"""D636 exact owner evidence for the D633-to-D634/D635 selection.

Read-only by default. The explicit initialization mode is used only by the
local administrative installer holding the existing history/profile locks.
No market GET, no change to the primary batch, plans, journal or profile.
"""
import argparse
from hashlib import sha256
import json
import os
from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import (
    ACTIVATION_SCHEMA,COHORT_ACTIVATION_SCHEMA,BatchState,load_batch,
    read_activation,initialize_supplemental_batch,active_funding_batch,_batch_name,
)
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_traces
from crypto_intelligence_agent.j4_funding_cohorts_d635 import read_cohorts,assess_frozen_cohorts
from scripts import preflight_coordinated_paper_d627 as original

PRIMARY=original.PLAN
SUPPLEMENT="410e4a81421f7079109f31d0b691b0ea0520c32cbb66a09cf67c42332bdfaec0"
PRIMARY_BATCH="0742faa9b6a1be498c799e8b8eb6883d8b7e204c0683aaa0085e635df6fa0388"
PROFILE="7736cb69a3ffb2d81433a464117a4ab630b10173ad9865d19bf7f1532df5ce7e"


def require(ok):
    original.require(ok)


def check(*,initialize=False,selected=False):
    require(os.name=="posix" and os.getuid()==os.geteuid()!=0)
    require(type(initialize) is bool and type(selected) is bool and not (initialize and selected))
    activation=read_activation()
    primary=load_batch(original.STATE,PRIMARY)
    require(primary.mode=="complete" and primary.public_gets==75
            and sha256(primary.encode()).hexdigest()==PRIMARY_BATCH)
    if selected:
        require(type(activation) is dict and activation.get("schema")==COHORT_ACTIVATION_SCHEMA
                and activation.get("plan_sha256")==PRIMARY
                and activation.get("primary_batch_sha256")==PRIMARY_BATCH
                and activation.get("supplemental_plan_sha256s")==[SUPPLEMENT])
        state,is_supp,_=active_funding_batch(original.STATE,activation)
        require(is_supp and state.plan_sha256==SUPPLEMENT)
        return {"status":"d636_selected_cohorts_verified","primary_batch_sha256":PRIMARY_BATCH,
                "supplement_plan":SUPPLEMENT,"supplement_state_mode":state.mode,
                "motor_commit":activation["motor_commit"],"public_gets":0,"orders_sent":False}
    require(activation=={"schema":ACTIVATION_SCHEMA,"plan_sha256":PRIMARY,
                         "motor_commit":original.D633_PREDECESSOR})
    before=original.check(compatible_held=True,successor_of_commit=original.D633_PREDECESSOR)
    require(before["profile_sha256"]==PROFILE and before["ready_for_compatible_held_selection"]
            and before["successor_funding_evidence"]["funding_batch_sha256"]==PRIMARY_BATCH)
    traces,digest=read_traces(original.PAPER)
    require(digest==before["inventory_sha256"])
    chain=(PRIMARY,SUPPLEMENT)
    cohorts=read_cohorts(traces,evidence_directory=original.EVIDENCE,plan_sha256s=chain)
    require(len(cohorts[0][0])==219 and len(cohorts[1][0])==23
            and cohorts[1][1]==1796737500000)
    report=assess_frozen_cohorts(traces,evidence_directory=original.EVIDENCE,plan_sha256s=chain)
    first,second=report["cohorts"]
    require(first["conditionally_covered"] is True and first["resolved_closed_positions"]==219
            and first["pending_requests"]==0 and second["pending_requests"]==17
            and second["resolved_closed_positions"]==0)
    target=original.STATE/_batch_name(SUPPLEMENT,supplemental=True)
    state=None
    if target.exists() or target.is_symlink():
        state=load_batch(original.STATE,SUPPLEMENT,supplemental=True)
        require(state==BatchState(SUPPLEMENT))
    require(read_activation()==activation and load_batch(original.STATE,PRIMARY)==primary
            and read_traces(original.PAPER)[1]==digest
            and sha256(original.POLICY.read_bytes()).hexdigest()==PROFILE)
    if initialize and state is None:
        state=initialize_supplemental_batch(original.STATE,SUPPLEMENT,activation=activation)
    require(read_activation()==activation and load_batch(original.STATE,PRIMARY)==primary)
    return {**before,"status":"d636_owner_cohort_checked","primary_plan":PRIMARY,
            "primary_batch_sha256":PRIMARY_BATCH,"primary_positions":219,"primary_resolved":219,
            "supplement_plan":SUPPLEMENT,"supplement_positions":23,"supplement_pending":17,
            "supplement_initial_or_absent":True,"supplement_state_initialized":state is not None,
            "supplement_state_sha256":None if state is None else sha256(state.encode()).hexdigest(),
            "activation_unchanged":True,"funding_reset":False,"read_only":not initialize}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-owner-cohort-rehearsal",action="store_true",required=True)
    modes=p.add_mutually_exclusive_group()
    modes.add_argument("--initialize-unapproved-supplement",action="store_true")
    modes.add_argument("--verify-selected",action="store_true")
    a=p.parse_args()
    print(json.dumps(check(initialize=a.initialize_unapproved_supplement,selected=a.verify_selected),
                     sort_keys=True,separators=(",",":")))

if __name__=="__main__":main()
