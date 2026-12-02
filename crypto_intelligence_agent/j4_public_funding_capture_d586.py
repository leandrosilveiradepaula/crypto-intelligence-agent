"""D586: bounded funding evidence from the EXISTING public ticker lease.

Observed schedules and BBO/mark state are not settled funding. Keep at most
one initial and two near-boundary samples per symbol/time/session. Never
write on a ticker callback, open a network connection or change a fill.
"""
from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import re

from .bybit_public_ticker_state_d385 import BybitTickerQuote, SOURCE, MAX_UTC_MS
from .j3_long_history_d528 import canonical
from .j3_derivatives_history_d536 import _atomic_page, MAX_PAGE_BYTES
from .j4_automatic_entry_materializer_d448 import _read_owner_bytes
from .j4_private_paper_ws_operator_d425 import _private_directory, exclusive_paper_operator_lock
from .market_data import DataValidationError

SCHEMA = "d586-public-funding-observations-v1"
MAX_RECORDS = 400
MAX_ARCHIVES = 4096
NEAR_MS = 10_000
MAX_SCHEDULE_OFFSET_MS = 7 * 86_400_000
_HASH = re.compile(r"[0-9a-f]{64}\Z")
_SYMBOL = re.compile(r"[A-Z0-9]{1,28}USDT\Z")
_MODES = ("public_ws_observed_unverified", "injected_offline_protocol_replay")
_PREFIX = "d586-funding-lease-"


