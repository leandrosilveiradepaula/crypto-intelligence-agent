"""D592: reviewed, independent mark-price acquisition; no fabricated trade rows.

The existing D558 state schema and original coverage denominators are preserved.
An immutable, owner-only receipt is required to select mark while trade has gaps.
No market I/O, trade retry, or replay approval occurs in this module.
"""
from dataclasses import dataclass, replace
from hashlib import sha256
import json
import re

from .j3_gap_quarantine_d587 import TradeGapLedger, canonical
from .j3_long_history_d528 import read_window
from .j3_local_supervisor_d558 import decode_state
from .j4_automatic_entry_materializer_d448 import _read_owner_bytes
from .j4_private_paper_ws_operator_d425 import _private_directory
from .market_data import DataValidationError

REVIEW_FILE = "d592-reviewed-independent-mark.json"
SCHEMA = "d592-reviewed-independent-mark-v1"
_SHA = re.compile(r"[0-9a-f]{64}\Z")


def require(ok):
    if not ok:
        raise DataValidationError("D592 independent mark review rejected")


@dataclass(frozen=True)
class Review:
    prior: object
    state_sha256: str
    ledger_sha256: str
    missing: int

    def encode(self):
        return canonical({
            "schema": SCHEMA,
            "prior_state": json.loads(self.prior.encode()),
            "prior_state_sha256": self.state_sha256,
            "gap_ledger_sha256": self.ledger_sha256,
            "missing_trade_rows": self.missing,
        })


def make_review(state, *, expected_state_sha256, expected_ledger_sha256):
    state.validate()
    require(type(expected_state_sha256) is str
            and sha256(state.encode()).hexdigest() == expected_state_sha256
            and type(expected_ledger_sha256) is str
            and _SHA.fullmatch(expected_ledger_sha256) is not None
            and state.mode == "halted" and state.reason == "no_progress"
            and not state.block_rest and state.dataset == "trade-5m"
            and state.coverage.mark_saved == 0 and state.coverage.mark_gaps == 0)
    return Review(state, expected_state_sha256, expected_ledger_sha256,
                  state.coverage.trade_expected - state.coverage.trade_saved)


def decode_review(raw):
    require(type(raw) is bytes and 0 < len(raw) <= 8192)
    try:
        d = json.loads(raw)
        require(type(d) is dict and d.get("schema") == SCHEMA)
        prior = decode_state(canonical(d["prior_state"]))
        review = make_review(prior, expected_state_sha256=d["prior_state_sha256"],
                             expected_ledger_sha256=d["gap_ledger_sha256"])
        require(raw == review.encode())
        return review
    except (ValueError, TypeError, KeyError, UnicodeError, RecursionError) as exc:
        raise DataValidationError("D592 invalid review receipt") from exc


def read_review(directory, state):
    p = directory / REVIEW_FILE
    if not p.exists() and not p.is_symlink():
        # Losing a receipt after independent mark starts must fail closed.
        require(not (state.coverage.trade_saved < state.coverage.trade_expected
                     and state.coverage.mark_saved > 0
                     and state.mode in ("ready", "inflight")))
        return None
    review = decode_review(_read_owner_bytes(_private_directory(directory), REVIEW_FILE, 8192))
    verify_state(review, state)
    return review


def verify_state(review, state):
    prior = review.prior
    require((state.plan_sha256, state.permit_sha256) ==
            (prior.plan_sha256, prior.permit_sha256)
            and (state.coverage.trade_saved, state.coverage.trade_expected,
                 state.coverage.mark_expected) ==
                (prior.coverage.trade_saved, prior.coverage.trade_expected,
                 prior.coverage.mark_expected)
            and state.updated_ms >= prior.updated_ms
            and state.last_slot_ms >= prior.last_slot_ms
            and state.not_before_ms >= prior.not_before_ms)
    return state


def effective_state(review, state):
    verify_state(review, state)
    # Only the exact original terminal state may transition once. A subsequent
    # mark failure, interruption or rate-limit halt is NEVER automatically reset.
    if sha256(state.encode()).hexdigest() == review.state_sha256:
        return replace(state, mode="ready", reason="batch_progress").validate()
    return state


def prove_trade_gaps(home, plan, actual, review):
    """All missing rows must be exactly the verified, still-absent ledger ranges.

    Caller holds the original history/owner locks and obtained actual via
    the ordinary read-only D558 snapshot, not from the receipt.
    """
    require(plan.digest == review.prior.plan_sha256
            and (actual.trade_saved, actual.trade_expected, actual.mark_expected) ==
                (review.prior.coverage.trade_saved,
                 review.prior.coverage.trade_expected, review.prior.coverage.mark_expected))
    ledger = TradeGapLedger(home, plan)
    summary = ledger.summary()
    require(summary["gap_ledger_sha256"] == review.ledger_sha256
            and summary["observed_deferred_rows_at_capture"] == review.missing
            and len(ledger.rows) > 0)
    # Ledger validation excludes overlaps/out-of-plan ranges. Matching the
    # total missing count plus proving every hole absent excludes other holes.
    for row in ledger.rows:
        require(not read_window(home, plan, row["symbol"], "5m",
                                row["start_ms"], row["end_ms"], allow_gaps=True))
    return summary
