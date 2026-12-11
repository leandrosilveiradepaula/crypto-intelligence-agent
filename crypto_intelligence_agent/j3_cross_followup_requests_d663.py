"""D663 owner-registered successor sources and durable continuation requests.

A source registration identifies local data; it does not attest complete
coverage. HTTP can select only a registered digest, never a filesystem path.
Saving a request has no subprocess, collection or financial side effect.
"""
from __future__ import annotations
import os
from pathlib import Path
import re
import tempfile
import shutil

from .j3_cross_margin_d660 import require
from .j3_long_history_d528 import load_plan,DAY
from .j4_private_paper_ws_operator_d425 import _private_directory
from scripts.run_j3_annual_lifecycle_d658 import read,publish
from scripts.run_j3_cross_benchmark_d660 import scenario_name
from .j3_cross_followup_projection_d663 import project_followup

SHA=re.compile(r"[a-f0-9]{64}\Z")
SOURCE=re.compile(r"d528-history-d663-([a-f0-9]{64})\Z")
TARGET=re.compile(r"until-([0-9]{13})\Z")
REGISTER="d663-source-registration.json"
SOURCE_SCHEMA="d663-registered-successor-v1"
REQUEST_SCHEMA="d663-followup-request-v1"
MAX_SOURCES=32
MAX_REQUESTS=32

def present(path):
    return path.exists() or path.is_symlink()

def source_root(base):
    return _private_directory(base)/"d663-successor-sources"

def registered_sources(base):
    """Small metadata-only catalogue; no data pages or network calls."""
    root=base/"d663-successor-sources"
    if not present(root):return []
    base=_private_directory(base)
    _private_directory(root)
    paths=sorted(root.iterdir())
    require(len(paths)<=MAX_SOURCES,"successor catalogue capacity")
    base_plan=load_plan(_private_directory(base/"d528-history-20261124"))
    out=[]
    for path in paths:
        name=SOURCE.fullmatch(path.name)
        require(name is not None,"unexpected successor directory")
        _private_directory(path)
        if not present(path/REGISTER):continue
        plan=load_plan(path)
        receipt,h=read(path/REGISTER)
        require(plan.digest==name[1] and plan.members==base_plan.members and
                plan.cohort_sha256==base_plan.cohort_sha256 and
                plan.source_mode==base_plan.source_mode=="public_rest_observed_unverified" and
                base_plan.cutoff_ms<plan.cutoff_ms and receipt=={
                    "schema":SOURCE_SCHEMA,"source_plan_sha256":plan.digest,
                    "base_plan_sha256":base_plan.digest,"cutoff_ms":plan.cutoff_ms,
                    "orders_sent":False,"coverage_verified":False},
                "registered successor identity")
        # The worker is read-only outside the benchmark queue. Require the
        # source lock to have been created during owner registration.
        from .j4_private_paper_ws_operator_d425 import _owner_file
        os.close(_owner_file(path,".d528-collect.lock"))
        out.append({"source_plan_sha256":plan.digest,"cutoff_ms":plan.cutoff_ms,
                    "base_plan_sha256":base_plan.digest,"coverage_verified":False})
    return sorted(out,key=lambda x:(x["cutoff_ms"],x["source_plan_sha256"]))

def register_source(base,source_sha):
    """Explicit owner operation on an already provisioned local source."""
    from scripts.run_j3_long_history_d528 import owner_lock
    require(os.name=="posix" and os.getuid()==os.geteuid()!=0 and
            type(source_sha) is str and SHA.fullmatch(source_sha),"owner source registration")
    base=_private_directory(base)
    original=_private_directory(base/"d528-history-20261124")
    home=_private_directory(_private_directory(source_root(base))/("d528-history-d663-"+source_sha))
    with owner_lock(original),owner_lock(home):
        b=load_plan(original);p=load_plan(home)
        require(p.digest==source_sha and p.members==b.members and p.cohort_sha256==b.cohort_sha256
                and p.source_mode==b.source_mode=="public_rest_observed_unverified"
                and b.cutoff_ms<p.cutoff_ms,"successor must preserve frozen cohort")
        expected={"schema":SOURCE_SCHEMA,"source_plan_sha256":p.digest,
                  "base_plan_sha256":b.digest,"cutoff_ms":p.cutoff_ms,
                  "orders_sent":False,"coverage_verified":False}
        if present(home/REGISTER):
            d,h=read(home/REGISTER);require(d==expected,"registration differs")
        else:h=publish(home/REGISTER,expected)
        return {**expected,"registration_sha256":h}

