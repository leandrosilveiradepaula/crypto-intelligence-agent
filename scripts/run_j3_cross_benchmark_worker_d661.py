"""Execute one bounded, explicitly requested D660/D661 research slice.

Run outside the 192MB panel, as its non-root owner, with the reviewed repo
checkout and fixed private annual history. Never a trading executor. A
separate deployment/acceptance gate must enable this worker; a saved draft
or UI request alone cannot start market replay. No network access in the
pipeline. Automatic bounded dispatch only for confirmed requests; failure or interruption
requires explicit inspection/retry. No resident processes.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue, dispatch_state, DISPATCH_SCHEMA
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
from scripts.run_j3_annual_lifecycle_d658 import publish
from crypto_intelligence_agent.j3_cross_margin_d660 import require
from scripts.run_j3_long_history_d528 import owner_lock

ROOT=Path(__file__).resolve().parents[1]


PROTECTED=("cia-j1-rest-hourly","cia-post-collection","cia-collection-supervisor","cia-paper-recovery-d655")
MIN_BUDGET=180
MAX_BUDGET=900

def collection_budget(requested,*,read=None,clock=time.time,stale_proof=None):
    """Fit the slice inside actual idle timer windows, without changing them."""
    require(type(requested) is int and MIN_BUDGET<=requested<=MAX_BUDGET,"bounded worker slice")
    def systemctl(*args):
        env={**os.environ,"LC_ALL":"C","TZ":"UTC","SYSTEMD_COLORS":"0"}
        return subprocess.check_output(["/usr/bin/systemctl",*args],text=True,timeout=5,env=env).strip()
    read=systemctl if read is None else read
    if stale_proof is None:
        from scripts.run_j3_local_supervisor_d558 import stale_n2_local_no_get_proven
        stale_proof=stale_n2_local_no_get_proven
    try:
        future=[]
        for name in PROTECTED:
            service=read("show","--property=ActiveState","--value",name+".service")
            if service!="inactive":
                # The installed N2 two-symbol canary can be terminal with a
                # proven local stale-cursor refusal. This does NOT approve
                # data acquisition; it only establishes no competing I/O.
                if not (name=="cia-j1-rest-hourly" and service=="failed"
                        and read("show","--property=Result","--value",name+".service")=="exit-code"
                        and read("show","--property=ExecMainStatus","--value",name+".service")=="65"
                        and read("show","--property=MainPID","--value",name+".service")=="0"
                        and stale_proof(int(clock())//3600*3600000)):
                    return 0
            timer=read("show","--property=ActiveState","--value",name+".timer")
            if timer!="active":return 0
            next_at=read("show","--property=NextElapseUSecRealtime","--value",name+".timer")
            future.append(datetime.strptime(next_at,"%a %Y-%m-%d %H:%M:%S UTC").replace(tzinfo=timezone.utc).timestamp())
        admin=read("list-units","--type=service","--state=activating,running","--plain","--no-legend","agente-financeiro-admin-*.service")
        if admin:return 0
        budget=min(requested,int(min(future)-clock())-60)
        return budget if budget>=MIN_BUDGET else 0
    except (OSError,ValueError,subprocess.SubprocessError):
        return 0

def progress(path,status):
    # Checkpoint files are exclusive and immutable; the pipeline validates the
    # full chain before replay. No private report content enters the scheduler.
    checkpoints=sum(1 for p in (path/"scenarios").glob("*/checkpoint-*.json") if p.is_file())
    return (status["prepared"],status["completed"],checkpoints,status["status"])

def _run_locked(queue,job,source,budget,runner,*,journal=False,automatic=False):
    path,d=queue.authorized_workspace(job)
    status=queue.status(job)
    if status["status"]=="finished_scenarios":
        return {"status":"already_finished","completed":status["completed"],"orders_sent":False}
    request_sha=status["run_request_sha256"]
    previous=dispatch_state(path,request_sha)
    if automatic and previous["state"] in ("failed","no_progress","unconfirmed"):
        return {"status":"dispatch_blocked","id":job,"orders_sent":False}
    attempt=None
    if journal:
        directory=path/"dispatch"
        if not directory.exists() and not directory.is_symlink():directory.mkdir(mode=0o700)
        _private_directory(directory)
        seq=previous["sequence"]+1
        require(seq<=10000,"dispatch journal capacity")
        start={"schema":DISPATCH_SCHEMA,"id":job,"request_sha256":request_sha,
               "sequence":seq,"orders_sent":False}
        h=publish(directory/f"attempt-{seq:06d}.start.json",start)
        attempt=(directory/f"attempt-{seq:06d}.result.json",h)
    def finish(state):
        if attempt is not None:
            publish(attempt[0],{"schema":DISPATCH_SCHEMA,"start_sha256":attempt[1],
                                "state":state,"orders_sent":False})
    before=progress(path,status)
    action="replay" if (path/"observations.json").exists() else "prepare"
    argv=[sys.executable,"-B","-m","scripts.run_j3_cross_benchmark_d660",action,
          "--config",str(path/"config.json"),"--directory",str(source),
          "--policy-file",str(path/"policy.json"),"--workspace",str(path),
          "--expected-profile-revision",d["policy_revision"],"--budget-seconds",str(budget),
          "--confirm-market-benchmark"]
    try:
        result=runner(argv,cwd=ROOT,timeout=budget+15,check=False)
        require(result.returncode==0,"worker slice failed; inspect before retry")
        current=queue.status(job)
        state=("finished" if current["status"]=="finished_scenarios" else
               "progress" if progress(path,current)!=before else "no_progress")
    except Exception:
        finish("failed")
        raise
    finish(state)
    return {"status":current["status"],"prepared":current["prepared"],
            "completed":current["completed"],"expected":current["expected"],
            "id":job,"orders_sent":False,"profile_modified":False}

def run_slice(queue,job,source,budget,*,runner=subprocess.run,journal=False):
    require(type(budget) is int and MIN_BUDGET<=budget<=MAX_BUDGET,"bounded worker slice")
    root=queue._root()
    require(root is not None,"no benchmark archive")
    with owner_lock(root):
        return _run_locked(queue,job,source,budget,runner,journal=journal)

def run_next(queue,source,budget,*,runner=subprocess.run):
    """Continue one approved draft; never dispatch saved-only or blocked jobs."""
    require(type(budget) is int and MIN_BUDGET<=budget<=MAX_BUDGET,"bounded worker slice")
    root=queue._root()
    if root is None:return {"status":"no_requested_work","orders_sent":False}
    with owner_lock(root):
        for path in queue._paths():
            d,_=queue._request(path)
            if queue._run_receipt(path,d) is None:continue
            status=queue.status(path.name)
            if status["status"]=="finished_scenarios":continue
            if status["dispatch"]["state"] in ("failed","no_progress","unconfirmed"):continue
            return _run_locked(queue,path.name,source,budget,runner,journal=True,automatic=True)
    from scripts.run_j3_cross_followup_worker_d663 import run_followup_next
    return run_followup_next(queue,source,budget,runner=runner)

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--policy-file",type=Path,required=True)
    p.add_argument("--history-directory",type=Path,required=True)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--job-id")
    mode.add_argument("--next",action="store_true")
    mode.add_argument("--retry-followup",metavar="REQUEST_SHA256")
    p.add_argument("--budget-seconds",type=int,default=300)
    p.add_argument("--confirm-accepted-offline-research",action="store_true")
    a=p.parse_args(argv)
    require(a.confirm_accepted_offline_research and os.name=="posix"
            and os.getuid()==os.geteuid()!=0,"accepted offline worker opt-in")
    os.umask(0o077)
    q=CrossBenchmarkQueue(a.policy_file)
    # Even explicit recovery uses the real collection window. The admin
    # operator may call run_slice in tests; the production CLI cannot bypass.
    budget=collection_budget(a.budget_seconds)
    if not budget:
        print(json.dumps({"status":"deferred_collection_window","orders_sent":False}),flush=True)
        return 0
    try:
        if a.retry_followup is not None:
            from scripts.run_j3_cross_followup_worker_d663 import run_followup_next
            result=run_followup_next(q,a.history_directory,budget,retry_sha=a.retry_followup)
        else:
            result=run_next(q,a.history_directory,budget) if a.next else run_slice(
                q,a.job_id,a.history_directory,budget,journal=True)
    except BlockingIOError:
        result={"status":"deferred_queue_lock","orders_sent":False}
    print(json.dumps(result,ensure_ascii=False),flush=True)
    return 0

if __name__=="__main__":raise SystemExit(main())
