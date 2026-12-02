"""D586: funding bounds using actual PAPER fill times, observed public rates/marks.

No account settlement is inferred. D537's historical hourly scenario contract
is preserved. This path is a read-only reconciliation for CLOSED positions.
"""
from __future__ import annotations

from bisect import bisect_left, bisect_right
from decimal import Decimal, ROUND_FLOOR, ROUND_CEILING, localcontext
from pathlib import Path

from .j3_funding_replay_d537 import ObservedFundingHistory
from .j3_long_history_d528 import load_plan
from .j4_private_paper_ws_operator_d425 import _private_directory
from .market_data import DataValidationError, interval_duration_ms
from .paper_position_inspection import inspect_paper_position
from .synthetic_cost_scenarios import _amount, _EXACT_CONTEXT
from .synthetic_order_lifecycle import PaperOrderEventKind, PaperVenue

GUARD_MS = 5000
_QUANT = Decimal("1e-18")
_MAX_FILLS = 100_000


def _report(status, *, count=None, low=None, high=None):
    def v(x):
        return None if x is None else format(x, "f")
    return {
        "schema_version": "d586-observed-paper-funding-bounds-v1",
        "status": status, "observed_exposed_events": count,
        "conditional_signed_funding_cost_low_quote": v(low),
        "conditional_signed_funding_cost_high_quote": v(high),
        "funding_calendar_verified": False, "funding_settlement_verified": False,
        "orders_sent": False,
    }


def closed_fill_funding_bounds(*, history: ObservedFundingHistory, side: str,
                              opened_at_ms: int, initial_units: Decimal,
                              exit_fills: tuple[tuple[int, Decimal], ...]) -> dict:
    """Positive cost = debit; negative = credit; uncertainty spans +/-5 sec.

    Rate comes from historical published events, NOT indicative WS rates.
    Use the range of every observed mark bar touching that time window.
    Exposure may differ if opening/partial/closing falls in the uncertainty
    window. No event found in a complete query is NOT a verified zero fee.
    """
    if (type(history) is not ObservedFundingHistory or side not in ("LONG", "SHORT")
            or type(opened_at_ms) is not int or opened_at_ms <= 2 * GUARD_MS
            or type(exit_fills) is not tuple or not 1 <= len(exit_fills) <= _MAX_FILLS):
        raise DataValidationError("D586 explicit closed fill trace required")
    _amount(initial_units, "funding opening quantity")
    times, cumulative = [], [Decimal(0)]
    with localcontext(_EXACT_CONTEXT):
        previous = opened_at_ms
        for item in exit_fills:
            if (type(item) is not tuple or len(item) != 2 or type(item[0]) is not int
                    or not opened_at_ms < item[0] or item[0] < previous):
                raise DataValidationError("D586 exit chronology invalid")
            t, qty = item
            _amount(qty, "funding exit quantity")
            cumulative.append(cumulative[-1] + qty)
            if cumulative[-1] > initial_units:
                raise DataValidationError("D586 overfilled funding trace")
            times.append(t)
            previous = t
        if cumulative[-1] != initial_units:
            raise DataValidationError("D586 closed trace must conserve quantity")
        closed_at_ms = times[-1]
        if (history.start > opened_at_ms - 2 * GUARD_MS
                or history.end <= closed_at_ms + 2 * GUARD_MS):
            return _report("observation_range_unavailable")
        if not history.query_complete:
            return _report("funding_query_incomplete")
        low = high = Decimal(0)
        count = 0
        sign = Decimal(1 if side == "LONG" else -1)
        a = bisect_left(history.times, opened_at_ms - GUARD_MS)
        b = bisect_right(history.times, closed_at_ms + GUARD_MS)
        for t, rate in history.rates[a:b]:
            earliest, latest = t - GUARD_MS, t + GUARD_MS
            qmax = (initial_units - cumulative[bisect_left(times, earliest)]
                    if opened_at_ms <= latest else Decimal(0))
            if qmax == 0:
                continue
            qmin = (initial_units - cumulative[bisect_right(times, latest)]
                    if opened_at_ms < earliest else Decimal(0))
            count += 1
            start = earliest // history.duration * history.duration
            end = latest // history.duration * history.duration
            marks = [history.marks.get(x) for x in range(start, end + 1, history.duration)]
            if any(m is None for m in marks):
                return _report("mark_window_incomplete")
            mark_low = min(m[0] for m in marks)
            mark_high = max(m[1] for m in marks)
            x = sign * rate * qmin * mark_low
            y = sign * rate * qmax * mark_high
            low += min(x, y).quantize(_QUANT, rounding=ROUND_FLOOR)
            high += max(x, y).quantize(_QUANT, rounding=ROUND_CEILING)
        return _report("observed_event_conditional_bounds" if count else
                       "no_observed_event_in_covered_query", count=count, low=low, high=high)


def read_closed_position_funding(*, paper_directory: Path, history_directory: Path,
                                 position_id: str, resolution: str = "1h") -> dict:
    """Read exact AUTO2/AUTO4 journals and D536 archive; no new GET or write."""
    paper = _private_directory(paper_directory)
    home = _private_directory(history_directory)
    if resolution not in ("1h", "5m"):
        raise DataValidationError("D586 supported mark resolution required")
    plan = load_plan(home)
    inspection = inspect_paper_position(
        paper / "paper-positions.sqlite", position_id,
        opening_order_path=paper / "paper-orders.sqlite",
    )
    view = inspection.balance
    if (not inspection.opening_order_cross_checked or view.venue is not PaperVenue.BYBIT_V5
            or view.opening_margin_intent is None
            or view.opening_margin_intent.quote_currency != "USDT"):
        raise DataValidationError("D586 USDT linear checked PAPER position required")
    report = {"symbol": view.symbol, "side": view.side.value,
              "opened_at_ms": view.opened_at_ms, "checkpoint_ms": view.as_of_ms,
              "source_mode": plan.source_mode, "plan_sha256": plan.digest,
              "archive_cutoff_ms": plan.cutoff_ms, "mark_resolution": resolution,
              "public_gets": 0}
    if view.confirmed_remaining_units != 0:
        return {**report, **_report("active_position_not_finalized")}
    fills = tuple(sorted((e.event_at_ms, e.filled_units)
                         for order in view.exit_orders for e in order.events
                         if e.kind is PaperOrderEventKind.FILL))
    if not fills or sum((q for _, q in fills), Decimal(0)) != view.initial_confirmed_units:
        raise DataValidationError("D586 checked position lacks closed quantity trace")
    closed_at = fills[-1][0]
    duration = interval_duration_ms(resolution)
    start = (view.opened_at_ms - 2 * GUARD_MS) // duration * duration
    end = ((closed_at + 2 * GUARD_MS) // duration + 1) * duration
    member_launch = dict(plan.members).get(view.symbol)
    if member_launch is None or start < member_launch or end > plan.cutoff_ms:
        return {**report, **_report("archive_range_unavailable")}
    # D536 retains up to MAX_DAYS; do not ask it for an unplanned old window.
    from .j3_long_history_d528 import MAX_DAYS, DAY
    if start < plan.cutoff_ms - MAX_DAYS * DAY:
        return {**report, **_report("archive_range_unavailable")}
    history = ObservedFundingHistory.load(home, plan, view.symbol, start, end, resolution)
    bounds = closed_fill_funding_bounds(history=history, side=view.side.value,
                                       opened_at_ms=view.opened_at_ms,
                                       initial_units=view.initial_confirmed_units,
                                       exit_fills=fills)
    return {**report, **bounds, "source_manifest": history.manifest}
