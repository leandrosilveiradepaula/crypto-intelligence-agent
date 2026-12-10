"""Execute one bounded, explicitly requested D660/D661 research slice.

Run outside the 192MB panel, as its non-root owner, with the reviewed repo
checkout and fixed private annual history. Never a trading executor. A
separate deployment/acceptance gate must enable this worker; a saved draft
or UI request alone cannot start market replay. No network access in the
pipeline. No automatic retries or resident processes.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue
from crypto_intelligence_agent.j3_cross_margin_d660 import require
from scripts.run_j3_long_history_d528 import owner_lock

ROOT=Path(__file__).resolve().parents[1]


def run_slice(queue,job,source,budget,*,runner=subprocess.run):
    require(type(budget) is int and 180<=budget<=900,"bounded worker slice")
    root=queue._root()
    require(root is not None,"no benchmark archive")
    # One worker for the entire queue; pipeline separately locks job/source.
    with owner_lock(root):
        path,d=queue.authorized_workspace(job)
        status=queue.status(job)
        if status["status"]=="finished_scenarios":
            return {"status":"already_finished","completed":status["completed"],"orders_sent":False}
        action="replay" if (path/"observations.json").exists() else "prepare"
        argv=[sys.executable,"-B","-m","scripts.run_j3_cross_benchmark_d660",action,
              "--config",str(path/"config.json"),"--directory",str(source),
              "--policy-file",str(path/"policy.json"),"--workspace",str(path),
              "--expected-profile-revision",d["policy_revision"],"--budget-seconds",str(budget),
              "--confirm-market-benchmark"]
        # No shell or client-supplied module/command. Child output remains
        # private under the authorized owner. Bounded by the slice timeout.
        result=runner(argv,cwd=ROOT,timeout=budget+15,check=False)
        require(result.returncode==0,"worker slice failed; inspect before retry")
        current=queue.status(job)
        return {"status":current["status"],"prepared":current["prepared"],
                "completed":current["completed"],"expected":current["expected"],
                "id":job,"orders_sent":False,"profile_modified":False}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--policy-file",type=Path,required=True)
    p.add_argument("--history-directory",type=Path,required=True)
    p.add_argument("--job-id",required=True)
    p.add_argument("--budget-seconds",type=int,default=300)
    p.add_argument("--confirm-accepted-offline-research",action="store_true")
    a=p.parse_args(argv)
    require(a.confirm_accepted_offline_research and os.name=="posix"
            and os.getuid()==os.geteuid()!=0,"accepted offline worker opt-in")
    os.umask(0o077)
    q=CrossBenchmarkQueue(a.policy_file)
    result=run_slice(q,a.job_id,a.history_directory,a.budget_seconds)
    print(json.dumps(result,ensure_ascii=False),flush=True)
    return 0


if __name__=="__main__":raise SystemExit(main())
