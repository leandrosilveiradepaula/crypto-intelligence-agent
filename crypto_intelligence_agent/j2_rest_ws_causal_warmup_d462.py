"""D462: causal 24 REST historical hours + ONE genuine journaled WS close.

This is NOT a migration or REST backfill into a WS journal. Historical
OHLCV retains REST quality; only the final bar has post-ACK WS provenance.
A frozen REST set is reread/checksummed at use, and the final WS receipt is
read from the existing canonical immutable D451 SQLite journal. No new
trading order, account access, credentials, polling or network request.
"""
from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import stat

from .bybit_closed_stream_cache import (
    HOUR_MS, OfflineReviewedStreamScope, SQLiteOfflineClosedStreamJournal,
    _validated_payload,
)
from .j2_bybit_closed_research_bridge import BybitClosedResearchSeries
from .j2_rest_n50_history_d461 import (
    RestN50History, reopen_frozen_rest_n50_for_research,
)
from .j2_local_warmup_d644 import LocalN50History,reopen as reopen_local_history
from .j4_private_paper_ws_operator_d425 import _owner_file
from .market_data import ClosedCandle, DataGapError, DataValidationError

_STATUS = "research_only_mixed_rest24_ws1_closed_series"
_ROLL_STATUS = "research_only_rolling_rest_ws_closed_series"
_REST = "bybit_public_rest_historical_closed_unverified"
_WS = "bybit_public_ws_confirmed_unverified"


@dataclass(frozen=True)
class CausalRestWsResearch:
    series: BybitClosedResearchSeries
    rest_warmup_count: int
    ws_confirmed_close_count: int
    last_ws_received_ms: int
    historical_rest_snapshot_sha256: str | None
    ws_confirmed_event_sha256: str
    historical_local_snapshot_sha256: str | None = None
    historical_ws_count: int = 0

    def sanitized_report(self) -> dict:
        return {
            "schema_version": ("d644-causal-historical-warmup-ws-close-v1"
                               if self.historical_local_snapshot_sha256 else
                               "d462-causal-rest24-ws1-closed-hour-v1"),
            "status": ("causal_local_history_and_ws_close_validated_for_paper_research"
                       if self.historical_local_snapshot_sha256 else
                       "causal_rest_warmup_and_ws_close_validated_for_paper_research"),
            "symbol": self.series.candles[-1].symbol,
            "rest_historical_candles": self.rest_warmup_count,
            "post_ack_ws_confirmed_candles": self.ws_confirmed_close_count,
            "last_ws_received_ms": self.last_ws_received_ms,
            "rest_snapshot_sha256": self.historical_rest_snapshot_sha256,
            "last_ws_event_sha256": self.ws_confirmed_event_sha256,
            "combined_research_sha256": self.series.journal_digest_sha256,
            "historical_and_live_sources_distinct": True,
            **({"historical_ws_candles":self.historical_ws_count,
                "local_snapshot_sha256":self.historical_local_snapshot_sha256}
               if self.historical_local_snapshot_sha256 else {}),
            "source_authenticated": False,
            "native_protective_orders": False,
            "orders_sent": False,
            "approved_for_live_trading": False,
        }


# D566 reason codes are local and finite: never persist provider text,
# filesystem paths or ticker payloads in an owner-facing diagnostic.
CAUSAL_REJECTION_REASONS = frozenset((
    "input", "archive", "journal", "missing_receipt", "receipt_identity",
    "server_lag", "clock",
))


class CausalWarmupRejected(DataGapError):
    """An all-or-none cohort could not be joined under the original gate."""

    def __init__(self, reason: str):
        if reason not in CAUSAL_REJECTION_REASONS:
            raise ValueError("unknown causal warmup rejection")
        self.reason = reason
        super().__init__("D566 causal REST/WS cohort rejected: " + reason)


