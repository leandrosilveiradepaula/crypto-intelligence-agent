"""D644: read-only proof that a motor code repin preserves funding state."""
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
from scripts import run_j3_local_supervisor_d558 as supervisor

PREDECESSOR=original.D643_PREDECESSOR
TREE="9adeb700793c18dcc6eda1ece60da6bb416c0ede"
RECEIPT=Path("/opt/cia-collection-supervisor/d643-publication-receipt.json")
RECEIPT_SHA="db18e7a01c0616579e85afbb3d2c0d114ffd05d2b546f672e691ac64c5d83151"
LIMITS={"max_new_cohorts":128,"max_positions_per_cohort":16,
        "max_new_positions":128,"max_public_gets":500}


def predecessor():
    raw=sup._root_bytes(RECEIPT,65536)
    roll.require(sha256(raw).hexdigest()==RECEIPT_SHA)
    receipt=json.loads(raw)
    roll.require(raw==canonical(receipt) and receipt["commit"]==PREDECESSOR
                 and receipt["tree"]==TREE and receipt["funding_reset"] is False
                 and receipt["orders_sent"] is False and receipt["profile_modified"] is False)
    old=receipt["marker"]
    roll.require(sup.decode_activation(canonical(old))==old
                 and old["motor_commit"]==PREDECESSOR
                 and old["schema"]==sup.ROLLING_ACTIVATION_SCHEMA
                 and {k:old["rolling"][k] for k in LIMITS}==LIMITS)
    return receipt


def check(*,target_commit,verify=False,prefix_cohorts=None):
    roll.require(os.name=="posix" and os.getuid()==os.geteuid()!=0
                 and type(target_commit) is str and re.fullmatch(r"[a-f0-9]{40}",target_commit)
                 and target_commit!=PREDECESSOR and type(verify) is bool
                 and (prefix_cohorts is None if not verify else type(prefix_cohorts) is int))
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
    historic=receipt["prefix"]["preserved_cohorts"]
    n=prefix_cohorts if verify else len(states)
    roll.require(historic<=n<=len(states)
                 and all(x.mode=="complete" for x in states[:n])
                 and sha256(roll.encode_states(old,bases,states[:historic])).hexdigest()
                     ==receipt["prefix"]["prepared_state_sha256"])
    traces,inventory=sup.read_traces(original.PAPER)
    chain=roll.plan_chain(home,active,states=states)
    cohorts=read_cohorts(traces,evidence_directory=original.EVIDENCE,plan_sha256s=chain)
    used=roll.validate_cohort_sizes(active,states,cohorts)
    b=len(bases)
    for rows,end,_,_ in cohorts[:b+n]:
        report,pending=assess_recent_funding(rows,evidence_directory=original.EVIDENCE,
                                             closed_before_ms=end)
        roll.require(report["all_filled_positions_conditionally_covered"] and not pending)
    roll.require(sum(len(c[0]) for c in cohorts[b:b+historic])==receipt["prefix"]["preserved_positions"]
                 and sum(x.public_gets for x in states[:historic])==receipt["prefix"]["preserved_gets"])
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
        current_repo=Path('/opt/cia-collection-supervisor/d643-repo'))
    roll.require(sup.read_activation()==active and roll.read_states(home,active)==states
                 and roll.base_states(home,active)==bases
                 and _read_owner_bytes(home,roll.state_name(active),roll.MAX_STATE_BYTES)==raw
                 and sha256(original.POLICY.read_bytes()).hexdigest()==profile_sha)
    return {"status":"d644_motor_repin_preflight","old_marker":old,"marker":new,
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
