"""D629: optional conditional capital budget for existing PAPER admission.

One reference bankroll, the same checked AUTO2/AUTO4 fills and the same mark
book. No second ledger, venue account, funding settlement, strategy selection
or live authorization. No implicit caps or active-profile changes.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal, localcontext
from .market_data import DataValidationError
from .synthetic_manual_exit_replay import _EXACT_CONTEXT

ZERO=Decimal(0)
BPS=Decimal(10_000)
_FIELDS=("reference_bankroll_quote","max_committed_margin_quote",
         "max_reference_drawdown_quote","max_abs_directional_exposure_quote",
         "funding_reserve_quote")
_CROSS_FIELD="cross_maintenance_bps"
REASONS=frozenset(("paper_portfolio_budget_unavailable","paper_reference_capital_insufficient",
                  "paper_committed_margin_exceeded","paper_reference_drawdown_exceeded",
                  "paper_directional_exposure_exceeded"))

def _input(value,*,zero=False):
    if (type(value) is not Decimal or not value.is_finite() or value<0
            or (not zero and value==0) or value>Decimal("1e24")
            or value.as_tuple().exponent < -18 or len(value.as_tuple().digits)>43):
        raise DataValidationError("D629 invalid exact budget amount")
    return value

def _computed(value,*,nonnegative=False):
    if (type(value) is not Decimal or not value.is_finite()
            or abs(value)>Decimal("1e35") or (nonnegative and value<0)):
        raise DataValidationError("D629 invalid reference state amount")
    return value

@dataclass(frozen=True)
class PortfolioBudgetPolicy:
    reference_bankroll_quote: Decimal
    max_committed_margin_quote: Decimal
    max_reference_drawdown_quote: Decimal
    max_abs_directional_exposure_quote: Decimal
    funding_reserve_quote: Decimal
    cross_maintenance_bps: Decimal | None = None
    def __post_init__(self):
        for key in _FIELDS:
            _input(getattr(self,key),zero=key=="funding_reserve_quote")
        if (self.max_committed_margin_quote>self.reference_bankroll_quote
                or self.max_reference_drawdown_quote>self.reference_bankroll_quote
                or self.funding_reserve_quote>=self.reference_bankroll_quote):
            raise DataValidationError("D629 budget caps inconsistent with reference bankroll")
        if self.cross_maintenance_bps is not None:
            _input(self.cross_maintenance_bps)
            if self.cross_maintenance_bps>=BPS:
                raise DataValidationError("D661 invalid cross maintenance assumption")
    def as_json(self):
        values={k:format(getattr(self,k),"f") for k in _FIELDS}
        if self.cross_maintenance_bps is not None:
            values[_CROSS_FIELD]=format(self.cross_maintenance_bps,"f")
        return values

def parse_budget_policy(value):
    if type(value) is not dict or set(value) not in (set(_FIELDS),set(_FIELDS)|{_CROSS_FIELD}):
        raise DataValidationError("D629 explicit complete portfolio budget required")
    try:
        if any(type(v) is not str or not 1<=len(v)<=64 for v in value.values()):
            raise ValueError("decimal strings only")
        return PortfolioBudgetPolicy(**{k:Decimal(v) for k,v in value.items()})
    except (ValueError,ArithmeticError) as exc:
        raise DataValidationError("D629 malformed budget amount") from exc

@dataclass(frozen=True)
class ReferencePortfolioState:
    as_of_ms: int
    bankroll: Decimal
    cash: Decimal
    realized_peak: Decimal
    committed_margin: Decimal
    long_notional: Decimal
    short_notional: Decimal
    unrealized: Decimal
    remaining_exit_cost: Decimal
    # Optional fixed maintenance hypothesis, not an actual venue account.
    cross_maintenance_bps: Decimal | None = None
    cross_reserved_margin: Decimal | None = None
    cross_maintenance_margin: Decimal | None = None
    def __post_init__(self):
        if type(self.as_of_ms) is not int or not 0<self.as_of_ms<=253_402_300_799_999:
            raise DataValidationError("D629 invalid reference state clock")
        _input(self.bankroll)
        for k in ("cash","realized_peak","committed_margin","long_notional",
                  "short_notional","unrealized","remaining_exit_cost"):
            _computed(getattr(self,k),nonnegative=k not in ("cash","unrealized"))
        if self.realized_peak<max(self.cash,self.bankroll):
            raise DataValidationError("D629 inconsistent realized high-water")
        cross=(self.cross_maintenance_bps,self.cross_reserved_margin,self.cross_maintenance_margin)
        if any(v is not None for v in cross):
            if any(v is None for v in cross):
                raise DataValidationError("D661 incomplete cross reference")
            _input(self.cross_maintenance_bps)
            _computed(self.cross_reserved_margin,nonnegative=True)
            _computed(self.cross_maintenance_margin,nonnegative=True)
            with localcontext(_EXACT_CONTEXT):
                if (self.cross_maintenance_bps>=BPS or self.cross_reserved_margin<self.committed_margin
                        or self.cross_maintenance_margin!=(self.long_notional+self.short_notional)*self.cross_maintenance_bps/BPS):
                    raise DataValidationError("D661 inconsistent cross reference")
    @property
    def conservative_equity(self):
        # Do not finance additional entries with an unconfirmed mark gain.
        with localcontext(_EXACT_CONTEXT):
            return self.cash+min(ZERO,self.unrealized-self.remaining_exit_cost)
    def report(self,policy):
        if (type(policy) is not PortfolioBudgetPolicy or policy.reference_bankroll_quote!=self.bankroll
                or policy.cross_maintenance_bps!=self.cross_maintenance_bps):
            raise DataValidationError("D629 reference policy mismatch")
        with localcontext(_EXACT_CONTEXT):
            f=lambda x:format(x,"f")
            reserved=self.committed_margin if self.cross_reserved_margin is None else self.cross_reserved_margin
            cross={} if self.cross_maintenance_bps is None else {
                "margin_mode":"cross",
                "cross_maintenance_assumption_bps":f(self.cross_maintenance_bps),
                "cross_reserved_margin_quote":f(reserved),
                "cross_maintenance_margin_quote":f(self.cross_maintenance_margin),
                "cross_reference_equity_after_exit_cost_and_funding_reserve_quote":f(self.conservative_equity-policy.funding_reserve_quote),
                "cross_reference_admission_stress":self.conservative_equity-policy.funding_reserve_quote<=self.cross_maintenance_margin,
                "cross_maintenance_is_hypothetical":True,"liquidation_verified":False}
            return {"status":"conditional_portfolio_reference_before_funding",**cross,
                    "as_of_ms":self.as_of_ms,"reference_bankroll_quote":f(self.bankroll),
                    "cashflow_balance_quote":f(self.cash),"realized_high_water_quote":f(self.realized_peak),
                    "reference_equity_quote":f(self.cash+self.unrealized),
                    "conservative_equity_after_remaining_exit_cost_quote":f(self.conservative_equity),
                    "reference_drawdown_from_realized_high_water_quote":f(self.realized_peak-self.conservative_equity),
                    "committed_requested_margin_quote":f(self.committed_margin),
                    "long_mark_exposure_quote":f(self.long_notional),
                    "short_mark_exposure_quote":f(self.short_notional),
                    "net_directional_mark_exposure_quote":f(self.long_notional-self.short_notional),
                    "funding_reserve_quote":f(policy.funding_reserve_quote),
                    "free_reference_capital_quote":f(self.conservative_equity-reserved-policy.funding_reserve_quote),
                    "funding_settlement_verified":False,"account_equity_verified":False,
                    "historical_mark_equity_high_water_verified":False,"orders_sent":False}

@dataclass(frozen=True)
class PortfolioEntryTerms:
    margin: Decimal
    leverage: int
    price_upper: Decimal
    entry_fee_bps: Decimal
    entry_slippage_bps: Decimal
    def __post_init__(self):
        _input(self.margin);_input(self.price_upper)
        if type(self.leverage) is not int or not 1<=self.leverage<=200:
            raise DataValidationError("D629 invalid entry leverage")
        for x in (self.entry_fee_bps,self.entry_slippage_bps):
            _input(x,zero=True)
        if self.entry_fee_bps+self.entry_slippage_bps>=BPS:
            raise DataValidationError("D629 invalid entry cost assumptions")

def build_reference_state(traces, *, witnesses, as_of_ms, max_age_ms, policy):
    """Use D619/D622, with no credit for missing marks or unrealized gains."""
    from .j4_paper_portfolio_finance_d619 import _flows
    from .j4_paper_protection_finance_d622 import reference_mark_risk
    if type(policy) is not PortfolioBudgetPolicy:
        raise DataValidationError("D629 explicit portfolio policy required")
    with localcontext(_EXACT_CONTEXT):
        ref=reference_mark_risk(traces,witnesses=witnesses,as_of_ms=as_of_ms,
                               max_age_ms=max_age_ms,bankroll=policy.reference_bankroll_quote)
        if not ref["mark_coverage_complete"]:
            return None
        by_time=defaultdict(lambda:ZERO)
        committed=long=short=exit_cost=reserved=ZERO
        mark={w.symbol:w.price for w in witnesses}
        for t in traces:
            for at,_,g,f,s in _flows(t):
                by_time[at]+=g-f-s
            if not t.remaining:
                continue
            initial=t.margin*t.remaining/t.units
            committed+=initial
            notional=t.remaining*mark[t.symbol]
            reserved+=max(initial,notional/Decimal(t.leverage))
            if t.side=="LONG":
                long+=notional
            else:
                short+=notional
            exit_cost+=notional*(t.exit_fee_bps+t.exit_slip_bps)/BPS
        cash=peak=policy.reference_bankroll_quote
        for at in sorted(by_time):
            cash+=by_time[at]
            peak=max(peak,cash)
        if cash!=Decimal(ref["reference_cash_balance_before_funding_quote"]) or long+short!=Decimal(ref["gross_mark_exposure_quote"]):
            raise DataValidationError("D629 reference accounting conservation failed")
        cross=policy.cross_maintenance_bps
        return ReferencePortfolioState(as_of_ms,policy.reference_bankroll_quote,cash,peak,
                    committed,long,short,Decimal(ref["unrealized_reference_quote"]),exit_cost,
                    cross,reserved if cross is not None else None,
                    (long+short)*cross/BPS if cross is not None else None)

def budget_reason(*, policy, state, terms, side, units, mark, observed_at_ms, gross):
    """Return a bounded refusal reason or None. Existing caps take precedence.

    The receipt margin is a reservation, not the cost. Include prospective
    opening fees/slippage exactly once, and the larger of original margin
    and conditional current notional/leverage at the fill-time witness.
    """
    if (type(policy) is not PortfolioBudgetPolicy or type(state) is not ReferencePortfolioState
            or type(terms) is not PortfolioEntryTerms or side not in ("LONG","SHORT")
            or state.as_of_ms!=observed_at_ms or state.bankroll!=policy.reference_bankroll_quote
            or state.cross_maintenance_bps!=policy.cross_maintenance_bps):
        return "paper_portfolio_budget_unavailable"
    with localcontext(_EXACT_CONTEXT):
        if state.long_notional+state.short_notional!=gross or terms.price_upper<mark:
            return "paper_portfolio_budget_unavailable"
        nominal=units*terms.price_upper
        required=max(terms.margin,nominal/Decimal(terms.leverage))
        debit=nominal*(terms.entry_fee_bps+terms.entry_slippage_bps)/BPS
        equity=state.conservative_equity-debit
        reserved=state.committed_margin if state.cross_reserved_margin is None else state.cross_reserved_margin
        committed=reserved+required
        if policy.cross_maintenance_bps is not None:
            # Opening is a reservation, never a debit. Existing and proposed
            # maintenance use one account and no position-local loss ceiling.
            # Conservative admission uses the upper candidate notional.
            maintenance=state.cross_maintenance_margin+nominal*policy.cross_maintenance_bps/BPS
            if equity-policy.funding_reserve_quote<=maintenance:
                return "paper_reference_capital_insufficient"
        if equity-committed-policy.funding_reserve_quote<0:
            return "paper_reference_capital_insufficient"
        if committed>policy.max_committed_margin_quote:
            return "paper_committed_margin_exceeded"
        if state.realized_peak-equity>=policy.max_reference_drawdown_quote:
            return "paper_reference_drawdown_exceeded"
        sign=Decimal(1 if side=="LONG" else -1)
        net=state.long_notional-state.short_notional
        # Worst endpoint, so a higher BBO cannot manufacture a hedge.
        if max(abs(net+sign*units*mark),abs(net+sign*nominal))>policy.max_abs_directional_exposure_quote:
            return "paper_directional_exposure_exceeded"
        return None
