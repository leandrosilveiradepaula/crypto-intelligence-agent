"""One confirmed D663 continuation slice, sharing the existing D661 timer."""
from __future__ import annotations
from contextlib import contextmanager
import os
from pathlib import Path
import subprocess
import sys

from crypto_intelligence_agent.j3_cross_margin_d660 import require
from crypto_intelligence_agent.j3_cross_followup_requests_d663 import (
    pending_requests,scenario_base,source_path,present,
)
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import dispatch_state,DISPATCH_SCHEMA
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory,_owner_file
from scripts.run_j3_annual_lifecycle_d658 import publish,read

ROOT=Path(__file__).resolve().parents[1]

@contextmanager
def dispatch_lock(root):
    import fcntl
    name=".d663-followup-dispatch.lock"
    try:os.close(os.open(root/name,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600))
    except FileExistsError:pass
    fd=_owner_file(root,name)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield
    finally:os.close(fd)

def progress(target):
    # Existing immutable files are counted only. Child validates content.
    if not present(target):return (0,False,0,False)
    _private_directory(target)
    obs=target/"observations"
    if present(obs):_private_directory(obs)
    return (sum(1 for p in obs.glob("*.sqlite") if p.is_file() and not p.is_symlink()),
        present(target/"observations.json"),
        sum(1 for p in target.glob("checkpoint-*.json") if p.is_file() and not p.is_symlink()),
        present(target/"summary.json"))

def run_followup_next(queue,base_history,budget,*,runner=subprocess.run,retry_sha=None):
    require(type(budget) is int and 180<=budget<=900,"bounded continuation worker")
    from crypto_intelligence_agent.j3_cross_followup_requests_d663 import SHA
    require(retry_sha is None or type(retry_sha) is str and SHA.fullmatch(retry_sha),
            "explicit retry receipt digest")
    root=queue._root()
    if root is None:
        require(retry_sha is None,"retry request not found")
        return {"status":"no_requested_work","orders_sent":False}
    with dispatch_lock(root):
        for job in queue._paths():
            d,_=queue._request(job)
            if queue._run_receipt(job,d) is None:continue
            status=queue.status(job.name)
            if status["status"]!="finished_scenarios":continue
            for row in status["rows"]:
                if not row["followup"]["eligible"]:continue
                scenario,original,original_sha=scenario_base(job,row)
                requests=pending_requests(scenario,original,original_sha)
                if not requests:continue
                path,r,h,target=requests[0]
                previous=dispatch_state(path,h)
                if retry_sha is None:
                    if previous["state"] in ("failed","no_progress","unconfirmed","finished"):continue
                else:
                    if h!=retry_sha:continue
                    require(previous["state"] in ("failed","no_progress","unconfirmed"),"retry requires inspected interruption")
                source,registration=source_path(queue.policy.parent.parent,r["source_plan_sha256"])
                require(registration["base_plan_sha256"]==read(job/"contract.json")[0]["plan"],
                        "continuation registration base differs")
                directory=path/"dispatch"
                if not present(directory):directory.mkdir(mode=0o700)
                _private_directory(directory)
                seq=previous["sequence"]+1
                require(seq<=10000,"continuation dispatch capacity")
                start=publish(directory/f"attempt-{seq:06d}.start.json",{
                    "schema":DISPATCH_SCHEMA,"id":path.name,"request_sha256":h,
                    "sequence":seq,"orders_sent":False})
                def finish(state):
                    publish(directory/f"attempt-{seq:06d}.result.json",{
                        "schema":DISPATCH_SCHEMA,"start_sha256":start,"state":state,"orders_sent":False})
                before=progress(target)
                action="replay" if before[1] else "prepare"
                argv=[sys.executable,"-B","-m","scripts.run_j3_cross_followup_d663",action,
                      "--policy-file",str(queue.policy),"--job-id",job.name,
                      "--base-history",str(base_history),"--successor-history",str(source),
                      "--successor-plan-sha256",r["source_plan_sha256"],"--request-sha256",h,
                      "--strategy",row["strategy"],"--stop","none" if row["stop_bps"] is None else str(row["stop_bps"]),
                      "--order",row["order"],"--budget-seconds",str(budget),
                      "--confirm-post-window-followup"]
                try:
                    result=runner(argv,cwd=ROOT,timeout=budget+15,check=False)
                    require(result.returncode==0,"continuation worker failed")
                    after=progress(target)
                    # Confirm terminal report via the existing chain projection.
                    projected=queue.status(job.name)
                    current=next(x for x in projected["rows"] if
                        (x["strategy"],x["stop_bps"],x["order"])==(row["strategy"],row["stop_bps"],row["order"]))
                    if after[3]:
                        require(current["followup"]["latest"] is not None and
                            current["followup"]["latest"]["followup_data_end_ms"]==r["end_ms"],
                            "terminal continuation readback")
                    state="finished" if after[3] else "progress" if after!=before else "no_progress"
                except Exception:
                    finish("failed")
                    raise
                finish(state)
                return {"status":"followup_"+state,"id":job.name,"request_sha256":h,
                        "orders_sent":False,"profile_modified":False}
        require(retry_sha is None,"retry request not found")
        return {"status":"no_requested_work","orders_sent":False}
