"""D454: conditional realized PAPER PnL from immutable priced AUTO2/AUTO4 fills.

No extra financial ledger. Every price must be part of the canonical FILL
event persisted by D448 or D394 and matched against exact AUTO2 opening and
D448 immutable policy. BBO and fee/slippage models are HYPOTHETICAL only.
Funding, liquidation, taxes and venue-native execution remain UNKNOWN.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, localcontext
from pathlib import Path

from .j4_automatic_entry_materializer_d448 import _read_plan, _read_policy
from .j4_private_paper_ws_operator_d425 import _private_directory, _JOURNAL
from .market_data import DataGapError, DataValidationError
from .paper_margin_receipt import META_PREFIX, PaperMarginIntentReceipt
from .paper_order_store import (
    SQLitePaperOrderJournal, _TABLES as _ORDER_TABLES, _VERSION as _ORDER_VERSION,
)
from .paper_position_inspection import (
    _checked_path, _crosscheck_opening, _read_database,
    _validate_explicit_position_ids, inspect_paper_position,
)
from .paper_position_reservations import (
    SQLitePaperPositionJournal, _balance, _TABLES as _POSITION_TABLES,
    _VERSION as _POSITION_VERSION,
)
from .synthetic_cost_scenarios import (
    BPS_DENOMINATOR, SyntheticCostScenario, evaluate_synthetic_costs,
)
from .synthetic_partial_exits import SyntheticExitPlan
from .synthetic_intrabar_barriers import ResearchDirection
from .synthetic_manual_exit_replay import _EXACT_CONTEXT
from .synthetic_order_lifecycle import PaperOrderEventKind, PaperVenue
from .synthetic_position_state import SyntheticSide


@dataclass(frozen=True)
class FrozenPaperCostBasis:
    """D584: display-only notionals and rates from the same immutable fills."""
    as_of_ms: int
    requested_margin_quote: Decimal
    allocated_margin_quote: Decimal
    sizing_notional_quote: Decimal
    entry_reference_price_quote: Decimal
    initial_entry_notional_quote: Decimal
    closed_entry_notional_quote: Decimal
    exit_reference_notional_quote: Decimal
    remaining_entry_notional_quote: Decimal
    entry_fee_bps: Decimal
    exit_fee_bps: Decimal
    entry_slippage_bps: Decimal
    exit_slippage_bps: Decimal

    def report(self, pnl):
        with localcontext(_EXACT_CONTEXT):
            gross = pnl.gross_realized_reference_quote
            net = pnl.conditional_realized_before_funding_quote
            fees = pnl.allocated_entry_fee_quote + pnl.exit_fee_quote
            slip = pnl.allocated_entry_slippage_quote + pnl.exit_slippage_quote
            if gross - fees - slip != net:
                raise DataValidationError("D584 inconsistent priced PAPER costs")
            def v(n):
                return format(n, "f")
            def pct(n, d):
                return v((100 * n / d).quantize(Decimal("0.000001"))) if d else None
            return {
                "schema_version": "d584-frozen-paper-cost-breakdown-v1",
                "as_of_ms": self.as_of_ms,
                "quote_currency": "USDT",
                "source": "immutable_paper_plan_and_reference_fills",
                "requested_margin_quote": v(self.requested_margin_quote),
                "allocated_margin_quote": v(self.allocated_margin_quote),
                "sizing_notional_quote": v(self.sizing_notional_quote),
                "entry_reference_price_quote": v(self.entry_reference_price_quote),
                "initial_entry_notional_quote": v(self.initial_entry_notional_quote),
                "closed_entry_notional_quote": v(self.closed_entry_notional_quote),
                "exit_reference_notional_quote": v(self.exit_reference_notional_quote),
                "remaining_entry_notional_quote": v(self.remaining_entry_notional_quote),
                "entry_fee_bps": v(self.entry_fee_bps),
                "exit_fee_bps": v(self.exit_fee_bps),
                "entry_slippage_bps": v(self.entry_slippage_bps),
                "exit_slippage_bps": v(self.exit_slippage_bps),
                "gross_realized_quote": v(gross),
                "entry_fee_allocated_quote": v(pnl.allocated_entry_fee_quote),
                "exit_fee_quote": v(pnl.exit_fee_quote),
                "entry_slippage_allocated_quote": v(pnl.allocated_entry_slippage_quote),
                "exit_slippage_quote": v(pnl.exit_slippage_quote),
                "total_fee_quote": v(fees),
                "total_slippage_quote": v(slip),
                "total_cost_quote": v(fees + slip),
                "net_before_funding_quote": v(net),
                "remaining_entry_cost_quote": v(pnl.outstanding_entry_cost_quote),
                # Closed PnL prorates entry costs; accumulated position cashflow
                # recognizes the whole hypothetical opening cost immediately.
                "accumulated_before_funding_quote": v(net - pnl.outstanding_entry_cost_quote),
                "roi_initial_margin_pct": pct(net, self.requested_margin_quote),
                "roi_closed_margin_pct": pct(net, self.allocated_margin_quote),
                "roi_accumulated_margin_pct": pct(net - pnl.outstanding_entry_cost_quote, self.requested_margin_quote),
                "closed_quantity_pct": pct(pnl.realized_exit_units, pnl.priced_entry_units),
                "leverage_at_intent": pnl.leverage_at_open,
                "venue_fee_schedule_verified": False,
                "funding_settlement_verified": False,
                "unrealized_mark_pnl_available": False,
                "orders_sent": False,
            }


@dataclass(frozen=True)
class ConditionalPaperPnL:
    """Not an account balance or net trading PnL; funding is never silently 0."""

    status: str
    priced_entry_units: Decimal | None
    realized_exit_units: Decimal
    gross_realized_reference_quote: Decimal | None
    allocated_entry_fee_quote: Decimal | None
    exit_fee_quote: Decimal | None
    allocated_entry_slippage_quote: Decimal | None
    exit_slippage_quote: Decimal | None
    conditional_realized_before_funding_quote: Decimal | None
    outstanding_entry_cost_quote: Decimal | None
    leverage_at_open: int | None
    priced_fill_events: int
    cost_basis: FrozenPaperCostBasis | None = None

    def sanitized_report(self) -> dict[str, object]:
        def v(number):
            return None if number is None else format(number, "f")
        return {
            "schema_version": "d454-paper-conditional-priced-fills-v1",
            "status": self.status,
            "priced_entry_units": v(self.priced_entry_units),
            "realized_exit_units": v(self.realized_exit_units),
            "gross_realized_reference_quote": v(self.gross_realized_reference_quote),
            "entry_fee_allocated_quote": v(self.allocated_entry_fee_quote),
            "exit_fee_quote": v(self.exit_fee_quote),
            "entry_slippage_allocated_quote": v(self.allocated_entry_slippage_quote),
            "exit_slippage_quote": v(self.exit_slippage_quote),
            "conditional_realized_before_funding_quote":
                v(self.conditional_realized_before_funding_quote),
            "outstanding_entry_cost_quote": v(self.outstanding_entry_cost_quote),
            "leverage_at_open": self.leverage_at_open,
            "priced_fill_events": self.priced_fill_events,
            "cost_breakdown": (None if self.cost_basis is None else self.cost_basis.report(self)),
            "funding_calendar_verified": False,
            "funding_settlement_unknown": True,
            "true_realized_net_pnl_available": False,
            "source_is_hypothetical_post_latency_bbo": True,
            "venue_fill_verified": False,
            "venue_fee_schedule_verified": False,
            "liquidation_verified": False,
            "orders_sent": False,
            "approved_for_live_use": False,
        }


def conditional_paper_pnl_from_existing_fills(
    *, private_paper_directory: Path, position_id: str,
) -> ConditionalPaperPnL:
    """Read through checked AUTO2+AUTO4 journals and original signed-like plan.

    A legacy quantity-only event returns no numeric price PnL. A pending
    REDUCE_ONLY has no simulated FILL, hence contributes zero realized units.
    All costs come from immutable D448 policy and the existing J3 cost model.
    """
    home = _private_directory(private_paper_directory)
    order_path = home / "paper-orders.sqlite"
    position_path = home / _JOURNAL
    view = inspect_paper_position(
        position_path, position_id, opening_order_path=order_path,
    ).balance
    if view.venue is not PaperVenue.BYBIT_V5:
        raise DataValidationError("D454 expects existing Bybit PAPER position only")
    with _read_database(
        order_path, _ORDER_TABLES, "paper_order_meta", _ORDER_VERSION,
    ) as conn:
        opening = SQLitePaperOrderJournal._checked_entry(
            conn, view.opening_intent_id,
        )
        row = conn.execute(
            "SELECT value FROM paper_order_meta WHERE key=?",
            (META_PREFIX + view.opening_intent_id,),
        ).fetchone()
        if row is None:
            raise DataValidationError("D454 missing original PAPER margin receipt")
        receipt = PaperMarginIntentReceipt.deserialize(row["value"])
        receipt.verify_intent(opening.intent)
    return _conditional_pnl_from_checked(home, view, opening, receipt)


def conditional_paper_pnls_from_existing_fills(
    *, private_paper_directory: Path, position_ids: tuple[str, ...],
) -> tuple[ConditionalPaperPnL, ...]:
    """Bounded read-only batch: validate each journal once per snapshot.

    All selected AUTO4 records and their AUTO2 openings/receipts are checked
    exactly as in the single-position reader. No persistent cache or skipped
    schema checks. The two databases are not an atomic cross-file snapshot.
    Every returned result has the original checked balance/checkpoint.
    """
    _validate_explicit_position_ids(position_ids)
    home = _private_directory(private_paper_directory)
    order_path = home / "paper-orders.sqlite"
    position_path = home / _JOURNAL
    if _checked_path(order_path) == _checked_path(position_path):
        raise DataValidationError("order and position journals must be independent")
    checked = []
    with _read_database(
        order_path, _ORDER_TABLES, "paper_order_meta", _ORDER_VERSION,
    ) as orders, _read_database(
        position_path, _POSITION_TABLES, "paper_position_meta", _POSITION_VERSION,
    ) as positions:
        for pid in position_ids:
            record = SQLitePaperPositionJournal._read(positions, pid)
            view = _balance(record)
            if view.venue is not PaperVenue.BYBIT_V5:
                raise DataValidationError("D454 expects existing Bybit PAPER position only")
            opening, receipt = _crosscheck_opening(orders, record)
            if receipt is None:
                raise DataValidationError("D454 missing original PAPER margin receipt")
            checked.append((view, opening, receipt))
    return tuple(
        _conditional_pnl_from_checked(home, view, opening, receipt)
        for view, opening, receipt in checked
    )


def _conditional_pnl_from_checked(home, view, opening, receipt) -> ConditionalPaperPnL:
    """Identical D454 arithmetic for single and batch checked snapshots."""
    planned = _read_plan(home, opening.intent, receipt)
    return _conditional_pnl_from_verified_policy(view, opening, receipt,
                                                  _read_policy(planned["policy"]))


def _conditional_pnl_from_verified_policy(view, opening, receipt, policy) -> ConditionalPaperPnL:
    """Internal arithmetic after the caller checked D448 in the same read."""
    entrance = [event for event in opening.events
                if event.kind is PaperOrderEventKind.FILL]
    exits = [
        (order.intent, event)
        for order in view.exit_orders
        for event in order.events
        if event.kind is PaperOrderEventKind.FILL
    ]
    exit_qty = sum((e.filled_units for _, e in exits), Decimal(0))
    if (len(entrance) != 1
            or entrance[0].filled_units != view.initial_confirmed_units
            or any(not event.event_at_ms >= entrance[0].event_at_ms
                   for _, event in exits)):
        raise DataValidationError("D454 inconsistent opening/exit FILL chronology")
    if (entrance[0].hypothetical_reference_price_quote is None
            or any(event.hypothetical_reference_price_quote is None
                   for _, event in exits)):
        return ConditionalPaperPnL(
            "legacy_unpriced_fill_no_pnl", None, exit_qty,
            None, None, None, None, None, None, None,
            view.leverage_at_intent, 0,
        )
    price = entrance[0].hypothetical_reference_price_quote
    direction = (ResearchDirection.LONG
                 if view.side is SyntheticSide.LONG else ResearchDirection.SHORT)
    multiplier = Decimal(1) if view.side is SyntheticSide.LONG else Decimal(-1)
    gross = entry_fee = exit_fee = entry_slip = exit_slip = exit_notional = Decimal(0)
    with localcontext(_EXACT_CONTEXT):
        for intent, event in exits:
            reference = event.hypothetical_reference_price_quote
            cost = evaluate_synthetic_costs(SyntheticCostScenario(
                direction=direction,
                entry_at_ms=entrance[0].event_at_ms,
                exit_at_ms=event.event_at_ms,
                entry_hypothetical_notional_quote_units=price * event.filled_units,
                exit_hypothetical_notional_quote_units=reference * event.filled_units,
                entry_fee_bps=policy.entry_fee_bps,
                exit_fee_bps=policy.exit_fee_bps,
                entry_adverse_slippage_bps=policy.entry_adverse_slippage_bps,
                exit_adverse_slippage_bps=policy.exit_adverse_slippage_bps,
            ))
            exit_notional += reference * event.filled_units
            gross += multiplier * (reference - price) * event.filled_units
            entry_fee += cost.entry_fee_units
            exit_fee += cost.exit_fee_units
            entry_slip += cost.entry_slippage_cost_units
            exit_slip += cost.exit_slippage_cost_units
        remaining = view.initial_confirmed_units - exit_qty
        outstanding_entry_cost = (price * remaining *
                                  (policy.entry_fee_bps +
                                   policy.entry_adverse_slippage_bps) / Decimal(10000))
        net = gross - entry_fee - exit_fee - entry_slip - exit_slip
        basis = None
        if receipt.quote_currency == "USDT":
            basis = FrozenPaperCostBasis(
                as_of_ms=view.as_of_ms,
                requested_margin_quote=receipt.requested_margin_quote,
                allocated_margin_quote=(receipt.requested_margin_quote * exit_qty /
                                        view.initial_confirmed_units),
                sizing_notional_quote=receipt.assumed_notional_quote,
                entry_reference_price_quote=price,
                initial_entry_notional_quote=price * view.initial_confirmed_units,
                closed_entry_notional_quote=price * exit_qty,
                exit_reference_notional_quote=exit_notional,
                remaining_entry_notional_quote=price * remaining,
                entry_fee_bps=policy.entry_fee_bps,
                exit_fee_bps=policy.exit_fee_bps,
                entry_slippage_bps=policy.entry_adverse_slippage_bps,
                exit_slippage_bps=policy.exit_adverse_slippage_bps,
            )
    return ConditionalPaperPnL(
        status="conditional_paper_reference_before_unverified_funding",
        priced_entry_units=view.initial_confirmed_units,
        realized_exit_units=exit_qty,
        gross_realized_reference_quote=gross,
        allocated_entry_fee_quote=entry_fee,
        exit_fee_quote=exit_fee,
        allocated_entry_slippage_quote=entry_slip,
        exit_slippage_quote=exit_slip,
        conditional_realized_before_funding_quote=net,
        outstanding_entry_cost_quote=outstanding_entry_cost,
        leverage_at_open=view.leverage_at_intent,
        priced_fill_events=1 + len(exits),
        cost_basis=basis,
    )



def _checked_daily_record_inputs(*, home: Path, record, view, now_ms: int):
    """D568 validation shared by daily loss and D630 portfolio admission.

    Re-read the original owner plan on every risk snapshot. These values
    remain local to that snapshot; they are never a persistent plan cache.
    """
    if (type(now_ms) is not int or not 0 < view.opened_at_ms <= view.as_of_ms <= now_ms
            or view.venue is not PaperVenue.BYBIT_V5
            or view.margin_quote_currency != "USDT"
            or record.opening_margin_intent is None
            or record.opening_margin_intent != view.opening_margin_intent):
        raise DataValidationError("D568 checked priced Bybit PAPER position required")
    planned = _read_plan(home, record.opening_intent, record.opening_margin_intent)
    policy = _read_policy(planned["policy"])
    if (planned["position_id"] != view.position_id
            or planned["plan_version"] != view.plan_version
            or planned["symbol"] != view.symbol
            or planned["side"] != view.side.value
            or record.opening_intent.requested_units != view.initial_confirmed_units
            or record.plan != SyntheticExitPlan(
                view.initial_confirmed_units, policy.tranches, policy.runner_floor_percent)
            or view.synthetic_lot_step_units != policy.synthetic_lot_step_units):
        raise DataValidationError("D568 original PAPER plan mismatch")
    entrance = tuple(e for e in record.opening_events if e.kind is PaperOrderEventKind.FILL)
    exits = tuple(e for order in view.exit_orders for e in order.events
                  if e.kind is PaperOrderEventKind.FILL)
    if (len(entrance) != 1 or entrance[0].event_at_ms != view.opened_at_ms
            or entrance[0].filled_units != view.initial_confirmed_units
            or any(not entrance[0].event_at_ms < e.event_at_ms <= view.as_of_ms
                   for e in exits)):
        raise DataValidationError("D568 invalid priced fill chronology")
    entry = entrance[0]
    if (entry.hypothetical_reference_price_quote is None
            or any(e.hypothetical_reference_price_quote is None for e in exits)):
        raise DataGapError("D568 unpriced PAPER fill cannot authorize loss budget")
    with localcontext(_EXACT_CONTEXT):
        if sum((e.filled_units for e in exits), Decimal(0)) != view.filled_exit_units:
            raise DataValidationError("D568 inconsistent exit quantity")
    return planned, policy, entry, exits


def _conditional_daily_cashflow_from_checked_record(
    *, home: Path, record, view, now_ms: int,
) -> Decimal:
    """D568: exact UTC-day simulated cashflow, full opening cost once.

    Preserve the original legacy admission behavior. D630 reuses its
    validations and canonical D619 flows when the optional budget is on.
    """
    _,policy,entry,exits=_checked_daily_record_inputs(
        home=home,record=record,view=view,now_ms=now_ms)
    day_start = now_ms // 86_400_000 * 86_400_000
    price = entry.hypothetical_reference_price_quote
    direction = ResearchDirection.LONG if view.side is SyntheticSide.LONG else ResearchDirection.SHORT
    sign = Decimal(1) if view.side is SyntheticSide.LONG else Decimal(-1)
    with localcontext(_EXACT_CONTEXT):
        cashflow = Decimal(0)
        if entry.event_at_ms >= day_start:
            cashflow -= (price * entry.filled_units *
                         (policy.entry_fee_bps + policy.entry_adverse_slippage_bps)
                         / BPS_DENOMINATOR)
        for event in exits:
            reference = event.hypothetical_reference_price_quote
            costs = evaluate_synthetic_costs(SyntheticCostScenario(
                direction=direction, entry_at_ms=entry.event_at_ms,
                exit_at_ms=event.event_at_ms,
                entry_hypothetical_notional_quote_units=price * event.filled_units,
                exit_hypothetical_notional_quote_units=reference * event.filled_units,
                entry_fee_bps=policy.entry_fee_bps, exit_fee_bps=policy.exit_fee_bps,
                entry_adverse_slippage_bps=policy.entry_adverse_slippage_bps,
                exit_adverse_slippage_bps=policy.exit_adverse_slippage_bps,
            ))
            if event.event_at_ms >= day_start:
                cashflow += (sign * (reference - price) * event.filled_units
                             - costs.exit_fee_units - costs.exit_slippage_cost_units)
        return cashflow
