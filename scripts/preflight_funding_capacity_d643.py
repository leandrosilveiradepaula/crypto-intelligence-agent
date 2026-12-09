"""D643 owner-side migration rehearsal, no network or root marker writes.

The local administrative release must hold D539 and the existing profile
lock before invoking prepare. An approved/missing or conflicting state is
never reconstructed; a prepared orphan cannot authorize a market GET.
"""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile

from crypto_intelligence_agent import j4_rolling_funding_d640 as roll
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import _read_owner_bytes
from crypto_intelligence_agent.j4_funding_cohorts_d635 import MAX_COHORTS,read_cohorts
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import assess_recent_funding
from scripts import preflight_coordinated_paper_d627 as original

PREDECESSOR=original.D641_PREDECESSOR
TREE="9e4467b70e8d126858ff23dfab1dd58b2cd2b553"
CAPACITY_RECEIPT=Path("/opt/cia-collection-supervisor/d642-funding-capacity-receipt.json")
OLD_LIMITS={"max_new_cohorts":8,"max_new_positions":128,
            "max_positions_per_cohort":16,"max_public_gets":500}


def read_predecessor():
    raw=sup._root_bytes(CAPACITY_RECEIPT,65536)
    receipt=json.loads(raw)
    roll.require(raw==canonical(receipt))
    roll.require(receipt["schema"]=="d642-cohort-capacity-v1"
                 and receipt["commit"]==PREDECESSOR and receipt["tree"]==TREE
                 and receipt["orders_sent"] is False and receipt["profile_modified"] is False)
    old=receipt["old_marker"];current=receipt["new_marker"]
    roll.require(sup.decode_activation(canonical(old))==old
                 and sup.decode_activation(canonical(current))==current
                 and old["motor_commit"]==PREDECESSOR
                 and old["schema"]==sup.ROLLING_ACTIVATION_SCHEMA
                 and {k:old["rolling"][k] for k in OLD_LIMITS}==OLD_LIMITS
                 and current=={**old,"rolling":{**old["rolling"],"max_new_cohorts":30}})
    return receipt


def target_marker(predecessor,target_commit):
    roll.require(predecessor["motor_commit"]==PREDECESSOR
                 and predecessor["schema"]==sup.ROLLING_ACTIVATION_SCHEMA
                 and predecessor["rolling"]["max_new_cohorts"]==30
                 and target_commit!=PREDECESSOR)
    policy=roll.validate_policy(predecessor)
    capacity=min(policy["max_new_positions"],MAX_COHORTS-len(roll.base_plans(predecessor)))
    roll.require(capacity>policy["max_new_cohorts"])
    new={**predecessor,"motor_commit":target_commit,
         "rolling":{**policy,"max_new_cohorts":capacity}}
    roll.require(sup.decode_activation(canonical(new))==new)
    return new


