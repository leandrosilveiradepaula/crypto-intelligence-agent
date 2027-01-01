import unittest
import os
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import parse_qs, urlsplit

from crypto_intelligence_agent.bybit_public_j1_transport import kline_url
from crypto_intelligence_agent.j1_rank_resume import HOUR_MS, ResumeClient, capture_with_resume
from crypto_intelligence_agent.market_data import DataValidationError


class Provider:
    def __init__(self):
        self.calls = []
        self.requests_attempted = 0
        self.last_provider_retcode = None

    def get(self, url):
        self.calls.append(url)
        self.requests_attempted += 1
        return b"observed", {"source": "observed"}


class RankResumeTests(unittest.TestCase):
    def setUp(self):
        self.hour = 1_800_000_000_000 // HOUR_MS * HOUR_MS
        self.now = self.hour + 100_000
        self.provider = Provider()
        self.client = ResumeClient(self.provider, decision_ms=self.hour,
                                   clock_ms=lambda: self.now)
        self.url = kline_url("BTCUSDT", self.hour-24*HOUR_MS, self.hour)

    def test_only_validated_candles_are_reused_catalog_is_always_fetched(self):
        with patch("scripts.run_j1_auto_closed24h_rank_once._rank_closed_page") as validate:
            self.client.get(self.url)
            self.client.get(self.url)
        self.assertEqual(self.provider.calls, [self.url])
        validate.assert_called_once()
        self.assertEqual(self.client.remaining_klines(("BTCUSDT", "ETHUSDT"), self.hour), 1)
        catalog = "https://api.bybit.com/v5/market/instruments-info?category=linear&limit=1000"
        self.client.get(catalog)
        self.client.get(catalog)
        self.assertEqual(self.provider.calls.count(catalog), 2)

    def test_invalid_candle_never_cached(self):
        with patch("scripts.run_j1_auto_closed24h_rank_once._rank_closed_page", side_effect=DataValidationError("bad")):
            with self.assertRaises(DataValidationError):
                self.client.get(self.url)
            with self.assertRaises(DataValidationError):
                self.client.get(self.url)
        self.assertEqual(self.provider.calls, [self.url, self.url])

    def test_hour_change_aborts_without_network(self):
        self.now = self.hour + HOUR_MS
        with self.assertRaises(DataValidationError):
            self.client.get(self.url)
        self.assertEqual(self.provider.calls, [])

    def test_rate_limit_retries_bounded_and_other_errors_stop(self):
        seen = []
        responses = iter([
            {"status":"abstain", "rank_diagnostic_code":"provider_rate_limit_no_retry"},
            {"status":"sealed_current_auto_rank_research_scope_only"},
        ])
        def capture(**kw):
            seen.append(kw["client"])
            return next(responses)
        with patch("scripts.run_j1_current_ranked_epoch_once.capture_and_seal_current_rank_once", side_effect=capture):
            result = capture_with_resume(scope_directory=None, allow_public_network=True,
                confirm_region_and_personal_research=True, allow_private_manifest_write=True,
                clock_ms=lambda:self.now, recovery_extended_window=True,
                owner_ok=True, client=self.provider, sleeper=lambda seconds:seen.append(seconds))
        self.assertEqual(result["rate_limit_retries"], 1)
        self.assertIs(seen[0], seen[2])
        self.assertEqual(seen[1], 60)

    def test_other_failure_never_retried(self):
        with patch("scripts.run_j1_current_ranked_epoch_once.capture_and_seal_current_rank_once",
                   return_value={"status":"abstain", "rank_diagnostic_code":"provider_region_restriction"}) as capture:
            out = capture_with_resume(scope_directory=None, allow_public_network=True,
                confirm_region_and_personal_research=True, allow_private_manifest_write=True,
                clock_ms=lambda:self.now, recovery_extended_window=True,
                owner_ok=True, client=self.provider, sleeper=lambda _:self.fail("unexpected retry"))
        self.assertEqual(out["rate_limit_retries"], 0)
        capture.assert_called_once()

    def test_repeated_rate_limit_stops_after_two_retries(self):
        with patch("scripts.run_j1_current_ranked_epoch_once.capture_and_seal_current_rank_once",
                   return_value={"status":"abstain", "rank_diagnostic_code":"provider_rate_limit_no_retry"}) as capture:
            pauses = []
            out = capture_with_resume(scope_directory=None, allow_public_network=True,
                confirm_region_and_personal_research=True, allow_private_manifest_write=True,
                clock_ms=lambda:self.now, recovery_extended_window=True,
                owner_ok=True, client=self.provider, sleeper=pauses.append)
        self.assertEqual(out["rate_limit_retries"], 2)
        self.assertEqual(capture.call_count, 3)
        self.assertEqual(pauses, [60, 60])

    def test_provider_reset_extends_cooldown(self):
        self.provider.last_provider_quota = type("Quota", (), {"reset_header_delta_ms": 125_001})()
        with patch("scripts.run_j1_current_ranked_epoch_once.capture_and_seal_current_rank_once",
                   side_effect=[{"status":"abstain", "rank_diagnostic_code":"provider_rate_limit_no_retry"},
                                {"status":"sealed_current_auto_rank_research_scope_only"}]):
            pauses = []
            capture_with_resume(scope_directory=None, allow_public_network=True,
                confirm_region_and_personal_research=True, allow_private_manifest_write=True,
                clock_ms=lambda:self.now, recovery_extended_window=True,
                owner_ok=True, client=self.provider, sleeper=pauses.append)
        self.assertEqual(pauses, [126])

    def test_rotation_disallows_resume_without_reviewed_successor(self):
        from scripts.rotate_j1_n50_ws_epoch_once import rotate_n50_ws_owner_epoch_once
        out = rotate_n50_ws_owner_epoch_once(state_directory=Path('/tmp/never'),
            epoch_root=Path('/tmp/never-root'), allow_private_rotation=True,
            allow_public_network=True, confirm_region_and_personal_research=True,
            allow_private_manifest_write=True, allow_private_ws_cache_write=True,
            reviewed_recovery_claim_sha256="a"*64,
            resume_rate_limited_rank=True)
        self.assertEqual(out["status"], "n50_ws_rank_resume_optin_required")
        self.assertEqual(out["rank_network_requests"], 0)

    def test_normal_rotation_stops_retrying_at_its_original_deadline(self):
        self.now = self.hour + 850_000
        with patch("scripts.run_j1_current_ranked_epoch_once.capture_and_seal_current_rank_once",
                   return_value={"status":"abstain", "rank_diagnostic_code":"provider_rate_limit_no_retry"}) as capture:
            out = capture_with_resume(scope_directory=None, allow_public_network=True,
                confirm_region_and_personal_research=True, allow_private_manifest_write=True,
                clock_ms=lambda:self.now, recovery_extended_window=False,
                owner_ok=True, client=self.provider, sleeper=lambda _:self.fail("deadline exceeded"))
        self.assertEqual(out["rate_limit_retries"], 0)
        capture.assert_called_once()

    @unittest.skipUnless(os.name == "posix", "private owner manifests require POSIX")
    def test_full_rank_resumes_after_one_provider_limit(self):
        from test_j1_auto_current_closed24h_once import FakeClient, BASE, NOW
        from crypto_intelligence_agent.bybit_public_j1_transport import J1BybitCaptureError
        from crypto_intelligence_agent.j1_auto_research_epoch import FILE_NAME

        now = [NOW]
        class LimitedOnce(FakeClient):
            def __init__(self):
                super().__init__(clock=lambda: now[0])
                self.failed = False
                self.kline_symbols = []
                self.last_provider_retcode = None
            def get(self, url):
                if urlsplit(url).path == "/v5/market/kline":
                    symbol = parse_qs(urlsplit(url).query)["symbol"][0]
                    self.kline_symbols.append(symbol)
                    if len(self.kline_symbols) == 12 and not self.failed:
                        self.failed = True
                        self.requests_attempted += 1
                        self.last_provider_retcode = 10006
                        raise J1BybitCaptureError("provider_rate_limit_no_retry")
                return super().get(url)
        for extended in (False, True):
            with self.subTest(extended=extended), TemporaryDirectory() as tmp:
                now[0] = NOW
                provider = LimitedOnce()
                result = capture_with_resume(scope_directory=Path(tmp),
                    allow_public_network=True, confirm_region_and_personal_research=True,
                    allow_private_manifest_write=True, recovery_extended_window=extended,
                    owner_ok=True, client=provider, clock_ms=lambda:now[0],
                    sleeper=lambda seconds:now.__setitem__(0, now[0]+seconds*1000))
                self.assertEqual(result["status"], "sealed_current_auto_rank_research_scope_only", result)
                self.assertTrue((Path(tmp)/FILE_NAME).is_file())
                self.assertEqual(result["rate_limit_retries"], 1)
                self.assertEqual(result["reused_validated_klines"], 11)
                self.assertEqual(len(provider.kline_symbols), 51)
                self.assertEqual(len(set(provider.kline_symbols)), 50)
                self.assertEqual(provider.catalog_calls, 3)

    @unittest.skipUnless(os.name == "posix", "private owner manifests require POSIX")
    def test_catalog_drift_after_resume_does_not_seal(self):
        from test_j1_auto_current_closed24h_once import FakeClient, NOW
        from crypto_intelligence_agent.bybit_public_j1_transport import J1BybitCaptureError
        from crypto_intelligence_agent.j1_auto_research_epoch import FILE_NAME
        now = [NOW]
        class DriftAfterLimit(FakeClient):
            def __init__(self):
                super().__init__(clock=lambda:now[0])
                self.failed = False
                self.last_provider_retcode = None
            def get(self, url):
                if urlsplit(url).path == "/v5/market/kline" and not self.failed:
                    self.failed = True
                    self.requests_attempted += 1
                    self.last_provider_retcode = 10006
                    raise J1BybitCaptureError("provider_rate_limit_no_retry")
                if self.catalog_calls >= 2:
                    self.changed = True
                return super().get(url)
        with TemporaryDirectory() as tmp:
            result = capture_with_resume(scope_directory=Path(tmp), allow_public_network=True,
                confirm_region_and_personal_research=True, allow_private_manifest_write=True,
                recovery_extended_window=True, owner_ok=True, client=DriftAfterLimit(),
                clock_ms=lambda:now[0], sleeper=lambda s:now.__setitem__(0,now[0]+s*1000))
            self.assertEqual(result["status"], "abstain")
            self.assertFalse((Path(tmp)/FILE_NAME).exists())
