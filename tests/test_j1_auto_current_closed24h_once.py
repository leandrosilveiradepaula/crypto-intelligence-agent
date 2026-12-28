"""D286: fake Bybit-only full-current closed24h research rank, zero network/IO."""
from __future__ import annotations

import json
from urllib.parse import parse_qs, urlsplit
import unittest
from unittest.mock import patch

from crypto_intelligence_agent.bybit_public_j1_transport import (
    J1BybitCaptureError,
)
from scripts.run_j1_auto_closed24h_rank_once import (
    HOUR_MS, research_current_closed24h_once,
)

BASE = (1_800_000_000_000 // HOUR_MS) * HOUR_MS
NOW = BASE + 70_000
SYMS = tuple("TOK" + str(n) + "USDT" for n in range(50))


def instrument(sym):
    return dict(
        symbol=sym, baseCoin=sym[:-4], quoteCoin="USDT",
        settleCoin="USDT", contractType="LinearPerpetual",
        status="Trading", deliveryTime="0", isPreListing=False,
        preListingInfo=None, marketRegion="", underlyingTicker="",
        symbolType="", tags=[], fullName="",
    )


class FakeClient:
    def __init__(self, *, symbols=SYMS, changed=False, short=False,
                 fail_symbol=None, clock=lambda: NOW):
        self.symbols = tuple(symbols)
        self.changed = changed
        self.short = short
        self.fail_symbol = fail_symbol
        self.clock = clock
        self.requests_attempted = 0
        self.catalog_calls = 0
        self.klines = 0

    def get(self, url):
        self.requests_attempted += 1
        parts = urlsplit(url)
        q = parse_qs(parts.query)
        if parts.path == "/v5/market/instruments-info":
            self.catalog_calls += 1
            symbols = list(self.symbols)
            if self.changed and self.catalog_calls > 1:
                symbols[-1] = "NEWSYMBOLUSDT"
            obj = {
                "retCode": 0, "time": self.clock() - 1000,
                "result": {
                    "category": "linear", "nextPageCursor": "",
                    "list": [instrument(s) for s in symbols],
                }
            }
        elif parts.path == "/v5/market/kline":
            self.klines += 1
            sym = q["symbol"][0]
            if sym == self.fail_symbol:
                raise J1BybitCaptureError("provider_rate_limit_no_retry")
            opened = int(q["start"][0])
            qty = 23 if self.short and sym == self.symbols[-1] else 24
            # A young listing lacks the EARLIEST hour, never the newest.
            start_index = 24 - qty
            rows = [
                [str(opened+i*HOUR_MS), "1", "2", "1", "2", "20",
                 str(self.symbols.index(sym) + 1)]
                for i in reversed(range(start_index, 24))
            ]
            obj = {"retCode": 0, "result": {
                "category": "linear", "symbol": sym, "list": rows}}
        else:
            raise AssertionError("non-allowlisted GET")
        return json.dumps(obj).encode("ascii"), obj


def call(*, client=None, clock=lambda: NOW, **kw):
    c = client if client is not None else FakeClient()
    return research_current_closed24h_once(
        client=c, clock_ms=clock, owner_ok=True,
        allow_public_network=True,
        confirm_region_and_personal_research=True, **kw,
    ), c


class Closed24hCurrentAutoTests(unittest.TestCase):
    def test_fifty_perps_two_catalogs_and_real_closed_hour_turnover(self):
        out, client = call()
        self.assertEqual(
            out["status"], "current_closed24h_provisional_perpetual_rank_research_only",
            out)
        self.assertEqual(client.requests_attempted, 52)
        self.assertEqual((client.catalog_calls, client.klines), (2, 50))
        self.assertTrue(out["catalog_census_matches_before_after"])
        self.assertEqual(out["current_catalog_provisional_candidates"], 50)
        self.assertEqual(out["complete_closed24h_candidates"], 50)
        self.assertEqual(out["ranked_research_candidates"], 50)
        self.assertEqual(out["insufficient_closed24h_candidates"], 0)
        self.assertEqual(len(out["rank_digest_sha256"]), 64)
        self.assertEqual(out["decision_closed_hour_end_ms"], BASE)
        self.assertFalse(out["rolling_ticker_volume_used"])
        self.assertFalse(out["marketwide_top50_verified"])
        self.assertFalse(out["current_crypto_identity_independently_verified"])
        self.assertFalse(out["database_modified"])
        self.assertFalse(out["orders_sent"])
        self.assertNotIn("TOK", json.dumps(out))
        again, _ = call()
        self.assertEqual(out["rank_digest_sha256"], again["rank_digest_sha256"])

    def test_tradfi_name_and_known_negative_are_excluded_before_klines(self):
        class WithTradFi(FakeClient):
            def get(self, url):
                raw, data = super().get(url)
                if urlsplit(url).path == "/v5/market/instruments-info":
                    data["result"]["list"].extend([
                        {**instrument("DUOLUSDT"), "marketRegion": "US"},
                        {**instrument("BZUSDT"), "fullName": "Brent Oil"},
                    ])
                    return json.dumps(data).encode("ascii"), data
                return raw, data

        out, c = call(client=WithTradFi())
        self.assertEqual(out["status"],
                         "current_closed24h_provisional_perpetual_rank_research_only",
                         out)
        self.assertEqual(out["catalog_scanned_contracts"], 52)
        self.assertEqual(out["current_catalog_provisional_candidates"], 50)
        self.assertEqual(c.klines, 50)
        self.assertEqual(c.requests_attempted, 52)
        self.assertFalse(out["marketwide_top50_verified"])

    def test_optin_only_public_ranked_identifiers_and_volume_sort(self):
        out, _ = call(include_public_symbols=True)
        self.assertEqual(len(out["ranked_public_research_symbols_only"]), 50)
        self.assertEqual(out["ranked_public_research_symbols_only"][0],
                         SYMS[-1])
        self.assertEqual(out["ranked_public_research_symbols_only"][-1],
                         SYMS[0])
        self.assertNotIn("wallet", json.dumps(out))

    def test_missing_closed_hours_are_not_imputed(self):
        out, c = call(client=FakeClient(short=True))
        self.assertEqual(out["status"], "abstain")
        self.assertEqual(out["failure_category"], "current_rank_rejected")
        self.assertEqual(c.klines, 50)

    def test_fifty_complete_and_one_short_is_subset_only_not_full_pool(self):
        # Selection can still serve provisional N50 research, but must
        # never be described as the top 50 of the FULL candidate pool.
        more = tuple(SYMS) + ("NEWTOKENUSDT",)
        result, client = call(client=FakeClient(symbols=more, short=True))
        self.assertEqual(
            result["status"], "current_closed24h_provisional_perpetual_rank_research_only",
            result)
        self.assertEqual(result["current_catalog_provisional_candidates"], 51)
        self.assertEqual(result["complete_closed24h_candidates"], 50)
        self.assertEqual(result["insufficient_closed24h_candidates"], 1)
        self.assertEqual(result["zero_closed24h_turnover_candidates"], 0)
        self.assertFalse(result["all_provisional_candidates_have_complete24h"])
        self.assertEqual(result["ranked_research_candidates"], 50)
        self.assertEqual(client.requests_attempted, 53)
        self.assertFalse(result["marketwide_top50_verified"])
        self.assertFalse(result["orders_sent"])

    def test_internal_or_latest_gap_excludes_only_that_candidate(self):
        extra = "GAPPEDUSDT"
        for index in (0, 9, 23):
            class Gapped(FakeClient):
                def get(self, url):
                    raw, data = super().get(url)
                    if (urlsplit(url).path == "/v5/market/kline"
                            and data["result"]["symbol"] == extra):
                        data["result"]["list"].pop(index)
                    return raw, data
            result, client = call(client=Gapped(symbols=SYMS+(extra,)),
                                  include_public_symbols=True)
            self.assertEqual(result["status"],
                             "current_closed24h_provisional_perpetual_rank_research_only",
                             result)
            self.assertEqual(result["validated_kline_candidates"], 51)
            self.assertEqual(result["gapped_closed24h_candidates"], int(index != 23))
            self.assertEqual(result["insufficient_closed24h_candidates"], 1)
            self.assertEqual(result["complete_closed24h_candidates"], 50)
            self.assertFalse(result["all_provisional_candidates_have_complete24h"])
            self.assertNotIn(extra, result["ranked_public_research_symbols_only"])
            self.assertEqual(client.requests_attempted, 53)
            self.assertFalse(result["marketwide_top50_verified"])
            self.assertFalse(result["orders_sent"])

    def test_real_gap_does_not_make_malformed_rows_or_provider_errors_eligible(self):
        extra = "GAPPEDUSDT"
        for damage in ("duplicate", "reorder", "future", "too_old", "off_grid",
                       "invalid_ohlc", "invalid_volume", "wrong_symbol", "retcode"):
            class Gapped(FakeClient):
                def get(self, url):
                    raw, data = super().get(url)
                    if (urlsplit(url).path == "/v5/market/kline"
                            and data["result"]["symbol"] == extra):
                        rows = data["result"]["list"]
                        rows.pop(5)
                        if damage == "duplicate":
                            rows[7][0] = rows[6][0]
                        elif damage == "reorder":
                            rows[7], rows[8] = rows[8], rows[7]
                        elif damage == "future":
                            rows[0][0] = str(BASE)
                        elif damage == "too_old":
                            rows[-1][0] = str(BASE-25*HOUR_MS)
                        elif damage == "off_grid":
                            rows[8][0] = str(int(rows[8][0])+1)
                        elif damage == "invalid_ohlc":
                            rows[-1][2] = "0.1"
                        elif damage == "invalid_volume":
                            rows[-1][6] = "-1"
                        elif damage == "wrong_symbol":
                            data["result"]["symbol"] = "WRONGUSDT"
                        elif damage == "retcode":
                            data["retCode"] = 10006
                    return raw, data
            result, client = call(client=Gapped(symbols=SYMS+(extra,)))
            self.assertEqual(result["status"], "abstain", damage)
            self.assertEqual(result["failure_category"], "current_closed_kline_rejected")
            self.assertEqual(result["gapped_closed24h_candidates"], 0)
            self.assertLess(client.klines, 51)
            self.assertEqual(client.catalog_calls, 1)

    def test_incomplete_gap_cannot_supply_fiftieth_rank_member(self):
        class Gapped(FakeClient):
            def get(self, url):
                raw, data = super().get(url)
                if (urlsplit(url).path == "/v5/market/kline"
                        and data["result"]["symbol"] == SYMS[-1]):
                    data["result"]["list"].pop(9)
                return raw, data
        out, client = call(client=Gapped())
        self.assertEqual(out["status"], "abstain")
        self.assertEqual(out["failure_category"], "current_rank_rejected")
        self.assertEqual(out["validated_kline_candidates"], 50)
        self.assertEqual(out["gapped_closed24h_candidates"], 1)
        self.assertEqual(client.requests_attempted, 52)

    def test_catalog_churn_blocks_result_after_50_gets(self):
        out, c = call(client=FakeClient(changed=True))
        self.assertEqual(out["status"], "abstain")
        self.assertEqual(out["failure_category"], "current_catalog_after_rejected")
        self.assertEqual(c.requests_attempted, 52)
        self.assertFalse(out["catalog_census_matches_before_after"])

    def test_provider_rate_limit_abstains_without_retry(self):
        # Enumeration is lexicographic; never assume a token index is a
        # lexical position (TOK10 precedes TOK1 in bytewise ordering).
        denied_symbol = "TOK1USDT"
        out, c = call(client=FakeClient(fail_symbol=denied_symbol))
        self.assertEqual(out["status"], "abstain")
        self.assertEqual(out["failure_category"], "current_closed_kline_rejected")
        self.assertEqual(out["diagnostic_category"],"provider_capacity_or_rate")
        self.assertEqual(out["diagnostic_code"],"provider_rate_limit_no_retry")
        expected_klines = sorted(SYMS).index(denied_symbol) + 1
        self.assertEqual(c.klines, expected_klines)
        self.assertEqual(c.catalog_calls, 1)
        self.assertEqual(c.requests_attempted, expected_klines + 1)
        self.assertFalse(out["database_modified"])

    def test_utc_deadline_and_bad_clock_abstain(self):
        bad, c = call(clock=lambda: BASE + 500_000)
        self.assertEqual(bad["status"], "abstain")
        self.assertEqual(bad["failure_category"], "current_clock_rejected")
        self.assertEqual(c.requests_attempted, 0)
        now = {"t": NOW}
        class Clocked(FakeClient):
            def get(self, url):
                answer = super().get(url)
                if self.klines == 1:
                    now["t"] = BASE + 900_001
                return answer
        out, c = call(client=Clocked(clock=lambda: now["t"]),
                      clock=lambda: now["t"])
        self.assertEqual(out["status"], "abstain")
        self.assertEqual(out["failure_category"], "current_closed_kline_rejected")
        self.assertEqual(c.requests_attempted, 2)

    def test_reviewed_recovery_can_start_later_without_crossing_hour(self):
        from scripts.run_j1_auto_closed24h_rank_once import RECOVERY_LATEST_START_MS
        late=BASE+5*60_000
        normal,c=call(clock=lambda:late,client=FakeClient(clock=lambda:late))
        self.assertEqual(normal['status'],'abstain');self.assertEqual(c.requests_attempted,0)
        recovered,c=call(clock=lambda:late,client=FakeClient(clock=lambda:late),
                         recovery_extended_window=True)
        self.assertEqual(recovered['status'],'current_closed24h_provisional_perpetual_rank_research_only')
        self.assertTrue(recovered['recovery_extended_window'])
        self.assertEqual(recovered['decision_closed_hour_end_ms'],BASE)
        self.assertEqual(c.requests_attempted,52)
        too_late=BASE+RECOVERY_LATEST_START_MS+1
        denied,c=call(clock=lambda:too_late,client=FakeClient(clock=lambda:too_late),
                      recovery_extended_window=True)
        self.assertEqual(denied['status'],'abstain');self.assertEqual(c.requests_attempted,0)

    def test_reviewed_recovery_rejects_catalog_crossing_deadline(self):
        from scripts.run_j1_auto_closed24h_rank_once import RECOVERY_END_AFTER_CLOSE_MS
        now={'t':BASE+5*60_000}
        class Crossed(FakeClient):
            def get(self,url):
                answer=super().get(url)
                if self.klines==1:now['t']=BASE+RECOVERY_END_AFTER_CLOSE_MS+1
                return answer
        clock=lambda:now['t']
        out,c=call(client=Crossed(clock=clock),clock=clock,recovery_extended_window=True)
        self.assertEqual(out['status'],'abstain')
        self.assertEqual(out['failure_category'],'current_closed_kline_rejected')
        self.assertEqual(c.requests_attempted,2)

    def test_under_over_budget_and_default_deny_are_inert(self):
        c = FakeClient()
        with patch("socket.create_connection", side_effect=AssertionError("GET")):
            out = research_current_closed24h_once(
                client=c, clock_ms=lambda: self.fail("clock must not run"),
                owner_ok=True)
        self.assertEqual(out["status"], "optin_required")
        self.assertEqual(c.requests_attempted, 0)
        out, c = call(max_candidates=49)
        self.assertEqual(out["failure_category"], "invalid_configuration")
        self.assertEqual(c.requests_attempted, 0)
        out, c = call(client=FakeClient(symbols=tuple(
            "T" + str(i) + "USDT" for i in range(401))))
        self.assertEqual(out["status"], "abstain")
        self.assertEqual(out["failure_category"], "current_catalog_before_rejected")
        self.assertEqual(out["diagnostic_code"],"candidate_count_outside_budget")
        self.assertEqual(out["current_catalog_provisional_candidates"],401)
        self.assertEqual(c.klines, 0)


if __name__ == "__main__":
    unittest.main()
