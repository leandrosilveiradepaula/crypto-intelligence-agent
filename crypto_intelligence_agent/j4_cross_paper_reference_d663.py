"""D663 ephemeral public mark projection and read-only Cross PAPER account view.

No additional feed, exchange account, settlement or admission authority.
Project the already accepted mark book outside financial callbacks; stale or
incomplete marks never become invented zero exposure/equity. The displayed
policy is the saved future-session policy, not an authenticated account.
"""
from __future__ import annotations
from decimal import Decimal,localcontext
import json
import os
from pathlib import Path
import re
import tempfile
import time

from .j4_private_paper_ws_operator_d425 import _private_directory,_owner_file
from .j4_paper_portfolio_finance_d619 import read_traces,replay_portfolio,_inventory,_inventory_digest
from .j4_paper_protection_finance_d622 import MarkWitness
from .j4_portfolio_budget_d629 import parse_budget_policy,build_reference_state
from .paper_profile_d487 import snapshot
from .paper_position_inspection import _read_database
from .paper_position_reservations import _TABLES,_VERSION
from .synthetic_manual_exit_replay import _EXACT_CONTEXT
from .market_data import DataValidationError,DataGapError

SCHEMA="d663-cross-paper-mark-book-v1"
REPORT="d663-cross-paper-reference-v1"
FILE="paper-cross-mark-book-d663.json"
MAX_BYTES=65536
MAX_AGE=3000
SYMBOL=re.compile(r"[A-Z0-9]{1,28}USDT\Z")

def require(ok,reason):
    if not ok:raise DataValidationError("D663 "+reason)

def unique(pairs):
    result={}
    for k,v in pairs:
        require(k not in result,"duplicate projection key");result[k]=v
    return result

def decode(raw):
    require(type(raw) is bytes and 0<len(raw)<=MAX_BYTES,"bounded mark projection")
    d=json.loads(raw,object_pairs_hook=unique)
    require(type(d) is dict and set(d)=={"schema","captured_at_ms","policy","marks","max_age_ms",
            "source_mode","orders_sent"} and d["schema"]==SCHEMA
            and d["source_mode"]=="public_ws_observed_unverified" and d["orders_sent"] is False
            and type(d["captured_at_ms"]) is int and d["captured_at_ms"]>0
            and type(d["max_age_ms"]) is int and 100<=d["max_age_ms"]<=MAX_AGE
            and type(d["marks"]) is list and len(d["marks"])<=100,"mark projection schema")
    policy=parse_budget_policy(d["policy"])
    seen=set();marks=[]
    for row in d["marks"]:
        require(type(row) is dict and set(row)=={"symbol","price","exchange_ms","received_ms"},"mark row")
        s=row["symbol"]
        require(type(s) is str and SYMBOL.fullmatch(s) is not None and s not in seen
                and type(row["price"]) is str and 0<len(row["price"])<=64
                and type(row["exchange_ms"]) is int and type(row["received_ms"]) is int
                and 0<row["exchange_ms"]<=row["received_ms"]<=d["captured_at_ms"]
                and d["captured_at_ms"]-row["exchange_ms"]<=d["max_age_ms"]
                and d["captured_at_ms"]-row["received_ms"]<=d["max_age_ms"],"mark clocks or symbol")
        price=Decimal(row["price"])
        require(price.is_finite() and 0<price<=Decimal("1e24") and price.as_tuple().exponent>=-18,
                "mark price")
        seen.add(s);marks.append(MarkWitness(s,price,row["exchange_ms"],row["received_ms"]))
    return d,policy,tuple(marks)

def build_payload(risk,now_ms):
    # Only copy the existing accepted post-ACK book under the lock. No journal
    # replay, disk or network under the callback lock.
    with risk._lock:
        policy=risk._portfolio_budget
        quotes=tuple(risk._quotes.values())
        age=risk._limit
    require(policy is not None,"no active budget")
    rows=[]
    for q in quotes:
        m=q.mark_observed_at_ms
        if (type(m) is int and 0<m<=q.exchange_at_ms<=q.received_at_ms<=now_ms
                and now_ms-m<=age and now_ms-q.received_at_ms<=age):
            rows.append({"symbol":q.symbol,"price":format(q.mark_price,"f"),
                         "exchange_ms":m,"received_ms":q.received_at_ms})
    d={"schema":SCHEMA,"captured_at_ms":now_ms,"policy":policy.as_json(),
       "marks":sorted(rows,key=lambda x:x["symbol"]),"max_age_ms":age,
       "source_mode":"public_ws_observed_unverified","orders_sent":False}
    raw=json.dumps(d,sort_keys=True,separators=(",",":")).encode("ascii")
    decode(raw)
    return raw

