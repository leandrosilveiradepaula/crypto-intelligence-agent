"""D621: bounded recent PAPER funding acquisition and reconciliation.

Freeze a checked closed-fill inventory, fetch only its symbol/time envelopes,
then mark bars only around published events possibly incident on those fills.
Reuse the existing D536 normalizer, bounded public client and D586 quantity
bounds. No scheduler, credentials, profile change, order or annual-plan change.
Production network calls require the caller's existing authorized supervisor
lease and durable quota claim; the standalone CLI never performs market GETs.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, localcontext
from hashlib import sha256
from pathlib import Path
import json
import re

from .bybit_public_j1_transport import (
    BoundedBybitPublicClient, research_funding_url, research_mark_url,
)
from .j3_derivatives_history_d536 import normalize_page, _atomic_page, MAX_PAGE_BYTES
from .j3_funding_replay_d537 import ObservedFundingHistory
from .j3_long_history_d528 import canonical
from .j4_automatic_entry_materializer_d448 import _read_owner_bytes
from .j4_paper_funding_reconciliation_d586 import GUARD_MS, closed_fill_funding_bounds
from .j4_paper_portfolio_finance_d619 import PaperTrace, ExitFill, _validate_trace, _EXACT_CONTEXT
from .j4_private_paper_ws_operator_d425 import _private_directory, exclusive_paper_operator_lock
from .market_data import DataValidationError

BAR=300_000
DAY=86_400_000
MAX_WINDOW=30*DAY
MAX_POSITIONS=4096
MAX_REQUESTS=8192
MAX_BATCH_GETS=50
SCHEMA="d621-recent-paper-funding-page-v1"
PUBLIC="public_rest_observed_unverified"
FIXTURE="injected_offline_protocol_replay"
_SHA=re.compile(r"[0-9a-f]{64}\Z")
_SYMBOL=re.compile(r"[A-Z0-9]{1,28}USDT\Z")


@dataclass(frozen=True, order=True)
class Request:
    kind: str
    symbol: str
    start: int
    end: int

    def validate(self):
        if (self.kind not in ("funding","mark-5m")
                or type(self.symbol) is not str or not _SYMBOL.fullmatch(self.symbol)
                or type(self.start) is not int or type(self.end) is not int
                or not 0<self.start<self.end<=4_000_000_000_000):
            raise DataValidationError("D621 invalid page identity")
        if self.kind=="funding":
            if self.end-self.start>MAX_WINDOW:
                raise DataValidationError("D621 funding window exceeds 30 days")
        elif self.start%BAR or self.end%BAR or not 1<=(self.end-self.start)//BAR<=2:
            raise DataValidationError("D621 mark request must cover one boundary")
        return self

    def identity(self):
        self.validate()
        return [self.kind,self.symbol,self.start,self.end]

    @property
    def name(self):
        return "d621-"+sha256(canonical(self.identity())).hexdigest()+".json"

    def url(self):
        self.validate()
        return (research_funding_url(self.symbol,self.start,self.end) if self.kind=="funding"
                else research_mark_url(self.symbol,"5m",self.start,self.end))


def _window(t):
    return ((t.opened_at_ms-2*GUARD_MS)//BAR*BAR,
            ((t.exits[-1].at_ms+2*GUARD_MS)//BAR+1)*BAR)


def _closed(traces):
    if type(traces) is not tuple or len(traces)>MAX_POSITIONS:
        raise DataValidationError("D621 bounded immutable inventory required")
    ids=set()
    closed=[]
    with localcontext(_EXACT_CONTEXT):
        for t in traces:
            _validate_trace(t)
            if t.position_id in ids:
                raise DataValidationError("D621 duplicate position")
            ids.add(t.position_id)
            if not t.remaining:
                closed.append(t)
    return tuple(closed)


def build_funding_plan(traces, *, closed_before_ms):
    """Only closed fills and closed mark windows; one envelope per symbol.

    A subsequent inventory is a different plan. Resume the frozen inventory
    first instead of moving its end to each new market tick.
    """
    if type(closed_before_ms) is not int or not 0<closed_before_ms<=4_000_000_000_000:
        raise DataValidationError("D621 explicit evidence cutoff required")
    closed=_closed(traces)
    ranges=defaultdict(list)
    for t in closed:
        start,end=_window(t)
        if end<=closed_before_ms:
            ranges[t.symbol].append((start,end))
    requests=[]
    for symbol,items in sorted(ranges.items()):
        a=min(x[0] for x in items)
        end=max(x[1] for x in items)
        while a<end:
            b=min(a+MAX_WINDOW,end)
            requests.append(Request("funding",symbol,a,b).validate())
            if len(requests)>MAX_REQUESTS:
                raise DataValidationError("D621 funding plan exceeds cap")
            a=b
    return tuple(requests)


def _recheck_rows(request,rows):
    try:
        if type(rows) is not list:
            raise ValueError("rows")
        if request.kind=="funding":
            provider=[{"symbol":request.symbol,"fundingRateTimestamp":str(t),"fundingRate":v}
                      for t,v in rows]
        else:
            provider=[[str(t),*values] for t,*values in rows]
        result=normalize_page({"retCode":0,"result":{"category":"linear",
                              "symbol":request.symbol,"list":provider}},
                              request.kind,request.symbol,request.start,request.end)
        if result!=rows:
            raise ValueError("noncanonical rows")
        return result
    except (ValueError,TypeError,KeyError,IndexError) as exc:
        raise DataValidationError("D621 malformed normalized page") from exc


def read_page(home: Path, request: Request, *, source_mode=PUBLIC):
    request.validate()
    if source_mode not in (PUBLIC,FIXTURE):
        raise DataValidationError("D621 invalid source mode")
    target=home/request.name
    if not target.exists() and not target.is_symlink():
        return None
    raw=_read_owner_bytes(home,request.name,MAX_PAGE_BYTES)
    try:
        env=json.loads(raw)
        p=env["payload"]
        if (type(env) is not dict or set(env)!={"schema","payload","sha256"}
                or env["schema"]!=SCHEMA or raw!=canonical(env)
                or env["sha256"]!=sha256(canonical(p)).hexdigest()
                or type(p) is not dict or set(p)!={"identity","source_mode","received_ms","raw_sha256","rows"}
                or p["identity"]!=request.identity() or p["source_mode"]!=source_mode
                or type(p["received_ms"]) is not int or p["received_ms"]<request.end
                or type(p["raw_sha256"]) is not str or not _SHA.fullmatch(p["raw_sha256"])):
            raise ValueError("invalid archive")
        return _recheck_rows(request,p["rows"])
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError) as exc:
        raise DataValidationError("D621 invalid immutable recent funding page") from exc


def _funding_pages(home, request, source_mode, *, pending, observed, count):
    count[0]+=1
    if count[0]>MAX_REQUESTS:
        raise DataValidationError("D621 saturated page tree exceeds cap")
    rows=read_page(home,request,source_mode=source_mode)
    if rows is None:
        pending.add(request)
        return False
    if len(rows)==200:
        # Parent saturated: only disjoint complete child queries are evidence.
        mid=(request.start+request.end)//2
        if mid<=request.start or mid>=request.end:
            raise DataValidationError("D621 indivisible saturated funding query")
        a=_funding_pages(home,Request("funding",request.symbol,request.start,mid),
                         source_mode,pending=pending,observed=observed,count=count)
        b=_funding_pages(home,Request("funding",request.symbol,mid,request.end),
                         source_mode,pending=pending,observed=observed,count=count)
        return a and b
    observed.extend(rows)
    return True


def _mark_request(symbol,epoch):
    return Request("mark-5m",symbol,(epoch-GUARD_MS)//BAR*BAR,
                   ((epoch+GUARD_MS)//BAR+1)*BAR).validate()


def assess_recent_funding(traces, *, evidence_directory: Path | None,
                          closed_before_ms: int, source_mode=PUBLIC, position_funding=None):
    """Pure readback plus next exact GETs; never infer payment from WS."""
    if source_mode not in (PUBLIC,FIXTURE):
        raise DataValidationError("D621 source mode invalid")
    plan=build_funding_plan(traces,closed_before_ms=closed_before_ms)
    closed=_closed(traces)
    home=None if evidence_directory is None else _private_directory(evidence_directory)
    pending=set()
    status=Counter()
    covered=defaultdict(list)
    count=[0]
    for req in plan:
        rows=[]
        if home is None:
            pending.add(req)
            complete=False
        else:
            complete=_funding_pages(home,req,source_mode,pending=pending,observed=rows,count=count)
        covered[req.symbol].append((req,complete,tuple(rows)))
    lower=upper=covered_cashflow=Decimal(0)
    events=0
    resolved=0
    needed_marks=set()
    checked_mark={}
    with localcontext(_EXACT_CONTEXT):
        for t in closed:
            start,end=_window(t)
            if end>closed_before_ms:
                status["await_closed_mark_window"]+=1
                continue
            pages=[(req,complete,rows) for req,complete,rows in covered[t.symbol]
                   if req.start<end and req.end>start]
            if not pages or any(not complete for _,complete,_ in pages):
                status["published_rate_query_pending"]+=1
                continue
            # The deterministic disjoint envelope covers the entire lifetime.
            if pages[0][0].start>start or pages[-1][0].end<end:
                raise DataValidationError("D621 incomplete planned lifetime")
            rates=sorted([row for _,_,rows in pages for row in rows if start<=row[0]<end])
            relevant=[(epoch,rate) for epoch,rate in rates
                      if t.opened_at_ms-GUARD_MS<=epoch<=t.exits[-1].at_ms+GUARD_MS]
            marks={}
            missing=False
            for epoch,_ in relevant:
                req=_mark_request(t.symbol,epoch)
                needed_marks.add(req)
                if len(needed_marks)>MAX_REQUESTS:
                    raise DataValidationError("D621 mark request cap exceeded")
                if req not in checked_mark:
                    checked_mark[req]=None if home is None else read_page(home,req,source_mode=source_mode)
                rows=checked_mark[req]
                if rows is None:
                    pending.add(req)
                    missing=True
                    continue
                if len(rows)!=(req.end-req.start)//BAR:
                    missing=True
                    status["incomplete_mark_page_encountered"]+=1
                    # Preserve incomplete evidence. No automatic re-query.
                    continue
                for row in rows:
                    if row[0] in marks and marks[row[0]]!=row:
                        raise DataValidationError("D621 conflicting mark evidence")
                    marks[row[0]]=row
            if missing:
                status["mark_boundary_pending_or_incomplete"]+=1
                continue
            history=ObservedFundingHistory(start=start,end=end,resolution="5m",
                funding={"query_coverage_complete":True,"rows":rates},
                mark={"query_coverage_complete":True,"rows":[marks[k] for k in sorted(marks)]})
            result=closed_fill_funding_bounds(history=history,side=t.side,
                 opened_at_ms=t.opened_at_ms,initial_units=t.units,
                 exit_fills=tuple((f.at_ms,f.units) for f in t.exits))
            state=result["status"]
            status[state]+=1
            if state not in ("observed_event_conditional_bounds","no_observed_event_in_covered_query"):
                continue
            lo=Decimal(result["conditional_signed_funding_cost_low_quote"])
            hi=Decimal(result["conditional_signed_funding_cost_high_quote"])
            lower+=lo
            upper+=hi
            if position_funding is not None:
                if t.position_id in position_funding or lo>hi:
                    raise DataValidationError("D649 conflicting position funding")
                position_funding[t.position_id]=(lo,hi)
            events+=result["observed_exposed_events"]
            from .j4_paper_portfolio_finance_d619 import _flows
            covered_cashflow+=sum((g-f-s for _,_,g,f,s in _flows(t)),Decimal(0))
            resolved+=1
    active=len(traces)-len(closed)
    status["active_position_not_finalized"]=active
    full=bool(traces) and resolved==len(traces)
    with localcontext(_EXACT_CONTEXT):
        net_low=covered_cashflow-upper
        net_high=covered_cashflow-lower
    # Mark coverage above is only event-boundary coverage, not complete bars.
    return {"schema_version":"d621-recent-funding-reconciliation-v1",
            "source_mode":source_mode,"closed_positions":len(closed),"active_positions":active,
            "resolved_closed_positions":resolved,"observed_exposed_events":events,
            "planned_funding_root_requests":len(plan),
            "planned_mark_boundary_requests":len(needed_marks),
            "pending_requests":len(pending),"status_counts":dict(status),
            "all_filled_positions_conditionally_covered":full,
            "covered_subset_cost_low_quote":format(lower,"f") if resolved else None,
            "covered_subset_cost_high_quote":format(upper,"f") if resolved else None,
            "conditional_funding_cost_low_quote":format(lower,"f") if full else None,
            "conditional_funding_cost_high_quote":format(upper,"f") if full else None,
            "covered_subset_cashflow_before_funding_quote":format(covered_cashflow,"f") if resolved else None,
            "covered_subset_conditional_net_after_funding_low_quote":format(net_low,"f") if resolved else None,
            "covered_subset_conditional_net_after_funding_high_quote":format(net_high,"f") if resolved else None,
            "conditional_net_after_funding_low_quote":format(net_low,"f") if full else None,
            "conditional_net_after_funding_high_quote":format(net_high,"f") if full else None,
            "funding_calendar_verified":False,"funding_settlement_verified":False,
            "mark_coverage_is_boundary_only":True,"orders_sent":False,"public_gets":0},tuple(sorted(pending))


def advance_recent_funding(*, traces, evidence_directory: Path, closed_before_ms: int,
                           client: BoundedBybitPublicClient, max_gets: int,
                           wall_ms, deadline_ms: int, guard,
                           supervisor_network_authorized=False):
    """One batch under existing caller's serialized network budget/claim.

    Standalone callers can use injected transport. Real transport is never
    selected implicitly. The guard must be the existing supervisor's actual
    authorization/readback, not a new timer or independent quota.
    All failures propagate; committed pages remain. No automatic retry.
    """
    if (type(client) is not BoundedBybitPublicClient or not client.allow_derivatives_history_research
            or type(max_gets) is not int or not 1<=max_gets<=MAX_BATCH_GETS
            or type(deadline_ms) is not int or type(supervisor_network_authorized) is not bool
            or not callable(guard) or not callable(wall_ms)):
        raise DataValidationError("D621 explicit bounded client and supervisor gate required")
    source=PUBLIC if client.transport is None else FIXTURE
    if source==PUBLIC and (not supervisor_network_authorized or client.min_interval_seconds<10):
        raise DataValidationError("D621 live data acquisition requires existing supervisor authorization")
    home=_private_directory(evidence_directory)
    import os
    import shutil
    if shutil.disk_usage(home).free<1024**3:
        raise DataValidationError("D621 insufficient free disk")
    lock=exclusive_paper_operator_lock(home)
    before=client.requests_attempted
    try:
        while client.requests_attempted-before<max_gets:
            report,pending=assess_recent_funding(traces,evidence_directory=home,
                        closed_before_ms=closed_before_ms,source_mode=source)
            if not pending:
                break
            req=pending[0]
            now=wall_ms()
            if (type(now) is not int or now<req.end or now>=deadline_ms-30_000
                    or guard() is not True):
                break
            # Guard may invoke systemd/git readback; recheck deadline AFTER it.
            checked=wall_ms()
            if type(checked) is not int or checked<now or checked>=deadline_ms-30_000:
                break
            now=checked
            if client.requests_attempted>=500:
                break
            raw,payload=client.get(req.url())
            received=wall_ms()
            if type(received) is not int or not now<=received<deadline_ms or received<req.end:
                raise DataValidationError("D621 response outside authorized slot")
            rows=normalize_page(payload,req.kind,req.symbol,req.start,req.end)
            body={"identity":req.identity(),"source_mode":source,"received_ms":received,
                  "raw_sha256":sha256(raw).hexdigest(),"rows":rows}
            envelope={"schema":SCHEMA,"payload":body,"sha256":sha256(canonical(body)).hexdigest()}
            _atomic_page(home,req.name,canonical(envelope))
        report,_=assess_recent_funding(traces,evidence_directory=home,
                           closed_before_ms=closed_before_ms,source_mode=source)
        return {**report,"public_gets":client.requests_attempted-before if source==PUBLIC else 0,
                "injected_gets":client.requests_attempted-before if source==FIXTURE else 0}
    finally:
        os.close(lock)


# Keep a frozen cohort across slots and new fills. These are private
# evidence manifests, not a new financial ledger or trading configuration.
PLAN_SCHEMA="d621-closed-funding-plan-v1"
PLAN_MAX_BYTES=4_000_000


def _trace_payload(t):
    return {"position_id":t.position_id,"symbol":t.symbol,"side":t.side,
            "opened_at_ms":t.opened_at_ms,"checkpoint_ms":t.checkpoint_ms,
            **{k:format(getattr(t,k),"f") for k in ("units","entry_price","margin","stop",
               "entry_fee_bps","exit_fee_bps","entry_slip_bps","exit_slip_bps","remaining",
               "runner_filled","stop_filled")},
            "leverage":t.leverage,
            "exits":[[f.at_ms,format(f.units,"f"),format(f.price,"f")] for f in t.exits]}


def _trace_from_payload(p):
    names=("units","entry_price","margin","stop","entry_fee_bps","exit_fee_bps",
           "entry_slip_bps","exit_slip_bps","remaining","runner_filled","stop_filled")
    try:
        if (type(p) is not dict or any(type(p[k]) is not str or len(p[k])>80 for k in names)
                or type(p["exits"]) is not list or len(p["exits"])>2048):
            raise ValueError("trace shape")
        exits=tuple(ExitFill(t,Decimal(q),Decimal(price)) for t,q,price in p["exits"]
                    if type(q) is str and type(price) is str and len(q)<=80 and len(price)<=80)
        trace=PaperTrace(position_id=p["position_id"],symbol=p["symbol"],side=p["side"],
                  opened_at_ms=p["opened_at_ms"],checkpoint_ms=p["checkpoint_ms"],leverage=p["leverage"],
                  exits=exits,**{k:Decimal(p[k]) for k in names})
        with localcontext(_EXACT_CONTEXT):
            _validate_trace(trace)
        if trace.remaining or _trace_payload(trace)!=p:
            raise ValueError("noncanonical or active trace")
        return trace
    except (ValueError,TypeError,KeyError,ArithmeticError) as exc:
        raise DataValidationError("D621 invalid frozen trace") from exc


def frozen_plan(traces, *, inventory_sha256, closed_before_ms):
    if type(inventory_sha256) is not str or not _SHA.fullmatch(inventory_sha256):
        raise DataValidationError("D621 exact inventory digest required")
    if type(closed_before_ms) is not int or not 0<closed_before_ms<=4_000_000_000_000:
        raise DataValidationError("D621 explicit frozen cutoff required")
    selected=tuple(sorted((t for t in _closed(traces) if _window(t)[1]<=closed_before_ms),
                         key=lambda t:t.position_id))
    if not selected:
        raise DataValidationError("D621 no closed positions eligible")
    requests=build_funding_plan(selected,closed_before_ms=closed_before_ms)
    payload={"inventory_sha256":inventory_sha256,"closed_before_ms":closed_before_ms,
             "positions":[_trace_payload(t) for t in selected],
             "requests":[x.identity() for x in requests]}
    envelope={"schema":PLAN_SCHEMA,"payload":payload,"sha256":sha256(canonical(payload)).hexdigest()}
    raw=canonical(envelope)
    if len(raw)>PLAN_MAX_BYTES:
        raise DataValidationError("D621 frozen plan size cap exceeded")
    return raw


def decode_frozen_plan(raw):
    if type(raw) is not bytes or not 0<len(raw)<=PLAN_MAX_BYTES:
        raise DataValidationError("D621 frozen plan size invalid")
    try:
        env=json.loads(raw)
        p=env["payload"]
        if (env["schema"]!=PLAN_SCHEMA or type(p["positions"]) is not list
                or not 1<=len(p["positions"])<=MAX_POSITIONS
                or type(p["closed_before_ms"]) is not int):
            raise ValueError("plan schema")
        traces=tuple(_trace_from_payload(x) for x in p["positions"])
        if raw!=frozen_plan(traces,inventory_sha256=p["inventory_sha256"],
                            closed_before_ms=p["closed_before_ms"]):
            raise ValueError("noncanonical plan")
        return traces,p["closed_before_ms"],env["sha256"],p["inventory_sha256"]
    except (ValueError,KeyError,TypeError,ArithmeticError,UnicodeError,RecursionError) as exc:
        raise DataValidationError("D621 frozen plan integrity invalid") from exc


def confirm_frozen_inventory(frozen, current):
    """Historical closed traces must still match the checked current ledger."""
    existing={t.position_id:t for t in _closed(current)}
    for old in frozen:
        if existing.get(old.position_id)!=old:
            raise DataValidationError("D621 frozen closed fill changed or disappeared")
    return True


def persist_frozen_plan(evidence_directory: Path, raw: bytes):
    """Private immutable plan; callers need explicit owner evidence consent."""
    import os
    import tempfile
    home=_private_directory(evidence_directory)
    traces,cutoff,digest,inventory=decode_frozen_plan(raw)
    name="d621-plan-"+digest+".json"
    lock=exclusive_paper_operator_lock(home)
    try:
        target=home/name
        if target.exists() or target.is_symlink():
            if _read_owner_bytes(home,name,PLAN_MAX_BYTES)!=raw:
                raise DataValidationError("D621 existing plan conflicts")
            return digest,False
        fd,tmp=tempfile.mkstemp(prefix=".d621-plan-",dir=home)
        try:
            os.fchmod(fd,0o600)
            with os.fdopen(fd,"wb") as stream:
                stream.write(raw);stream.flush();os.fsync(stream.fileno())
            os.link(tmp,target,follow_symlinks=False)
            directory=os.open(home,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        finally:
            os.unlink(tmp)
        return digest,True
    finally:
        os.close(lock)


def read_frozen_plan(evidence_directory: Path, digest: str):
    if type(digest) is not str or not _SHA.fullmatch(digest):
        raise DataValidationError("D621 explicit plan digest required")
    home=_private_directory(evidence_directory)
    raw=_read_owner_bytes(home,"d621-plan-"+digest+".json",PLAN_MAX_BYTES)
    result=decode_frozen_plan(raw)
    if result[2]!=digest:
        raise DataValidationError("D621 plan filename differs from identity")
    return result


def assess_frozen_funding_against_inventory(traces,*,evidence_directory:Path,plan_sha256:str,position_funding=None):
    """Read exact approved cohort and compare to current inventory.

    Never re-plan enlarged symbol windows as new positions arrive. Keep
    unresolved new/active positions explicitly outside the old cohort.
    This performs zero GETs and never changes the supervisor's active plan.
    """
    fixed,cutoff,digest,original=read_frozen_plan(evidence_directory,plan_sha256)
    confirm_frozen_inventory(fixed,traces)
    report,_=assess_recent_funding(fixed,evidence_directory=evidence_directory,
                                  closed_before_ms=cutoff,
                                  **({"position_funding":position_funding} if position_funding is not None else {}))
    complete_current=bool(traces) and len(fixed)==len(traces) and report["all_filled_positions_conditionally_covered"]
    return {**report,
            "frozen_plan_sha256":digest,"original_inventory_sha256":original,
            "frozen_cutoff_ms":cutoff,"frozen_positions":len(fixed),
            "frozen_cohort_conditionally_covered":report["all_filled_positions_conditionally_covered"],
            "current_positions":len(traces),"current_closed_positions":sum(not t.remaining for t in traces),
            "current_active_positions":sum(bool(t.remaining) for t in traces),
            "outside_frozen_cohort":len(traces)-len(fixed),
            "outside_frozen_cohort_closed":sum(not t.remaining for t in traces)-len(fixed),
            "all_filled_positions_conditionally_covered":complete_current,
            **{k:report[k] if complete_current else None for k in (
                 "conditional_funding_cost_low_quote","conditional_funding_cost_high_quote",
                 "conditional_net_after_funding_low_quote","conditional_net_after_funding_high_quote")},
            "current_inventory_matches_frozen_closed_traces":True,"public_gets":0}
