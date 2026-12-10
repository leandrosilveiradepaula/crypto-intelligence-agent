"""D658: event-driven annual futures research, no holding-time exit.

Gross-only counterfactual, isolated fixed-tier liquidation, two explicit
OHLC orderings. Uses no account, live orders, funding, fees or slippage.
Unknown entry/exit data blocks later admissions on that symbol/scenario
rather than pretending that a position closed or never existed.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from decimal import Decimal as D, Context, localcontext
from datetime import datetime, timezone
from hashlib import sha256
import json

from .market_data import DataValidationError
from .bybit_usdt_financial_reference_d585 import reference_isolated_liquidation
from .synthetic_partial_exits import SyntheticExitPlan, SyntheticExitTranche, ExitBasis, plan_synthetic_partial_exits
from .j3_long_replay_d529 import (contiguous_runs, bars_digest, btc_returns, make_policies, _regime,
    BybitClosedResearchSeries, evaluate_observed_bybit_research, _RETROSPECTIVE_STATUS,
    EntryExperiment, entry_events, rsi_directions)
from .j3_intrahour_replay_d518 import FIVE_MS, refine_hourly_path
from .j3_long_history_d528 import HOUR_MS, DAY, read_window
from .j3_derivatives_history_d536 import read_derivatives_window

ZERO=D(0); ONE=D(1); BPS=D(10000)
CTX=Context(prec=60)
ORDERS=("adverse_first","favorable_first")

@dataclass(frozen=True)
class Terms:
    invested:D
    leverage:int
    targets_bps:tuple
    portions_pct:tuple
    maintenance_bps:D
    def __post_init__(self):
        if (type(self.invested) is not D or not self.invested.is_finite() or not ZERO<self.invested<=D(1000000)
                or type(self.leverage) is not int or not 1<=self.leverage<=200
                or len(self.targets_bps)!=4 or len(self.portions_pct)!=4
                or any(type(x) is not D or not x.is_finite() or x<=0 for x in (*self.targets_bps,*self.portions_pct,self.maintenance_bps))
                or tuple(sorted(set(self.targets_bps)))!=self.targets_bps or self.targets_bps[-1]>=BPS
                or sum(self.portions_pct)!=100 or self.maintenance_bps>=BPS/self.leverage):
            raise DataValidationError("D658 invalid explicit capital, four targets/tranches or maintenance")
    @property
    def nominal(self):return self.invested*self.leverage
    @property
    def fractions(self):
        plan=SyntheticExitPlan(ONE,tuple(SyntheticExitTranche(ExitBasis.INITIAL_POSITION,p) for p in self.portions_pct),ZERO)
        return tuple(a.exit_units for a in plan_synthetic_partial_exits(plan).allocations)

@dataclass
class Position:
    terms:Terms
    side:str
    stop_bps:int|None
    opened:int
    entry:D
    order:str
    remaining:D=ONE
    gross:D=ZERO
    hits:int=0
    fills:list=field(default_factory=list)
    next_at:int=0
    last_trade_close:D|None=None
    last_mark_close:D|None=None
    terminal:str|None=None
    closed_bar_end:int|None=None
    def __post_init__(self):
        if (self.side not in ("LONG","SHORT") or self.order not in ORDERS or type(self.entry) is not D
                or not self.entry.is_finite() or self.entry<=ZERO or type(self.opened) is not int or self.opened%FIVE_MS
                or self.stop_bps is not None and (type(self.stop_bps) is not int or not 0<self.stop_bps<10000)):
            raise DataValidationError("D658 invalid position")
        self.sign=ONE if self.side=="LONG" else -ONE
        self.stop=None if self.stop_bps is None else self.entry*(ONE-self.sign*D(self.stop_bps)/BPS)
        self.targets=tuple(self.entry*(ONE+self.sign*x/BPS) for x in self.terms.targets_bps)
        self.fractions=self.terms.fractions
        # Reference per unit: proportional release of isolated allocated capital
        # on partials, no reinvestment, extra collateral, fees or maintenance deduction.
        ref=reference_isolated_liquidation(side=self.side,leverage=self.terms.leverage,entry_price=self.entry,
            units=ONE,maintenance_bps=self.terms.maintenance_bps,mm_deduction_quote=ZERO,
            extra_margin_quote=ZERO,taker_bps=ZERO,stop_mark_price=self.stop or self.entry)
        self.liq=ref.reference_liquidation_price_quote
        if self.liq is None or self.sign*(self.entry-self.liq)<=0:
            raise DataValidationError("D658 no adverse liquidation room")
        self.next_at=self.opened
    def pnl(self,q,price):
        return self.terms.nominal*q*self.sign*(price-self.entry)/self.entry
    def reduce(self,at,q,price,kind,*,mark_trigger=None):
        if self.terminal or not ZERO<q<=self.remaining:
            raise DataValidationError("D658 invalid reduction")
        # A hypothetical liquidation consumes remaining allocated isolated capital.
        # Bankruptcy-price accounting is an explicit settlement assumption,
        # NOT an observed fill at the trigger or a venue liquidation fee.
        gross=-self.terms.invested*q if kind=="liquidation" else self.pnl(q,price)
        self.gross+=gross
        self.remaining-=q
        self.fills.append({"bar_start_ms":at,"bar_end_exclusive_ms":at+FIVE_MS,
            "kind":kind,"fraction":q,"price_reference":price,"gross_quote":gross,
            "mark_trigger_reference":mark_trigger})
        if not self.remaining:
            self.terminal=kind if kind in ("stop","liquidation") else "tp4"
            self.closed_bar_end=at+FIVE_MS
    def step(self,bar,mark):
        """Resume only at the exact next candle; missing data never jumps a gap."""
        if self.terminal or bar.open_time_ms!=self.next_at or mark[0]!=self.next_at:
            raise DataValidationError("D658 noncontiguous position event")
        at=self.next_at
        mo,mh,ml,mc=mark[1:]
        if (bar.interval!="5m" or bar.close_time_ms!=at+FIVE_MS-1
                or any(type(x) is not D or not x.is_finite() or x<=0 for x in (mo,mh,ml,mc))
                or ml>min(mo,mc) or mh<max(mo,mc) or ml>mh):
            raise DataValidationError("D658 invalid mark or trade bar")
        def liquidate(price):
            if self.remaining and self.sign*(price-self.liq)<=0:
                bankruptcy=self.entry*(ONE-self.sign/D(self.terms.leverage))
                self.reduce(at,self.remaining,bankruptcy,"liquidation",mark_trigger=self.liq)
        def stop(price,gap=False):
            if self.remaining and self.stop is not None and self.sign*(price-self.stop)<=0:
                self.reduce(at,self.remaining,price if gap else self.stop,"stop")
        def targets(price):
            while self.remaining and self.hits<4 and self.sign*(price-self.targets[self.hits])>=0:
                i=self.hits
                self.hits+=1
                self.reduce(at,self.fractions[i],self.targets[i],"tp"+str(i+1))
        # Both references apply the mark open first, then trade-open gap and
        # targets. Independent trade/mark extremes have unknown joint ordering.
        liquidate(mo)
        stop(bar.open,True)
        targets(bar.open)
        adverse_trade=bar.low if self.sign>0 else bar.high
        favorable_trade=bar.high if self.sign>0 else bar.low
        adverse_mark=ml if self.sign>0 else mh
        if self.order=="adverse_first":
            liquidate(adverse_mark);stop(adverse_trade);targets(favorable_trade)
        else:
            targets(favorable_trade);liquidate(adverse_mark);stop(adverse_trade)
        self.next_at+=FIVE_MS
        self.last_trade_close=bar.close
        self.last_mark_close=mc
    def report(self,reason=None):
        if self.remaining+sum((f["fraction"] for f in self.fills),ZERO)!=ONE:
            raise DataValidationError("D658 quantity mismatch")
        mark=self.last_mark_close
        unrealized=None if mark is None or not self.remaining else self.pnl(self.remaining,mark)
        return {"side":self.side,"opened_at_ms":self.opened,"entry_price":self.entry,
            "closed_bar_end_exclusive_ms":self.closed_bar_end,"last_observed_end_ms":self.next_at,
            "duration_observed_ms":self.next_at-self.opened,"status":self.terminal or reason or "open_at_data_end",
            "remaining":self.remaining,"realized_gross_quote":self.gross,"open_mark_gross_quote":unrealized,
            "last_valid_mark":mark,"targets_reached":self.hits,"liquidation_reference":self.liq,
            "stop_reference":self.stop,"fills":self.fills,"next_required_bar_ms":self.next_at if self.remaining else None}

def signal_lists(hourly,market,plan,settings,warmup,start,end):
    out={name:[] for name in settings}
    eligible=0
    for run in contiguous_runs(hourly):
        if len(run)<warmup:continue
        series=BybitClosedResearchSeries(run,bars_digest(run),plan.digest,_RETROSPECTIVE_STATUS)
        by_config={};gates={}
        closes=tuple(b.close for b in run)
        for cfg,threshold,veto in settings.values():
            if cfg not in by_config:
                if type(cfg) is EntryExperiment:by_config[cfg]=entry_events(run,cfg)
                else:
                    found=evaluate_observed_bybit_research(series,config=cfg,
                        decision_at_ms=run[-1].close_time_ms+1,close_safety_ms=1,
                        allow_rest_historical_research=True,all_retrospective_hypotheses=True)
                    by_config[cfg]={h.earliest_research_at_ms:h.side.value for h in found.hypotheses}
            if veto is not None and veto not in gates:gates[veto]=rsi_directions(closes,veto)
        for i in range(max(23,warmup-1),len(run)):
            at=run[i].close_time_ms+1
            if not start<=at<end or at not in market:continue
            eligible+=1
            with localcontext(CTX):relative=run[i].close/run[i-23].open-1-market[at]
            for name,(cfg,threshold,veto) in settings.items():
                side=by_config[cfg].get(at)
                t=threshold/BPS
                if not (side=="LONG" and relative>t or side=="SHORT" and relative<-t):continue
                if veto is not None and gates[veto][i]!=(1 if side=="LONG" else -1):continue
                out[name].append((at,side,_regime(market[at])))
    return out,eligible

def replay_signals(signals,*,trade,marks,good_hours,terms,stop_bps,order,end):
    """One admitted position per asset/strategy/stop/order; no time cutoff exit."""
    records=[];occupied=0;unavailable=0;blocked=False;available_at=0
    for at,side,regime in signals:
        if at<available_at:occupied+=1;continue
        if blocked:unavailable+=1;continue
        b=trade.get(at);m=marks.get(at)
        if b is None or m is None or at//HOUR_MS*HOUR_MS not in good_hours:
            # Entry itself cannot be established. No fabricated fill or later
            # assumption that the slot is free.
            unavailable+=1;blocked=True
            records.append({"status":"entry_unresolved","opened_at_ms":at,"side":side,
                "regime":regime,"next_required_bar_ms":at})
            continue
        with localcontext(CTX):
            p=Position(terms,side,stop_bps,at,b.open,order)
            while not p.terminal and p.next_at<end:
                t=p.next_at;bar=trade.get(t);mark=marks.get(t)
                if bar is None or mark is None or t//HOUR_MS*HOUR_MS not in good_hours:break
                p.step(bar,mark)
            reason="open_at_data_end" if p.next_at==end else "unresolved_gap"
            rec=p.report(reason);rec["regime"]=regime
        records.append(rec)
        available_at=p.closed_bar_end if p.terminal else p.next_at
        if not p.terminal:blocked=True
    admitted=sum(x["status"]!="entry_unresolved" for x in records)
    if admitted+occupied+unavailable!=len(signals):raise DataValidationError("D658 admission reconciliation")
    return {"opportunities":len(signals),"admitted":admitted,"occupied":occupied,
        "unavailable":unavailable,"records":records}

def load_btc(home,plan,start,end,warmup):
    warm_start=max(plan.cutoff_ms-390*DAY,start-max(24,warmup)*HOUR_MS)
    bars=read_window(home,plan,"BTCUSDT","1h",warm_start,end,allow_gaps=True)
    return btc_returns(bars),bars_digest(bars)

def mark_read_start(start,launch):
    # D597 accepts marks from the first complete hourly launch boundary.
    # Signals are hourly, so no admissible entry precedes this boundary.
    return max(start,((launch+HOUR_MS-1)//HOUR_MS)*HOUR_MS)

def run_symbol(home,plan,symbol,launch,*,start,end,market,settings,warmup,terms,stops):
    warm_start=max(plan.cutoff_ms-390*DAY,start-max(24,warmup)*HOUR_MS)
    hourly=read_window(home,plan,symbol,"1h",warm_start,end,allow_gaps=True)
    finer=read_window(home,plan,symbol,"5m",start,end,allow_gaps=True)
    trade={b.open_time_ms:b for b in finer}
    good_hours={b.open_time_ms for b in hourly if b.open_time_ms>=start and refine_hourly_path((b,),{symbol:trade}) is not None}
    fine_start=max(start,((launch+FIVE_MS-1)//FIVE_MS)*FIVE_MS)
    mark_start=mark_read_start(start,launch)
    raw=read_derivatives_window(home,plan,"mark-5m",symbol,mark_start,end,review_preperiod_mark=True) if mark_start<end else {"rows":(),"query_coverage_complete":False}
    marks={row[0]:(row[0],*(D(v) for v in row[1:])) for row in raw["rows"]}
    signals,eligible=signal_lists(hourly,market,plan,settings,warmup,start,end)
    cells=[]
    for name,ss in signals.items():
        for stop in stops:
            for order in ORDERS:
                cell=replay_signals(ss,trade=trade,marks=marks,good_hours=good_hours,terms=terms,stop_bps=stop,order=order,end=end)
                cells.append({"strategy":name,"stop_bps":stop,"order":order,**cell})
    return {"symbol":symbol,"eligible_symbol_hours":eligible,"hourly_sha256":bars_digest(hourly),
        "trade_sha256":bars_digest(finer),"fine_bars":len(finer),"mark_bars":len(marks),
        "mark_sha256":sha256(json.dumps(raw["rows"],separators=(",",":")).encode()).hexdigest(),
        "expected_fine_bars":max(0,(end-fine_start)//FIVE_MS),
        "mark_query_complete":raw["query_coverage_complete"],"corroborated_hours":len(good_hours),"cells":cells}

def aggregate(reports):
    """Aggregate only disjoint symbol shards of the exact same contract."""
    totals={}
    for report in reports:
        for c in report["cells"]:
            key=(c["strategy"],c["stop_bps"],c["order"])
            v=totals.setdefault(key,{"strategy":key[0],"stop_bps":key[1],"order":key[2],
              "opportunities":0,"admitted":0,"occupied":0,"unavailable":0,"closed":0,"wins":0,"losses":0,"flat":0,
              "tp4":0,"stop":0,"liquidation":0,"open_at_data_end":0,"unresolved_gap":0,"entry_unresolved":0,
              "targets":[0,0,0,0],"gross_closed_quote":ZERO,"gross_closed_profit_quote":ZERO,"gross_closed_loss_quote":ZERO,
              "gross_open_realized_quote":ZERO,"gross_open_mark_known_quote":ZERO,"open_mark_known_count":0,
              "duration_closed_ms_sum":0,"duration_closed_ms_max":0,"longest_open_observed_ms":0,"monthly":{},"regimes":{},"close_events":{}})
            for k in ("opportunities","admitted","occupied","unavailable"):v[k]+=c[k]
            for t in c["records"]:
                status=t["status"];v[status]+=1
                if status=="entry_unresolved":continue
                gross=D(t["realized_gross_quote"])
                for i in range(t["targets_reached"]):v["targets"][i]+=1
                closed=status in ("tp4","stop","liquidation")
                month=datetime.fromtimestamp(t["opened_at_ms"]/1000,timezone.utc).strftime("%Y-%m")
                for groups,k in ((v["monthly"],month),(v["regimes"],t["regime"])):
                    g=groups.setdefault(k,{"admitted":0,"closed":0,"closed_gross_quote":ZERO,"open_realized_quote":ZERO})
                    g["admitted"]+=1;g["closed"]+=int(closed)
                    g["closed_gross_quote" if closed else "open_realized_quote"]+=gross
                if closed:
                    v["closed"]+=1;v["wins" if gross>0 else "losses" if gross<0 else "flat"]+=1
                    v["gross_closed_quote"]+=gross;v["gross_closed_profit_quote"]+=max(ZERO,gross)
                    v["gross_closed_loss_quote"]+=min(ZERO,gross)
                    v["duration_closed_ms_sum"]+=t["duration_observed_ms"]
                    v["duration_closed_ms_max"]=max(v["duration_closed_ms_max"],t["duration_observed_ms"])
                    at=t["closed_bar_end_exclusive_ms"]
                    v["close_events"][at]=v["close_events"].get(at,ZERO)+gross
                else:
                    v["gross_open_realized_quote"]+=gross
                    v["longest_open_observed_ms"]=max(v["longest_open_observed_ms"],t["duration_observed_ms"])
                    if t["open_mark_gross_quote"] is not None:
                        v["gross_open_mark_known_quote"]+=D(t["open_mark_gross_quote"]);v["open_mark_known_count"]+=1
    for v in totals.values():
        flow=peak=dd=ZERO
        for at,pnl in sorted(v.pop("close_events").items()):
            flow+=pnl;peak=max(peak,flow);dd=max(dd,peak-flow)
        v["closed_pnl_drawdown_quote"]=dd
        assert v["closed"]+v["open_at_data_end"]+v["unresolved_gap"]==v["admitted"]
        assert v["wins"]+v["losses"]+v["flat"]==v["closed"]
    return list(totals.values())
