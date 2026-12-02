"""D587 exact reviewed ProviderGap state reconciliation, NO provider requests.

This is not a generic latch reset. It requires the recorded halted state,
its original plan/permit, verified committed progress and a bounded elapsed
review interval. Installation and coordinator's terminal log review are separate.
"""
from __future__ import annotations

import argparse
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path

from crypto_intelligence_agent.j3_gap_quarantine_d587 import TradeGapLedger, canonical
from crypto_intelligence_agent.j3_derivatives_history_d536 import _atomic_page
from crypto_intelligence_agent.j3_local_supervisor_d558 import Coverage, HOUR_MS
from crypto_intelligence_agent.market_data import DataValidationError
from scripts import run_j3_local_supervisor_d558 as runner


def reviewed_ready(state, actual, *, now, expected_state_sha256, expected_trade_rows):
    if (sha256(state.encode()).hexdigest()!=expected_state_sha256
            or state.mode!="halted" or state.reason!="unclassified_failure"
            or state.dataset!="trade-5m" or not state.block_rest
            or type(now) is not int or now<state.updated_ms+HOUR_MS
            or type(expected_trade_rows) is not int or type(actual) is not Coverage
            or actual.trade_saved!=expected_trade_rows
            or not 0<actual.trade_saved-state.coverage.trade_saved<=50_000
            or replace(actual,trade_saved=state.coverage.trade_saved)!=state.coverage):
        raise DataValidationError("D587 exact reviewed partial-progress recovery rejected")
    # Use an existing D558 reason for compatibility with installed REST guard.
    # The immutable recovery receipt retains the true reason and prior bytes.
    return replace(state,coverage=actual,mode="ready",reason="batch_progress",
                   updated_ms=now,not_before_ms=max(state.not_before_ms,now+300_000),
                   block_rest=False).validate()


def recover(*, expected_state_sha256, expected_trade_rows, confirm_reviewed_provider_gap,
            preflight_only=False):
    if confirm_reviewed_provider_gap is not True or type(preflight_only) is not bool:
        raise DataValidationError("D587 explicit reviewed ProviderGap required")
    with runner.history_lease():
        state=runner.read_state()
        home,plan,permit=runner.bind_plan(state)
        with runner.owner_lock(home):
            actual=runner.snapshot(home,plan)
            proposed=reviewed_ready(state,actual,now=runner.now_ms(),
                    expected_state_sha256=expected_state_sha256,expected_trade_rows=expected_trade_rows)
            ledger=TradeGapLedger(home,plan)
            name="d587-recovery-"+expected_state_sha256+".json"
            if (home/name).exists() or (home/name).is_symlink():
                raise DataValidationError("D587 prior recovery receipt exists")
            payload={"schema":"d587-reviewed-provider-gap-recovery-v1",
                     "prior_state":json.loads(state.encode()),
                     "prior_state_sha256":expected_state_sha256,
                     "new_state":json.loads(proposed.encode()),
                     "new_state_sha256":sha256(proposed.encode()).hexdigest(),
                     "reconciled_trade_rows":actual.trade_saved,
                     "terminal_review_category":"ProviderGap",
                     "public_gets":0,"orders_sent":False,
                     "automatic_gap_retry":False}
            if not preflight_only:
                # No overwrite; if interrupted between receipt and state, review
                # is required rather than replaying a state mutation.
                _atomic_page(home,name,canonical(payload))
                if runner.read_state()!=state:
                    raise DataValidationError("D587 state changed after recovery receipt")
                runner.save_state(proposed)
                if runner.read_state()!=proposed:
                    raise DataValidationError("D587 recovered state readback mismatch")
            return {**payload,"status":"preflight_only" if preflight_only else "reviewed_gap_recovered",
                    **ledger.summary()}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expected-state-sha256",required=True)
    p.add_argument("--expected-trade-rows",required=True,type=int)
    p.add_argument("--confirm-reviewed-provider-gap",action="store_true")
    p.add_argument("--preflight-only",action="store_true")
    print(json.dumps(recover(**vars(p.parse_args())),sort_keys=True,separators=(",",":")))
