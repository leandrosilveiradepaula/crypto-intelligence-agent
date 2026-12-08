"""D640 owner-only funding rollout rehearsal. No network or implicit activation."""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
import os
import time

from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent import j4_rolling_funding_d640 as rolling
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.j4_funding_cohorts_d635 import read_cohorts
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import (
    assess_recent_funding, confirm_frozen_inventory, decode_frozen_plan,
)
from scripts import preflight_coordinated_paper_d627 as original


def check(*, predecessor_commit, target_commit, limits, initialize=False, check_motor=False):
    """Candidate marker, exact preserved anchors and a read-only next plan.

    Initialization is a separate explicit preparation for the local release
    installer holding D539/profile locks. It cannot select the root marker.
    """
    rolling.require(os.name=="posix" and os.getuid()==os.geteuid()!=0 and
                    type(initialize) is bool and type(check_motor) is bool and target_commit!=predecessor_commit)
    motor=(original.check(compatible_held=True,successor_of_commit=predecessor_commit)
           if check_motor else None)
    old=sup.read_activation()
    rolling.require(type(old) is dict and old["schema"]==sup.COHORT_ACTIVATION_SCHEMA
                    and old["motor_commit"]==predecessor_commit)
    plans=rolling.base_plans(old)
    bases=tuple(sup.load_batch(original.STATE,p,supplemental=i!=0)
                for i,p in enumerate(plans))
    marker={**old,"schema":sup.ROLLING_ACTIVATION_SCHEMA,"motor_commit":target_commit,
            "rolling":{**limits,"base_supplemental_batch_sha256s":[
                sha256(s.encode()).hexdigest() for s in bases[1:]]}}
    rolling.require(sup.decode_activation(canonical(marker))==marker and
                    rolling.base_states(original.STATE,marker)==bases)
    traces,inventory=sup.read_traces(original.PAPER)
    fixed=read_cohorts(traces,evidence_directory=original.EVIDENCE,plan_sha256s=plans)
    for rows,end,_,_ in fixed:
        report,pending=assess_recent_funding(rows,evidence_directory=original.EVIDENCE,
                                             closed_before_ms=end)
        rolling.require(report["all_filled_positions_conditionally_covered"] and not pending)
    cutoff=time.time_ns()//1_000_000
    raw=rolling.propose(traces,inventory,activation=marker,states=(),cohorts=fixed,cutoff=cutoff)
    selected=()
    pending_count=0
    if raw is not None:
        selected,end,_,_=decode_frozen_plan(raw)
        report,_=assess_recent_funding(selected,evidence_directory=original.EVIDENCE,
                                       closed_before_ms=end)
        pending_count=report["pending_requests"]
    latest,_=sup.read_traces(original.PAPER)
    for rows,_,_,_ in fixed:
        confirm_frozen_inventory(rows,latest)
    confirm_frozen_inventory(selected,latest)
    path=original.STATE/rolling.state_name(marker)
    exists=path.exists() or path.is_symlink()
    if exists:
        rolling.require(rolling.read_states(original.STATE,marker)==())
    rolling.require(sup.read_activation()==old and rolling.base_states(original.STATE,marker)==bases)
    if motor is not None:
        rolling.require(motor["successor_funding_evidence"]["predecessor_activation_sha256"]==
                        sha256(canonical(old)).hexdigest()
                        and motor["unfinished_open_intents"]==0
                        and (motor["ready_for_motor_selection"] or motor["ready_for_compatible_held_selection"])
                        and sha256(original.POLICY.read_bytes()).hexdigest()==motor["profile_sha256"])
    if initialize and not exists:
        rolling.require(rolling.initialize(original.STATE,marker,predecessor=old)==())
        exists=True
    rolling.require(sup.read_activation()==old and rolling.base_states(original.STATE,marker)==bases)
    return {"status":"d640_owner_rolling_preflight","marker":marker,
            "authorization_sha256":rolling.authorization_digest(marker),
            "initial_state_present":exists,"legacy_positions":sum(len(x[0]) for x in fixed),
            "legacy_gets":sum(s.public_gets for s in bases),"candidate_positions":len(selected),
            "candidate_pending_requests":pending_count,"activation_unchanged":True,
            "legacy_batches_unchanged":True,"orders_sent":False,"public_gets":0,
            "read_only":not initialize,**({"motor_compatibility":motor} if motor is not None else {})}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-owner-rolling-rehearsal",action="store_true",required=True)
    p.add_argument("--predecessor-commit",required=True)
    p.add_argument("--target-commit",required=True)
    for key in ("max_new_cohorts","max_positions_per_cohort","max_new_positions","max_public_gets"):
        p.add_argument("--"+key.replace("_","-"),type=int,required=True)
    p.add_argument("--initialize-unapproved-state",action="store_true")
    p.add_argument("--check-motor-compatible",action="store_true")
    a=p.parse_args()
    keys=("max_new_cohorts","max_positions_per_cohort","max_new_positions","max_public_gets")
    print(json.dumps(check(predecessor_commit=a.predecessor_commit,target_commit=a.target_commit,
        limits={key:getattr(a,key) for key in keys},initialize=a.initialize_unapproved_state,
        check_motor=a.check_motor_compatible),
        sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
