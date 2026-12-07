"""D622: cost-aware protective stop and reference mark risk, PAPER only.

Pure calculation from frozen fill traces; no route mutation or order.
A stop trigger mark is not an execution price. Prospective tightening is
a pre-funding, assumed-fill diagnostic and never relaxes an original stop.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, replace
from decimal import Decimal, localcontext, ROUND_CEILING, ROUND_FLOOR

from .bybit_usdt_financial_reference_d585 import reference_isolated_liquidation
from .j4_paper_portfolio_finance_d619 import _validate_trace, _flows, ZERO, _EXACT_CONTEXT, _v
from .market_data import DataValidationError
from .synthetic_cost_scenarios import _amount, _rate, BPS_DENOMINATOR


def _cash(t):
    return sum((g-f-s for _,_,g,f,s in _flows(t)),ZERO)


def remaining_exit_cashflow(t,price):
    """Total opening + executed exits + hypothetical remaining exit."""
    _amount(price,"D622 hypothetical remaining execution price")
    sign=Decimal(1 if t.side=="LONG" else -1)
    r=(t.exit_fee_bps+t.exit_slip_bps)/BPS_DENOMINATOR
    return _cash(t)+t.remaining*(sign*(price-t.entry_price)-price*r)


def _break_even(t):
    r=(t.exit_fee_bps+t.exit_slip_bps)/BPS_DENOMINATOR
    if not t.remaining or r>=1:
        return None
    cash=_cash(t)
    if t.side=="LONG":
        return (t.remaining*t.entry_price-cash)/(t.remaining*(1-r))
    return (t.remaining*t.entry_price+cash)/(t.remaining*(1+r))


def protective_ratchet(t, *, tick_size: Decimal | None=None):
    """After confirmed partials, compute an optional monotonic stop candidate.

    Recompute all prior partial-fill checkpoints rather than using a
    mutable cache. Round toward protecting the target net, not toward a
    more optimistic execution; the exchange tick is explicit if supplied.
    No candidate can loosen the original protective stop. Zero/negative
    short threshold means no positive exit price breaks even.
    """
    with localcontext(_EXACT_CONTEXT):
        _validate_trace(t)
        if tick_size is not None:
            _amount(tick_size,"D622 explicit tick size")
        stop=t.stop
        applied=0
        breakeven=None
        sold=ZERO
        for i,f in enumerate(t.exits):
            sold+=f.units
            remaining=t.units-sold
            if remaining<=0:
                break
            prefix=replace(t,exits=t.exits[:i+1],remaining=remaining,
                           checkpoint_ms=f.at_ms,runner_filled=ZERO,stop_filled=ZERO)
            # This is winner protection, not a new loss-management policy.
            if _cash(prefix)<=0:
                continue
            value=_break_even(prefix)
            if value is None:
                continue
            if value<=0:
                # Long already paid for at any positive price; short not
                # feasible at any positive price. Keep existing stop.
                continue
            breakeven=value
            direction=ROUND_CEILING if t.side=="LONG" else ROUND_FLOOR
            if tick_size is not None:
                value=(value/tick_size).to_integral_value(rounding=direction)*tick_size
            # A recurring decimal from an exact ratio must become a bounded
            # price without overstating protection. Even with a venue tick
            # the internal representation is bounded; not a venue order.
            if value.adjusted()>24:
                continue
            quantum=Decimal(1).scaleb(max(-18,value.adjusted()-39))
            value=value.quantize(quantum,rounding=direction).normalize()
            if value<=0 or value.adjusted()>24:
                continue
            improved=max(stop,value) if t.side=="LONG" else min(stop,value)
            if improved!=stop:
                applied+=1
                stop=improved
        if t.remaining:
            current=_break_even(t)
            at_original=remaining_exit_cashflow(t,t.stop)
            at_candidate=remaining_exit_cashflow(t,stop)
            state=("partial_profit_protection_candidate" if applied else "original_stop_preserved")
            if current is None:
                state="break_even_unavailable"
            elif current<=0:
                state="already_recovered_for_positive_long_price" if t.side=="LONG" else "no_positive_short_break_even_price"
        else:
            current=at_original=at_candidate=None
            state="closed_position"
        return {"status":state,"remaining_units":_v(t.remaining),
                "cashflow_to_date_before_funding_quote":_v(_cash(t)),
                "initial_stop_mark_price":_v(t.stop),
                "break_even_execution_price_quote":None if current is None else _v(current.quantize(Decimal(1).scaleb(max(-18,current.adjusted()-39)))),
                "tightened_reference_stop_price_quote":_v(stop) if t.remaining else None,
                "partial_checkpoint_tightenings":applied,
                "conditional_total_at_original_stop_quote":_v(at_original),
                "conditional_total_at_reference_stop_quote":_v(at_candidate),
                "tick_size_verified":False,"trigger_execution_equivalence_assumed":True,
                "funding_settlement_verified":False,"stop_changed":False,"orders_sent":False}


@dataclass(frozen=True)
class MarkWitness:
    symbol: str
    price: Decimal
    exchange_ms: int
    received_ms: int


def reference_mark_risk(traces, *, witnesses: tuple[MarkWitness,...],
                        as_of_ms: int, max_age_ms: int,
                        bankroll: Decimal, isolated_scenario_bps=None):
    """Point-in-time diagnostic; caller must supply same-session accepted marks.

    Freshness and causality are checked; input type alone is not venue
    authentication. No stale/future/duplicate mark silently becomes zero.
    Model mark exit costs for remaining units separately from mark equity.
    Risk-tier parameters are explicit scenario, not current Bybit terms.
    """
    _amount(bankroll,"D622 reference bankroll")
    if (type(as_of_ms) is not int or not 0<as_of_ms<=253_402_300_799_999
            or type(max_age_ms) is not int or not 100<=max_age_ms<=3000
            or type(witnesses) is not tuple or len(witnesses)>100):
        raise DataValidationError("D622 invalid mark witness contract")
    if type(traces) is not tuple or len(traces)>4096:
        raise DataValidationError("D622 bounded trace inventory required")
    index={}
    for w in witnesses:
        if (type(w) is not MarkWitness or type(w.symbol) is not str
                or w.symbol in index or type(w.exchange_ms) is not int
                or type(w.received_ms) is not int or not 0<w.exchange_ms<=w.received_ms<=as_of_ms):
            raise DataValidationError("D622 invalid/duplicate mark witness")
        _amount(w.price,"D622 mark price")
        index[w.symbol]=w
    if isolated_scenario_bps is not None:
        if type(isolated_scenario_bps) is not tuple or len(isolated_scenario_bps)!=2:
            raise DataValidationError("D622 explicit assumed fixed tier")
        for rate in isolated_scenario_bps:
            _rate(rate,"D622 assumed risk rate",signed=False)
    unrealized=exit_cost=exposure=directional=ZERO
    cash=bankroll
    active=missing=0
    relation=Counter()
    minimum_distance=None
    identities=set()
    with localcontext(_EXACT_CONTEXT):
        for t in traces:
            _validate_trace(t)
            if t.position_id in identities:
                raise DataValidationError("D622 duplicate position")
            identities.add(t.position_id)
            if t.checkpoint_ms>as_of_ms:
                raise DataValidationError("D622 future journal state")
            cash+=_cash(t)
            if not t.remaining:
                continue
            active+=1
            w=index.get(t.symbol)
            if (w is None or as_of_ms-w.exchange_ms>max_age_ms
                    or as_of_ms-w.received_ms>max_age_ms or w.exchange_ms<t.opened_at_ms):
                missing+=1
                continue
            sign=Decimal(1 if t.side=="LONG" else -1)
            notional=t.remaining*w.price
            exposure+=notional
            directional+=sign*notional
            unrealized+=sign*t.remaining*(w.price-t.entry_price)
            exit_cost+=notional*(t.exit_fee_bps+t.exit_slip_bps)/BPS_DENOMINATOR
            if isolated_scenario_bps is not None:
                mm,taker=isolated_scenario_bps
                scenario=reference_isolated_liquidation(side=t.side,leverage=t.leverage,
                    entry_price=t.entry_price,units=t.remaining,maintenance_bps=mm,
                    mm_deduction_quote=ZERO,extra_margin_quote=ZERO,
                    taker_bps=taker,stop_mark_price=t.stop)
                threshold=scenario.reference_liquidation_price_quote
                if threshold is None:
                    relation["threshold_unavailable"]+=1
                    continue
                distance=sign*(w.price-threshold)/w.price*100
                minimum_distance=distance if minimum_distance is None else min(minimum_distance,distance)
                relation["at_or_beyond_threshold" if distance<=0 else "before_threshold"]+=1
        complete=missing==0
        return {"status":"conditional_mark_snapshot" if complete else "mark_coverage_incomplete",
                "active_positions":active,"missing_or_stale_marks":missing,
                "mark_coverage_complete":complete,
                "reference_cash_balance_before_funding_quote":_v(cash),
                "unrealized_reference_quote":_v(unrealized) if complete else None,
                "reference_equity_before_funding_quote":_v(cash+unrealized) if complete else None,
                "reference_equity_after_modeled_remaining_exit_cost_quote":_v(cash+unrealized-exit_cost) if complete else None,
                "gross_mark_exposure_quote":_v(exposure) if complete else None,
                "directional_mark_exposure_quote":_v(directional) if complete else None,
                "minimum_assumed_isolated_distance_pct":_v(minimum_distance) if complete and not relation.get("threshold_unavailable") else None,
                "assumed_liquidation_relations":dict(relation),
                "funding_settlement_verified":False,"account_equity_verified":False,
                "risk_tier_verified":False,"mark_source_authenticated":False,
                "risk_gate_applied":False,"orders_sent":False}


def audit_winner_management(traces):
    """Measure actual PAPER exit paths, not a grid of alternative strategies."""
    counts=Counter()
    recovered=lost=ZERO
    with localcontext(_EXACT_CONTEXT):
        for t in traces:
            _validate_trace(t)
            if not t.exits:
                counts["no_exit_fill"]+=1
                continue
            # Track realized net after full opening debit at each fill,
            # including profits that were subsequently lost at later fills.
            cumulative=ZERO
            peak=ZERO
            positive=False
            for _,_,g,f,s in _flows(t):
                cumulative+=g-f-s
                peak=max(peak,cumulative)
                positive|=cumulative>0
            if t.remaining:
                counts["active_with_partial"]+=1
                report=protective_ratchet(t)
                if report["partial_checkpoint_tightenings"]:
                    counts["active_with_tightening_candidate"]+=1
                a=Decimal(report["conditional_total_at_original_stop_quote"])
                b=Decimal(report["conditional_total_at_reference_stop_quote"])
                counts["active_original_stop_conditional_loss"]+=a<0
                counts["active_candidate_conditional_nonnegative"]+=b>=0
            else:
                counts["closed"]+=1
                counts["closed_positive_then_nonpositive"]+=positive and cumulative<=0
                counts["closed_with_positive_peak"]+=positive
                if positive:
                    lost+=peak-cumulative
                    recovered+=peak
            counts["positions_with_runner_fills"]+=t.runner_filled>0
            counts["positions_with_stop_fills"]+=t.stop_filled>0
        return {"status":"observed_fill_winner_management_diagnostic",
                **dict(counts),
                "positive_peak_cashflow_sum_quote":_v(recovered),
                "positive_peak_to_final_giveback_quote":_v(lost),
                "intrabar_favorable_excursion_verified":False,
                "counterfactual_stop_execution_simulated":False,
                "profile_modified":False,"orders_sent":False}
