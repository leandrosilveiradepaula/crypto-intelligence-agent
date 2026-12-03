"""D592 regression: progress on independent mark without declaring trade complete."""
from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from crypto_intelligence_agent.j3_independent_mark_d592 import (
    make_review, decode_review, effective_state, prove_trade_gaps, verify_state,
)
from crypto_intelligence_agent.j3_local_supervisor_d558 import (
    Coverage, initial_state, halt, claim, settle, next_action, decode_state, rest_allowed,
)
from crypto_intelligence_agent.market_data import DataValidationError

START = 500_000 * 3_600_000 + 18 * 60_000
COVERAGE = Coverage(908, 1000, 0, 1000)
LEDGER = "d" * 64


def terminal():
    state = initial_state("a"*64, "b"*64, COVERAGE, START-300_001, 0)
    return halt(state, START-1, "no_progress", block_rest=False)


def review(state=None):
    state = terminal() if state is None else state
    return make_review(state, expected_state_sha256=sha256(state.encode()).hexdigest(),
                       expected_ledger_sha256=LEDGER)


class IndependentMarkTests(unittest.TestCase):
    def test_reviewed_mark_without_trade_completion(self):
        prior = terminal()
        permit = decode_review(review(prior).encode())
        self.assertEqual(next_action(prior, START), "halted")
        ready = effective_state(permit, prior)
        self.assertEqual(next_action(ready, START, mark_after_trade_gaps=True), "mark-5m")
        pending = claim(ready, START, mark_after_trade_gaps=True)
        self.assertFalse(rest_allowed(pending, START))
        with self.assertRaises(DataValidationError):
            settle(pending, replace(COVERAGE, trade_saved=909), START+1,
                   outcome="ok", gets=1, mark_after_trade_gaps=True)
        finished = settle(pending, replace(COVERAGE, mark_saved=1000), START+1,
                          outcome="ok", gets=1, mark_after_trade_gaps=True)
        self.assertEqual(finished.coverage.trade_saved, 908)
        self.assertEqual(finished.dataset, "trade-5m")  # Original completeness contract.
        self.assertEqual(decode_state(finished.encode()), finished)
        self.assertEqual(next_action(finished, START+300_001,
                                     mark_after_trade_gaps=True), "preflight")
        with self.assertRaises(DataValidationError):
            replace(finished, mode="complete").validate()

    def test_no_retry_after_mark_failure_or_rate_limit(self):
        p = review()
        pending = claim(effective_state(p, p.prior), START, mark_after_trade_gaps=True)
        for outcome, gets in (("ok", 0), ("rate_limit", 1)):
            stopped = settle(pending, COVERAGE, START+1, outcome=outcome, gets=gets,
                             mark_after_trade_gaps=True)
            self.assertEqual(effective_state(p, stopped), stopped)
            self.assertEqual(next_action(stopped, START+86_400_002,
                                         mark_after_trade_gaps=True), "halted")
        self.assertEqual(next_action(pending, START+1, mark_after_trade_gaps=True), "interrupted")

    def test_only_exact_terminal_can_be_reviewed(self):
        for bad in (replace(terminal(), reason="unclassified_failure"),
                    replace(terminal(), reason="rate_limit_no_progress"),
                    replace(terminal(), block_rest=True),
                    replace(terminal(), coverage=replace(COVERAGE, mark_saved=1))):
            with self.assertRaises(DataValidationError):
                review(bad)
        with self.assertRaises(DataValidationError):
            decode_review(review().encode()+b"\n")
        with self.assertRaises(DataValidationError):
            decode_review(review().encode().replace(b'"missing_trade_rows":92', b'"missing_trade_rows":91'))
        with self.assertRaises(DataValidationError):
            verify_state(review(), replace(terminal(), permit_sha256="c"*64))
        with self.assertRaises(DataValidationError):
            verify_state(review(), replace(terminal(), coverage=replace(COVERAGE,trade_saved=909)))

    def test_proof_requires_every_gap_absent_and_exact_count_and_digest(self):
        p = review()
        plan = SimpleNamespace(digest=p.prior.plan_sha256)
        ledger = SimpleNamespace(rows=[dict(symbol="BTCUSDT", start_ms=300000, end_ms=600000)],
                                 summary=lambda: {"gap_ledger_sha256":LEDGER,
                                                  "observed_deferred_rows_at_capture":92})
        with patch("crypto_intelligence_agent.j3_independent_mark_d592.TradeGapLedger",
                   return_value=ledger), patch(
                   "crypto_intelligence_agent.j3_independent_mark_d592.read_window", return_value=()) as read:
            self.assertEqual(prove_trade_gaps(None, plan, COVERAGE, p)["gap_ledger_sha256"], LEDGER)
            read.assert_called_once()
            read.return_value = (object(),)
            with self.assertRaises(DataValidationError):
                prove_trade_gaps(None, plan, COVERAGE, p)
            read.return_value = ()
            ledger.summary = lambda: {"gap_ledger_sha256":LEDGER,
                                      "observed_deferred_rows_at_capture":91}
            with self.assertRaises(DataValidationError):
                prove_trade_gaps(None, plan, COVERAGE, p)
            ledger.summary = lambda: {"gap_ledger_sha256":"e"*64,
                                      "observed_deferred_rows_at_capture":92}
            with self.assertRaises(DataValidationError):
                prove_trade_gaps(None, plan, COVERAGE, p)


if __name__ == "__main__":
    unittest.main()
