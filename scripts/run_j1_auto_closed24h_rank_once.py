"""D286: one-shot current 24-closed-hour research rank of ALL automatic USDT perps.

No ticker rolling volume, no token-by-token dossiers, no orders, no database IO.
An owner-only public Bybit GET census is repeated before and AFTER all candles.
The selected Top 50 is PROVISIONAL research, never a trading allowlist.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from typing import Any, Callable

from crypto_intelligence_agent.bybit_paginated_universe_research import (
    MAX_PAGES, _cursor, _response,
)
from crypto_intelligence_agent.bybit_public_j1_transport import (
    BoundedBybitPublicClient, J1BybitCaptureError, instruments_url, kline_url,
)
from crypto_intelligence_agent.j1_auto_usdt_perp import (
    AutomaticPerpResearchPool, screen_bybit_usdt_perps_offline,
    rank_auto_candidates_closed24h_offline,
)
from crypto_intelligence_agent.market_data import DataValidationError
from scripts.audit_bybit_marketwide_closed24h import (
    CensusAbstain, _closed_candles, _dec, _failure_details,
)

HOUR_MS = 3_600_000
MIN_START_AFTER_CLOSE_MS = 60_000
MAX_START_AFTER_CLOSE_MS = 120_000
MAX_END_AFTER_CLOSE_MS = 900_000
MAX_CANDIDATES = 400
MAX_GET_BUDGET = 450
# Recovery may begin later within the SAME UTC hour, while reserving five
# minutes after the rank for metadata. Normal scheduled rotation is unchanged.
RECOVERY_END_AFTER_CLOSE_MS = HOUR_MS - 5 * 60_000
RECOVERY_MIN_BUDGET_MS = 2_000 * (MAX_CANDIDATES + 2 * MAX_PAGES + 2) + 20_000
RECOVERY_LATEST_START_MS = RECOVERY_END_AFTER_CLOSE_MS - RECOVERY_MIN_BUDGET_MS

# Safe fixed local failure codes. Provider errors use the existing allowlist.
_LOCAL_FAILURES = {
    "invalid observation clock": "invalid_observation_clock",
    "not in safe initial closed-hour window": "outside_rank_start_window",
    "catalog outside closed UTC research window": "catalog_outside_deadline",
    "catalog response crossed UTC deadline": "catalog_crossed_deadline",
    "catalog cursor cycle": "catalog_cursor_cycle",
    "catalog page limit": "catalog_page_limit",
    "provisional universe below50 or over budget": "candidate_count_outside_budget",
    "insufficient safe UTC budget before first kline": "insufficient_capture_time_budget",
    "closed kline request outside safe window": "kline_outside_deadline",
    "closed kline response crossed deadline": "kline_crossed_deadline",
    "catalog candidate drift during capture": "catalog_candidate_drift",
    "fewer than 50 complete closed-hour candidates": "fewer_than_50_complete",
}


def _blank() -> dict[str, Any]:
    return {
        "schema_version": "j1-auto-current-closed24h-research-only-v1",
        "status": "optin_required",
        "failure_category": None,
        "diagnostic_category": None,
        "diagnostic_code": None,
        "decision_closed_hour_end_ms": None,
        "catalog_census_matches_before_after": False,
        "current_catalog_provisional_candidates": 0,
        "validated_kline_candidates": 0,
        "gapped_closed24h_candidates": 0,
        "complete_closed24h_candidates": 0,
        "insufficient_closed24h_candidates": 0,
        "ranked_research_candidates": 0,
        "requests_attempted": 0,
        "database_modified": False,
        "network_accessed": False,
        "recovery_extended_window": False,
        "rolling_ticker_volume_used": False,
        "current_crypto_identity_independently_verified": False,
        "marketwide_top50_verified": False,
        "live_trading_authorized": False,
        "orders_sent": False,
    }


def _catalog(*, client: Any, clock: Callable[[], int], decision: int,
             end_after_close_ms: int = MAX_END_AFTER_CLOSE_MS
             ) -> AutomaticPerpResearchPool:
    pages: list[dict] = []
    cursors: list[str | None] = []
    timestamps: list[int] = []
    expected: str | None = None
    for _ in range(MAX_PAGES):
        before = clock()
        if (type(before) is not int or not decision + MIN_START_AFTER_CLOSE_MS
                <= before <= decision + end_after_close_ms):
            raise DataValidationError("catalog outside closed UTC research window")
        _, payload = client.get(instruments_url(cursor=expected))
        received = clock()
        if (type(received) is not int or not decision + MIN_START_AFTER_CLOSE_MS
                <= received <= decision + end_after_close_ms):
            raise DataValidationError("catalog response crossed UTC deadline")
        _response(payload, label="current closed24h catalog", at_ms=received,
                  age_ms=120_000)
        pages.append(payload)
        cursors.append(expected)
        timestamps.append(received)
        next_cursor = _cursor(
            payload["result"].get("nextPageCursor"), terminal_ok=True,
        )
        if next_cursor == "":
            break
        if next_cursor == expected or next_cursor in cursors:
            raise DataValidationError("catalog cursor cycle")
        expected = next_cursor
    else:
        raise DataValidationError("catalog page limit")
    return screen_bybit_usdt_perps_offline(
        instrument_pages=tuple(pages),
        requested_cursors=tuple(cursors),
        page_received_at_ms=tuple(timestamps),
        observed_at_ms=timestamps[-1],
    )


def _rank_closed_page(payload, symbol, decision):
    """Classify genuine within-window omissions without weakening row integrity.

    The legacy parser accepts a contiguous suffix (including young listings).
    Missing latest or internal hours previously aborted the entire provisional
    ranking. Only an otherwise valid, strictly descending, in-window grid with
    omitted hours may be excluded as incomplete. Every observed row still goes
    through the original OHLCV parser. No partial turnover is ranked or imputed.
    """
    try:
        return _closed_candles(payload, symbol, decision, allow_short=True), False
    except CensusAbstain as exc:
        if str(exc) != "kline_missing_open_or_future_hour":
            raise
    # The original parser checked response identity, retCode, list and size
    # before reporting the timestamp discontinuity. Recheck those explicitly
    # so this path cannot turn a provider/identity failure into a missing bar.
    result = payload.get("result") if type(payload) is dict else None
    if (type(payload) is not dict or type(payload.get("retCode")) is not int
            or payload["retCode"] != 0 or type(result) is not dict
            or result.get("category") != "linear" or result.get("symbol") != symbol
            or type(result.get("list")) is not list
            or not 1 <= len(result["list"]) < 24):
        raise CensusAbstain("kline_missing_open_or_future_hour")
    previous = decision
    for row in result["list"]:
        if (type(row) is not list or len(row) != 7 or type(row[0]) is not str
                or not 1 <= len(row[0]) <= 16 or not row[0].isascii()
                or not row[0].isdecimal() or str(int(row[0])) != row[0]):
            raise CensusAbstain("kline_missing_open_or_future_hour")
        opened = int(row[0])
        if not decision - 24*HOUR_MS <= opened < previous or opened % HOUR_MS:
            raise CensusAbstain("kline_missing_open_or_future_hour")
        _closed_candles({**payload, "result": {**result, "list": [row]}},
                        symbol, opened + HOUR_MS, allow_short=True)
        previous = opened
    # Missing observations are NOT zero-volume candles and cannot contribute
    # even a partial total to the rank. The coverage contract counts this
    # candidate as incomplete and the remaining catalog is still evaluated.
    return (), True


def research_current_closed24h_once(
    *, client: Any, clock_ms: Callable[[], int],
    allow_public_network: bool = False,
    confirm_region_and_personal_research: bool = False,
    include_public_symbols: bool = False,
    owner_ok: bool | None = None,
    max_candidates: int = MAX_CANDIDATES,
    recovery_extended_window: bool = False,
) -> dict[str, Any]:
    """Bounded 2-catalog + N-kline public GET; zero persistent side effects.

    The GET cadence is enforced by BoundedBybitPublicClient. The default
    deadline remains HH:15; explicit recovery reserves time before next hour.
    """
    out = _blank()
    owner = ((os.name == "posix" and os.getuid() == os.geteuid()
              and os.geteuid() != 0) if owner_ok is None else owner_ok)
    if (owner is not True or allow_public_network is not True
            or confirm_region_and_personal_research is not True):
        return out
    if (client is None or not callable(getattr(client, "get", None))
            or not callable(clock_ms) or type(include_public_symbols) is not bool
            or type(max_candidates) is not int
            or type(recovery_extended_window) is not bool
            or not 50 <= max_candidates <= MAX_CANDIDATES):
        out["status"] = "abstain"
        out["failure_category"] = "invalid_configuration"
        return out
    stage = "clock"
    try:
        now = clock_ms()
        if type(now) is not int or not 1_600_000_000_000 <= now < 4_102_444_800_000:
            raise DataValidationError("invalid observation clock")
        decision = now // HOUR_MS * HOUR_MS
        out["decision_closed_hour_end_ms"] = decision
        end_delay = RECOVERY_END_AFTER_CLOSE_MS if recovery_extended_window else MAX_END_AFTER_CLOSE_MS
        start_limit = RECOVERY_LATEST_START_MS if recovery_extended_window else MAX_START_AFTER_CLOSE_MS
        from crypto_intelligence_agent.j1_rank_resume import ResumeClient
        if (recovery_extended_window and type(client) is ResumeClient
                and client.has_cached_klines):
            # A later pass may use only already-validated bars from this same
            # hour; the actual outstanding network budget is checked below.
            start_limit = RECOVERY_END_AFTER_CLOSE_MS - 30_000
        if not MIN_START_AFTER_CLOSE_MS <= now - decision <= start_limit:
            raise DataValidationError("not in safe initial closed-hour window")
        out["recovery_extended_window"] = recovery_extended_window
        stage = "catalog_before"
        before = _catalog(client=client, clock=clock_ms, decision=decision,
                          end_after_close_ms=end_delay)
        candidates = before.candidate_symbols
        out["current_catalog_provisional_candidates"] = len(candidates)
        if not 50 <= len(candidates) <= max_candidates:
            raise DataValidationError("provisional universe below50 or over budget")
        # Real transport imposes >=2 seconds between GETs, no hidden retry.
        remaining = decision + end_delay - clock_ms()
        # A bounded, same-hour recovery client may already hold validated
        # closed-candle responses. The second catalog is always fetched anew.
        remaining_klines = len(candidates)
        if type(client) is ResumeClient:
            remaining_klines = client.remaining_klines(candidates, decision)
            if type(remaining_klines) is not int or not 0 <= remaining_klines <= len(candidates):
                raise DataValidationError("invalid observation clock")
        minimum_ms = 2_000 * (remaining_klines + before.catalog_pages + 1) + 20_000
        if type(remaining) is not int or remaining < minimum_ms:
            raise DataValidationError("insufficient safe UTC budget before first kline")
        turnovers: dict[str, tuple] = {}
        stage = "closed_kline"
        start = decision - 24 * HOUR_MS
        for sym in candidates:
            now_get = clock_ms()
            if (type(now_get) is not int
                    or not decision + MIN_START_AFTER_CLOSE_MS
                    <= now_get <= decision + end_delay):
                raise DataValidationError("closed kline request outside safe window")
            _, payload = client.get(kline_url(sym, start, decision))
            receipt = clock_ms()
            if (type(receipt) is not int
                    or not decision + MIN_START_AFTER_CLOSE_MS
                    <= receipt <= decision + end_delay):
                raise DataValidationError("closed kline response crossed deadline")
            bars, gapped = _rank_closed_page(payload, sym, decision)
            out["validated_kline_candidates"] += 1
            out["gapped_closed24h_candidates"] += int(gapped)
            turnovers[sym] = tuple(
                (int(row[0]), _dec(row[-1], field="quote_turnover"))
                for row in reversed(bars)
            )
        stage = "catalog_after"
        after = _catalog(client=client, clock=clock_ms, decision=decision,
                         end_after_close_ms=end_delay)
        same = (
            before.candidate_symbols == after.candidate_symbols
            and before.scanned_contracts == after.scanned_contracts
            and before.excluded_documented_tradfi == after.excluded_documented_tradfi
            and before.excluded_provider_tradfi == after.excluded_provider_tradfi
            and before.excluded_fullname_tradfi == after.excluded_fullname_tradfi
            and before.excluded_ambiguous_or_malformed ==
                after.excluded_ambiguous_or_malformed
            and before.excluded_product == after.excluded_product
        )
        if not same:
            raise DataValidationError("catalog candidate drift during capture")
        out["catalog_census_matches_before_after"] = True
        stage = "rank"
        ranked = rank_auto_candidates_closed24h_offline(
            before, closed_hour_end_ms=decision,
            closed_candle_turnovers=turnovers,
        )
        if len(ranked.ranked) < 50:
            raise DataValidationError("fewer than 50 complete closed-hour candidates")
        rank_report = ranked.sanitized_report(
            include_public_symbols=include_public_symbols,
        )
        out.update({
            "status": "current_closed24h_provisional_perpetual_rank_research_only",
            "failure_category": None,
            "catalog_pre_observed_at_ms": before.observed_at_ms,
            "catalog_post_observed_at_ms": after.observed_at_ms,
            "catalog_scanned_contracts": before.scanned_contracts,
            "catalog_pages_each_pass": before.catalog_pages,
            "catalog_provisional_pool_digest_sha256":
                before.sanitized_report()["candidate_digest_sha256"],
            "complete_closed24h_candidates": ranked.covered_count,
            "insufficient_closed24h_candidates": ranked.insufficient_count,
            "zero_closed24h_turnover_candidates": ranked.zero_turnover_count,
            "ranked_research_candidates": len(ranked.ranked),
            "rank_digest_sha256": rank_report["rank_digest_sha256"],
            "source_research_only": True,
            "all_provisional_candidates_have_complete24h":
                ranked.insufficient_count == 0,
        })
        if include_public_symbols:
            out["ranked_public_research_symbols_only"] = rank_report[
                "research_ranked_symbols_only"
            ]
    except (DataValidationError, CensusAbstain, J1BybitCaptureError,
            TypeError, ValueError, OSError, OverflowError) as exc:
        out["status"] = "abstain"
        out["failure_category"] = "current_" + stage + "_rejected"
        if type(exc) is DataValidationError and str(exc) in _LOCAL_FAILURES:
            out["diagnostic_category"] = "local_rank_validation"
            out["diagnostic_code"] = _LOCAL_FAILURES[str(exc)]
        else:
            out["diagnostic_category"], out["diagnostic_code"] = _failure_details(exc)
    finally:
        gets = getattr(client, "requests_attempted", 0)
        out["requests_attempted"] = (
            gets if type(gets) is int and 0 <= gets <= MAX_GET_BUDGET
            else MAX_GET_BUDGET
        )
        out["network_accessed"] = out["requests_attempted"] > 0
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-public-network", action="store_true")
    parser.add_argument("--confirm-region-and-personal-research",
                        action="store_true")
    parser.add_argument("--include-public-symbols", action="store_true")
    args = parser.parse_args(argv)
    result = research_current_closed24h_once(
        client=BoundedBybitPublicClient(),
        clock_ms=lambda: time.time_ns() // 1_000_000,
        allow_public_network=args.allow_public_network,
        confirm_region_and_personal_research=args.confirm_region_and_personal_research,
        include_public_symbols=args.include_public_symbols,
    )
    print(json.dumps(result, sort_keys=True, separators=(",", ":"),
                     ensure_ascii=True))
    return 0 if result["status"] == (
        "current_closed24h_provisional_perpetual_rank_research_only"
    ) else 65


if __name__ == "__main__":
    raise SystemExit(main())