class FundingObservationCapture:
    def __init__(self, *, symbols: frozenset[str], scope_sha256: str, data_mode: str):
        if (type(symbols) is not frozenset or not 1 <= len(symbols) <= 100
                or any(type(s) is not str or not _SYMBOL.fullmatch(s) for s in symbols)
                or type(scope_sha256) is not str or not _HASH.fullmatch(scope_sha256)
                or data_mode not in _MODES):
            raise DataValidationError("D586 bounded funding scope required")
        self.symbols = symbols
        self.scope_sha256 = scope_sha256
        self.data_mode = data_mode
        self.sessions = 0
        self.records = {}
        self.current = {}
        self.missing_schedule_frames = 0
        self.invalid_clock_frames = 0
        self.truncated = False

    def reset_session(self):
        self.sessions += 1
        self.current.clear()
        if self.sessions > 3:
            self.truncated = True

    @staticmethod
    def _sample(q):
        return {
            "exchange_at_ms": q.exchange_at_ms,
            "received_at_ms": q.received_at_ms,
            "cross_sequence": q.cross_sequence,
            "mark_price_quote": format(q.mark_price, "f"),
            "mark_observed_at_ms": q.mark_observed_at_ms,
            "indicated_funding_rate": (None if q.funding_rate is None
                                       else format(q.funding_rate, "f")),
            "funding_rate_observed_at_ms": q.funding_rate_observed_at_ms,
            "next_funding_at_ms": q.next_funding_at_ms,
            "next_funding_observed_at_ms": q.next_funding_observed_at_ms,
        }

    def observe(self, q: BybitTickerQuote):
        # Called ONLY with D385 post-ACK typed observations; no filesystem I/O.
        if (type(q) is not BybitTickerQuote or q.symbol not in self.symbols
                or q.source != SOURCE or not 1 <= self.sessions <= 3):
            return
        if (not 0 < q.exchange_at_ms <= q.received_at_ms < MAX_UTC_MS
                or q.received_at_ms - q.exchange_at_ms > 3000):
            self.invalid_clock_frames += 1
            return
        at = q.exchange_at_ms
        epoch = q.next_funding_at_ms
        old = self.current.get(q.symbol)
        if (type(epoch) is not int or not 0 < epoch < MAX_UTC_MS
                or abs(epoch - at) > MAX_SCHEDULE_OFFSET_MS
                or type(q.next_funding_observed_at_ms) is not int
                or not 0 < q.next_funding_observed_at_ms <= at):
            self.missing_schedule_frames += 1
            self.current.pop(q.symbol, None)
            return
        if old is not None:
            old_row = self.records[old]
            # A quote advertising the NEW epoch may be useful after the old
            # boundary. Keep its actual advertised epoch/rate, not a fake
            # settled rate of the old interval. Never bridge a session reset.
            if 0 <= at - old[2] <= NEAR_MS and old_row["after"] is None:
                old_row["after"] = self._sample(q)
        key = (self.sessions, q.symbol, epoch)
        row = self.records.get(key)
        if row is None:
            if len(self.records) >= MAX_RECORDS:
                self.truncated = True
                self.current.pop(q.symbol, None)
                return
            row = {"session": self.sessions, "symbol": q.symbol,
                   "advertised_funding_at_ms": epoch, "first": self._sample(q),
                   "last_advertised_exchange_at_ms": at, "before": None, "after": None}
            self.records[key] = row
        # Exact duplicate redelivery cannot move the sample time.
        if at < row["last_advertised_exchange_at_ms"]:
            return
        self.current[q.symbol] = key
        row["last_advertised_exchange_at_ms"] = at
        if 0 < epoch - at <= NEAR_MS:
            before = row["before"]
            if before is None or at > before["exchange_at_ms"]:
                row["before"] = self._sample(q)
        elif 0 <= at - epoch <= NEAR_MS and row["after"] is None:
            row["after"] = self._sample(q)

    def payload(self, lease_status):
        if lease_status not in ("lease_completed", "lease_abstained"):
            # Transport status labels may evolve; never persist arbitrary text.
            lease_status = "other_terminal_status"
        return {
            "source_mode": self.data_mode, "scope_sha256": self.scope_sha256,
            "ticker_lease_status": lease_status, "sessions_attempted": self.sessions,
            "missing_schedule_frames": self.missing_schedule_frames,
            "invalid_clock_frames": self.invalid_clock_frames,
            "capture_truncated": self.truncated,
            "records": [self.records[k] for k in sorted(self.records)],
            "funding_calendar_verified": False, "funding_settlement_verified": False,
            "orders_sent": False,
        }

    def archive(self, directory: Path, *, lease_status: str):
        payload = self.payload(lease_status)
        records = payload["records"]
        summary = {
            "schema_version": "d586-public-funding-capture-summary-v1",
            "status": "no_schedule_observed" if not records else "archive_unavailable",
            "source_mode": self.data_mode, "records": len(records),
            "near_before_count": sum(x["before"] is not None for x in records),
            "near_after_count": sum(x["after"] is not None for x in records),
            "capture_truncated": self.truncated, "archive_sha256": None,
            "funding_settlement_verified": False, "orders_sent": False,
        }
        if not records:
            return summary
        # After both streams finish. Auxiliary capture failure must not
        # invalidate the financial journal or require stopping held positions.
        lock = None
        try:
            home = _private_directory(directory)
            lock = exclusive_paper_operator_lock(home)
            digest = sha256(canonical(payload)).hexdigest()
            name = _PREFIX + digest + ".json"
            raw = canonical({"schema": SCHEMA, "payload": payload, "sha256": digest})
            if len(raw) > MAX_PAGE_BYTES:
                return summary
            if (home / name).exists() or (home / name).is_symlink():
                if _read_owner_bytes(home, name, MAX_PAGE_BYTES) != raw:
                    return summary
            else:
                count = 0
                with os.scandir(home) as entries:
                    for entry in entries:
                        if entry.name.startswith(_PREFIX):
                            count += 1
                            if count >= MAX_ARCHIVES:
                                summary["status"] = "archive_capacity_reached"
                                return summary
                _atomic_page(home, name, raw)
            summary["status"] = "archived_partial_capture" if self.truncated else "archived_observations"
            summary["archive_sha256"] = digest
        except (OSError, DataValidationError):
            pass
        finally:
            if lock is not None:
                os.close(lock)
        return summary


def read_observation_archive(directory: Path, digest: str) -> dict:
    """Read immutable owner-only observation evidence, never a settlement."""
    if type(digest) is not str or not _HASH.fullmatch(digest):
        raise DataValidationError("D586 invalid archive digest")
    home = _private_directory(directory)
    raw = _read_owner_bytes(home, _PREFIX + digest + ".json", MAX_PAGE_BYTES)
    try:
        env = json.loads(raw)
        p = env["payload"]
        if (type(env) is not dict or set(env) != {"schema", "payload", "sha256"}
                or env["schema"] != SCHEMA or env["sha256"] != digest
                or sha256(canonical(p)).hexdigest() != digest or raw != canonical(env)
                or type(p) is not dict or p["source_mode"] not in _MODES
                or type(p["scope_sha256"]) is not str or not _HASH.fullmatch(p["scope_sha256"])
                or type(p["records"]) is not list or not 1 <= len(p["records"]) <= MAX_RECORDS
                or any(p[k] is not False for k in
                       ("funding_calendar_verified", "funding_settlement_verified", "orders_sent"))):
            raise ValueError("D586 invalid archive")
        return p
    except (KeyError, TypeError, ValueError, UnicodeError, OverflowError) as exc:
        raise DataValidationError("D586 archive integrity invalid") from exc
