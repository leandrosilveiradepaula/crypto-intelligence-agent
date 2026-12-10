"""D655: read-only successor proof anchored to the installed D650 receipt.

This is NOT a service selector or authorization for more funding GETs.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re

from crypto_intelligence_agent import j4_rolling_funding_d640 as roll
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import _read_owner_bytes
from crypto_intelligence_agent.j4_funding_cohorts_d635 import read_cohorts
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import assess_recent_funding
from scripts import preflight_coordinated_paper_d627 as original
from scripts import preflight_rolling_warmup_d650 as prior
from scripts import run_j3_local_supervisor_d558 as supervisor

PREDECESSOR=original.D650_PREDECESSOR
SUCCESSOR="518eb791ecd3e2d7a9042f6e81a4f435f077bcc2"
TREE="e79c16120f39ecf2544bb4db2bd7605c5a97dd9c"
RECEIPT=Path("/opt/cia-collection-supervisor/d650-publication-receipt.json")
RECEIPT_SHA="73a5ec80cf7fbc115b889c42237abbe5d0934f368cb728fc1c1ddba38423e781"


def predecessor():
    base=prior.predecessor()
    raw=sup._root_bytes(RECEIPT,65536)
    roll.require(sha256(raw).hexdigest()==RECEIPT_SHA)
    receipt=json.loads(raw)
    roll.require(raw==canonical(receipt)
                 and receipt["schema"]=="d650-local-warmup-motor-v1"
                 and receipt["commit"]==PREDECESSOR and receipt["tree"]==TREE
                 and receipt["predecessor"]==prior.PREDECESSOR
                 and all(receipt[k] is False for k in (
                     "state_migration","funding_reset","motor_restart_requested",
                     "panel_changed","supervisor_changed","profile_modified","orders_sent"))
                 and receipt["marker"]=={**base["marker"],"motor_commit":PREDECESSOR})
    prefix=receipt["prefix"]
    roll.require(set(prefix)=={"authorization_sha256","prefix_sha256","prefix_cohorts",
                              "prefix_positions","prefix_gets"}
                 and prefix["authorization_sha256"]==roll.authorization_digest(receipt["marker"])
                 and type(prefix["prefix_cohorts"]) is int
                 and type(prefix["prefix_positions"]) is int
                 and type(prefix["prefix_gets"]) is int
                 and base["prefix"]["prefix_cohorts"]<=prefix["prefix_cohorts"]<=128
                 and base["prefix"]["prefix_positions"]<=prefix["prefix_positions"]<=128
                 and base["prefix"]["prefix_gets"]<=prefix["prefix_gets"]<=500
                 and re.fullmatch(r"[a-f0-9]{64}",prefix["prefix_sha256"]))
    return receipt


def check(*,target_commit,verify=False,prefix_cohorts=None):
    roll.require(os.name=="posix" and os.getuid()==os.geteuid()!=0
                 and type(target_commit) is str and re.fullmatch(r"[a-f0-9]{40}",target_commit)
                 and target_commit==SUCCESSOR and type(verify) is bool
                 and (type(prefix_cohorts) is int if verify else prefix_cohorts is None))
    receipt=predecessor()
    old=receipt["marker"]
    new={**old,"motor_commit":target_commit}
    active=new if verify else old
    roll.require(sup.read_activation()==active
                 and sup.decode_activation(canonical(new))==new
                 and roll.state_name(old)==roll.state_name(new)
                 and roll.authorization_digest(old)==roll.authorization_digest(new))
    home=original.STATE
    bases=roll.base_states(home,old)
    states=roll.read_states(home,old)
    raw=_read_owner_bytes(home,roll.state_name(old),roll.MAX_STATE_BYTES)
    roll.require(raw==roll.encode_states(old,bases,states)==roll.encode_states(new,bases,states)
                 and roll.base_states(home,new)==bases)
    anchor=receipt["prefix"]
    historic=anchor["prefix_cohorts"]
    n=prefix_cohorts if verify else len(states)
    roll.require(historic<=n<=len(states)
                 and all(x.mode=="complete" for x in states[:n])
                 and sha256(roll.encode_states(old,bases,states[:historic])).hexdigest()
                     ==anchor["prefix_sha256"])
    traces,inventory=sup.read_traces(original.PAPER)
    chain=roll.plan_chain(home,active,states=states)
    cohorts=read_cohorts(traces,evidence_directory=original.EVIDENCE,plan_sha256s=chain)
    used=roll.validate_cohort_sizes(active,states,cohorts)
    b=len(bases)
    for rows,end,_,_ in cohorts[:b+n]:
        report,pending=assess_recent_funding(rows,evidence_directory=original.EVIDENCE,
                                             closed_before_ms=end)
        roll.require(report["all_filled_positions_conditionally_covered"] and not pending)
    roll.require(sum(len(c[0]) for c in cohorts[b:b+historic])==anchor["prefix_positions"]
                 and sum(x.public_gets for x in states[:historic])==anchor["prefix_gets"])
    profile_sha=sha256(original.POLICY.read_bytes()).hexdigest()
    motor=None
    if not verify:
        motor=original.check(compatible_held=True,successor_of_commit=PREDECESSOR)
        roll.require(motor["profile_sha256"]==profile_sha
                     and motor["successor_funding_evidence"]["predecessor_activation_sha256"]==
                         sha256(canonical(old)).hexdigest()
                     and motor["unfinished_open_intents"]==0
                     and (motor["ready_for_motor_selection"] or motor["ready_for_compatible_held_selection"]))
    runtime=sup.verify_installed_interlock(active,supervisor.command,
        supervisor.EXPECTED_ROTATION_GUARD,
        current_repo=Path("/opt/cia-collection-supervisor/d643-repo"))
    if not verify:
        roll.require(runtime is True)
    roll.require(sup.read_activation()==active and roll.read_states(home,active)==states
                 and roll.base_states(home,active)==bases
                 and _read_owner_bytes(home,roll.state_name(active),roll.MAX_STATE_BYTES)==raw
                 and sha256(original.POLICY.read_bytes()).hexdigest()==profile_sha)
    return {"status":"d655_motor_repin_preflight","old_marker":old,"marker":new,
            "authorization_sha256":roll.authorization_digest(old),
            "prefix_sha256":sha256(roll.encode_states(old,bases,states[:n])).hexdigest(),
            "prefix_cohorts":n,"prefix_positions":sum(len(c[0]) for c in cohorts[b:b+n]),
            "prefix_gets":sum(x.public_gets for x in states[:n]),
            "current_cohorts":len(states),"current_positions":used,
            "current_gets":sum(x.public_gets for x in states),
            "profile_sha256":profile_sha,"runtime_verified":runtime,
            "read_only":True,"state_file_unchanged":True,"public_gets":0,"orders_sent":False,
            **({"motor_compatibility":motor} if motor is not None else {})}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target-commit",required=True)
    p.add_argument("--verify",action="store_true")
    p.add_argument("--prefix-cohorts",type=int)
    a=p.parse_args()
    print(json.dumps(check(target_commit=a.target_commit,verify=a.verify,
                           prefix_cohorts=a.prefix_cohorts),sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