def exclusive_state(path,raw):
    fd,tmp=tempfile.mkstemp(prefix=".d643-prepare-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            os.fchmod(stream.fileno(),0o600)
            stream.write(raw);stream.flush();os.fsync(stream.fileno())
        os.link(tmp,path,follow_symlinks=False)
        dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(dfd)
        finally:os.close(dfd)
    finally:os.unlink(tmp)


def check(*,target_commit,mode="inspect",check_motor=False):
    roll.require(os.name=="posix" and os.getuid()==os.geteuid()!=0
                 and mode in ("inspect","prepare","verify")
                 and type(check_motor) is bool and not (check_motor and mode=="verify"))
    rec=read_predecessor()
    old8=rec["old_marker"];old=rec["new_marker"];new=target_marker(old,target_commit)
    active=new if mode=="verify" else old
    roll.require(sup.read_activation()==active)
    motor=original.check(compatible_held=True,successor_of_commit=PREDECESSOR) if check_motor else None
    home=original.STATE
    bases=roll.base_states(home,old)
    prior=roll.read_states(home,old8)
    states=roll.read_states(home,old)
    roll.require(all(x.mode=="complete" for x in states) and states[:len(prior)]==prior)
    proof=rec["proof"]
    roll.require(proof["prefix_preserved"] is True
                 and proof["preserved_cohorts"]==len(prior)
                 and proof["preserved_gets"]==sum(x.public_gets for x in prior)
                 and proof["old_state_sha256"]==sha256(roll.encode_states(old8,bases,prior)).hexdigest()
                 and proof["prepared_state_sha256"]==sha256(roll.encode_states(old,bases,prior)).hexdigest())
    roll.require(roll.base_states(home,new)==bases)
    raw=roll.encode_states(new,bases,states)
    path=home/roll.state_name(new)
    exists=path.exists() or path.is_symlink()
    if mode=="verify":
        roll.require(exists)
        current=roll.read_states(home,new)
        roll.require(current[:len(states)]==states)
    else:
        current=states
        if exists:
            roll.require(_read_owner_bytes(home,path.name,roll.MAX_STATE_BYTES)==raw)
    traces,_=sup.read_traces(original.PAPER)
    chain=roll.plan_chain(home,new,states=current)
    cohorts=read_cohorts(traces,evidence_directory=original.EVIDENCE,plan_sha256s=chain)
    used=roll.validate_cohort_sizes(new,current,cohorts)
    n=len(bases)
    roll.require(proof["preserved_positions"]==sum(len(c[0]) for c in cohorts[n:n+len(prior)]))
    for rows,end,_,_ in cohorts[:n+len(states)]:
        report,pending=assess_recent_funding(rows,evidence_directory=original.EVIDENCE,
                                             closed_before_ms=end)
        roll.require(report["all_filled_positions_conditionally_covered"] and not pending)
    def stable():
        roll.require(sup.read_activation()==active and roll.read_states(home,old)==states
                     and roll.read_states(home,old8)==prior and roll.base_states(home,new)==bases)
    stable()
    if motor is not None:
        roll.require(motor["successor_funding_evidence"]["predecessor_activation_sha256"]==
                     sha256(canonical(old)).hexdigest() and motor["unfinished_open_intents"]==0
                     and (motor["ready_for_motor_selection"] or motor["ready_for_compatible_held_selection"])
                     and sha256(original.POLICY.read_bytes()).hexdigest()==motor["profile_sha256"])
    if mode=="prepare":
        if not exists:
            exclusive_state(path,raw)
            exists=True
        roll.require(roll.read_states(home,new)==states)
    if mode=="verify":
        roll.require(roll.read_states(home,new)==current)
    stable()
    return {"status":"d643_owner_capacity_preflight","old_marker":old,"marker":new,
            "old_state_sha256":sha256(roll.encode_states(old,bases,states)).hexdigest(),
            "prepared_state_sha256":sha256(raw).hexdigest(),
            "preserved_cohorts":len(states),
            "preserved_positions":sum(len(c[0]) for c in cohorts[n:n+len(states)]),
            "preserved_gets":sum(x.public_gets for x in states),
            "legacy_positions":sum(len(c[0]) for c in cohorts[:n]),
            "legacy_gets":sum(x.public_gets for x in bases),
            "current_positions_in_cohorts":used,
            "initial_state_present":exists,"prefix_preserved":True,
            "read_only":mode!="prepare","public_gets":0,"orders_sent":False,
            **({"motor_compatibility":motor} if motor is not None else {})}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-owner-capacity-rehearsal",action="store_true",required=True)
    p.add_argument("--target-commit",required=True)
    p.add_argument("--mode",choices=("inspect","prepare","verify"),default="inspect")
    p.add_argument("--check-motor-compatible",action="store_true")
    a=p.parse_args()
    print(json.dumps(check(target_commit=a.target_commit,mode=a.mode,
                           check_motor=a.check_motor_compatible),sort_keys=True,separators=(",",":")))

if __name__=="__main__":
    main()