def source_path(base,sha):
    require(type(sha) is str and SHA.fullmatch(sha),"successor digest")
    found=[s for s in registered_sources(base) if s["source_plan_sha256"]==sha]
    require(len(found)==1,"successor not registered")
    return _private_directory(source_root(base)/("d528-history-d663-"+sha)),found[0]

def scenario_base(job,row):
    name=scenario_name(row["strategy"],row["stop_bps"],row["order"])
    scenario=_private_directory(job/"scenarios"/name)
    original,h=read(scenario/"summary.json")
    require(h==row["summary_sha256"],"original summary changed")
    return scenario,original,h

def request_entries(scenario,original,base_sha):
    root=scenario/"followup-requests"
    if not present(root):return []
    _private_directory(root)
    paths=sorted(root.iterdir())
    require(len(paths)<=MAX_REQUESTS,"followup request capacity")
    out=[]
    for path in paths:
        name=TARGET.fullmatch(path.name)
        require(name is not None,"unexpected followup request directory")
        _private_directory(path)
        d,h=read(path/"request.json")
        require(type(d) is dict and set(d)=={"schema","original_summary_sha256","original_identity",
                "parent_summary_sha256","start_ms","end_ms","source_plan_sha256",
                "confirmed","orders_sent","profile_modified"} and d["schema"]==REQUEST_SCHEMA
                and d["original_summary_sha256"]==base_sha and d["original_identity"]==original["identity"]
                and type(d["start_ms"]) is int and original["entry_end_ms"]<=d["start_ms"]<d["end_ms"]
                and type(d["end_ms"]) is int and d["end_ms"]==int(name[1])
                and d["end_ms"]-d["start_ms"]<=365*DAY and d["start_ms"]%DAY==d["end_ms"]%DAY==0
                and type(d["parent_summary_sha256"]) is str and SHA.fullmatch(d["parent_summary_sha256"])
                and type(d["source_plan_sha256"]) is str and SHA.fullmatch(d["source_plan_sha256"])
                and d["confirmed"] is True and d["orders_sent"] is False and d["profile_modified"] is False,
                "followup request identity")
        out.append((path,d,h))
    return out

def target_contract(scenario,path,d):
    target=scenario/"followups"/path.name
    if present(target):
        _private_directory(target)
        cp=target/"contract.json"
        if present(cp):
            c,_=read(cp)
            require(c["source_plan_sha256"]==d["source_plan_sha256"] and
                    c["parent_summary_sha256"]==d["parent_summary_sha256"] and
                    c["original_identity"]==d["original_identity"] and
                    c["start_ms"]==d["start_ms"] and c["end_ms"]==d["end_ms"],
                    "followup target differs from request")
    return target

def pending_requests(scenario,original,base_sha):
    out=[]
    for path,d,h in request_entries(scenario,original,base_sha):
        target=target_contract(scenario,path,d)
        if not present(target/"summary.json"):out.append((path,d,h,target))
    require(len(out)<=1,"multiple pending continuations")
    return out

