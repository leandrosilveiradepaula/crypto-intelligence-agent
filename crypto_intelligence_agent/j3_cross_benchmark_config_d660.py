"""D660 validated, explicit benchmark contract; never modifies PAPER."""
from dataclasses import dataclass
from decimal import Decimal as D
import json,re
from .market_data import DataValidationError
from .j3_annual_lifecycle_d658 import Terms
from .j3_cross_margin_d660 import CrossTerms,CostTerms,RecoveryTerms,ORDERS,require
from .j3_combination_research_d520 import parse_matrix
from .j3_entry_research_d530 import parse_experiments
from .j3_long_replay_d529 import make_policies

SCHEMA="d660-cross-benchmark-config-v1"
MAX_BYTES=131072

def unique(pairs):
    out={}
    for k,v in pairs:
        require(k not in out,"duplicate config field")
        out[k]=v
    return out

def amount(value):
    require(type(value) is str and re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,12})?",value) is not None,
            "decimal string required")
    return D(value)

def exact(obj,fields):
    require(type(obj) is dict and set(obj)==set(fields),"unexpected or missing config fields")

def canonical(obj):
    return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

@dataclass(frozen=True)
class BenchmarkConfig:
    document:dict
    terms:CrossTerms
    stops:tuple
    strategies:tuple
    matrix_raw:bytes
    experiments_raw:bytes|None

    @classmethod
    def parse(cls,raw):
        require(type(raw) is bytes and 0<len(raw)<=MAX_BYTES,"bounded config")
        try:d=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
        except (UnicodeError,ValueError,TypeError,RecursionError) as exc:
            raise DataValidationError("D660 invalid config JSON") from exc
        fields=("schema","margin_mode","days","bankroll_quote","position","stops_price_pct",
                 "costs","strategies","indicator_matrix","entry_experiments")
        exact(d,fields+("recovery",) if type(d) is dict and "recovery" in d else fields)
        require(d["schema"]==SCHEMA and d["margin_mode"]=="cross" and type(d["days"]) is int
                and d["days"]==365,"one year of cross-margin entries")
        p=d["position"]
        exact(p,("invested_quote","leverage","maintenance_bps","targets_price_pct","portions_initial_pct"))
        require(type(p["targets_price_pct"]) is list and len(p["targets_price_pct"])==4 and
                type(p["portions_initial_pct"]) is list and len(p["portions_initial_pct"])==4,"four explicit partials")
        terms=Terms(amount(p["invested_quote"]),p["leverage"],tuple(amount(v)*100 for v in p["targets_price_pct"]),
                    tuple(amount(v) for v in p["portions_initial_pct"]),amount(p["maintenance_bps"]))
        c=d["costs"];exact(c,("enabled","entry_fee_bps","exit_fee_bps","entry_slippage_bps","exit_slippage_bps","funding_mode"))
        costs=CostTerms(c["enabled"],*(amount(c[k]) for k in ("entry_fee_bps","exit_fee_bps","entry_slippage_bps","exit_slippage_bps")),c["funding_mode"])
        stops_raw=d["stops_price_pct"]
        require(type(stops_raw) is list and 1<=len(stops_raw)<=8,"explicit stops including optional null")
        stops=[]
        for v in stops_raw:
            if v is None:stops.append(None);continue
            bps=amount(v)*100
            require(bps==bps.to_integral_value() and 0<bps<10000,"price stop must use whole bps")
            stops.append(int(bps))
        require(len(stops)==len(set(stops)),"duplicate stop")
        recovery=None
        if d.get("recovery") is not None:
            r=d["recovery"]
            require(type(r) is dict,"explicit recovery object")
            require(stops==[None],"3X recovery requires only the no-initial-stop scenario")
            if "exit_mode" in r:
                exact(r,("multiplier","post_stop_price_pct","exit_mode"))
                require(r["exit_mode"]=="normal_partials" and r["post_stop_price_pct"] is None,
                        "normal partials require explicit null post-stop")
                recovery=RecoveryTerms(amount(r["multiplier"]),None,"normal_partials")
            else:
                exact(r,("multiplier","post_stop_price_pct"))
                post_stop=amount(r["post_stop_price_pct"])*100
                require(post_stop==post_stop.to_integral_value() and 0<post_stop<10000,
                        "post-reinforcement stop must use whole price bps")
                recovery=RecoveryTerms(amount(r["multiplier"]),int(post_stop))
        strategies=d["strategies"]
        require(type(strategies) is list and 1<=len(strategies)<=12 and
                all(type(s) is str for s in strategies) and len(set(strategies))==len(strategies),
                "explicit unique strategy selection")
        matrix=canonical(d["indicator_matrix"])
        _,profiles,labels=parse_matrix(matrix,allow_empty=True)
        require(not any(item[1] is not None and item[1].rsi is not None and item[1].rsi.enabled
                    for item in profiles),"RSI only as confirmation in annual research")
        entries=None;names=set(labels)
        if d["entry_experiments"] is not None:
            entries=canonical(d["entry_experiments"])
            extra=parse_experiments(entries)
            require(not names.intersection(x[0] for x in extra),"experiment name collision")
            names.update(x[0] for x in extra)
        require(set(strategies)<=names,"unknown strategy")
        bankroll=None if d["bankroll_quote"] is None else amount(d["bankroll_quote"])
        return cls(d,CrossTerms(bankroll,terms,costs,recovery),tuple(stops),tuple(strategies),matrix,entries)

    def policies(self,owner):
        settings,labels,warmup=make_policies(owner,self.matrix_raw,self.experiments_raw,allow_empty_matrix=True)
        return {s:settings[s] for s in self.strategies},{s:labels[s] for s in self.strategies},warmup

    def describe(self):
        result={"schema":SCHEMA,"margin_mode":"cross","days":365,
            "bankroll_quote":None if self.terms.capital_nonbinding else str(self.terms.bankroll),"invested_quote":str(self.terms.position.invested),
            "nominal_quote":str(self.terms.position.nominal),"leverage":self.terms.position.leverage,
            "targets_price_pct":self.document["position"]["targets_price_pct"],
            "portions_initial_pct":self.document["position"]["portions_initial_pct"],
            "stops_price_pct":self.document["stops_price_pct"],"costs":self.document["costs"],
            "recovery":self.document.get("recovery"),
            "strategies":list(self.strategies),"scenario_count":len(self.strategies)*len(self.stops)*len(ORDERS),
            "holding_time_limit":None,"liquidation_model":"shared_account_fixed_maintenance_stress",
            "historical_tiers_verified":False,"orders_sent":False}
        if self.terms.capital_nonbinding:
            result.update(capital_mode="nonbinding_research",liquidation_model="not_modeled_capital_nonbinding")
        return result
