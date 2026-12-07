"""D625: public Bybit linear risk-limit evidence and isolated reference risk.

No private account risk tier, margin mode, funding settlement, liquidation
guarantee or order authority. A current public schedule is not historical PIT.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from decimal import Decimal, localcontext
from hashlib import sha256
from pathlib import Path
import json
import re

from .bybit_usdt_financial_reference_d585 import reference_isolated_liquidation
from .decimal_json import positive_market_decimal
from .j3_derivatives_history_d536 import _atomic_page
from .j3_long_history_d528 import canonical
from .j4_automatic_entry_materializer_d448 import _read_owner_bytes
from .j4_paper_portfolio_finance_d619 import _validate_trace, _v, ZERO, _EXACT_CONTEXT
from .j4_paper_protection_finance_d622 import MarkWitness
from .j4_private_paper_ws_operator_d425 import _private_directory
from .market_data import DataValidationError
from .synthetic_cost_scenarios import _rate, _amount

SCHEMA="d625-public-linear-risk-snapshot-v1"
PUBLIC="public_rest_observed_unverified"
FIXTURE="injected_offline_protocol_replay"
MAX_BYTES=131072
MAX_TIERS=128
MAX_ARCHIVES=8192
MAX_TIME=4_000_000_000_000
_SYMBOL=re.compile(r"[A-Z0-9]{1,28}USDT\Z")
_DIGEST=re.compile(r"[a-f0-9]{64}\Z")
_NAME=re.compile(r"d625-risk-([A-Z0-9]{1,28}USDT)-([0-9]{13})-([a-f0-9]{64})[.]json\Z")


@dataclass(frozen=True)
class PublicTier:
    risk_id: int
    limit_quote: Decimal
    maintenance_ratio: Decimal
    initial_ratio: Decimal
    max_leverage: Decimal
    mm_deduction_quote: Decimal | None
    lowest: bool


@dataclass(frozen=True)
class RiskSnapshot:
    symbol: str
    server_at_ms: int
    received_at_ms: int
    source_mode: str
    raw_sha256: str
    tiers: tuple[PublicTier,...]

    def payload(self):
        return {"symbol":self.symbol,"server_at_ms":self.server_at_ms,
                "received_at_ms":self.received_at_ms,"source_mode":self.source_mode,
                "raw_sha256":self.raw_sha256,
                "tiers":[{"id":t.risk_id,"riskLimitValue":_v(t.limit_quote),
                          "maintenanceMargin":_v(t.maintenance_ratio),
                          "initialMargin":_v(t.initial_ratio),"maxLeverage":_v(t.max_leverage),
                          "mmDeduction":_v(t.mm_deduction_quote),"isLowestRisk":int(t.lowest)}
                         for t in self.tiers]}

    def encode(self):
        p=self.payload()
        return canonical({"schema":SCHEMA,"payload":p,"sha256":sha256(canonical(p)).hexdigest()})

    @property
    def digest(self):
        return sha256(self.encode()).hexdigest()

    @property
    def name(self):
        return f"d625-risk-{self.symbol}-{self.received_at_ms}-{self.digest}.json"


def _require(ok):
    if not ok:
        raise DataValidationError("D625 invalid or incomplete public risk evidence")


def _decimal(value,label,*,zero=False):
    if zero and (type(value) in (str,int,Decimal)):
        if type(value) is str and len(value)>44:
            raise DataValidationError("D625 invalid decimal size")
        if type(value) is str and not re.fullmatch(r"(?:0|[1-9][0-9]{0,29})(?:\.[0-9]{1,24})?",value):
            raise DataValidationError("D625 invalid exact decimal")
        try:
            d=Decimal(value)
        except ArithmeticError as exc:
            raise DataValidationError("D625 invalid decimal") from exc
        if d.is_finite() and d==0:
            return ZERO
    return positive_market_decimal(value,label)


def parse_snapshot(payload,*,symbol,received_at_ms,source_mode,raw_sha256):
    """Exact symbol-specific page. Nonempty cursor is incomplete evidence.

    Public maintenance/initial margin are ratios, not bps or percentages.
    A missing deduction is explicitly unknown, including the lowest tier.
    Do not extrapolate above the venue's finite largest public limit.
    """
    try:
        _require(type(symbol) is str and _SYMBOL.fullmatch(symbol)
                 and source_mode in (PUBLIC,FIXTURE)
                 and type(raw_sha256) is str and _DIGEST.fullmatch(raw_sha256)
                 and type(received_at_ms) is int and 1_600_000_000_000<=received_at_ms<=MAX_TIME
                 and type(payload) is dict and type(payload.get("retCode")) is int
                 and payload["retCode"]==0 and type(payload.get("time")) is int
                 and 0<=received_at_ms-payload["time"]<=30_000)
        result=payload["result"]
        _require(type(result) is dict and result["category"]=="linear"
                 and result.get("nextPageCursor","")=="" and type(result["list"]) is list
                 and 1<=len(result["list"])<=MAX_TIERS)
        rows=[]
        for row in result["list"]:
            _require(type(row) is dict and row["symbol"]==symbol
                     and type(row["id"]) is int and 0<row["id"]<=1_000_000_000
                     and type(row["isLowestRisk"]) is int and row["isLowestRisk"] in (0,1))
            limit=_decimal(row["riskLimitValue"],"risk limit")
            mm=_decimal(row["maintenanceMargin"],"maintenance ratio",zero=True)
            im=_decimal(row["initialMargin"],"initial ratio")
            lev=_decimal(row["maxLeverage"],"max leverage")
            deduction=None if row.get("mmDeduction") in ("",None) else _decimal(row["mmDeduction"],"deduction",zero=True)
            _require(0<=mm<=im<=1 and mm<1 and 1<=lev<=1000
                     and (deduction is None or deduction<=limit*mm))
            rows.append(PublicTier(row["id"],limit,mm,im,lev,deduction,bool(row["isLowestRisk"])))
        rows=tuple(sorted(rows,key=lambda t:t.limit_quote))
        _require(rows[0].lowest and sum(t.lowest for t in rows)==1
                 and len({t.risk_id for t in rows})==len(rows))
        for a,b in zip(rows,rows[1:]):
            _require(a.limit_quote<b.limit_quote and a.maintenance_ratio<=b.maintenance_ratio
                     and a.initial_ratio<=b.initial_ratio and a.max_leverage>=b.max_leverage)
        return RiskSnapshot(symbol,payload["time"],received_at_ms,source_mode,raw_sha256,rows)
    except (ValueError,TypeError,KeyError,ArithmeticError) as exc:
        raise DataValidationError("D625 malformed public tier page") from exc


def decode_snapshot(raw):
    try:
        _require(type(raw) is bytes and 0<len(raw)<=MAX_BYTES)
        e=json.loads(raw)
        p=e["payload"]
        _require(e["schema"]==SCHEMA and type(p["tiers"]) is list)
        rows=[{"symbol":p["symbol"],**t} for t in p["tiers"]]
        result=parse_snapshot({"retCode":0,"time":p["server_at_ms"],
                    "result":{"category":"linear","list":rows,"nextPageCursor":""}},
                    symbol=p["symbol"],received_at_ms=p["received_at_ms"],
                    source_mode=p["source_mode"],raw_sha256=p["raw_sha256"])
        _require(raw==result.encode())
        return result
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError,ArithmeticError) as exc:
        raise DataValidationError("D625 corrupt archived tier snapshot") from exc


def archive_snapshot(home:Path,snapshot:RiskSnapshot):
    home=_private_directory(home)
    import shutil
    raw=snapshot.encode()
    _require(decode_snapshot(raw)==snapshot and shutil.disk_usage(home).free>=1024**3)
    _require(sum(1 for p in home.iterdir() if _NAME.fullmatch(p.name))<MAX_ARCHIVES)
    return _atomic_page(home,snapshot.name,raw)


def read_latest_snapshots(home:Path,*,symbols,as_of_ms,max_age_ms=3_600_000,source_mode=PUBLIC):
    """Bounded private archive, causal selection; never fallback past corruption."""
    home=_private_directory(home)
    _require(type(symbols) in (tuple,frozenset) and len(symbols)<=100
             and all(type(s) is str and _SYMBOL.fullmatch(s) for s in symbols)
             and type(as_of_ms) is int and 1_600_000_000_000<=as_of_ms<=MAX_TIME
             and type(max_age_ms) is int and 1000<=max_age_ms<=86_400_000
             and source_mode in (PUBLIC,FIXTURE))
    candidates={}
    count=0
    for p in home.iterdir():
        m=_NAME.fullmatch(p.name)
        if m is None:
            continue
        count+=1
        if count>MAX_ARCHIVES:
            raise DataValidationError("D625 risk archive cap reached")
        symbol,at,digest=m[1],int(m[2]),m[3]
        if symbol not in symbols or not 0<=as_of_ms-at<=max_age_ms:
            continue
        old=candidates.get(symbol)
        if old is None or at>=old[0]:
            if old is not None and at==old[0] and digest!=old[1]:
                raise DataValidationError("D625 conflicting same-clock snapshots")
            candidates[symbol]=(at,digest,p.name)
    result=[]
    for symbol,(_,digest,name) in sorted(candidates.items()):
        snap=decode_snapshot(_read_owner_bytes(home,name,MAX_BYTES))
        _require(snap.symbol==symbol and snap.name==name and snap.digest==digest
                 and snap.source_mode==source_mode)
        result.append(snap)
    return tuple(result)


def _tier_at(snapshot,notional):
    for t in snapshot.tiers:
        if notional<=t.limit_quote:
            return t
    return None


def _continuity(snapshot):
    first=snapshot.tiers[0]
    if first.mm_deduction_quote!=0:
        return False
    with localcontext(_EXACT_CONTEXT):
        for a,b in zip(snapshot.tiers,snapshot.tiers[1:]):
            if b.mm_deduction_quote is None or b.mm_deduction_quote!=(
                    a.mm_deduction_quote+a.limit_quote*(b.maintenance_ratio-a.maintenance_ratio)):
                return False
    return True


def conditional_position_threshold(t,w,snapshot):
    """Piecewise D585 threshold using the public schedule as a scenario.

    Match candidate threshold's notional to its own finite bracket. Leverage,
    extra margin and taker fee remain the frozen/assumed PAPER parameters.
    If observed tier cannot be reconciled, return unknown rather than zero.
    """
    with localcontext(_EXACT_CONTEXT):
        current=_tier_at(snapshot,t.remaining*w.price)
        if current is None:
            return "outside_public_limit",None
        if Decimal(t.leverage)>current.max_leverage or Decimal(1)/t.leverage<current.initial_ratio:
            return "leverage_exceeds_public_reference",None
        if not _continuity(snapshot):
            return "deduction_missing_or_discontinuous",None
        candidates=[]
        for tier in snapshot.tiers:
            try:
                scenario=reference_isolated_liquidation(side=t.side,leverage=t.leverage,
                    entry_price=t.entry_price,units=t.remaining,
                    maintenance_bps=tier.maintenance_ratio*10000,
                    mm_deduction_quote=tier.mm_deduction_quote,extra_margin_quote=ZERO,
                    taker_bps=t.exit_fee_bps,stop_mark_price=t.stop)
            except DataValidationError:
                continue
            price=scenario.reference_liquidation_price_quote
            if price is not None and _tier_at(snapshot,t.remaining*price)==tier:
                candidates.append(price)
        if len(candidates)!=1:
            return "threshold_unavailable",None
        sign=Decimal(1 if t.side=="LONG" else -1)
        return "conditional_tier_threshold",sign*(w.price-candidates[0])/w.price*100


def reference_public_tier_risk(traces,*,witnesses,snapshots,as_of_ms,max_mark_age_ms=3000,
                                max_tier_age_ms=3_600_000,source_mode=PUBLIC):
    _require(type(traces) is tuple and len(traces)<=4096
             and type(witnesses) is tuple and len(witnesses)<=100
             and type(snapshots) is tuple and len(snapshots)<=100
             and type(as_of_ms) is int and 1_600_000_000_000<=as_of_ms<=MAX_TIME
             and type(max_mark_age_ms) is int and 100<=max_mark_age_ms<=3000
             and type(max_tier_age_ms) is int and 1000<=max_tier_age_ms<=86_400_000
             and source_mode in (PUBLIC,FIXTURE))
    marks={}
    for w in witnesses:
        _require(type(w) is MarkWitness and w.symbol not in marks and type(w.exchange_ms) is int
                 and type(w.received_ms) is int and 0<w.exchange_ms<=w.received_ms<=as_of_ms)
        _amount(w.price,"D625 observed mark")
        marks[w.symbol]=w
    observed={}
    for s in snapshots:
        _require(type(s) is RiskSnapshot and s.symbol not in observed and s.source_mode==source_mode
                 and s.received_at_ms<=as_of_ms and decode_snapshot(s.encode())==s)
        observed[s.symbol]=s
    counts=Counter()
    distances=[]
    ids=set()
    with localcontext(_EXACT_CONTEXT):
        for t in traces:
            _validate_trace(t)
            _require(t.position_id not in ids and t.checkpoint_ms<=as_of_ms)
            ids.add(t.position_id)
            if not t.remaining:
                continue
            counts["active_positions"]+=1
            w=marks.get(t.symbol)
            if (w is None or as_of_ms-w.exchange_ms>max_mark_age_ms
                    or as_of_ms-w.received_ms>max_mark_age_ms or w.exchange_ms<t.opened_at_ms):
                counts["missing_or_stale_mark"]+=1
                continue
            snap=observed.get(t.symbol)
            if snap is None or as_of_ms-snap.received_at_ms>max_tier_age_ms:
                counts["missing_or_stale_tier"]+=1
                continue
            state,distance=conditional_position_threshold(t,w,snap)
            counts[state]+=1
            if distance is not None:
                distances.append(distance)
                counts["at_or_beyond_conditional_threshold"]+=distance<=0
    active=counts["active_positions"]
    return {"schema_version":"d625-public-tier-reference-risk-v1",
            "source_mode":source_mode,**dict(counts),"active_positions":active,
            "status":"no_active_positions" if not active else "conditional_reference_complete"
                     if active==len(distances) else "conditional_reference_incomplete",
            "positions_with_threshold":len(distances),
            "complete_active_reference_coverage":bool(active) and active==len(distances),
            "minimum_conditional_distance_pct":_v(min(distances)) if distances and active==len(distances) else None,
            "public_schedule_is_historical":False,"account_risk_tier_verified":False,
            "account_margin_mode_verified":False,"liquidation_verified":False,
            "funding_settlement_verified":False,"risk_gate_applied":False,"orders_sent":False}