def available_for_row(base,job,row,sources):
    """Read-only UI projection. No heavy checkpoint replay in the panel."""
    f=row["followup"]
    if not f["eligible"]:
        return {"sources":[],"request":None}
    scenario,original,h=scenario_base(job,row)
    pending=pending_requests(scenario,original,h)
    if pending:
        from .j3_cross_benchmark_queue_d660 import dispatch_state
        path,d,request_sha,_=pending[0]
        state=dispatch_state(path,request_sha)
        return {"sources":[],"request":{"end_ms":d["end_ms"],
                "source_plan_sha256":d["source_plan_sha256"],"dispatch":state,
                "request_sha256":request_sha}}
    if f["status"] not in ("not_started","open_after_followup"):
        return {"sources":[],"request":None}
    last=f["latest"]
    boundary=original["entry_end_ms"] if last is None else last["processed_until_ms"]
    parent=h if last is None else last["summary_sha256"]
    matching=[{**s,"start_ms":boundary,"parent_summary_sha256":parent}
              for s in sources if boundary<s["cutoff_ms"]<=boundary+365*DAY]
    return {"sources":matching,"request":None}

def save_request(queue,job,data):
    from .j3_cross_benchmark_config_d660 import exact
    require(queue.execution_enabled,"followup execution not enabled")
    exact(data,("strategy","stop_bps","order","original_summary_sha256",
                "parent_summary_sha256","source_plan_sha256","confirmed"))
    require(data["confirmed"] is True and
            (data["stop_bps"] is None or type(data["stop_bps"]) is int),"explicit continuation confirmation")
    workspace,_=queue.authorized_workspace(job)
    status=queue.status(job)
    rows=[r for r in status["rows"] if (r["strategy"],r["stop_bps"],r["order"],r["summary_sha256"])==
          (data["strategy"],data["stop_bps"],data["order"],data["original_summary_sha256"])]
    require(len(rows)==1,"scenario identity changed")
    row=rows[0]
    scenario,original,h=scenario_base(workspace,row)
    base=queue.policy.parent.parent
    _,source=source_path(base,data["source_plan_sha256"])
    root=scenario/"followup-requests"
    target_name=f"until-{source['cutoff_ms']:013d}"
    dest=root/target_name
    # Idempotent repeat of the exact consent, even after a finished slice.
    if present(dest):
        records=request_entries(scenario,original,h)
        found=[d for p,d,_ in records if p==dest]
        require(len(found)==1 and found[0]["parent_summary_sha256"]==data["parent_summary_sha256"]
                and found[0]["source_plan_sha256"]==data["source_plan_sha256"],"continuation request differs")
        return queue.status(job)
    permitted=[s for s in row["followup_control"]["sources"]
        if s["source_plan_sha256"]==data["source_plan_sha256"] and
        s["parent_summary_sha256"]==data["parent_summary_sha256"]]
    require(len(permitted)==1,"no registered successor for current boundary")
    req={ "schema":REQUEST_SCHEMA,"original_summary_sha256":h,"original_identity":original["identity"],
        "parent_summary_sha256":data["parent_summary_sha256"],"start_ms":permitted[0]["start_ms"],
        "end_ms":source["cutoff_ms"],"source_plan_sha256":source["source_plan_sha256"],
        "confirmed":True,"orders_sent":False,"profile_modified":False}
    # Same owner queue lock as benchmark/backup, no writes while executing.
    from scripts.run_j3_long_history_d528 import owner_lock
    with owner_lock(queue._root()):
        require(not pending_requests(scenario,original,h),"continuation already requested")
        current=project_followup(scenario,original,h)
        require(current["status"] in ("not_started","open_after_followup"),"continuation boundary changed")
        last=current["latest"]
        require((h if last is None else last["summary_sha256"])==req["parent_summary_sha256"]
                and (original["entry_end_ms"] if last is None else last["processed_until_ms"])==req["start_ms"],
                "continuation parent changed")
        if not present(root):root.mkdir(mode=0o700)
        _private_directory(root)
        require(len(list(root.iterdir()))<MAX_REQUESTS,"continuation request capacity")
        temp=Path(tempfile.mkdtemp(prefix=".followup-request-",dir=scenario))
        try:
            publish(temp/"request.json",req)
            require(not present(dest),"continuation request appeared")
            os.rename(temp,dest)
            fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:os.fsync(fd)
            finally:os.close(fd)
        finally:
            if temp.exists():shutil.rmtree(temp)
    return queue.status(job)
