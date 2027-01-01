"""Resume a single same-hour public rank without refetching validated candles.

This cache is private to one process, never changes a journal, never persists
prices, and cannot be reused across UTC hours. Catalog requests always go to
the provider. A provider limit still stops the request that encountered it.
"""
from __future__ import annotations

from urllib.parse import parse_qs, urlsplit
import time
import math

from .bybit_public_j1_transport import kline_url
from .market_data import DataValidationError

HOUR_MS = 3_600_000
MAX_CACHED = 400
MAX_RATE_LIMIT_RETRIES = 2
RATE_LIMIT_COOLDOWN_SECONDS = 60


class ResumeClient:
    def __init__(self, client, *, decision_ms, clock_ms):
        if (type(decision_ms) is not int or decision_ms <= 24 * HOUR_MS
                or decision_ms % HOUR_MS or not callable(clock_ms)):
            raise DataValidationError("invalid rank recovery clock")
        self._client = client
        self._decision = decision_ms
        self._clock = clock_ms
        self._cache = {}
        self.cache_hits = 0

    @property
    def requests_attempted(self):
        return self._client.requests_attempted

    @property
    def last_provider_retcode(self):
        return self._client.last_provider_retcode

    @property
    def has_cached_klines(self):
        return bool(self._cache)

    def _url(self, symbol):
        return kline_url(symbol, self._decision - 24 * HOUR_MS, self._decision)

    def _same_hour(self):
        now = self._clock()
        if type(now) is not int or now // HOUR_MS * HOUR_MS != self._decision:
            raise DataValidationError("rank recovery hour changed")

    def remaining_klines(self, candidates, decision):
        self._same_hour()
        if decision != self._decision:
            raise DataValidationError("rank recovery decision changed")
        return sum(self._url(symbol) not in self._cache for symbol in candidates)

    def get(self, url):
        self._same_hour()
        parsed = urlsplit(url)
        query = parse_qs(parsed.query)
        symbols = query.get("symbol", [])
        is_kline = (parsed.path == "/v5/market/kline" and len(symbols) == 1
                    and url == self._url(symbols[0]))
        if not is_kline:
            return self._client.get(url)
        if url in self._cache:
            self.cache_hits += 1
            return self._cache[url]
        raw, payload = self._client.get(url)
        # Apply the original rank validator before retaining any response.
        from scripts.run_j1_auto_closed24h_rank_once import _rank_closed_page
        _rank_closed_page(payload, symbols[0], self._decision)
        if len(self._cache) >= MAX_CACHED:
            raise DataValidationError("rank recovery cache capacity")
        self._cache[url] = (raw, payload)
        return raw, payload


def capture_with_resume(*, scope_directory, allow_public_network=False,
                        confirm_region_and_personal_research=False,
                        allow_private_manifest_write=False, clock_ms=None,
                        recovery_extended_window=False, owner_ok=None,
                        client=None, sleeper=time.sleep):
    """Capture and seal one rank, retrying a rate limit at most twice.

    A retry is permitted only in the same closed-hour window, after a bounded
    cooldown. Each pass repeats both catalog checks; only validated candles
    from the same decision hour are reused. No new provider or data is faked.
    """
    from .bybit_public_j1_transport import BoundedBybitPublicClient
    from scripts.run_j1_current_ranked_epoch_once import capture_and_seal_current_rank_once
    from scripts.run_j1_auto_closed24h_rank_once import RECOVERY_END_AFTER_CLOSE_MS, MAX_END_AFTER_CLOSE_MS

    clock = clock_ms or (lambda: time.time_ns() // 1_000_000)
    if (type(recovery_extended_window) is not bool or not callable(clock)
            or not callable(sleeper) or allow_public_network is not True
            or confirm_region_and_personal_research is not True
            or allow_private_manifest_write is not True):
        raise DataValidationError("rank recovery permissions required")
    now = clock()
    if type(now) is not int:
        raise DataValidationError("rank recovery clock invalid")
    decision = now // HOUR_MS * HOUR_MS
    underlying = client if client is not None else BoundedBybitPublicClient()
    resumed = ResumeClient(underlying, decision_ms=decision, clock_ms=clock)
    for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
        result = capture_and_seal_current_rank_once(
            scope_directory=scope_directory, allow_public_network=True,
            confirm_region_and_personal_research=True,
            allow_private_manifest_write=True, owner_ok=owner_ok,
            clock_ms=clock, client=resumed, recovery_extended_window=recovery_extended_window,
        )
        result["rate_limit_retries"] = attempt
        result["reused_validated_klines"] = resumed.cache_hits
        if (result.get("rank_diagnostic_code") != "provider_rate_limit_no_retry"
                or attempt == MAX_RATE_LIMIT_RETRIES):
            return result
        # Do not claim the provider is available: a later response must prove
        # it. Leave time for another catalog and at least one request.
        quota = getattr(underlying, "last_provider_quota", None)
        reset_ms = getattr(quota, "reset_header_delta_ms", None)
        pause = RATE_LIMIT_COOLDOWN_SECONDS
        if type(reset_ms) is int and 0 <= reset_ms <= 600_000:
            pause = max(pause, math.ceil(reset_ms / 1000))
        now = clock()
        if (type(now) is not int or now // HOUR_MS * HOUR_MS != decision
                or now + pause * 1000 + 30_000
                >= decision + (RECOVERY_END_AFTER_CLOSE_MS if recovery_extended_window else MAX_END_AFTER_CLOSE_MS)):
            return result
        sleeper(pause)
    raise AssertionError("unreachable")
