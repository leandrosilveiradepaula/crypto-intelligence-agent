"""D595: real evidence remains distinct from coverage, never a generic waiver."""
from types import SimpleNamespace
from unittest.mock import patch
import unittest

from crypto_intelligence_agent.j3_reviewed_development_gaps_d595 import (
    read_evidence, verified_development_gaps, reviewed_readiness, READY, DAY, FIVE,
)
from crypto_intelligence_agent.market_data import DataValidationError
from scripts.run_j3_post_collection_d560 import acquisition_eligible, orchestrate
from test_j3_mark_campaign_d547 import mark
from test_j3_post_collection_d560 import Fake

MOD = "crypto_intelligence_agent.j3_reviewed_development_gaps_d595"


def inputs():
    evidence, digest = read_evidence()
    cutoff = 1795564800000  # overridden from exact annual start below
    # MON begins at the original 365d cutoff boundary.
    mon = next(x for x in evidence["ranges"] if x["symbol"] == "MONUSDT")
    cutoff = mon["start_ms"] + 365*DAY
    members = tuple((x["symbol"], x["start_ms"]-1) for x in evidence["ranges"])
    plan = SimpleNamespace(digest=evidence["plan_sha256"], cutoff_ms=cutoff,
                           source_mode="public_rest_observed_unverified", members=members)
    ledger = SimpleNamespace(rows=[dict(x) for x in evidence["ranges"]],
                             summary=lambda: {
                                 "gap_ledger_sha256": evidence["gap_ledger_sha256"],
                                 "observed_deferred_rows_at_capture": 92})
    return evidence, plan, ledger


class ReviewedGapTests(unittest.TestCase):
    def setUp(self):
        self.e, self.plan, self.ledger = inputs()
        self.trade = {"dataset":"trade-5m","requested_days":365,"public_gets":0,
                      "saved_candles":self.e["trade_saved"],
                      "expected_candles":self.e["trade_expected"],"missing_candles":92}
        self.mark = {**mark(3,0,0,300), "plan_sha256":self.plan.digest}
        self.funding = {"schema_version":"d536-derivatives-coverage-v1","dataset":"funding",
                        "requested_days":365,"plan_sha256":self.plan.digest,"public_gets":0,
                        "funding_calendar_verified":False,"planned_windows":2,
                        "query_complete_windows":2,"status":"query_coverage_complete"}

    def read(self, home, plan, symbol, interval, a, b, *, allow_gaps=False):
        return () if allow_gaps else (SimpleNamespace(open_time_ms=a),)

    def readiness(self, **kw):
        return reviewed_readiness(**{"home":None, "plan":self.plan, "trade":self.trade,
                                    "mark":self.mark, "funding":self.funding, **kw})

    def test_actual_reviewed_receipt_and_original_denominator(self):
        with patch(MOD+".TradeGapLedger", return_value=self.ledger), \
             patch(MOD+".read_window", side_effect=self.read) as read:
            result=self.readiness()
            self.assertEqual(result["status"],READY)
            self.assertEqual(result["trade_saved"],5245706)
            self.assertEqual(result["trade_expected"],5245798)
            proof=result["reviewed_trade_gap_evidence"]
            self.assertEqual(proof["reviewed_development_missing_rows"],92)
            self.assertFalse(proof["canonical_trade_coverage_complete"])
            self.assertFalse(proof["archive_completeness_verified"])
            self.assertFalse(proof["synthetic_candles"])
            self.assertEqual(read.call_count,4)
            self.assertFalse(result["liquidation_verified"])
            self.assertFalse(result["oos_verified"])

    def test_all_other_coverage_still_required(self):
        with patch(MOD+".TradeGapLedger",return_value=self.ledger), \
             patch(MOD+".read_window",side_effect=self.read), \
             patch("crypto_intelligence_agent.j3_derivatives_history_d536.verified_preperiod_mark_gaps",return_value=None):
            for m in (mark(2,1,0,200),mark(2,0,1,250),
                      {**mark(2,1,0,200),"deferred_mark_windows":1,
                       "deferred_mark_observed_rows":80,"deferred_mark_missing_rows":20}):
                self.assertEqual(self.readiness(mark={**m,"plan_sha256":self.plan.digest})["status"],
                                 "incomplete")
            self.assertEqual(self.readiness(funding={**self.funding,"query_complete_windows":1,
                                                     "status":"query_coverage_partial"})["status"],
                             "incomplete")
            with self.assertRaises(DataValidationError):
                self.readiness(trade={**self.trade,"saved_candles":self.trade["saved_candles"]-1,
                                      "missing_candles":93})

    def test_unknown_plan_cannot_inherit_review(self):
        other=SimpleNamespace(digest="a"*64)
        with patch(MOD+".TradeGapLedger",side_effect=AssertionError("NO LEDGER")):
            self.assertEqual(self.readiness(plan=other,mark={**self.mark,"plan_sha256":other.digest},
                funding={**self.funding,"plan_sha256":other.digest})["status"],"incomplete")

    def test_reject_new_rows_internal_gap_or_changed_digest(self):
        with patch(MOD+".TradeGapLedger",return_value=self.ledger), \
             patch(MOD+".read_window",return_value=(object(),)):
            with self.assertRaises(DataValidationError):
                verified_development_gaps(None,self.plan)
        with patch(MOD+".TradeGapLedger",return_value=self.ledger), \
             patch(MOD+".read_window",side_effect=self.read):
            self.plan.members=tuple((s,t-FIVE) for s,t in self.plan.members)
            with self.assertRaises(DataValidationError):
                verified_development_gaps(None,self.plan)
            self.ledger.summary=lambda:{"gap_ledger_sha256":"a"*64,
                                        "observed_deferred_rows_at_capture":92}
            with self.assertRaises(DataValidationError):
                verified_development_gaps(None,self.plan)

    def test_post_collection_only_exact_terminal_can_use_review(self):
        io=Fake("halted")
        io.s=SimpleNamespace(mode="halted",reason="preflight_incomplete",
                             dataset="trade-5m",block_rest=False,plan_sha256=self.plan.digest,
                             coverage=SimpleNamespace(mark_gaps=0,mark_saved=300,mark_expected=300))
        io.reviewed_history_ready=lambda state:False
        self.assertEqual(orchestrate(io)["status"],"waiting_for_history")
        self.assertEqual(io.calls,[])
        io.reviewed_history_ready=lambda state:True
        self.assertTrue(acquisition_eligible(io,io.s))
        result=orchestrate(io)
        self.assertEqual(result["status"],"frozen_register_digest_before_validation")
        self.assertNotIn("validation",io.calls)
        self.assertNotIn("holdout",io.calls)
        for reason in ("no_progress","unclassified_failure","rate_limit_no_progress"):
            io.s.reason=reason
            self.assertFalse(acquisition_eligible(io,io.s))
        io.s.reason="preflight_incomplete"
        io.s.coverage.mark_saved=299
        self.assertFalse(acquisition_eligible(io,io.s))


if __name__=="__main__":
    unittest.main()