def _join_receipts(*, history: RestN50History | LocalN50History, scope: OfflineReviewedStreamScope,
                   journal_path: Path, open_ms: int, receipts: dict[str, int],
                   full_cohort: bool) -> dict[str, CausalRestWsResearch]:
    """One immutable archive decode and one SQLite read transaction.

    The admitted scope and every callback timestamp are mandatory. The
    shared read is not a cache across cohorts or a replacement for receipt
    validation. No network, no position writes, no tolerance change.
    """
    local=type(history) is LocalN50History
    if (type(history) not in (RestN50History,LocalN50History)
            or type(scope) is not OfflineReviewedStreamScope
            or not isinstance(journal_path, Path)
            or type(receipts) is not dict
            or not 1 <= len(receipts) <= 50
            or type(open_ms) is not int or open_ms <= 0 or open_ms % HOUR_MS
            or history.window_end_ms != open_ms
            or history.scope_sha256 != scope.registry_sha256
            or history.source_mode not in (
                "public_rest_observed_unverified", "injected_offline_protocol_replay",
            )
            or not isinstance(history.snapshot_file, Path)
            or len(history.series) != 50
            or not open_ms <= history.captured_at_ms < open_ms + HOUR_MS):
        raise CausalWarmupRejected("input")
    members = {m.symbol: m for m in scope.contracts}
    if (len(members) != len(scope.contracts)
            or not set(receipts) <= set(members) & set(history.symbols)
            or (full_cohort and (len(members) != 50
                or set(receipts) != set(members) or set(receipts) != set(history.symbols)))
            or any(type(s) is not str or type(t) is not int
                   or not open_ms + HOUR_MS <= t <= open_ms + HOUR_MS + 120_000
                   or history.captured_at_ms >= t for s, t in receipts.items())):
        raise CausalWarmupRejected("input")
    try:
        reader=reopen_local_history if local else reopen_frozen_rest_n50_for_research
        frozen = reader(
            private_j2_directory=history.snapshot_file.parent,
            filename=history.snapshot_file.name,
        )
        if (frozen.scope_sha256 != history.scope_sha256
                or frozen.digest_sha256 != history.digest_sha256
                or frozen.window_end_ms != history.window_end_ms
                or frozen.source_mode != history.source_mode
                or frozen.symbols != history.symbols
                or frozen.captured_at_ms != history.captured_at_ms
                or frozen.history_hours != history.history_hours
                or (local and (frozen!=history or dict(frozen.launches)!={
                    s:m.launch_time_ms for s,m in members.items()}))):
            raise CausalWarmupRejected("archive")
    except (DataGapError, DataValidationError, OSError) as exc:
        raise CausalWarmupRejected("archive") from exc
    all_bars = dict(frozen.series)
    for symbol in receipts:
        bars = all_bars[symbol]
        expected=(_REST,_WS) if local and symbol in frozen.rolled_symbols else (
            (_WS,) if local and symbol in frozen.ws_symbols else (_REST,))
        if (len(bars) != history.history_hours or bars[-1].close_time_ms + 1 != open_ms
                or any(c.quality not in expected for c in bars)
                or any(y.open_time_ms != x.open_time_ms + HOUR_MS
                       for x, y in zip(bars, bars[1:]))):
            raise CausalWarmupRejected("archive")

    path = journal_path
    symbols = tuple(sorted(receipts))
    placeholders = ",".join("?" for _ in symbols)
    try:
        fd = _owner_file(path.parent, path.name)
        try:
            before = os.fstat(fd)
            if (not stat.S_ISREG(before.st_mode)
                    or before.st_uid != os.geteuid()
                    or stat.S_IMODE(before.st_mode) != 0o600):
                raise CausalWarmupRejected("journal")
            with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, timeout=2)) as db:
                db.execute("PRAGMA query_only=ON")
                db.execute("BEGIN")
                SQLiteOfflineClosedStreamJournal(path)._check_schema(db)
                rows = db.execute(
                    "SELECT symbol,open_ms,received_ms,registry_sha256,payload,digest "
                    "FROM confirmed WHERE open_ms=? AND symbol IN (" + placeholders + ")",
                    (open_ms, *symbols),
                ).fetchall()
                if len(rows) != len(symbols) or {row[0] for row in rows} != set(symbols):
                    raise CausalWarmupRejected("missing_receipt")
                # Check payload integrity inside the same immutable read snapshot.
                records = {row[0]: (row, _validated_payload(row[4], row[5])) for row in rows}
            after = path.lstat()
            if (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino):
                raise CausalWarmupRejected("journal")
        finally:
            os.close(fd)
    except CausalWarmupRejected:
        raise
    except (sqlite3.DatabaseError, DataGapError, DataValidationError, OSError) as exc:
        raise CausalWarmupRejected("journal") from exc

    output = {}
    for symbol in symbols:
        row, data = records[symbol]
        recorded_symbol, recorded_open, recorded_receipt, registry, _, digest = row
        received_ms = receipts[symbol]
        member = members[symbol]
        if (recorded_symbol != symbol or recorded_open != open_ms
                or recorded_receipt != received_ms or registry != scope.registry_sha256
                or data["symbol"] != symbol or data["registry_sha256"] != registry
                or data["scope_observed_ms"] != scope.observed_at_ms
                or data["launch_ms"] != member.launch_time_ms
                or data["open_ms"] != open_ms
                or data["end_ms"] != open_ms + HOUR_MS - 1
                or data["received_ms"] != received_ms):
            raise CausalWarmupRejected("receipt_identity")
        if (not open_ms + HOUR_MS <= data["server_ms"] <= received_ms
                or not open_ms <= data["trade_ms"] <= data["server_ms"]
                or data["server_ms"] < scope.observed_at_ms):
            raise CausalWarmupRejected("clock")
        # Do not relax D462's tighter 3s decision gate to the journal's
        # broader admission tolerance. A durable close is not a fresh signal.
        if data["received_ms"] - data["server_ms"] > 3_000:
            raise CausalWarmupRejected("server_lag")
        ws = ClosedCandle(
            exchange="bybit_v5_public", market="linear_perpetual",
            symbol=symbol, interval="1h",
            open_time_ms=open_ms, close_time_ms=data["end_ms"],
            open=Decimal(data["open"]), high=Decimal(data["high"]),
            low=Decimal(data["low"]), close=Decimal(data["close"]),
            base_volume=Decimal(data["volume_base"]),
            quote_volume=Decimal(data["turnover_usdt"]), quality=_WS,
        )
        historical_ws=sum(c.quality==_WS for c in all_bars[symbol]) if local else 0
        combined = sha256(json.dumps({
            "schema": "d644-historical-plus-postack-ws1-v1" if local else "d462-rest24-plus-postack-ws1-v1",
            "scope": scope.registry_sha256,
            "symbol": symbol,
            ("local_history_sha256" if local else "rest_history_sha256"): frozen.digest_sha256,
            "ws_payload_sha256": digest,
            "ws_open_ms": open_ms,
            "ws_received_ms": received_ms,
        }, sort_keys=True, separators=(",", ":")).encode("ascii")).hexdigest()
        output[symbol] = CausalRestWsResearch(
            series=BybitClosedResearchSeries(
                tuple(all_bars[symbol]) + (ws,), combined, registry,
                ("research_only_public_closed_series" if historical_ws==history.history_hours
                 else _ROLL_STATUS if historical_ws else _STATUS),
            ),
            rest_warmup_count=history.history_hours-historical_ws,
            ws_confirmed_close_count=1,
            last_ws_received_ms=received_ms,
            historical_rest_snapshot_sha256=None if local else frozen.digest_sha256,
            ws_confirmed_event_sha256=digest,
            historical_local_snapshot_sha256=frozen.digest_sha256 if local else None,
            historical_ws_count=historical_ws,
        )
    return output