def publish_ephemeral(home,raw):
    home=_private_directory(home)
    decode(raw)
    p=home/FILE
    if p.exists() or p.is_symlink():
        os.close(_owner_file(home,FILE))
    fd,tmp=tempfile.mkstemp(prefix=".d663-mark-",dir=home)
    try:
        with os.fdopen(fd,"wb") as f:f.write(raw);f.flush()
        # Atomic reader visibility, intentionally no fsync: this projection
        # expires in seconds and is NOT part of the financial journal.
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def project_until_stopped(risk,stop,*,clock_ms=lambda:time.time_ns()//1000000):
    """Finite auxiliary thread, only for real public leases with a budget.

    Never raise into the trading loop. Failure merely leaves the projection
    stale/unavailable. No writes after the enclosing lease joins this worker.
    """
    while not stop.is_set():
        try:publish_ephemeral(risk._home,build_payload(risk,clock_ms()))
        except (OSError,DataValidationError,ArithmeticError,TypeError,ValueError,KeyError):
            pass
        if stop.wait(2):break

def read_projection(home):
    fd=_owner_file(home,FILE)
    with os.fdopen(fd,"rb") as f:
        return decode(f.read(MAX_BYTES+1))

def cross_report(traces,policy,marks,*,now_ms,max_age_ms,runtime_policy_confirmed,projection_at_ms):
    """Single checked inventory; mark-dependent values only with coverage."""
    r=replay_portfolio(traces,bankroll=policy.reference_bankroll_quote)
    active=sum(bool(t.remaining) for t in traces)
    base={"schema_version":REPORT,"status":"mark_coverage_incomplete","margin_mode":"cross",
          "saved_policy":policy.as_json(),"runtime_policy_confirmed":runtime_policy_confirmed,
          "reference_bankroll_quote":r["reference_bankroll_quote"],
          "cashflow_balance_quote":r["reference_balance_before_funding_quote"],
          "committed_requested_margin_quote":r["remaining_requested_margin_pro_rata_quote"],
          "active_positions":active,"as_of_ms":now_ms,"projection_at_ms":projection_at_ms,
          "mark_coverage_complete":False,"reference_equity_quote":None,
          "unrealized_mark_pnl_quote":None,"cross_current_initial_margin_quote":None,
          "cross_reserved_margin_quote":None,"cross_maintenance_margin_quote":None,
          "free_reference_capital_quote":None,"gross_mark_exposure_quote":None,
          "long_mark_exposure_quote":None,"short_mark_exposure_quote":None,
          "net_directional_mark_exposure_quote":None,"cross_reference_admission_stress":None,
          "funding_settlement_verified":False,"account_equity_verified":False,
          "liquidation_verified":False,"orders_sent":False,"profile_modified":False,
          "public_gets":0,"reference_only":True}
    state=build_reference_state(traces,witnesses=marks,as_of_ms=now_ms,max_age_ms=max_age_ms,policy=policy)
    if state is None:return base
    reference=state.report(policy)
    prices={m.symbol:m.price for m in marks}
    with localcontext(_EXACT_CONTEXT):
        im=sum((t.remaining*prices[t.symbol]/Decimal(t.leverage)
                for t in traces if t.remaining),Decimal(0))
        gross=state.long_notional+state.short_notional
        return {**base,**reference,"status":"conditional_cross_mark_reference" if policy.cross_maintenance_bps is not None
                else "conditional_mark_reference_without_maintenance",
                "margin_mode":"cross","mark_coverage_complete":True,
                "unrealized_mark_pnl_quote":format(state.unrealized,"f"),
                "gross_mark_exposure_quote":format(gross,"f"),
                "cross_current_initial_margin_quote":format(im,"f"),
                "cross_reserved_margin_quote":format(state.cross_reserved_margin,"f") if state.cross_reserved_margin is not None else None,
                "free_reference_capital_quote":reference["free_reference_capital_quote"]
                     if state.cross_reserved_margin is not None else None}

def read_cross_reference(*,paper_directory:Path,policy_file:Path,clock_ms=lambda:time.time_ns()//1000000):
    saved=snapshot(policy_file)
    value=saved.get("risk",{}).get("portfolio_budget")
    if value is None:
        return {"schema_version":REPORT,"status":"budget_not_configured","margin_mode":"cross",
                "runtime_policy_confirmed":False,"profile_revision":saved["revision"],"orders_sent":False,
                "profile_modified":False,"public_gets":0,"account_equity_verified":False,"reference_only":True}
    policy=parse_budget_policy(value)
    home=_private_directory(paper_directory)
    traces,digest=read_traces(home)
    projection=None;marks=();age=MAX_AGE;confirmed=False
    try:
        data,active_policy,accepted=read_projection(home)
        now=clock_ms()
        if 0<=now-data["captured_at_ms"]<=data["max_age_ms"]:
            projection=data["captured_at_ms"];age=data["max_age_ms"]
            if active_policy==policy:
                confirmed=True;marks=accepted
    except (OSError,DataValidationError,ValueError,TypeError,ArithmeticError,KeyError):
        pass
    now=clock_ms()
    # Fresh at calculation time, not merely when the file was read.
    if projection is not None and not 0<=now-projection<=age:
        confirmed=False;marks=()
    result=cross_report(traces,policy,marks,now_ms=now,max_age_ms=age,
                        runtime_policy_confirmed=confirmed,projection_at_ms=projection)
    with _read_database(home/"paper-positions.sqlite",_TABLES,"paper_position_meta",_VERSION) as db:
        if _inventory_digest(_inventory(db))!=digest:
            raise DataGapError("D663 inventory changed during Cross report")
    if snapshot(policy_file)["revision"]!=saved["revision"]:
        raise DataGapError("D663 saved policy changed during Cross report")
    return {**result,"profile_revision":saved["revision"],"position_inventory_stable_on_readback":True}
