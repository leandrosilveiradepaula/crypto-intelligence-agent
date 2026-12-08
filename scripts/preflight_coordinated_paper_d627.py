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
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_traces,_inventory,_inventory_digest
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import read_frozen_plan,confirm_frozen_inventory,assess_recent_funding
from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import load_batch,read_activation
from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal,_TABLES as OT,_VERSION as OV
from crypto_intelligence_agent.paper_position_reservations import _TABLES as PT,_VERSION as PV
from crypto_intelligence_agent.paper_position_inspection import _read_database
from scripts.preflight_paper_owner_d505 import preflight_paper_owner
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_local_supervisor_d558 import read_state,STATE

PLAN="c75970add1977a13cee71c57b5968f8b3a71b6ab83011d578e2504277ed9fdcc"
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

def check():
    require(os.name=="posix" and os.geteuid()!=0 and os.getuid()==os.geteuid())
    home=_private_directory(PAPER)
    policy=read_owner_paper_policy(POLICY)
    # A release of code must not silently activate a winner/runner policy.
    require(not policy.exits.protect_partial_profit)
    profile_sha=sha256(POLICY.read_bytes()).hexdigest()
    before=preflight_paper_owner(paper_directory=PAPER,policy_file=POLICY)
    traces,digest=read_traces(home)
    frozen,cutoff,plan,original=read_frozen_plan(EVIDENCE,PLAN)
    require(plan==PLAN and len(frozen)==219 and cutoff==1796685600000)
    confirm_frozen_inventory(frozen,traces)
    funding,_=assess_recent_funding(frozen,evidence_directory=EVIDENCE,closed_before_ms=cutoff)
    require(funding["planned_funding_root_requests"]==47 and funding["public_gets"]==0)
    state=read_state()
    review=read_review(STATE,state)
    state=effective_state(review,state) if review is not None else state
    annual_ok=(state.mode in ("complete","halted") and rest_allowed(state,time.time_ns()//1_000_000)
               and state.reason in ("annual_acquisition_complete","preflight_incomplete","no_progress"))
    batch=load_batch(STATE,PLAN)
    require(batch.mode=="ready" and batch.batches==0 and batch.public_gets==0)
    require(read_activation() is None)
    intents,pending,idigest=intent_inventory(home)
    with _read_database(home/"paper-positions.sqlite",PT,"paper_position_meta",PV) as db:
        require(_inventory_digest(_inventory(db))==digest)
    require(intent_inventory(home)==(intents,pending,idigest))
    require(sha256(POLICY.read_bytes()).hexdigest()==profile_sha)
    active=sum(t.remaining>0 for t in traces)
    require(before["historical_position_count"]==len(traces)
            and before["current_session_open_positions"]==active)
    return {"status":"d627_owner_rehearsal_checked","positions":len(traces),"open_positions":active,
            "open_intents":intents,"unfinished_open_intents":pending,"inventory_sha256":digest,
            "intent_inventory_sha256":idigest,"profile_sha256":profile_sha,
            "funding_plan_sha256":plan,"frozen_positions":len(frozen),
            "funding_root_requests":funding["planned_funding_root_requests"],
            "funding_pending_requests":funding["pending_requests"],
            "annual_terminal_eligible":annual_ok,"annual_mode":state.mode,
            "annual_reason":state.reason,"partial_profit_protection_enabled":False,
            "ready_for_motor_selection":annual_ok and active==0 and pending==0,
            "read_only":True,"public_gets":0,"orders_sent":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-owner-readonly",action="store_true",required=True)
    a=p.parse_args()
    print(json.dumps(check(),sort_keys=True,separators=(",",":")))
if __name__=="__main__":
    main()