def read_causal_rest_warmup_ws_close(
    *, history: RestN50History | LocalN50History,
    scope: OfflineReviewedStreamScope,
    journal_path: Path, symbol: str,
    open_ms: int, received_ms: int,
) -> CausalRestWsResearch:
    """Compatibility single-symbol reader; same digest and validation."""
    if type(symbol) is not str:
        raise DataValidationError("D462 exact causal REST warmup and WS scope required")
    try:
        return _join_receipts(
            history=history, scope=scope, journal_path=journal_path,
            open_ms=open_ms, receipts={symbol: received_ms}, full_cohort=False,
        )[symbol]
    except CausalWarmupRejected as exc:
        if exc.reason == "input":
            raise DataValidationError("D462 exact causal REST warmup and WS scope required") from exc
        raise


def read_causal_rest_warmup_ws_cohort(
    *, history: RestN50History | LocalN50History, scope: OfflineReviewedStreamScope,
    journal_path: Path, open_ms: int, receipts: dict[str, int],
) -> dict[str, CausalRestWsResearch]:
    """D566: atomic all-50 preparation, no partial cohort ever returned."""
    return _join_receipts(
        history=history, scope=scope, journal_path=journal_path,
        open_ms=open_ms, receipts=receipts, full_cohort=True,
    )
