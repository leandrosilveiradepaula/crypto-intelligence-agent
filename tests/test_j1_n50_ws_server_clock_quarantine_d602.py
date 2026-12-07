"""D602: clock rejects remain non-evidence; bounded N50-only continuity."""
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from crypto_intelligence_agent.bybit_closed_stream_cache import SQLiteOfflineClosedStreamJournal
from crypto_intelligence_agent.bybit_ws_supervisor import WSRunBudget, supervise_ws_research
from crypto_intelligence_agent.j1_n50_ws_temporal_quarantine import (
    classify_non_evidence_server_clock_frame, SERVER_CLOCK_AHEAD, SERVER_CLOCK_STALE,
)
from crypto_intelligence_agent.market_data import DataValidationError
from test_j1_n50_ws_hourly_attestation_d313 import MEMBERS, DECISION, candle, reviewed_scope
from test_j1_ws_supervisor import FakeClock, Session


class ServerClockQuarantineTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.journal = SQLiteOfflineClosedStreamJournal.create(Path(tmp.name) / "clock.sqlite")
        self.scope = reviewed_scope()
        self.time = FakeClock()

    def run_lease(self, frames, *, opt_in=True, callback=None):
        ack = {"op":"subscribe", "success":True, "ret_msg":"subscribe",
               "conn_id":"fixture", "req_id":"cia-ws-1"}
        session = Session(self.time, responses=[ack, *frames])
        with patch("socket.create_connection", side_effect=AssertionError("network forbidden")):
            result = supervise_ws_research(
                session_factory=lambda:session, scope=self.scope, journal=self.journal,
                budget=WSRunBudget(1, 150, 15), clock=self.time.clock,
                wall_ms=self.time.wall_ms, sleeper=self.time.sleep,
                allow_temporal_discard=True, allow_server_clock_discard=opt_in,
                on_confirmed_frame=callback,
            )
        self.assertTrue(session.closed)
        return result

    def ahead(self):
        msg = candle(MEMBERS[0])
        msg["ts"] = DECISION + 2500
        return msg, DECISION + 2000

    def audit_count(self):
        return self.journal.audit(scope=self.scope, decision_at_ms=DECISION,
                                  as_of_ms=DECISION+40000).persisted_rows

    def test_ahead_and_stale_then_real_fifty(self):
        ahead, at = self.ahead()
        stale = candle(MEMBERS[1], confirm=False)
        self.assertEqual(classify_non_evidence_server_clock_frame(
            ahead, scope=self.scope, received_at_ms=at), SERVER_CLOCK_AHEAD)
        self.assertEqual(classify_non_evidence_server_clock_frame(
            stale, scope=self.scope, received_at_ms=DECISION+32000), SERVER_CLOCK_STALE)
        valid = []
        for symbol in MEMBERS:
            row = candle(symbol)
            row["ts"] = DECISION+31000
            valid.append((row, DECISION+32000))
        r = self.run_lease([(ahead, at), (stale, DECISION+32000), *valid])
        self.assertEqual(r.status, "ws_budget_ended_research_only")
        self.assertEqual(r.closed_events_appended, 50)
        self.assertEqual(r.discarded_server_clock_ahead, 1)
        self.assertEqual(r.discarded_server_clock_stale, 1)
        self.assertEqual(r.open_updates, 0)
        self.assertEqual(r.sessions_attempted, 1)
        self.assertEqual(self.audit_count(), 50)
        self.assertFalse(r.sanitized_report()["orders_sent"])

    def test_default_remains_strict(self):
        r = self.run_lease([self.ahead()], opt_in=False)
        self.assertEqual(r.failure_category, "ws_server_clock_invalid")
        self.assertEqual(r.closed_events_appended, 0)
        self.assertEqual(r.discarded_server_clock_ahead, 0)
        self.assertEqual(self.audit_count(), 0)

    def test_fourth_clock_rejection_abstains_without_writing(self):
        r = self.run_lease([self.ahead()]*4 + [(candle(MEMBERS[0]), DECISION+2000)])
        self.assertEqual(r.status, "ws_fail_closed_abstain")
        self.assertEqual(r.failure_category, "ws_server_clock_discard_limit")
        self.assertEqual(r.discarded_server_clock_ahead, 3)
        self.assertEqual(r.closed_events_appended, 0)
        self.assertEqual(self.audit_count(), 0)

    def test_scope_or_corruption_or_large_skew_never_quarantined(self):
        msg, at = self.ahead()
        variants = []
        for key, value in (("confirm", 1), ("open", "bad"), ("high", "1"),
                           ("timestamp", DECISION+2501), ("interval", "5")):
            v = deepcopy(msg)
            v["data"][0][key] = value
            variants.append(v)
        for key, value in (("ts", at+1001), ("ts", at-120001), ("ts", 0),
                           ("topic", "kline.60.UNKNOWNUSDT"), ("data", [])):
            v = deepcopy(msg)
            v[key] = value
            variants.append(v)
        v = deepcopy(msg)
        v["data"].append(deepcopy(v["data"][0]))
        variants.append(v)
        for v in variants:
            self.assertIsNone(classify_non_evidence_server_clock_frame(
                v, scope=self.scope, received_at_ms=at))
        r = self.run_lease([(variants[0], at)])
        self.assertEqual(r.failure_category, "ws_server_clock_invalid")
        self.assertEqual(r.discarded_server_clock_ahead, 0)
        self.assertEqual(self.audit_count(), 0)

    def test_owner_discard_cannot_be_enabled_on_callback_stream(self):
        with self.assertRaises(DataValidationError):
            self.run_lease([self.ahead()], callback=lambda *args:None)


if __name__ == "__main__":
    unittest.main()
