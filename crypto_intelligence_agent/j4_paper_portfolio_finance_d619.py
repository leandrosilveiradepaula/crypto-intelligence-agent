"""D619: read-only chronological PAPER portfolio finance from checked fills.

Uses the existing AUTO2/AUTO4 journals and D454 frozen policy; no new trading
ledger, admission rule, orders, profile writes or network calls. A reference
bankroll is explicitly hypothetical. No mark-to-market equity, funding
settlement, account balance or venue protection is inferred.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, localcontext, ROUND_HALF_EVEN
from hashlib import sha256
import json
from pathlib import Path

from .bybit_usdt_financial_reference_d585 import reference_isolated_liquidation
from .j4_automatic_entry_materializer_d448 import _read_plan, _read_policy
from .j4_paper_conditional_pnl_d454 import (
    _checked_daily_record_inputs, _conditional_pnl_from_verified_policy,
)
from .j4_paper_funding_reconciliation_d586 import (
    GUARD_MS, read_closed_position_funding,
)
from .j4_private_paper_ws_operator_d425 import _private_directory
from .market_data import DataValidationError, interval_duration_ms
from .paper_order_store import _TABLES as ORDER_TABLES, _VERSION as ORDER_VERSION
from .paper_position_inspection import _checked_path, _crosscheck_opening, _read_database
from .paper_position_reservations import (
    SQLitePaperPositionJournal, _balance, _TABLES as POSITION_TABLES,
    _VERSION as POSITION_VERSION,
)
from .synthetic_cost_scenarios import (
    BPS_DENOMINATOR, SyntheticCostScenario, evaluate_synthetic_costs,
    _amount, _rate,
)
from .synthetic_intrabar_barriers import ResearchDirection
from .synthetic_manual_exit_replay import _EXACT_CONTEXT
from .synthetic_order_lifecycle import PaperOrderEventKind, PaperVenue

MAX_POSITIONS = 4096
MAX_FILLS = 100_000
MAX_UTC_MS = 253_402_300_799_999
ZERO = Decimal(0)


def _v(value):
    return None if value is None else format(value, "f")


def _display(value):
    # Margin allocation can be nonterminating; retain precision internally.
    return _v(value.quantize(Decimal("1e-18"), rounding=ROUND_HALF_EVEN))


@dataclass(frozen=True)
class ExitFill:
    at_ms: int
    units: Decimal
    price: Decimal


@dataclass(frozen=True)
class PaperTrace:
    position_id: str
    symbol: str
    side: str
    opened_at_ms: int
    checkpoint_ms: int
    units: Decimal
    entry_price: Decimal
    margin: Decimal
    leverage: int
    stop: Decimal
    entry_fee_bps: Decimal
    exit_fee_bps: Decimal
    entry_slip_bps: Decimal
    exit_slip_bps: Decimal
    exits: tuple[ExitFill, ...]
    remaining: Decimal
    runner_filled: Decimal = ZERO
    stop_filled: Decimal = ZERO


def _validate_trace(t):
    if (type(t) is not PaperTrace or type(t.position_id) is not str
            or not t.position_id or type(t.symbol) is not str or not t.symbol
            or t.side not in ("LONG", "SHORT")
            or type(t.leverage) is not int or not 1 <= t.leverage <= 200
            or type(t.opened_at_ms) is not int or type(t.checkpoint_ms) is not int
            or not 2 * GUARD_MS < t.opened_at_ms <= t.checkpoint_ms <= MAX_UTC_MS
            or type(t.exits) is not tuple or len(t.exits) > MAX_FILLS):
        raise DataValidationError("D619 invalid checked trace")
    for v in (t.units, t.entry_price, t.margin, t.stop):
        _amount(v, "D619 positive trace amount")
    for v in (t.entry_fee_bps, t.exit_fee_bps, t.entry_slip_bps, t.exit_slip_bps):
        _rate(v, "D619 assumed basis points", signed=False)
    for v in (t.remaining, t.runner_filled, t.stop_filled):
        if type(v) is not Decimal or not v.is_finite() or v < 0:
            raise DataValidationError("D619 invalid remaining or exit quantity")
        if v:
            _amount(v, "D619 bounded remaining/exit quantity")
        if v > t.units:
            raise DataValidationError("D619 invalid remaining or exit quantity")
    prior = t.opened_at_ms
    total = ZERO
    for f in t.exits:
        if (type(f) is not ExitFill or type(f.at_ms) is not int
                or not t.opened_at_ms < f.at_ms <= t.checkpoint_ms
                or f.at_ms < prior):
            raise DataValidationError("D619 invalid exit chronology")
        _amount(f.units, "D619 exit units")
        _amount(f.price, "D619 exit reference price")
        total += f.units
        prior = f.at_ms
    if (total + t.remaining != t.units
            or t.runner_filled + t.stop_filled > total):
        raise DataValidationError("D619 exit quantity conservation failed")


def _flows(t):
    """Full opening cost once; exit costs on each actual hypothetical fill."""
    entry_notional = t.entry_price * t.units
    entry_fee = entry_notional * t.entry_fee_bps / BPS_DENOMINATOR
    entry_slip = entry_notional * t.entry_slip_bps / BPS_DENOMINATOR
    result = [(t.opened_at_ms, t.units, ZERO, entry_fee, entry_slip)]
    direction = ResearchDirection.LONG if t.side == "LONG" else ResearchDirection.SHORT
    sign = Decimal(1 if t.side == "LONG" else -1)
    for f in t.exits:
        costs = evaluate_synthetic_costs(SyntheticCostScenario(
            direction=direction, entry_at_ms=t.opened_at_ms, exit_at_ms=f.at_ms,
            entry_hypothetical_notional_quote_units=t.entry_price * f.units,
            exit_hypothetical_notional_quote_units=f.price * f.units,
            entry_fee_bps=t.entry_fee_bps, exit_fee_bps=t.exit_fee_bps,
            entry_adverse_slippage_bps=t.entry_slip_bps,
            exit_adverse_slippage_bps=t.exit_slip_bps,
        ))
        result.append((f.at_ms, -f.units, sign * (f.price - t.entry_price) * f.units,
                       costs.exit_fee_units, costs.exit_slippage_cost_units))
    return result


def replay_portfolio(traces: tuple[PaperTrace, ...], *, bankroll: Decimal,
                     alternate_fee_bps: tuple[Decimal, Decimal] | None = None,
                     isolated_scenario_bps: tuple[Decimal, Decimal] | None = None):
    """Chronological observed-fill reference, not a counterfactual execution.

    Do not reject or reroute historical fills when a reference capital breach
    is observed. Same-millisecond events are grouped, with a conservative
    upper bound for occupancy if openings precede releases. Margin is
    allocated proportionally to remaining units, using original requested
    margin; not exchange margin or mark-based valuation.
    """
    _amount(bankroll, "D619 reference bankroll")
    if type(traces) is not tuple or len(traces) > MAX_POSITIONS:
        raise DataValidationError("D619 bounded trace inventory required")
    for scenario in (alternate_fee_bps, isolated_scenario_bps):
        if scenario is not None:
            if type(scenario) is not tuple or len(scenario) != 2:
                raise DataValidationError("D619 explicit two-rate scenario required")
            for rate in scenario:
                _rate(rate, "D619 scenario rate", signed=False)
    with localcontext(_EXACT_CONTEXT):
        by_id = {}
        events = defaultdict(list)
        gross = fees = slip = alt_fees = ZERO
        liquidation = Counter()
        position_results = Counter()
        for t in traces:
            _validate_trace(t)
            if t.position_id in by_id:
                raise DataValidationError("D619 duplicate position identity")
            by_id[t.position_id] = t
            flows = _flows(t)
            for at, dq, g, f, s in flows:
                events[at].append((t.position_id, dq, g, f, s))
                gross += g
                fees += f
                slip += s
            position_net = sum((g-f-s for _,_,g,f,s in flows), ZERO)
            if t.remaining == 0:
                position_results["closed"] += 1
                position_results["winner" if position_net > 0 else
                                 "loser" if position_net < 0 else "flat"] += 1
            else:
                position_results["open"] += 1
            if len(t.exits) > 1:
                position_results["multiple_exit_fills"] += 1
            if t.runner_filled > 0:
                position_results["runner_fill"] += 1
            if t.stop_filled > 0:
                position_results["protective_stop_fill"] += 1
            if alternate_fee_bps is not None:
                a, b = alternate_fee_bps
                alt_fees += (t.units*t.entry_price*a +
                             sum((f.units*f.price*b for f in t.exits), ZERO))/BPS_DENOMINATOR
            if isolated_scenario_bps is not None:
                mm, taker = isolated_scenario_bps
                x = reference_isolated_liquidation(
                    side=t.side, leverage=t.leverage, entry_price=t.entry_price,
                    units=t.units, maintenance_bps=mm, mm_deduction_quote=ZERO,
                    extra_margin_quote=ZERO, taker_bps=taker, stop_mark_price=t.stop,
                )
                liquidation[x.stop_relation] += 1
        if sum(map(len, events.values())) > MAX_FILLS:
            raise DataValidationError("D619 portfolio fill budget exceeded")
        active = {}
        balance = peak = bankroll
        drawdown = peak_margin = peak_gross = peak_count = ZERO
        peak_margin_upper = peak_gross_upper = peak_count_upper = ZERO
        min_free = bankroll
        capital_breach_groups = ambiguous_groups = 0
        max_symbol_concentration = ZERO
        max_abs_directional_notional = ZERO
        margin_used = gross_open = ZERO

        def exposure():
            m = n = signed = ZERO
            symbols = defaultdict(lambda: ZERO)
            for pid, qty in active.items():
                t = by_id[pid]
                value = qty * t.entry_price
                m += t.margin * qty / t.units
                n += value
                signed += value if t.side == "LONG" else -value
                symbols[t.symbol] += value
            concentration = max(symbols.values(), default=ZERO)/n if n else ZERO
            return m, n, signed, concentration

        for at in sorted(events):
            group = events[at]
            openings = [(pid, dq) for pid, dq, *_ in group if dq > 0]
            reductions = [(pid, dq) for pid, dq, *_ in group if dq < 0]
            if openings and reductions:
                ambiguous_groups += 1
            peak_margin_upper = max(peak_margin_upper,
                                    margin_used + sum((by_id[pid].margin for pid,_ in openings), ZERO))
            peak_gross_upper = max(peak_gross_upper,
                                   gross_open + sum((by_id[pid].entry_price*q for pid,q in openings), ZERO))
            peak_count_upper = max(peak_count_upper, len(active) + len(openings))
            for pid, dq in openings:
                if pid in active:
                    raise DataValidationError("D619 duplicated opening")
                active[pid] = dq
            for pid, dq in reductions:
                if pid not in active or active[pid] + dq < 0:
                    raise DataValidationError("D619 overfilled portfolio position")
                active[pid] += dq
                if active[pid] == 0:
                    del active[pid]
            balance += sum((g-f-s for _,_,g,f,s in group), ZERO)
            peak = max(peak, balance)
            drawdown = max(drawdown, peak-balance)
            margin_used, gross_open, signed, concentration = exposure()
            peak_margin = max(peak_margin, margin_used)
            peak_gross = max(peak_gross, gross_open)
            peak_count = max(peak_count, len(active))
            max_abs_directional_notional = max(max_abs_directional_notional, abs(signed))
            max_symbol_concentration = max(max_symbol_concentration, concentration)
            free = balance-margin_used
            min_free = min(min_free, free)
            capital_breach_groups += free < 0
        if active != {t.position_id:t.remaining for t in traces if t.remaining}:
            raise DataValidationError("D619 final portfolio quantity mismatch")
        if balance != bankroll+gross-fees-slip:
            raise DataValidationError("D619 cashflow conservation failed")
        return {
            "schema_version":"d619-chronological-paper-finance-v1",
            "positions":len(traces), "position_results":dict(position_results),
            "fill_events":sum(map(len,events.values())),
            "reference_bankroll_quote":_v(bankroll),
            "gross_realized_quote":_v(gross), "modeled_fees_quote":_v(fees),
            "modeled_slippage_quote":_v(slip),
            "cashflow_before_funding_quote":_v(gross-fees-slip),
            "reference_balance_before_funding_quote":_v(balance),
            "realized_cashflow_drawdown_quote":_v(drawdown),
            "remaining_requested_margin_pro_rata_quote":_display(margin_used),
            "reference_free_capital_before_funding_quote":_display(balance-margin_used),
            "minimum_reference_free_capital_quote":_display(min_free),
            "peak_requested_margin_pro_rata_quote":_display(peak_margin),
            "peak_requested_margin_upper_bound_quote":_display(peak_margin_upper),
            "remaining_entry_notional_quote":_v(gross_open),
            "peak_entry_notional_quote":_v(peak_gross),
            "peak_entry_notional_upper_bound_quote":_v(peak_gross_upper),
            "peak_active_positions":int(peak_count),
            "peak_active_positions_upper_bound":int(peak_count_upper),
            "same_ms_open_and_exit_groups":ambiguous_groups,
            "capital_breach_timestamp_groups":capital_breach_groups,
            "max_symbol_entry_notional_share_pct":_display(max_symbol_concentration*100),
            "max_abs_directional_entry_notional_quote":_v(max_abs_directional_notional),
            "alternate_same_fill_fee_scenario":None if alternate_fee_bps is None else {
                "entry_fee_bps":_v(alternate_fee_bps[0]),"exit_fee_bps":_v(alternate_fee_bps[1]),
                "modeled_fees_quote":_v(alt_fees),
                "cashflow_before_funding_quote":_v(gross-alt_fees-slip),
                "maker_fill_achievability_verified":False,
            },
            "fixed_tier_isolated_scenario":None if isolated_scenario_bps is None else {
                "maintenance_bps":_v(isolated_scenario_bps[0]),"taker_bps":_v(isolated_scenario_bps[1]),
                "assumed_extra_margin_quote":"0","assumed_maintenance_deduction_quote":"0",
                "initial_stop_relations":dict(liquidation),
            },
            "funding_settlement_verified":False,"venue_fee_schedule_verified":False,
            "liquidation_verified":False,"mark_to_market_equity_available":False,
            "correlation_verified":False,"account_balance_verified":False,
            "counterfactual_orders_simulated":False,"pending_intent_margin_included":False,
            "approved_for_live_use":False,"orders_sent":False,
        }


def _inventory(conn):
    rows = tuple(tuple(row) for row in conn.execute(
        "SELECT position_id,digest,checkpoint_at_ms FROM paper_positions "
        "ORDER BY position_id LIMIT ?", (MAX_POSITIONS+1,)))
    if len(rows)>MAX_POSITIONS:
        raise DataValidationError("D619 inventory exceeds bounded replay")
    return rows


def _inventory_digest(rows):
    return sha256(json.dumps(rows, ensure_ascii=True, separators=(",", ":")).encode()).hexdigest()


def _trace_from_checked(home,orders,positions,pid):
    record=SQLitePaperPositionJournal._read(positions,pid)
    view=_balance(record)
    opening,receipt=_crosscheck_opening(orders,record)
    trace,plan,_=_trace_from_verified_record(home,record,view,opening,receipt)
    return trace,plan


def _trace_from_verified_record(home,record,view,opening,receipt,*,admission_at_ms=None):
    """Construct the existing D619 trace from one already checked DB replay.

    Admission additionally applies every D568 original-plan and chronology
    check. The D448 sidecar is read once, not cached between calls. Preserve
    D454 independent cashflow conservation before returning canonical flows.
    """
    if (receipt is None or view.venue is not PaperVenue.BYBIT_V5
            or receipt.quote_currency!="USDT"):
        raise DataValidationError("D619 checked USDT PAPER only")
    if admission_at_ms is None:
        plan=_read_plan(home,opening.intent,receipt)
        policy=_read_policy(plan["policy"])
    else:
        plan,policy,_,_=_checked_daily_record_inputs(
            home=home,record=record,view=view,now_ms=admission_at_ms)
    pnl=_conditional_pnl_from_verified_policy(view,opening,receipt,policy)
    b=pnl.cost_basis
    if b is None:
        raise DataValidationError("D619 unpriced fill; no complete portfolio result")
    pid=view.position_id
    if (plan["position_id"] != pid or plan["symbol"] != view.symbol
            or plan["side"] != view.side.value or plan["plan_version"] != view.plan_version):
        raise DataValidationError("D619 plan identity mismatch")
    fills=tuple(sorted((ExitFill(e.event_at_ms,e.filled_units,e.hypothetical_reference_price_quote)
        for order in view.exit_orders for e in order.events
        if e.kind is PaperOrderEventKind.FILL),key=lambda f:f.at_ms))
    t=PaperTrace(pid,view.symbol,view.side.value,view.opened_at_ms,view.as_of_ms,
                 view.initial_confirmed_units,b.entry_reference_price_quote,
                 b.requested_margin_quote,view.leverage_at_intent,
                 Decimal(plan["stop_mark_price"]),b.entry_fee_bps,b.exit_fee_bps,
                 b.entry_slippage_bps,b.exit_slippage_bps,fills,
                 view.confirmed_remaining_units,view.runner_filled_units,
                 view.protective_filled_units)
    with localcontext(_EXACT_CONTEXT):
        _validate_trace(t)
        flows=tuple(_flows(t))
        net=sum((g-f-s for _,_,g,f,s in flows),ZERO)
        if net != pnl.conditional_realized_before_funding_quote-pnl.outstanding_entry_cost_quote:
            raise DataValidationError("D619 D454 reference cashflow mismatch")
    return t,plan,flows


def read_protected_trace(paper_directory: Path,position_id: str, *, expected_route=None):
    """Single checked opt-in position, original plan/route cross-checked."""
    from .j4_automatic_entry_materializer_d448 import _expected_route, _read_policy
    home=_private_directory(paper_directory)
    op,pp=home/"paper-orders.sqlite",home/"paper-positions.sqlite"
    if _checked_path(op)==_checked_path(pp):
        raise DataValidationError("D622 independent journals required")
    with _read_database(op,ORDER_TABLES,"paper_order_meta",ORDER_VERSION) as orders, \
         _read_database(pp,POSITION_TABLES,"paper_position_meta",POSITION_VERSION) as positions:
        trace,plan=_trace_from_checked(home,orders,positions,position_id)
    if not _read_policy(plan["policy"]).protect_partial_profit:
        raise DataValidationError("D622 protection was not frozen at opening")
    if expected_route is not None and _expected_route(plan)!=expected_route:
        raise DataValidationError("D622 route differs from original frozen plan")
    return trace


def read_traces(paper_directory: Path):
    """Checked position inventory, reusing D454 and matching its cashflow.
    Independent read-only DB transactions, not a cross-database atomic snapshot.
    """
    home = _private_directory(paper_directory)
    op, pp = home/"paper-orders.sqlite",home/"paper-positions.sqlite"
    if _checked_path(op)==_checked_path(pp):
        raise DataValidationError("D619 independent journals required")
    traces=[]
    with _read_database(op,ORDER_TABLES,"paper_order_meta",ORDER_VERSION) as orders, \
         _read_database(pp,POSITION_TABLES,"paper_position_meta",POSITION_VERSION) as positions:
        inventory=_inventory(positions)
        for pid, _, _ in inventory:
            t,_=_trace_from_checked(home,orders,positions,pid)
            traces.append(t)
    return tuple(traces),_inventory_digest(inventory)


def funding_coverage(traces, *, paper_directory: Path, history_directory: Path | None,
                     resolution: str):
    """Use D586 published-rate bounds where available; plan only uncovered windows."""
    if resolution not in ("1h","5m"):
        raise DataValidationError("D619 unsupported mark resolution")
    duration=interval_duration_ms(resolution)
    statuses=Counter()
    gaps=defaultdict(list)
    lo=hi=ZERO
    complete=bool(traces)
    with localcontext(_EXACT_CONTEXT):
        for t in traces:
            last=t.checkpoint_ms if t.remaining else t.exits[-1].at_ms
            if t.remaining:
                status="active_position_not_finalized"
                row=None
            elif history_directory is None:
                status="history_not_provided"
                row=None
            else:
                row=read_closed_position_funding(
                    paper_directory=paper_directory,history_directory=history_directory,
                    position_id=t.position_id,resolution=resolution)
                if (row["symbol"]!=t.symbol or row["side"]!=t.side or
                    row["opened_at_ms"]!=t.opened_at_ms or row["checkpoint_ms"]!=t.checkpoint_ms):
                    raise DataValidationError("D619 funding snapshot mismatch")
                status=row["status"]
            statuses[status]+=1
            if row is not None and status in ("observed_event_conditional_bounds",
                                                "no_observed_event_in_covered_query"):
                lo+=Decimal(row["conditional_signed_funding_cost_low_quote"])
                hi+=Decimal(row["conditional_signed_funding_cost_high_quote"])
            else:
                complete=False
                start=(t.opened_at_ms-2*GUARD_MS)//duration*duration
                end=((last+2*GUARD_MS)//duration+1)*duration
                gaps[t.symbol].append((start,end))
        windows=[]
        for symbol in sorted(gaps):
            merged=[]
            for a,b in sorted(gaps[symbol]):
                if merged and a<=merged[-1][1]:
                    merged[-1]=(merged[-1][0],max(b,merged[-1][1]))
                else:
                    merged.append((a,b))
            windows.extend({"symbol":symbol,"start_ms":a,"end_ms_exclusive":b}
                           for a,b in merged)
        return {
            "status_counts":dict(statuses),"mark_resolution":resolution,
            "all_filled_positions_conditionally_covered":complete,
            "conditional_funding_cost_low_quote":_v(lo) if complete else None,
            "conditional_funding_cost_high_quote":_v(hi) if complete else None,
            "uncovered_symbol_windows":windows,
            "funding_calendar_verified":False,"funding_settlement_verified":False,
            "public_gets":0,"orders_sent":False,
        }


def read_portfolio(*, paper_directory: Path, bankroll: Decimal,
                   history_directory: Path | None = None, resolution="5m",
                   alternate_fee_bps=None, isolated_scenario_bps=None,
                   audit_funding_capture=False, j2_history_directory: Path | None = None,
                   recent_funding_cutoff_ms: int | None = None,
                   recent_funding_directory: Path | None = None,
                   recent_funding_plan_sha256: str | None = None,
                   recent_funding_supplemental_plan_sha256s: tuple[str,...] = (),
                   audit_winners=False, include_trade_dashboard=False):
    home=_private_directory(paper_directory)
    position_funding={} if include_trade_dashboard else None
    funding_kwargs={"position_funding":position_funding} if include_trade_dashboard else {}
    traces,digest=read_traces(home)
    report=replay_portfolio(traces,bankroll=bankroll,alternate_fee_bps=alternate_fee_bps,
                            isolated_scenario_bps=isolated_scenario_bps)
    funding=funding_coverage(traces,paper_directory=home,history_directory=history_directory,
                             resolution=resolution)
    context={}
    if (type(recent_funding_supplemental_plan_sha256s) is not tuple
            or recent_funding_supplemental_plan_sha256s and recent_funding_plan_sha256 is None):
        raise DataValidationError("D635 supplemental funding requires an explicit primary plan")
    if recent_funding_directory is not None and recent_funding_cutoff_ms is None and recent_funding_plan_sha256 is None:
        raise DataValidationError("D621 explicit recent funding cutoff or frozen plan required")
    if (recent_funding_cutoff_ms is not None or recent_funding_plan_sha256 is not None) and history_directory is not None:
        raise DataValidationError("D621 select one funding source; do not mix archives")
    if recent_funding_plan_sha256 is not None:
        if recent_funding_cutoff_ms is not None or recent_funding_directory is None:
            raise DataValidationError("D629 frozen plan has its own cutoff and evidence directory")
        if recent_funding_supplemental_plan_sha256s:
            from .j4_funding_cohorts_d635 import assess_frozen_cohorts
            recent=assess_frozen_cohorts(traces,evidence_directory=recent_funding_directory,
                    plan_sha256s=(recent_funding_plan_sha256,*recent_funding_supplemental_plan_sha256s),**funding_kwargs)
        else:
            from .j4_paper_recent_funding_d621 import assess_frozen_funding_against_inventory
            recent=assess_frozen_funding_against_inventory(traces,
                    evidence_directory=recent_funding_directory,plan_sha256=recent_funding_plan_sha256,**funding_kwargs)
        context["recent_funding"]=recent
        funding=recent
    elif recent_funding_cutoff_ms is not None:
        from .j4_paper_recent_funding_d621 import assess_recent_funding
        recent,_=assess_recent_funding(traces,evidence_directory=recent_funding_directory,
                            closed_before_ms=recent_funding_cutoff_ms,**funding_kwargs)
        context["recent_funding"]=recent
        funding=recent
    if audit_winners:
        from .j4_paper_protection_finance_d622 import audit_winner_management
        context["winner_management"]=audit_winner_management(traces)
    if traces and (audit_funding_capture or j2_history_directory is not None):
        from .j4_paper_market_context_d620 import read_schedule_exposure, read_portfolio_correlations
        cutoff=max(t.checkpoint_ms for t in traces)
        if audit_funding_capture:
            context["funding_schedule_evidence"]=read_schedule_exposure(
                traces,paper_directory=home,cutoff_ms=cutoff)
        if j2_history_directory is not None:
            context.update(read_portfolio_correlations(
                traces,history_directory=j2_history_directory,cutoff_ms=cutoff))
    with _read_database(home/"paper-positions.sqlite",POSITION_TABLES,
                        "paper_position_meta",POSITION_VERSION) as conn:
        checked_inventory=_inventory(conn)
        if _inventory_digest(checked_inventory) != digest:
            raise DataValidationError("D619 inventory changed during read; no stable report")
    with localcontext(_EXACT_CONTEXT):
        net=Decimal(report["cashflow_before_funding_quote"])
        low=funding["conditional_funding_cost_low_quote"]
        high=funding["conditional_funding_cost_high_quote"]
        after={"conditional_cashflow_after_funding_low_quote":None if high is None else _v(net-Decimal(high)),
               "conditional_cashflow_after_funding_high_quote":None if low is None else _v(net-Decimal(low))}
    if include_trade_dashboard:
        from .paper_trade_dashboard_d649 import build_trade_dashboard
        # Same opaque revision as D637 session/history, from the exact
        # inventory already rechecked above; no separate database snapshot.
        ordered=tuple((pid,checkpoint,d) for pid,d,checkpoint in
                      sorted(checked_inventory,key=lambda x:(x[2],x[0]),reverse=True))
        context["trade_dashboard"]={**build_trade_dashboard(traces,report,position_funding,funding),
                                    "history_revision":_inventory_digest(ordered)}
    return {**report,**after,**context,"funding":funding,"position_inventory_sha256":digest,
            "position_inventory_stable_on_readback":True,
            "cross_database_atomic_snapshot_claimed":False,
            "profile_modified":False,"public_gets":0}
