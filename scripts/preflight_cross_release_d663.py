"""D663 read-only successor preflight anchored to the exact published D662 receipts."""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
from crypto_intelligence_agent import j4_rolling_funding_d640 as roll
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import _read_owner_bytes
from crypto_intelligence_agent.j4_funding_cohorts_d635 import read_cohorts
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import assess_recent_funding
from scripts import preflight_coordinated_paper_d627 as original
from scripts import preflight_cross_release_d662 as prior
from scripts import run_j3_local_supervisor_d558 as supervisor

OLD="2012424537a586dc45cf95ee3615574c7a7e4319"
NEW="d25541494c0102064bb119f3be7a71fb2043c454"
BASE=Path("/opt/cia-paper-product")
INTENT_SHA="0a77ad6cf354b2dcbd9192c69081ae6f574833386e2c0aa386b1ab35b6e2bf1b"
RECEIPT_SHA="339ce2982878614c021de43ed11ff837b8b38616921172f712609c1363e68109"

def anchored():
    iraw=sup._root_bytes(BASE/"d662-cross-selection-intent.json",65536)
    rraw=sup._root_bytes(BASE/"d662-cross-selection-receipt.json",65536)
    roll.require(sha256(iraw).hexdigest()==INTENT_SHA and sha256(rraw).hexdigest()==RECEIPT_SHA)
    i=json.loads(iraw);r=json.loads(rraw)
    roll.require(canonical(i)==iraw and canonical(r)==rraw
                 and i["schema"]=="d662-cross-selection-v1"
                 and r["schema"]=="d662-cross-selection-receipt-v1"
                 and i["pins"]==r["pins"] and i["pins"][0][0]==OLD
                 and r["intent_sha256"]==INTENT_SHA and r["orders_sent"] is False
                 and r["funding_reset"] is False and r["profile_modified"] is False
                 and r["market_work_requested"] is False)
    predecessor,_=prior.anchored()
    return {**predecessor,"motor_commit":OLD},i["prefix"]

def check(*,selected=False,prefix_cohorts=None):
    roll.require(os.name=="posix" and os.getuid()==os.geteuid()!=0
                 and type(selected) is bool and (type(prefix_cohorts) is int if selected else prefix_cohorts is None))
    old,anchor=anchored()
    new={**old,"motor_commit":NEW}
    active=new if selected else old
    roll.require(sup.read_activation()==active and sup.decode_activation(canonical(new))==new
                 and roll.state_name(old)==roll.state_name(new)
                 and roll.authorization_digest(old)==roll.authorization_digest(new)==anchor["authorization_sha256"])
    home=original.STATE;bases=roll.base_states(home,active)
    states=roll.read_states(home,active)
    raw=_read_owner_bytes(home,roll.state_name(active),roll.MAX_STATE_BYTES)
    roll.require(raw==roll.encode_states(old,bases,states)==roll.encode_states(new,bases,states)
                 and roll.base_states(home,new)==bases and all(s.mode!="inflight" for s in states))
    historic=anchor["prefix_cohorts"]
    complete=sum(s.mode=="complete" for s in states)
    n=prefix_cohorts if selected else complete
    roll.require(historic<=n<=complete and all(s.mode=="complete" for s in states[:n])
                 and sha256(roll.encode_states(old,bases,states[:historic])).hexdigest()==anchor["prefix_sha256"])
    traces,_=sup.read_traces(original.PAPER)
    chain=roll.plan_chain(home,active,states=states)
    cohorts=read_cohorts(traces,evidence_directory=original.EVIDENCE,plan_sha256s=chain)
    used=roll.validate_cohort_sizes(active,states,cohorts);b=len(bases)
    for rows,end,_,_ in cohorts[:b+n]:
        report,pending=assess_recent_funding(rows,evidence_directory=original.EVIDENCE,closed_before_ms=end)
        roll.require(report["all_filled_positions_conditionally_covered"] and not pending)
    roll.require(sum(len(c[0]) for c in cohorts[b:b+historic])==anchor["prefix_positions"]
                 and sum(x.public_gets for x in states[:historic])==anchor["prefix_gets"])
    profile=sha256(original.POLICY.read_bytes()).hexdigest()
    runtime=sup.verify_installed_interlock(active,supervisor.command,supervisor.EXPECTED_ROTATION_GUARD,
                    current_repo=Path("/opt/cia-collection-supervisor/d643-repo"))
    motor=None
    if not selected:
        motor=original.check(compatible_held=True,successor_of_commit=OLD)
        roll.require(runtime is True and motor["profile_sha256"]==profile
                     and motor["successor_funding_evidence"]["predecessor_activation_sha256"]==sha256(canonical(old)).hexdigest()
                     and motor["unfinished_open_intents"]==0
                     and (motor["ready_for_motor_selection"] or motor["ready_for_compatible_held_selection"]))
    roll.require(sup.read_activation()==active and roll.read_states(home,active)==states
                 and roll.base_states(home,active)==bases
                 and _read_owner_bytes(home,roll.state_name(active),roll.MAX_STATE_BYTES)==raw
                 and sha256(original.POLICY.read_bytes()).hexdigest()==profile)
    return {"status":"d663_cross_repin_preflight","old_marker":old,"marker":new,
            "authorization_sha256":roll.authorization_digest(old),
            "prefix_sha256":sha256(roll.encode_states(old,bases,states[:n])).hexdigest(),
            "prefix_cohorts":n,"prefix_positions":sum(len(c[0]) for c in cohorts[b:b+n]),
            "prefix_gets":sum(x.public_gets for x in states[:n]),
            "current_cohorts":len(states),"current_positions":used,
            "current_gets":sum(x.public_gets for x in states),"profile_sha256":profile,
            "runtime_verified":runtime,"read_only":True,"state_file_unchanged":True,
            "public_gets":0,"orders_sent":False,
            **({"motor_compatibility":motor} if motor is not None else {})}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--selected",action="store_true")
    p.add_argument("--prefix-cohorts",type=int)
    a=p.parse_args()
    print(json.dumps(check(selected=a.selected,prefix_cohorts=a.prefix_cohorts),sort_keys=True,separators=(",",":")))

if __name__=="__main__":main()
