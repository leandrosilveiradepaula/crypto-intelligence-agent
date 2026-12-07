"""D461: dynamic 50 x 24 REST closed candles -> immutable J2 research, no WS spoofs."""
from __future__ import annotations

from decimal import Decimal
import json
import os
from pathlib import Path
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from crypto_intelligence_agent.bybit_public_j1_transport import BoundedBybitPublicClient
from crypto_intelligence_agent.j2_rest_n50_history_d461 import (
    capture_rest_n50_24h, read_rest_n50_24h, research_rest_n50_24h,
    reopen_frozen_rest_n50_for_research,
)
from crypto_intelligence_agent.j2_observed_bybit_research import (
    evaluate_observed_bybit_research,
)
from crypto_intelligence_agent.j2_bybit_closed_research_bridge import (
    BybitClosedResearchSeries,
)
from crypto_intelligence_agent.market_data import DataGapError, DataValidationError
from test_j2_dynamic_public_n50_d451 import NOW, selected
from test_j2_j4_public_paper_cycle_d449 import SETTINGS

HOUR = 3_600_000
END = NOW // HOUR * HOUR


def historical_payload(symbol, start, end):
    bars = []
    for n in range((end - start) // HOUR - 1, -1, -1):
        opened = start + n * HOUR
        v = Decimal("100") + Decimal(n) / Decimal(10)
        bars.append([
            str(opened), format(v, "f"), format(v + 1, "f"),
            format(v - 1, "f"), format(v, "f"),
            "10", "1000",
        ])
    return {"retCode": 0, "result": {
        "category": "linear", "symbol": symbol, "list": bars,
    }}


@unittest.skipUnless(
    os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() != 0,
    "POSIX owner-only REST research",
)
class ImmutableRestN50Tests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="cia-d461-")
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.home.chmod(0o700)
        self.snapshot = selected(at=NOW)
        self.calls = []
        self.broken_symbol = None

        def transport(url, limit):
            self.calls.append(url)
            qs = parse_qs(urlsplit(url).query)
            symbol = qs["symbol"][0]
            start = int(qs["start"][0])
            end = int(qs["end"][0]) + 1
            data = historical_payload(symbol, start, end)
            if symbol == self.broken_symbol:
                data["result"]["list"].pop()
            return json.dumps(data, separators=(",", ":")).encode("ascii")

        self.client = BoundedBybitPublicClient(transport=transport)
        self.flags = dict(
            allow_public_network=True,
            confirm_personal_readonly_research=True,
            confirm_region_eligible=True,
            confirm_public_data_rights=True,
        )

    def capture(self, *, client=None, snapshot=None):
        return capture_rest_n50_24h(
            snapshot=snapshot or self.snapshot,
            private_j2_directory=self.home,
            client=client or self.client,
            wall_ms=lambda: NOW + 1500,
            **self.flags,
        )

    def test_d575_stop_between_pages_preserves_no_partial_capture(self):
        from crypto_intelligence_agent.j2_j4_paper_shutdown_d575 import PaperStopRequested
        with self.assertRaises(PaperStopRequested):
            capture_rest_n50_24h(
                snapshot=self.snapshot, private_j2_directory=self.home,
                client=self.client, wall_ms=lambda: NOW + 1500,
                history_hours=122, stop_requested=lambda: len(self.calls)>=1,
                **self.flags)
        self.assertEqual(len(self.calls),1)
        self.assertFalse(tuple(self.home.glob("*.json")))
        self.assertFalse(tuple(self.home.glob(".d461-staged-*")))

    def test_complete_1200_closed_immutable_rest_research_and_replay(self):
        with patch("socket.create_connection",
                   side_effect=AssertionError("offline transport should not network")):
            history = self.capture()
        self.assertEqual(len(self.calls), 50)
        self.assertEqual(history.sanitized_report()["validated_closed_candles"], 1200)
        self.assertEqual(history.sanitized_report()["websocket_confirmed_candles"], 0)
        self.assertTrue(history.snapshot_file.exists())
        self.assertEqual(history.snapshot_file.stat().st_mode & 0o777, 0o600)
        self.assertEqual(history.source_mode, "injected_offline_protocol_replay")
        self.assertFalse(tuple(self.home.glob("*.sqlite")))
        reopened = read_rest_n50_24h(
            snapshot=self.snapshot, private_j2_directory=self.home,
            window_end_ms=END,
        )
        self.assertEqual(history, reopened)
        # The original frozen REST history must remain usable after the
        # ticker cohort/membership/clock moves; research reads no new GETs.
        frozen = reopen_frozen_rest_n50_for_research(
            private_j2_directory=self.home,
            filename=history.snapshot_file.name,
        )
        self.assertEqual(frozen, history)
        self.assertEqual(len(self.calls), 50)
        report = research_rest_n50_24h(history=history,
                                       config=SETTINGS.research)
        self.assertEqual(report["closed_candles_analyzed"], 1200)
        self.assertEqual(report["members_analyzed"], 50)
        self.assertEqual(len(report["rows"]), 50)
        self.assertEqual(report["total_quote_turnover_usdt"], "1200000")
        self.assertFalse(report["approved_for_signals"])
        self.assertFalse(report["orders_sent"])
        self.assertTrue(all(row["provenance"].startswith("public_rest")
                            for row in report["rows"]))
        self.assertFalse(tuple(self.home.glob("paper-*.sqlite")))

    def test_d503_ema60_history_uses_same_50_gets_and_separate_immutable_archive(self):
        from crypto_intelligence_agent.synthetic_entry_hypotheses import CompressionBreakoutConfig
        from crypto_intelligence_agent.synthetic_feature_engine import FeatureConfig
        from decimal import Decimal
        extended = capture_rest_n50_24h(
            snapshot=self.snapshot, private_j2_directory=self.home,
            client=self.client, wall_ms=lambda: NOW + 1500,
            history_hours=62, **self.flags,
        )
        self.assertEqual(extended.history_hours, 62)
        self.assertEqual(extended.sanitized_report()["validated_closed_candles"], 3100)
        self.assertEqual(len(self.calls), 50)
        self.assertIn("-w62.json", extended.snapshot_file.name)
        opened = read_rest_n50_24h(
            snapshot=self.snapshot, private_j2_directory=self.home,
            window_end_ms=END, history_hours=62,
        )
        self.assertEqual(extended, opened)
        again = reopen_frozen_rest_n50_for_research(
            private_j2_directory=self.home,
            filename=extended.snapshot_file.name,
        )
        self.assertEqual(again, extended)
        cfg = CompressionBreakoutConfig(
            FeatureConfig(2, 2, 2, 2), 2, 2,
            Decimal("1"), Decimal("1"), entry_mode="ema_cross",
            ema_cross_periods=(10, 30, 60),
        )
        study = research_rest_n50_24h(history=extended, config=cfg)
        self.assertEqual(study["closed_candles_analyzed"], 3100)
        self.assertEqual(len(self.calls), 50)
        self.assertFalse(study["approved_for_signals"])
        for invalid in (True, 23, 123):
            with self.subTest(invalid=invalid), self.assertRaises(DataValidationError):
                capture_rest_n50_24h(
                    snapshot=self.snapshot, private_j2_directory=self.home,
                    client=self.client, wall_ms=lambda: NOW + 1500,
                    history_hours=invalid, **self.flags,
                )

    def test_d516_full_122_hour_history_pages_without_changing_j1_transport(self):
        result = capture_rest_n50_24h(
            snapshot=self.snapshot, private_j2_directory=self.home,
            client=self.client, wall_ms=lambda: NOW + 1500,
            history_hours=122, **self.flags,
        )
        self.assertEqual(result.history_hours, 122)
        self.assertEqual(len(self.calls), 100)
        self.assertEqual(result.sanitized_report()["validated_closed_candles"], 6100)
        limits = [int(parse_qs(urlsplit(u).query)["limit"][0]) for u in self.calls]
        self.assertEqual(limits, [72, 50] * 50)
        for _, bars in result.series:
            self.assertEqual(bars[0].open_time_ms, END-122*HOUR)
            self.assertEqual(bars[-1].close_time_ms, END-1)
            self.assertTrue(all(b.open_time_ms-a.open_time_ms == HOUR
                                for a,b in zip(bars,bars[1:])))
        self.assertEqual(reopen_frozen_rest_n50_for_research(
            private_j2_directory=self.home, filename=result.snapshot_file.name), result)

    def test_hourly_worker_reuses_same_frozen_1200_candles_after_new_n50_clock(self):
        initial = self.capture()
        first_calls = len(self.calls)
        from test_j2_dynamic_public_n50_d451 import selected
        refreshed = selected(
            received=(NOW+9500,NOW+9700),
            at=NOW+10_000,
        )
        self.assertEqual(refreshed.fingerprint_sha256,
                         self.snapshot.fingerprint_sha256)
        from crypto_intelligence_agent.j2_rest_n50_history_d461 import (
            capture_rest_n50_24h,
        )
        reused = capture_rest_n50_24h(
            snapshot=refreshed,private_j2_directory=self.home,
            client=self.client,wall_ms=lambda:NOW+10_050,**self.flags,
        )
        self.assertEqual(reused.digest_sha256,initial.digest_sha256)
        self.assertEqual(reused.snapshot_file,initial.snapshot_file)
        self.assertEqual(reused.captured_at_ms,initial.captured_at_ms)
        self.assertEqual(len(self.calls),first_calls)
        self.assertEqual(len(tuple(self.home.glob("rest-history-d461-*.json"))),1)

    def test_d608_rate_limit_resumes_only_missing_symbols_without_retry(self):
        from crypto_intelligence_agent.bybit_public_j1_transport import J1BybitCaptureError
        original = self.client.transport
        attempts = []
        def limited(url, limit):
            attempts.append(url)
            if len(attempts) == 13:
                return b'{"retCode":10006,"retMsg":"rate limited"}'
            return original(url, limit)
        with self.assertRaisesRegex(J1BybitCaptureError,"provider_rate_limit_no_retry"):
            capture_rest_n50_24h(
                snapshot=self.snapshot,private_j2_directory=self.home,
                client=BoundedBybitPublicClient(transport=limited),
                wall_ms=lambda:NOW+1500,resume_rate_limited_warmup=True,**self.flags)
        self.assertEqual(len(attempts),13)
        self.assertFalse(list(self.home.glob("rest-history-d461-*.json")))
        checkpoint=self.home/"rest-warmup-d608-rate-limit.json"
        self.assertEqual(checkpoint.stat().st_mode & 0o777,0o600)
        before=checkpoint.read_bytes()
        records=json.loads(before)["payload"]["records"]
        self.assertEqual(len(records),12)
        self.assertTrue(all(x["completed_at_ms"]==NOW+1500 for x in records.values()))
        refreshed=selected(received=(NOW+9500,NOW+9700),at=NOW+10000)
        self.assertEqual(refreshed.fingerprint_sha256,self.snapshot.fingerprint_sha256)
        remaining=[]
        def resumed(url,limit):
            remaining.append(url)
            return original(url,limit)
        result=capture_rest_n50_24h(
            snapshot=refreshed,private_j2_directory=self.home,
            client=BoundedBybitPublicClient(transport=resumed),
            wall_ms=lambda:NOW+10050,resume_rate_limited_warmup=True,**self.flags)
        self.assertEqual(len(remaining),38)
        self.assertTrue(set(remaining).isdisjoint(attempts[:12]))
        self.assertEqual(result.sanitized_report()["validated_closed_candles"],1200)
        self.assertEqual(result.captured_at_ms,NOW+10050)
        self.assertEqual(checkpoint.read_bytes(),before)
        self.assertEqual(reopen_frozen_rest_n50_for_research(
            private_j2_directory=self.home,filename=result.snapshot_file.name),result)

    def test_d608_checkpoint_tamper_and_other_window_cannot_supply_rows(self):
        from crypto_intelligence_agent.bybit_public_j1_transport import J1BybitCaptureError
        original=self.client.transport
        attempts=[]
        def limited(url,limit):
            attempts.append(url)
            if len(attempts)==3:
                return b'{"retCode":10006,"retMsg":"rate limited"}'
            return original(url,limit)
        with self.assertRaises(J1BybitCaptureError):
            capture_rest_n50_24h(snapshot=self.snapshot,private_j2_directory=self.home,
                client=BoundedBybitPublicClient(transport=limited),
                wall_ms=lambda:NOW+1500,resume_rate_limited_warmup=True,**self.flags)
        cp=self.home/"rest-warmup-d608-rate-limit.json"
        raw=cp.read_bytes()
        cp.write_bytes(raw.replace(b'"schema":',b'"schema_bad":'))
        prior=len(self.calls)
        with self.assertRaises(DataGapError):
            capture_rest_n50_24h(snapshot=self.snapshot,private_j2_directory=self.home,
                client=self.client,wall_ms=lambda:NOW+1500,
                resume_rate_limited_warmup=True,**self.flags)
        self.assertEqual(len(self.calls),prior)
        cp.write_bytes(raw)
        from test_j2_dynamic_public_n50_d451 import scenario
        pages,ticks=scenario()
        for response in (*pages,ticks):
            response["time"]+=HOUR
        later=selected(pages=pages,ticks=ticks,
                       received=(NOW+HOUR-300,NOW+HOUR-200),at=NOW+HOUR)
        self.assertEqual(later.fingerprint_sha256,self.snapshot.fingerprint_sha256)
        result=capture_rest_n50_24h(snapshot=later,private_j2_directory=self.home,
            client=self.client,wall_ms=lambda:NOW+HOUR+1500,
            resume_rate_limited_warmup=True,**self.flags)
        self.assertEqual(len(self.calls)-prior,50)
        self.assertEqual(result.window_end_ms,END+HOUR)

    def test_malformed_symbol_fails_all_or_none_without_snapshot(self):
        self.broken_symbol = "ALT25USDT"
        with self.assertRaises(DataGapError):
            self.capture()
        self.assertEqual(list(self.home.iterdir()), [])

    def test_frozen_replay_is_not_a_fresh_ws_or_auto2_signal(self):
        history = self.capture()
        replayed = reopen_frozen_rest_n50_for_research(
            private_j2_directory=self.home,
            filename=history.snapshot_file.name,
        )
        scan = research_rest_n50_24h(
            history=replayed, config=SETTINGS.research,
        )
        self.assertEqual(scan["closed_candles_analyzed"], 1200)
        self.assertEqual(scan["websocket_confirmed_candles"], 0)
        self.assertFalse(scan["approved_for_signals"])
        with self.assertRaises(DataValidationError):
            reopen_frozen_rest_n50_for_research(
                private_j2_directory=self.home,
                filename="../" + history.snapshot_file.name,
            )

    def test_tamper_and_duplicate_json_fail_without_refetch(self):
        history = self.capture()
        prior = len(self.calls)
        history.snapshot_file.write_text('{"schema":"broken"}')
        history.snapshot_file.chmod(0o600)
        with self.assertRaises(DataGapError):
            read_rest_n50_24h(
                snapshot=self.snapshot, private_j2_directory=self.home,
                window_end_ms=END,
            )
        with self.assertRaises(DataGapError):
            self.capture()
        self.assertEqual(len(self.calls), prior)

    def test_explicit_rest_research_does_not_admit_rest_candles_into_ws_only(self):
        history = self.capture()
        rows = dict(history.series)
        self.assertEqual(rows["BTCUSDT"][-1].quality,
                         "bybit_public_rest_historical_closed_unverified")
        fake_from_rest = BybitClosedResearchSeries(
            rows["BTCUSDT"], history.digest_sha256, history.scope_sha256,
            "research_only_public_closed_series",
        )
        # D447 invokes the D435 default, never the explicit REST history
        # flag. Rejecting this prevents retroactive REST from becoming WS.
        with self.assertRaises(DataValidationError):
            evaluate_observed_bybit_research(
                fake_from_rest, config=SETTINGS.research,
                decision_at_ms=END,
            )
        expected = evaluate_observed_bybit_research(
            fake_from_rest, config=SETTINGS.research,
            decision_at_ms=END, allow_rest_historical_research=True,
        )
        self.assertEqual(expected.evaluated_candle_count, 24)
        self.assertFalse(expected.approved_for_signals)

    def test_denied_auth_does_not_issue_even_one_request(self):
        with self.assertRaises(DataValidationError):
            capture_rest_n50_24h(
                snapshot=self.snapshot,
                private_j2_directory=self.home,
                client=self.client, wall_ms=lambda: NOW+1500,
                allow_public_network=True,
                confirm_personal_readonly_research=True,
                confirm_region_eligible=True,
            )
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
