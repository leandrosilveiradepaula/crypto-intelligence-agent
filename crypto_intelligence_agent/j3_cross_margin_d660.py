"""D660 USDT-only cross-margin benchmark ledger and chronological replay.

Separate hypothetical account per scenario. No per-position loss cap.
No exchange orders, account connections, historical tier or settlement claim.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from decimal import Decimal as D, localcontext, Context, ROUND_HALF_EVEN
import re
from typing import Mapping

from .market_data import DataValidationError
from .j3_annual_lifecycle_d658 import Terms, FIVE_MS, ORDERS

ZERO=D(0); ONE=D(1); BPS=D(10000)
CTX=Context(prec=80, rounding=ROUND_HALF_EVEN)
Q=D("0.000000000001")
SYMBOL=re.compile(r"[A-Z0-9]{1,28}USDT\Z")
SIDES=("LONG","SHORT")


def require(ok,reason):
    if not ok:
        raise DataValidationError("D660 "+reason)


def money(value):
    return value.quantize(Q,rounding=ROUND_HALF_EVEN)


def decimal(value,*,minimum=ZERO,maximum=D("1e12")):
    require(type(value) is D and value.is_finite() and minimum<=value<=maximum
            and -18<=value.as_tuple().exponent<=18 and len(value.as_tuple().digits)<=48,
            "invalid finite decimal")


@dataclass(frozen=True)
class CostTerms:
    enabled: bool
    entry_fee_bps: D
    exit_fee_bps: D
    entry_slippage_bps: D
    exit_slippage_bps: D
    funding_mode: str

    def __post_init__(self):
        require(type(self.enabled) is bool,"explicit cost switch required")
        values=(self.entry_fee_bps,self.exit_fee_bps,self.entry_slippage_bps,self.exit_slippage_bps)
        for v in values:
            decimal(v,maximum=D(1000))
        require((self.enabled and self.funding_mode=="observed_open_mark")
                or (not self.enabled and not any(values) and self.funding_mode=="zero_assumption"),
                "cost-off means all costs zero; cost-on requires observed funding")


@dataclass(frozen=True)
class RecoveryTerms:
    """Optional single new-signal reinforcement, never a live policy."""
    multiplier: D
    post_stop_bps: int|None
    exit_mode: str="break_even"

    def __post_init__(self):
        decimal(self.multiplier,minimum=ONE,maximum=D(10))
        require((self.exit_mode=="break_even" and type(self.post_stop_bps) is int and 0<self.post_stop_bps<10000)
                or (self.exit_mode=="normal_partials" and self.post_stop_bps is None),
                "legacy break-even with stop, or normal partials without stop")


@dataclass(frozen=True)
class CrossTerms:
    bankroll: D|None
    position: Terms
    costs: CostTerms
    recovery: RecoveryTerms|None=None

    def __post_init__(self):
        if self.bankroll is not None:decimal(self.bankroll,minimum=Q)
        require(type(self.position) is Terms and type(self.costs) is CostTerms,
                "explicit cross account terms")
        for v in (self.position.invested,*self.position.targets_bps,*self.position.portions_pct,
                  self.position.maintenance_bps):
            decimal(v,minimum=Q)
        require(self.bankroll is None or self.bankroll>=self.position.invested,"bankroll below opening allocation")
        require(self.recovery is None or type(self.recovery) is RecoveryTerms,"recovery terms")

    @property
    def capital_nonbinding(self):
        return self.bankroll is None

    @property
    def starting_cash(self):
        # In nonbinding research this is a zero-origin PnL ledger, NOT a funded account.
        return ZERO if self.capital_nonbinding else self.bankroll


@dataclass(frozen=True)
class MarketBar:
    """A simultaneous five-minute trade/mark candle and optional funding event.

    None funding_rate means no observed event in a *covered* query window.
    An uncovered query must never be represented as zero in costs-on mode.
    """
    at: int
    trade: tuple
    mark: tuple
    funding_rate: D|None=None
    funding_covered: bool=False

    def __post_init__(self):
        require(type(self.at) is int and self.at>0 and self.at%FIVE_MS==0,"bar clock")
        for values in (self.trade,self.mark):
            require(type(values) is tuple and len(values)==4,"OHLC required")
            for v in values:decimal(v,minimum=D("1e-18"),maximum=D("1e18"))
            o,h,l,c=values
            require(l<=min(o,c)<=max(o,c)<=h,"invalid OHLC")
        require(type(self.funding_covered) is bool,"funding coverage flag")
        if self.funding_rate is not None:
            decimal(self.funding_rate,minimum=-ONE,maximum=ONE)


@dataclass
class CrossPosition:
    symbol: str
    side: str
    opened: int
    entry: D
    terms: Terms
    stop_bps: int|None
    regime: str
    remaining: D=ONE
    gross: D=ZERO
    fees: D=ZERO
    slippage: D=ZERO
    funding: D=ZERO
    hits: int=0
    mark: D|None=None
    fills: list=field(default_factory=list)
    average_entry: D|None=None
    reinforcement_fraction: D=ZERO
    reinforcement_at: int|None=None
    reinforcement_price: D|None=None
    reinforcement_invested: D=ZERO
    reinforcement_nominal: D=ZERO
    post_partial_base: D|None=None
    pre_reinforcement_hits: int=0

    def arm_post_partials(self,base,pre_hits):
        require(self.reinforced and base>ZERO and type(pre_hits) is int and 0<=pre_hits<=3,
                "post-reinforcement partial basis")
        self.post_partial_base=base;self.pre_reinforcement_hits=pre_hits
        self.stop=None
        self.targets=tuple(self.average_entry*(ONE+self.sign*x/BPS) for x in self.terms.targets_bps)
        first=tuple(base*f for f in self.terms.fractions[:3])
        self.fractions=first+(base-sum(first,ZERO),)

    def __post_init__(self):
        require(type(self.symbol) is str and SYMBOL.fullmatch(self.symbol) is not None
                and self.side in SIDES and type(self.opened) is int and self.opened>0
                and self.opened%FIVE_MS==0 and type(self.terms) is Terms
                and type(self.regime) is str and 0<len(self.regime)<=80,
                "position identity")
        require(self.stop_bps is None or type(self.stop_bps) is int and 0<self.stop_bps<10000,
                "stop distance in price bps or null")
        decimal(self.entry,minimum=D("1e-18"),maximum=D("1e18"))
        self.sign=ONE if self.side=="LONG" else -ONE
        self.stop=None if self.stop_bps is None else self.entry*(ONE-self.sign*D(self.stop_bps)/BPS)
        self.targets=tuple(self.entry*(ONE+self.sign*x/BPS) for x in self.terms.targets_bps)
        self.fractions=self.terms.fractions
        if self.mark is None:self.mark=self.entry
        if self.average_entry is None:self.average_entry=self.entry

    def notional(self,price,q=None):
        return money(self.terms.nominal*(self.remaining if q is None else q)*price/self.entry)

    def pnl(self,price,q=None):
        return money(self.terms.nominal*(self.remaining if q is None else q)*self.sign*(price-self.average_entry)/self.entry)

    @property
    def reinforced(self):
        return self.reinforcement_at is not None

    def exit_net(self,price,costs):
        n=self.notional(price)
        return (self.net+self.pnl(price)-money(n*costs.exit_fee_bps/BPS)
                -money(n*costs.exit_slippage_bps/BPS))

    def break_even(self,costs):
        # Costs proportional to exit reference price, signed funding in net.
        q=self.terms.nominal*self.remaining/self.entry
        rate=(costs.exit_fee_bps+costs.exit_slippage_bps)/BPS
        return (self.sign*q*self.average_entry-self.net)/(q*(self.sign-rate))

    @property
    def net(self):
        return self.gross-self.fees-self.slippage-self.funding

    def record(self,status,end):
        require(self.remaining+sum((D(f["fraction"]) for f in self.fills),ZERO)==ONE+self.reinforcement_fraction,
                "partial conservation")
        record={"symbol":self.symbol,"side":self.side,"regime":self.regime,
            "opened_at_ms":self.opened,"observed_end_ms":end,"duration_ms":end-self.opened,
            "closed":not bool(self.remaining),"status":status,"entry_price":self.entry,
            "average_entry_price":self.average_entry,
            "reinforcement_at_ms":self.reinforcement_at,
            "reinforcement_price":self.reinforcement_price,
            "reinforcement_fraction_initial":self.reinforcement_fraction,
            "reinforcement_invested_quote":self.reinforcement_invested,
            "reinforcement_nominal_quote":self.reinforcement_nominal,
            "total_invested_quote":self.terms.invested+self.reinforcement_invested,
            "total_entry_nominal_quote":self.terms.nominal+self.reinforcement_nominal,
            "recovery_stop_price":self.stop if self.reinforced else None,
            "return_realized_on_total_invested_pct":money(self.net/(self.terms.invested+self.reinforcement_invested)*100),
            "initial_invested_quote":self.terms.invested,"initial_nominal_quote":self.terms.nominal,
            "leverage":self.terms.leverage,"remaining":self.remaining,
            "gross_quote":self.gross,"fees_quote":self.fees,"slippage_quote":self.slippage,
            "funding_quote":self.funding,"realized_net_quote":self.net,
            "unrealized_gross_quote":self.pnl(self.mark) if self.remaining else ZERO,
            "last_mark":self.mark,"targets_reached":self.hits,
            "return_realized_on_initial_invested_pct":money(self.net/self.terms.invested*100),
            "fills":list(self.fills)}
        if self.post_partial_base is not None:
            post=[f for f in self.fills if f.get("phase")=="post_reinforcement"]
            require(self.remaining+sum((D(f["fraction"]) for f in post),ZERO)==self.post_partial_base,
                    "post-reinforcement quantity conservation")
            record.update(post_partial_base=self.post_partial_base,
                          pre_reinforcement_targets_reached=self.pre_reinforcement_hits,
                          post_reinforcement_targets_reached=self.hits)
        return record


class CrossAccount:
    """Deterministic global account path; no independent-symbol PnL summation.

    Reference only: USDT collateral at par, no other assets/orders/borrow,
    one net position per symbol, fixed maintenance hypothesis, conservative
    admission (no credit for open gains). Cross risk at shared mark snapshots.
    At a modeled account breach, close ALL remaining legs at those sampled
    marks, record it as a stress settlement and halt the scenario. This is
    not the venue's real reduction waterfall or a guaranteed loss bound.
    """
    def __init__(self,terms:CrossTerms,*,stop_bps,order,start):
        require(type(terms) is CrossTerms and order in ORDERS and type(start) is int
                and start>0 and start%FIVE_MS==0,"scenario terms")
        require(stop_bps is None or type(stop_bps) is int and 0<stop_bps<10000,
                "stop price distance")
        require(terms.recovery is None or stop_bps is None,"recovery requires no initial stop")
        self.terms=terms;self.stop_bps=stop_bps;self.order=order
        self.start=self.next_at=start
        self.wallet=terms.starting_cash
        self.positions={}
        self.closed=[]
        self.counts=Counter()
        self.totals={k:ZERO for k in ("gross","fees","slippage","funding")}
        self.status="running";self.reason=None;self.terminal_at=None;self.breach=None
        self.peak=terms.starting_cash;self.drawdown=ZERO
        self.reference_capital_lower_bound=ZERO
        self.max_open=0;self.max_initial=ZERO;self.max_maintenance=ZERO;self.max_exposure=ZERO
        self.last_snapshot=self.snapshot()

    def snapshot(self):
        with localcontext(CTX):
            upl=initial=maintenance=reserved=exposure=ZERO
            for p in self.positions.values():
                n=p.notional(p.mark)
                initial+=money(n/D(p.terms.leverage))
                reserved+=max(money(p.notional(p.average_entry)/D(p.terms.leverage)),money(n/D(p.terms.leverage)))
                maintenance+=money(n*p.terms.maintenance_bps/BPS)
                exposure+=n
                upl+=p.pnl(p.mark)
            equity=self.wallet+upl
            return {"wallet_quote":self.wallet,"unrealized_quote":upl,"equity_quote":equity,
                "initial_margin_quote":initial,"maintenance_margin_quote":maintenance,
                "admission_reserved_quote":reserved,
                "free_reference_capital_quote":min(self.wallet,equity)-reserved,
                "gross_mark_exposure_quote":exposure,"open":len(self.positions)}

    def _capture(self):
        snap=self.snapshot()
        self.peak=max(self.peak,snap["equity_quote"])
        self.drawdown=max(self.drawdown,self.peak-snap["equity_quote"])
        self.max_open=max(self.max_open,snap["open"])
        self.max_initial=max(self.max_initial,snap["initial_margin_quote"])
        self.max_maintenance=max(self.max_maintenance,snap["maintenance_margin_quote"])
        self.max_exposure=max(self.max_exposure,snap["gross_mark_exposure_quote"])
        if self.terms.capital_nonbinding:
            # Lower bound along this realized path, not a funding recommendation or
            # a replay proving survival with that balance. No implicit cash deposits.
            self.reference_capital_lower_bound=max(self.reference_capital_lower_bound,
                snap["admission_reserved_quote"]-min(self.wallet,snap["equity_quote"]),
                snap["maintenance_margin_quote"]-snap["equity_quote"],ZERO)
        self.last_snapshot=snap
        return snap

    def _flow(self,p,*,gross=ZERO,fees=ZERO,slippage=ZERO,funding=ZERO):
        for k,v in (("gross",gross),("fees",fees),("slippage",slippage),("funding",funding)):
            self.totals[k]+=v
            setattr(p,k,getattr(p,k)+v)
        self.wallet+=gross-fees-slippage-funding
        require(self.wallet==self.terms.starting_cash+self.totals["gross"]-self.totals["fees"]
                -self.totals["slippage"]-self.totals["funding"],"wallet conservation")

    def _reduce(self,p,at,price,q,kind,stage):
        require(p.symbol in self.positions and ZERO<q<=p.remaining,"reduction")
        c=self.terms.costs
        n=p.notional(price,q)
        gross=p.pnl(price,q)
        fees=money(n*c.exit_fee_bps/BPS)
        slip=money(n*c.exit_slippage_bps/BPS)
        self._flow(p,gross=gross,fees=fees,slippage=slip)
        p.remaining-=q
        p.fills.append({"bar_start_ms":at,"stage":stage,"kind":kind,"fraction":q,
                        "price_reference":price,"gross_quote":gross,"fee_quote":fees,
                        "slippage_quote":slip})
        if p.post_partial_base is not None:p.fills[-1]["phase"]="post_reinforcement"
        if not p.remaining:
            self.closed.append(p.record(kind if kind in ("stop","account_stress_close","recovery_stop","recovery_zero") else "tp4",at+FIVE_MS))
            del self.positions[p.symbol]
            self.counts["closed"]+=1

    def _risk(self,at,stage):
        s=self._capture()
        if self.terms.capital_nonbinding:return True
        if self.positions and s["equity_quote"]<=s["maintenance_margin_quote"]:
            self.breach={"bar_start_ms":at,"stage":stage,**s}
            for symbol in sorted(tuple(self.positions)):
                p=self.positions[symbol]
                self._reduce(p,at,p.mark,p.remaining,"account_stress_close",stage)
            self.status="account_stress_liquidated";self.terminal_at=at
            self._capture()
            return False
        if not self.positions and self.wallet<=ZERO:
            self.status="account_balance_exhausted";self.terminal_at=at
            return False
        return True

    def _stop(self,p,at,price,stage,*,gap=False):
        if p.remaining and p.stop is not None and p.sign*(price-p.stop)<=0:
            self._reduce(p,at,price if gap else p.stop,p.remaining,"recovery_stop" if p.reinforced else "stop",stage)

    def _targets(self,p,at,price,stage):
        if p.reinforced and self.terms.recovery.exit_mode=="break_even":
            if not p.remaining:return
            # A new funding event can move the target; never fill retroactively.
            # At the open use the observed price, otherwise the causal crossing
            # of the calculated positive target in this modeled OHLC path.
            if p.exit_net(price,self.terms.costs)>=ZERO:
                target=p.break_even(self.terms.costs)
                if stage in ("trade_open","reinforcement_open") or target<=ZERO:
                    target=price
                # Round target toward the profitable side by a tiny reference
                # amount if monetary rounding would otherwise leave a loss.
                elif p.exit_net(target,self.terms.costs)<ZERO:
                    target+=p.sign*Q*p.entry/(p.terms.nominal*p.remaining)*D(4)
                    if target<=ZERO or p.sign*(price-target)<ZERO:target=price
                self._reduce(p,at,target,p.remaining,"recovery_zero",stage)
            return
        while p.remaining and p.hits<4 and p.sign*(price-p.targets[p.hits])>=0:
            i=p.hits;p.hits+=1
            target=p.targets[i]
            if p.post_partial_base is not None and stage in ("trade_open","reinforcement_open"):
                target=price # newly armed/gapped targets cannot fill retroactively
            self._reduce(p,at,target,p.fractions[i],"tp"+str(i+1),stage)

    def _open(self,symbol,side,regime,bar):
        t=self.terms.position;c=self.terms.costs
        p=CrossPosition(symbol,side,bar.at,bar.trade[0],t,self.stop_bps,regime,mark=bar.mark[0])
        fees=money(t.nominal*c.entry_fee_bps/BPS)
        slip=money(t.nominal*c.entry_slippage_bps/BPS)
        before=self.snapshot()
        n=p.notional(p.mark)
        required=max(t.invested,money(n/D(t.leverage)))
        projected_wallet=self.wallet-fees-slip
        projected_equity=before["equity_quote"]-fees-slip+p.pnl(p.mark)
        projected_reserved=before["admission_reserved_quote"]+required
        projected_maintenance=before["maintenance_margin_quote"]+money(n*t.maintenance_bps/BPS)
        if not self.terms.capital_nonbinding and (min(projected_wallet,projected_equity)<projected_reserved or projected_equity<=projected_maintenance):
            self.counts["insufficient_capital"]+=1
            return
        self.positions[symbol]=p
        self._flow(p,fees=fees,slippage=slip)
        self.counts["admitted"]+=1
        self._capture()

    def _reinforce(self,p,side,bar):
        r=self.terms.recovery;c=self.terms.costs
        if r is None or p.reinforced or side!=p.side or p.opened>=bar.at:
            return
        price=bar.trade[0]
        if p.net+p.pnl(price)>=ZERO:return
        self.counts["recovery_signals"]+=1
        # Fraction in units of the ORIGINAL quantity, not the remainder;
        # this keeps initial partials and all realized flows auditable.
        add=(r.multiplier*p.entry/price).quantize(D("1e-24"))
        if add<=ZERO:
            self.counts["recovery_rejected_quantity"]+=1
            return
        t=p.terms;qty=p.remaining+add
        avg=(p.remaining*p.average_entry+add*price)/qty
        nominal=money(t.nominal*add*price/p.entry)
        fees=money(nominal*c.entry_fee_bps/BPS)
        slip=money(nominal*c.entry_slippage_bps/BPS)
        before=self.snapshot()
        old_n=p.notional(p.mark)
        new_n=money(t.nominal*qty*p.mark/p.entry)
        old_res=max(money(p.notional(p.average_entry)/D(t.leverage)),money(old_n/D(t.leverage)))
        new_res=max(money(t.nominal*qty*avg/p.entry/D(t.leverage)),money(new_n/D(t.leverage)))
        equity=before["equity_quote"]-p.pnl(p.mark)+money(t.nominal*qty*p.sign*(p.mark-avg)/p.entry)-fees-slip
        wallet=self.wallet-fees-slip
        reserved=before["admission_reserved_quote"]-old_res+new_res
        maintenance=before["maintenance_margin_quote"]-money(old_n*t.maintenance_bps/BPS)+money(new_n*t.maintenance_bps/BPS)
        if not self.terms.capital_nonbinding and (min(wallet,equity)<reserved or equity<=maintenance):
            self.counts["recovery_rejected_capital"]+=1
            return
        p.remaining=qty;p.average_entry=avg;p.reinforcement_fraction=add
        p.reinforcement_at=bar.at;p.reinforcement_price=price
        p.reinforcement_invested=t.invested*r.multiplier;p.reinforcement_nominal=nominal
        if r.exit_mode=="normal_partials":
            p.arm_post_partials(qty,p.hits)
            p.hits=0
        else:p.stop=price*(ONE-p.sign*D(r.post_stop_bps)/BPS)
        self._flow(p,fees=fees,slippage=slip)
        self.counts["reinforced"]+=1
        self._capture()
        self._targets(p,bar.at,price,"reinforcement_open")

    def advance(self,at:int,bars:Mapping[str,MarketBar],signals):
        """Process one common clock tick. No time-based exit.

        Funding at bar open applies only to positions already open. Marks
        are set simultaneously for all held symbols, not one symbol at a
        time. Trade-open gaps first, then alphabetical simultaneous signals,
        then two explicit cross-symbol OHLC order assumptions, then close.
        Missing required data halts the *whole* account, preserving its last
        known state. No subsequent trading with imaginary available margin.
        """
        require(self.status=="running" and at==self.next_at,"noncontiguous account clock")
        with localcontext(CTX):
            signals=tuple(signals);seen=set()
            for symbol,side,regime in signals:
                require(type(symbol) is str and SYMBOL.fullmatch(symbol) is not None
                        and symbol not in seen and side in SIDES
                        and type(regime) is str and 0<len(regime)<=80,"signal identity")
                seen.add(symbol)
            required=set(self.positions)|seen
            if not required:
                self.next_at=at+FIVE_MS
                return True
            missing=sorted(s for s in required if s not in bars or
                type(bars[s]) is not MarketBar or bars[s].at!=at or
                self.terms.costs.enabled and not bars[s].funding_covered)
            if missing:
                self.status="unresolved_data_gap";self.terminal_at=at
                self.reason={"symbols":missing,"at_ms":at,"opportunities_unprocessed":len(signals)}
                return False
            previously_held=set(self.positions)
            for s,p in self.positions.items():
                bar=bars[s];p.mark=bar.mark[0]
                if self.terms.costs.enabled and bar.funding_rate is not None:
                    # Open mark and prior-bar exposure are an explicit timing
                    # approximation. Observed rate is not verified settlement.
                    self._flow(p,funding=money(p.sign*bar.funding_rate*p.notional(p.mark)))
            if not self._risk(at,"open_mark"):return False
            for s in sorted(previously_held):
                p=self.positions.get(s)
                if p is None:continue
                price=bars[s].trade[0]
                self._stop(p,at,price,"trade_open",gap=True)
                self._targets(p,at,price,"trade_open")
            if not self._risk(at,"after_open_exits"):return False
            self.counts["opportunities"]+=len(signals)
            for s,side,regime in sorted(signals):
                if s in previously_held:
                    self.counts["occupied"]+=1
                    p=self.positions.get(s)
                    if p is not None:self._reinforce(p,side,bars[s])
                else:self._open(s,side,regime,bars[s])
            if not self._risk(at,"after_entries"):return False

            def favorable():
                for s,p in self.positions.items():
                    p.mark=bars[s].mark[1 if p.sign>0 else 2]
                self._capture()
                for s in sorted(tuple(self.positions)):
                    p=self.positions[s]
                    self._targets(p,at,bars[s].trade[1 if p.sign>0 else 2],"favorable_extreme")
                return self._risk(at,"after_targets")

            def adverse():
                for s,p in self.positions.items():
                    p.mark=bars[s].mark[2 if p.sign>0 else 1]
                if not self._risk(at,"adverse_mark"):return False
                for s in sorted(tuple(self.positions)):
                    p=self.positions[s]
                    self._stop(p,at,bars[s].trade[2 if p.sign>0 else 1],"adverse_trade")
                return self._risk(at,"after_stops")

            stages=(adverse,favorable) if self.order=="adverse_first" else (favorable,adverse)
            for stage in stages:
                if not stage():return False
            for s,p in self.positions.items():p.mark=bars[s].mark[3]
            if not self._risk(at,"close_mark"):return False
            self.next_at=at+FIVE_MS
            return True

    def report(self):
        with localcontext(CTX):
            self._capture()
            open_records=[p.record("unresolved_gap" if self.status=="unresolved_data_gap" else "open_at_data_end",
                self.next_at) for _,p in sorted(self.positions.items())]
            records=self.closed+open_records
            net=sum((r["realized_net_quote"] for r in records),ZERO)
            require(net==self.wallet-self.terms.starting_cash and
                    len(records)==self.counts["admitted"] and len(self.closed)==self.counts["closed"] and
                    self.counts["opportunities"]==self.counts["admitted"]+self.counts["occupied"]+self.counts["insufficient_capital"],
                    "report conservation")
            closed_profit=sum((max(ZERO,r["realized_net_quote"]) for r in self.closed),ZERO)
            closed_loss=sum((min(ZERO,r["realized_net_quote"]) for r in self.closed),ZERO)
            closed_gross=sum((r["gross_quote"] for r in self.closed),ZERO)
            result={"margin_mode":"cross","stop_bps":self.stop_bps,"intrabar_order":self.order,
                "status":self.status,"reason":self.reason,"terminal_at_ms":self.terminal_at,
                "processed_until_ms":self.next_at,"bankroll_initial_quote":self.terms.bankroll,
                **self.last_snapshot,"counts":dict(self.counts),"closed":len(self.closed),
                "wins":sum(r["realized_net_quote"]>0 for r in self.closed),
                "losses":sum(r["realized_net_quote"]<0 for r in self.closed),
                "flat":sum(r["realized_net_quote"]==0 for r in self.closed),
                "closed_gross_quote":closed_gross,
                "closed_gross_profit_quote":sum((max(ZERO,r["gross_quote"]) for r in self.closed),ZERO),
                "closed_gross_loss_quote":sum((min(ZERO,r["gross_quote"]) for r in self.closed),ZERO),
                "closed_profit_quote":closed_profit,
                "closed_loss_quote":closed_loss,"closed_net_quote":closed_profit+closed_loss,
                "open_realized_net_quote":sum((r["realized_net_quote"] for r in open_records),ZERO),
                "gross_realized_quote":self.totals["gross"],"fees_quote":self.totals["fees"],
                "slippage_quote":self.totals["slippage"],"funding_quote":self.totals["funding"],
                "target_hits":[sum(r["targets_reached"]>=i for r in records) for i in range(1,5)],
                "closed_by":dict(Counter(r["status"] for r in self.closed)),
                "recovery_enabled":self.terms.recovery is not None,
                "recovery_reinforced":sum(r["reinforcement_at_ms"] is not None for r in records),
                "recovery_zero":sum(r["status"]=="recovery_zero" for r in self.closed),
                "recovery_stopped":sum(r["status"]=="recovery_stop" for r in self.closed),
                "recovery_longest_wait_ms":max((r["reinforcement_at_ms"]-r["opened_at_ms"] for r in records if r["reinforcement_at_ms"] is not None),default=0),
                "recovery_longest_to_close_ms":max((r["observed_end_ms"]-r["reinforcement_at_ms"] for r in self.closed if r["reinforcement_at_ms"] is not None),default=0),
                "longest_closed_ms":max((r["duration_ms"] for r in self.closed),default=0),
                "longest_open_observed_ms":max((r["duration_ms"] for r in open_records),default=0),
                "equity_peak_quote":self.peak,"modeled_mark_drawdown_quote":self.drawdown,
                "max_positions":self.max_open,"max_initial_margin_quote":self.max_initial,
                "max_maintenance_quote":self.max_maintenance,"max_gross_exposure_quote":self.max_exposure,
                "account_breach":self.breach,"records":records,"costs_enabled":self.terms.costs.enabled,
                "reference_only":True,"actual_liquidation_verified":False,
                "funding_settlement_verified":False,"orders_sent":False}
            if self.terms.recovery is not None and self.terms.recovery.exit_mode=="normal_partials":
                result.update(recovery_exit_mode="normal_partials",
                    pre_reinforcement_target_hits=[sum(r.get("pre_reinforcement_targets_reached",r["targets_reached"])>=i for r in records) for i in range(1,5)],
                    post_reinforcement_target_hits=[sum(r.get("post_reinforcement_targets_reached",0)>=i for r in records) for i in range(1,5)],
                    reinforced_closed=sum(r.get("reinforcement_at_ms") is not None for r in self.closed),
                    reinforced_closed_net_quote=sum((r["realized_net_quote"] for r in self.closed if r.get("reinforcement_at_ms") is not None),ZERO))
            if self.terms.capital_nonbinding:
                deployed=sum((r.get("total_invested_quote",r["initial_invested_quote"]) for r in records),ZERO)
                result.update(capital_mode="nonbinding_research",account_liquidation_modeled=False,
                    wallet_quote=None,equity_quote=None,free_reference_capital_quote=None,equity_peak_quote=None,
                    realized_net_pnl_quote=net,marked_net_pnl_quote=net+result["unrealized_quote"],
                    marked_pnl_peak_quote=self.peak,
                    total_allocated_entry_margin_quote=deployed,
                    reference_capital_lower_bound_quote=self.reference_capital_lower_bound,
                    return_marked_on_allocations_pct=money((net+result["unrealized_quote"])*100/deployed) if deployed else None)
            return result


    def finish(self,end):
        require(self.status=="running" and self.next_at==end,"finish requires exact end of available data")
        self.status="data_end";self.terminal_at=end

    def state(self):
        """Checkpoint without closed history; the enclosing journal binds it."""
        positions=[]
        for _,p in sorted(self.positions.items()):
            positions.append({k:getattr(p,k) for k in ("symbol","side","opened","entry","regime",
                "remaining","gross","fees","slippage","funding","hits","mark","fills",
                "average_entry","reinforcement_fraction","reinforcement_at","reinforcement_price",
                "reinforcement_invested","reinforcement_nominal","stop")})
            if p.post_partial_base is not None:
                positions[-1].update(post_partial_base=p.post_partial_base,pre_reinforcement_hits=p.pre_reinforcement_hits)
        result={k:getattr(self,k) for k in ("start","next_at","wallet","status","reason",
            "terminal_at","breach","peak","drawdown","max_open","max_initial","max_maintenance",
            "max_exposure")}|{"positions":positions,"counts":dict(self.counts),"totals":dict(self.totals)}
        if self.terms.capital_nonbinding:result["reference_capital_lower_bound"]=self.reference_capital_lower_bound
        return result

    @classmethod
    def restore(cls,terms,*,stop_bps,order,state,closed):
        """Only used with verified immutable checkpoint chains, not network input."""
        a=cls(terms,stop_bps=stop_bps,order=order,start=state["start"])
        with localcontext(CTX):
            for k in ("next_at","status","reason","terminal_at","breach","max_open"):
                setattr(a,k,state[k])
            for k in ("wallet","peak","drawdown","max_initial","max_maintenance","max_exposure"):
                setattr(a,k,D(state[k]))
            if terms.capital_nonbinding:
                a.reference_capital_lower_bound=D(state["reference_capital_lower_bound"])
                require(a.reference_capital_lower_bound.is_finite() and a.reference_capital_lower_bound>=ZERO and a.breach is None
                        and a.status not in ("account_stress_liquidated","account_balance_exhausted"),"nonbinding checkpoint")
            require(a.next_at>=a.start and a.next_at%FIVE_MS==0 and
                a.status in ("running","data_end","unresolved_data_gap","account_stress_liquidated","account_balance_exhausted"),
                "checkpoint clock or status")
            require(type(state["counts"]) is dict and all(type(v) is int and v>=0 for v in state["counts"].values()),
                "checkpoint counts")
            a.counts=Counter(state["counts"])
            require(set(state["totals"])==set(a.totals),"checkpoint cash fields")
            a.totals={k:D(v) for k,v in state["totals"].items()}
            def fills(values):
                return [{k:(D(v) if k in ("fraction","price_reference","gross_quote","fee_quote","slippage_quote") else v)
                         for k,v in f.items()} for f in values]
            for item in state["positions"]:
                p=CrossPosition(item["symbol"],item["side"],item["opened"],D(item["entry"]),terms.position,
                    stop_bps,item["regime"],mark=D(item["mark"]))
                for k in ("remaining","gross","fees","slippage","funding"):
                    setattr(p,k,D(item[k]))
                p.hits=item["hits"];p.fills=fills(item["fills"])
                p.average_entry=D(item.get("average_entry",item["entry"]))
                p.reinforcement_fraction=D(item.get("reinforcement_fraction","0"))
                p.reinforcement_at=item.get("reinforcement_at")
                p.reinforcement_price=None if item.get("reinforcement_price") is None else D(item["reinforcement_price"])
                p.reinforcement_invested=D(item.get("reinforcement_invested","0"))
                p.reinforcement_nominal=D(item.get("reinforcement_nominal","0"))
                if p.reinforced:
                    require(terms.recovery is not None and p.reinforcement_price is not None and
                            p.opened<p.reinforcement_at<a.next_at and p.reinforcement_fraction>ZERO,
                            "checkpoint recovery state")
                    if terms.recovery.exit_mode=="normal_partials":
                        require(item["stop"] is None,"normal partials have no stop")
                        p.arm_post_partials(D(item["post_partial_base"]),item["pre_reinforcement_hits"])
                        post=[f for f in p.fills if f.get("phase")=="post_reinforcement"]
                        require(len(post)==p.hits and p.remaining+sum((f["fraction"] for f in post),ZERO)==p.post_partial_base,
                                "post-reinforcement checkpoint conservation")
                    else:p.stop=D(item["stop"])
                else:require(not p.reinforcement_fraction and not p.reinforcement_invested,"unexpected recovery state")
                require(p.symbol not in a.positions and ZERO<p.remaining<=ONE+p.reinforcement_fraction and 0<=p.hits<=3
                        and p.opened<a.next_at,"checkpoint open position")
                a.positions[p.symbol]=p
            decimal_fields=("entry_price","initial_invested_quote","initial_nominal_quote","remaining",
                "gross_quote","fees_quote","slippage_quote","funding_quote","realized_net_quote",
                "unrealized_gross_quote","last_mark","return_realized_on_initial_invested_pct")
            extra_fields=("average_entry_price","reinforcement_price","reinforcement_fraction_initial",
                "reinforcement_invested_quote","reinforcement_nominal_quote","total_invested_quote",
                "total_entry_nominal_quote","recovery_stop_price","return_realized_on_total_invested_pct","post_partial_base")
            a.closed=[{**r,**{k:D(r[k]) for k in decimal_fields},
                "reinforcement_at_ms":r.get("reinforcement_at_ms"),
                **{k:D(r[k]) if r[k] is not None else None for k in extra_fields if k in r},
                "fills":fills(r["fills"])} for r in closed]
            require(all(r["closed"] is True and r["remaining"]==ZERO for r in a.closed),"checkpoint closed record")
            a.report()
        return a
