"""D592 owner-only approval of independent mark collection after verified trade gaps.

This writes one immutable review receipt, NOT state, and makes zero market GETs.
The installed scheduled D558 runner revalidates the proof before a normal claim.
"""
import argparse
import json
import os
from hashlib import sha256

from crypto_intelligence_agent.j3_derivatives_history_d536 import _atomic_page
from crypto_intelligence_agent.j3_independent_mark_d592 import (
    REVIEW_FILE, make_review, prove_trade_gaps, require,
)
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
from scripts import run_j3_local_supervisor_d558 as runner


def approve(*, expected_state_sha256, expected_gap_ledger_sha256,
            confirm_reviewed_trade_gaps, preflight_only=False):
    require(os.getuid() == os.geteuid() and os.geteuid() != 0
            and confirm_reviewed_trade_gaps is True and type(preflight_only) is bool)
    with runner.history_lease():
        state = runner.read_state()
        review = make_review(state, expected_state_sha256=expected_state_sha256,
                             expected_ledger_sha256=expected_gap_ledger_sha256)
        home, plan, permit = runner.bind_plan(state)
        with runner.owner_lock(home):
            actual = runner.snapshot(home, plan)
            require(actual == state.coverage)
            evidence = prove_trade_gaps(home, plan, actual, review)
            directory = _private_directory(runner.STATE)
            target = directory / REVIEW_FILE
            require(not target.exists() and not target.is_symlink())
            if not preflight_only:
                require(runner.read_state() == state)
                _atomic_page(directory, REVIEW_FILE, review.encode())
            return {
                "status": "preflight_only" if preflight_only else "independent_mark_review_recorded",
                "review_sha256": sha256(review.encode()).hexdigest(),
                "state_sha256": expected_state_sha256,
                "state_modified": False, "public_gets": 0, "orders_sent": False,
                "annual_replay_authorized": False, **evidence,
            }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--expected-state-sha256", required=True)
    p.add_argument("--expected-gap-ledger-sha256", required=True)
    p.add_argument("--confirm-reviewed-trade-gaps", action="store_true")
    p.add_argument("--preflight-only", action="store_true")
    print(json.dumps(approve(**vars(p.parse_args())), sort_keys=True, separators=(",", ":")))
