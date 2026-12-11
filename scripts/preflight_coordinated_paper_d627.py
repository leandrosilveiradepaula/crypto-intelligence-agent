"""D627 owner-only coordinated release rehearsal; never selects a service."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import time

from crypto_intelligence_agent.j3_local_supervisor_d558 import rest_allowed
from crypto_intelligence_agent.j3_independent_mark_d592 import read_review,effective_state
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_traces,_inventory,_inventory_digest,_trace_from_checked
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import _read_routes,_expected_route
from crypto_intelligence_agent.paper_open_health import audit_paper_open_health,PaperProtectionState
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import read_frozen_plan,confirm_frozen_inventory,assess_recent_funding
from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import BatchState,ACTIVATION_SCHEMA,load_batch,read_activation
from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal,_TABLES as OT,_VERSION as OV
from crypto_intelligence_agent.paper_position_reservations import _TABLES as PT,_VERSION as PV
from crypto_intelligence_agent.paper_position_inspection import _read_database
from scripts.preflight_paper_owner_d505 import preflight_paper_owner
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_local_supervisor_d558 import read_state,STATE

PLAN="c75970add1977a13cee71c57b5968f8b3a71b6ab83011d578e2504277ed9fdcc"
D628_PREDECESSOR="7995f10ad57df81c3654a59810ff60f68a7d4147"
D633_PREDECESSOR="678f3283f16d9d7c6305a22ad7550fead0bd0f9a"
D636_PREDECESSOR="0fa31d7d55be70223a15ee0f4f49a18981e336cb"
D641_PREDECESSOR="9ae1204fba76148d143baf31a9e401bac855efce"
D643_PREDECESSOR="84162a2cf8f8463861c2a5c7a16325b574e973f0"
D644_PREDECESSOR="2bf861b73873e34b2d45eff2b2b66de896690e0c"
D650_PREDECESSOR="b8af0c3a6b5adbd0f413bfce98223f956256c7ce"
D655_PREDECESSOR="518eb791ecd3e2d7a9042f6e81a4f435f077bcc2"
D662_PREDECESSOR="2012424537a586dc45cf95ee3615574c7a7e4319"
BASE=Path("/home/cia-probe/agent")
PAPER=BASE/"d487-profile-20261123/paper_live"
POLICY=PAPER.parent/"strategy.json"
EVIDENCE=BASE/"d621-recent-paper-funding"

def require(value):
    if not value:
        raise DataValidationError("D627 coordinated owner preflight mismatch")

def intent_inventory(home):
    with _read_database(home/"paper-orders.sqlite",OT,"paper_order_meta",OV) as db:
        rows=db.execute("SELECT intent_id,payload_sha256,snapshot_sha256 "
                        "FROM paper_order_intents WHERE effect='OPEN' ORDER BY intent_id LIMIT 4097").fetchall()
        require(len(rows)<=4096)
        all_rows=[]
        pending=0
        for row in rows:
            e=SQLitePaperOrderJournal._checked_entry(db,row["intent_id"])
            pending+=e.snapshot.status.value not in ("FILLED","CANCELLED","REJECTED")
            all_rows.append([row["intent_id"],row["payload_sha256"],row["snapshot_sha256"]])
        digest=sha256(json.dumps(all_rows,separators=(",",":")).encode()).hexdigest()
        return len(rows),pending,digest

def compatible_held_report(*,traces,health,manifest,expected):
    """Only known legacy routes; no inference from presence of a position.

    Closed manifest rows can coexist with active ones. The entire financial
    inventory must reconcile; pending reduce-only exits, unknown/unprotected
    positions and unsupported held policies cannot authorize this selection.
    """
    positions={t.position_id:t for t in traces}
    active={pid for pid,t in positions.items() if t.remaining>0}
    states={}
    healthy=True
    for item in health.fills:
        pid=item.position_id
        if pid not in positions or pid in states:
            healthy=False
        states[pid]=item.protection_state
    healthy=healthy and set(states)==set(positions) and all(
        state is (PaperProtectionState.PROTECTED_HYPOTHETICAL_ONLY if pid in active
                  else PaperProtectionState.CLOSED_FLAT_HYPOTHETICAL_ONLY)
        for pid,state in states.items())
    routed={r["position_id"]:r for r in manifest}
    unique=len(routed)==len(manifest)
    matches=0
    for pid in active:
        route=routed.get(pid)
        if (route is not None and route==expected.get(pid)
                and "protect_partial_profit" not in route and route.get("runner") is None):
            matches+=1
    eligible=(bool(positions) and healthy and unique and set(routed)<=set(positions)
              and set(expected)==active and matches==len(active))
    return {"eligible":eligible,"positions":len(positions),"held_positions":len(active),
            "matching_legacy_held_routes":matches,"all_local_health_reconciled":healthy,
            "legacy_route_scope_only":True,"native_stop_verified":False,
            "continuous_coverage_verified":False}

def successor_funding_snapshot(batch,activation,predecessor):
    """Read-only evidence for a successor, not permission to acquire funding.

    Keep the exact frozen cohort, last claim, counters and terminal status.
    An interrupted inflight batch needs separate owner review, not migration.
    """
    require(predecessor in (D628_PREDECESSOR,D633_PREDECESSOR,D636_PREDECESSOR,D641_PREDECESSOR,D643_PREDECESSOR,D644_PREDECESSOR,D650_PREDECESSOR,D655_PREDECESSOR,D662_PREDECESSOR))
    require(type(batch) is BatchState and batch.plan_sha256==PLAN
            and batch.mode in ("ready","halted","complete","complete_with_gaps"))
    extra={}
    if predecessor in (D636_PREDECESSOR,D641_PREDECESSOR,D643_PREDECESSOR,D644_PREDECESSOR,D650_PREDECESSOR,D655_PREDECESSOR,D662_PREDECESSOR):
        from crypto_intelligence_agent.j3_long_history_d528 import canonical
        from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import (
            COHORT_ACTIVATION_SCHEMA,ROLLING_ACTIVATION_SCHEMA,decode_activation,
        )
        expected_schema=ROLLING_ACTIVATION_SCHEMA if predecessor in (D641_PREDECESSOR,D643_PREDECESSOR,D644_PREDECESSOR,D650_PREDECESSOR,D655_PREDECESSOR,D662_PREDECESSOR) else COHORT_ACTIVATION_SCHEMA
        require(type(activation) is dict and decode_activation(canonical(activation))==activation
                and activation["schema"]==expected_schema
                and activation["plan_sha256"]==PLAN and activation["motor_commit"]==predecessor
                and batch.mode=="complete"
                and activation["primary_batch_sha256"]==sha256(batch.encode()).hexdigest())
        extra={"predecessor_activation_sha256":sha256(canonical(activation)).hexdigest()}
    else:
        require(activation=={"schema":ACTIVATION_SCHEMA,"plan_sha256":PLAN,
                             "motor_commit":predecessor})
    return {**extra,"predecessor_commit":predecessor,"funding_batch_sha256":sha256(batch.encode()).hexdigest(),
            "funding_batch_mode":batch.mode,"funding_batch_reason":batch.reason,
            "funding_batches":batch.batches,"historical_funding_gets":batch.public_gets,
            "funding_last_slot_ms":batch.last_slot_ms,"funding_deadline_ms":batch.deadline_ms,
            "funding_reset_authorized":False,"funding_retry_authorized":False}

def check(*,compatible_held=False,successor_of_commit=None):
    require(os.name=="posix" and os.geteuid()!=0 and os.getuid()==os.geteuid())
    home=_private_directory(PAPER)
    policy=read_owner_paper_policy(POLICY)
    # A release of code must not silently activate a winner/runner policy.
    require(not policy.exits.protect_partial_profit)
    if successor_of_commit is not None:
        require(compatible_held is True and successor_of_commit in (D628_PREDECESSOR,D633_PREDECESSOR,D636_PREDECESSOR,D641_PREDECESSOR,D643_PREDECESSOR,D644_PREDECESSOR,D650_PREDECESSOR,D655_PREDECESSOR,D662_PREDECESSOR)
                and policy.limits.portfolio_budget is None and policy.runner_trailing is None)
    profile_sha=sha256(POLICY.read_bytes()).hexdigest()
    before=preflight_paper_owner(paper_directory=PAPER,policy_file=POLICY)
    traces,digest=read_traces(home)
    frozen,cutoff,funding_plan_digest,original=read_frozen_plan(EVIDENCE,PLAN)
    require(funding_plan_digest==PLAN and len(frozen)==219 and cutoff==1796685600000)
    confirm_frozen_inventory(frozen,traces)
    funding,_=assess_recent_funding(frozen,evidence_directory=EVIDENCE,closed_before_ms=cutoff)
    require(funding["planned_funding_root_requests"]==47 and funding["public_gets"]==0)
    state=read_state()
    review=read_review(STATE,state)
    state=effective_state(review,state) if review is not None else state
    annual_ok=(state.mode in ("complete","halted") and rest_allowed(state,time.time_ns()//1_000_000)
               and state.reason in ("annual_acquisition_complete","preflight_incomplete","no_progress"))
    batch=load_batch(STATE,PLAN)
    activation=read_activation()
    successor=None
    if successor_of_commit is None:
        require(batch.mode=="ready" and batch.batches==0 and batch.public_gets==0)
        require(activation is None)
    else:
        successor=successor_funding_snapshot(batch,activation,successor_of_commit)
    intents,pending,idigest=intent_inventory(home)
    held=None
    if compatible_held:
        # Read-only current eligibility, not a reservation or a service
        # transition. Compare every held route to its original AUTO2/AUTO4
        # receipt and sidecar, never to the current profile.
        manifest=_read_routes(home)
        health=audit_paper_open_health(home/"paper-orders.sqlite",home/"paper-positions.sqlite")
        active={t.position_id:t for t in traces if t.remaining>0}
        expected={}
        with _read_database(home/"paper-orders.sqlite",OT,"paper_order_meta",OV) as orders, \
             _read_database(home/"paper-positions.sqlite",PT,"paper_position_meta",PV) as positions:
            require(_inventory_digest(_inventory(positions))==digest)
            for pid,t in active.items():
                checked,entry_plan=_trace_from_checked(home,orders,positions,pid)
                require(checked==t)
                expected[pid]=_expected_route(entry_plan)
        held=compatible_held_report(traces=traces,health=health,manifest=manifest,expected=expected)
        require(_read_routes(home)==manifest)
    with _read_database(home/"paper-positions.sqlite",PT,"paper_position_meta",PV) as db:
        require(_inventory_digest(_inventory(db))==digest)
    require(intent_inventory(home)==(intents,pending,idigest))
    require(sha256(POLICY.read_bytes()).hexdigest()==profile_sha)
    if successor is not None:
        require(successor_funding_snapshot(load_batch(STATE,PLAN),read_activation(),
                                           successor_of_commit)==successor)
    active=sum(t.remaining>0 for t in traces)
    require(before["historical_position_count"]==len(traces)
            and before["current_session_open_positions"]==active)
    return {"status":"d627_owner_rehearsal_checked","positions":len(traces),"open_positions":active,
            "open_intents":intents,"unfinished_open_intents":pending,"inventory_sha256":digest,
            "intent_inventory_sha256":idigest,"profile_sha256":profile_sha,
            "funding_plan_sha256":funding_plan_digest,"frozen_positions":len(frozen),
            "funding_root_requests":funding["planned_funding_root_requests"],
            "funding_pending_requests":funding["pending_requests"],
            "annual_terminal_eligible":annual_ok,"annual_mode":state.mode,
            "annual_reason":state.reason,"partial_profit_protection_enabled":False,
            "ready_for_motor_selection":annual_ok and active==0 and pending==0,
            **({"compatible_held_evidence":held,
                "ready_for_compatible_held_selection":annual_ok and pending==0 and held["eligible"]}
               if compatible_held else {}),
            **({"successor_funding_evidence":successor} if successor is not None else {}),
            "read_only":True,"public_gets":0,"orders_sent":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-owner-readonly",action="store_true",required=True)
    p.add_argument("--check-compatible-held",action="store_true",
                   help="D628 explicit read-only evidence for separately approved held code selection")
    p.add_argument("--successor-of-commit",choices=(D628_PREDECESSOR,D633_PREDECESSOR,D636_PREDECESSOR,D641_PREDECESSOR,D643_PREDECESSOR,D644_PREDECESSOR,D650_PREDECESSOR,D655_PREDECESSOR,D662_PREDECESSOR),
                   help="Rehearse successor of installed D628, preserve its funding state")
    a=p.parse_args()
    print(json.dumps(check(compatible_held=a.check_compatible_held,
                           successor_of_commit=a.successor_of_commit),
                     sort_keys=True,separators=(",",":")))
if __name__=="__main__":
    main()
