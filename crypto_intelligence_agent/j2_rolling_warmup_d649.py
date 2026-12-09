"""D649: roll a checked owner REST/WS window using one original J2 close.

No exchange I/O, no historical relabeling, and no change to the current
D462 decision receipt. A complete D644/D649 predecessor and a compatible
original D451 journal are required. Gaps/ambiguity fall back to REST.
The materialized rolling record carries the original REST batch and each
WS payload/digest/clock, without an unbounded recursive archive chain.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sqlite3
import stat

from .bybit_closed_stream_cache import (
    HOUR_MS, MAX_FRAME_BYTES, SQLiteOfflineClosedStreamJournal, _validated_payload,
)
from .j2_j4_paper_shutdown_d575 import check_paper_stop
from .market_data import DataGapError, DataValidationError

JOURNAL = re.compile(r"n50-d451-([a-f0-9]{18})-([0-9]{13})[.]sqlite\Z")
MAX_JOURNALS = 4
EPOCH_MAX_MS = 6 * 86_400_000


def _ws_item(item, *, symbol, launch, op, as_of):
    from . import j2_local_warmup_d644 as w
    w.require(type(item) is dict and set(item) == {
        "payload", "digest", "prior_scope_sha256", "prior_archive_sha256",
        "prior_capture_ms", "epoch_ms",
    }, "rolling WS proof shape")
    raw, digest = item["payload"], item["digest"]
    epoch, cap = item["epoch_ms"], item["prior_capture_ms"]
    w.require(type(raw) is str and len(raw) <= MAX_FRAME_BYTES
        and w.digest(digest) and w.digest(item["prior_scope_sha256"])
        and w.digest(item["prior_archive_sha256"])
        and type(epoch) is int and type(cap) is int
        and op <= cap < op + HOUR_MS and 0 < epoch <= cap
        and cap - epoch < EPOCH_MAX_MS, "rolling WS proof clock")
    d = _validated_payload(raw, digest)
    w.require(d["symbol"] == symbol and d["launch_ms"] == launch
        and d["open_ms"] == op and d["end_ms"] == op + HOUR_MS - 1
        and d["registry_sha256"] == item["prior_scope_sha256"]
        and d["scope_observed_ms"] == epoch
        and cap < d["received_ms"] <= min(as_of, op + HOUR_MS + 120_000)
        and op + HOUR_MS <= d["server_ms"] <= d["received_ms"]
        and op <= d["trade_ms"] <= d["server_ms"]
        and epoch <= d["server_ms"]
        and d["received_ms"] - d["server_ms"] <= 3_000,
        "rolling WS receipt identity or clock")
    return w._ws_candle(d)


def decode_roll(data, *, symbol, launch, start, end, as_of):
    """Revalidate every materialized origin; preserve exact per-bar quality."""
    from . import j2_local_warmup_d644 as w
    w.require(type(data) is dict and set(data) == {"base", "ws"}
        and type(data["ws"]) is list
        and 1 <= len(data["ws"]) <= (end-start)//HOUR_MS <= 122,
        "rolling window shape")
    base = data["base"]
    bars = ()
    if base is not None:
        w.require(type(base) is dict and set(base) == {
            "start_ms", "end_ms", "captured_at_ms", "launch_ms",
            "archive_sha256", "record",
        }, "rolling REST proof shape")
        lo, hi, cap = base["start_ms"], base["end_ms"], base["captured_at_ms"]
        w.require(all(type(t) is int for t in (lo, hi, cap, base["launch_ms"]))
            and lo % HOUR_MS == hi % HOUR_MS == 0
            and 24 <= (hi-lo)//HOUR_MS <= 122
            and lo <= start < hi < end and hi <= cap < hi + HOUR_MS
            and cap <= as_of and base["launch_ms"] == launch
            and w.digest(base["archive_sha256"]), "rolling REST proof clock")
        original = w._rest_candles(symbol, base["record"], lo, hi, cap)
        bars = tuple(b for b in original if start <= b.open_time_ms < end)
    ws_start = start + len(bars) * HOUR_MS
    w.require(len(data["ws"]) == (end-ws_start)//HOUR_MS,
        "rolling window gap or duplicate")
    return bars + tuple(_ws_item(item, symbol=symbol, launch=launch, op=op, as_of=as_of)
        for op, item in zip(range(ws_start, end, HOUR_MS), data["ws"]))


def _read_prior_receipts(home, prior, needed, as_of, stop_requested):
    from . import j2_local_warmup_d644 as w
    candidates = []
    for path in home.iterdir():
        match = JOURNAL.fullmatch(path.name)
        if match and match[1] == prior.scope_sha256[:18]:
            epoch = int(match[2])
            if 0 < epoch <= prior.captured_at_ms and prior.captured_at_ms-epoch < EPOCH_MAX_MS:
                candidates.append((epoch, path))
    if not 1 <= len(candidates) <= MAX_JOURNALS:
        return {}
    observed = {}
    duplicates = set()
    marks = ",".join("?" for _ in needed)
    for epoch, path in sorted(candidates):
        check_paper_stop(stop_requested)
        # A malformed candidate cannot be silently discarded in favor of
        # a potentially conflicting one. The outer reader falls back.
        fd = w._owner_file(home, path.name)
        try:
            before = os.fstat(fd)
            w.require(0 < before.st_size <= 64*1024*1024, "rolling journal size")
            with w._read_db(path, fd, before, scratch=home, same_directory_j2=True) as db:
                SQLiteOfflineClosedStreamJournal(path)._check_schema(db)
                rows = db.execute(
                    "SELECT symbol,open_ms,received_ms,registry_sha256,payload,digest "
                    "FROM confirmed WHERE open_ms=? AND symbol IN ("+marks+") LIMIT 51",
                    (prior.window_end_ms, *sorted(needed)),
                ).fetchall()
                w.require(len(rows) <= 50, "rolling receipt bound")
                for sym, op, receipt, registry, raw, digest in rows:
                    item = {"payload":raw, "digest":digest,
                        "prior_scope_sha256":prior.scope_sha256,
                        "prior_archive_sha256":prior.digest_sha256,
                        "prior_capture_ms":prior.captured_at_ms, "epoch_ms":epoch}
                    try:
                        d = _validated_payload(raw, digest)
                        w.require(sym in needed and (sym,op,receipt,registry)==(
                            d["symbol"],d["open_ms"],d["received_ms"],d["registry_sha256"]),
                            "rolling row identity")
                        _ws_item(item,symbol=sym,launch=needed[sym],
                            op=prior.window_end_ms,as_of=as_of)
                    except (DataGapError,DataValidationError,ValueError,TypeError,KeyError,
                            UnicodeError,OverflowError):
                        # A late or invalid receipt is not reusable. If another
                        # candidate claims this symbol, ambiguity also vetoes it.
                        duplicates.add(sym)
                        continue
                    if sym in observed:
                        duplicates.add(sym)
                    observed[sym] = item
            after = path.lstat()
            w.require((before.st_dev,before.st_ino)==(after.st_dev,after.st_ino)
                and stat.S_ISREG(after.st_mode),"rolling journal replaced")
        finally:
            os.close(fd)
    return {s:item for s,item in observed.items() if s not in duplicates}


def select_rolling_records(*, home, launches, end, hours, as_of, excluded, stop_requested=None):
    """Return only complete one-hour rolls; never write or request market data.

    A prior purely J1 window is not rolled in this version: ordinary D644
    local selection remains preferred. More than one predecessor snapshot
    for an hour is ambiguous and conservatively uses the existing fallback.
    """
    from . import j2_local_warmup_d644 as w
    home = w._safe_directory(home)
    check_paper_stop(stop_requested)
    try:
        candidates = []
        for path in home.iterdir():
            m = w.NAME.fullmatch(path.name) or w.ROLL_NAME.fullmatch(path.name)
            if m and int(m[2]) == end-HOUR_MS and int(m[3]) == hours:
                candidates.append(path)
        if len(candidates) != 1:
            return {}
        path = candidates[0]
        envelope = w._read_envelope(home,path.name)
        prior = w.decode(envelope,path)
        w.require(prior.window_end_ms == end-HOUR_MS and prior.history_hours == hours
            and prior.captured_at_ms < as_of,"rolling predecessor time")
        old = envelope["payload"]["rows"]
        prior_launch = dict(prior.launches)
        needed = {s:t for s,t in launches.items() if s not in excluded
            and prior_launch.get(s)==t and s in old and old[s]["source"] in ("rest","roll")}
        if not needed:
            return {}
        receipts = _read_prior_receipts(home,prior,needed,as_of,stop_requested)
        result = {}
        start = end-hours*HOUR_MS
        for symbol, item in receipts.items():
            check_paper_stop(stop_requested)
            record = old[symbol]
            if record["source"] == "rest":
                base = {"start_ms":prior.window_end_ms-hours*HOUR_MS,
                    "end_ms":prior.window_end_ms,"captured_at_ms":prior.captured_at_ms,
                    "launch_ms":needed[symbol],"archive_sha256":prior.digest_sha256,
                    "record":record["data"]}
                ws = []
            else:
                base = record["data"]["base"]
                ws = [x for x in record["data"]["ws"]
                    if _validated_payload(x["payload"],x["digest"])["open_ms"] >= start]
            if base is not None and base["end_ms"] <= start:
                base = None
            data = {"base":base,"ws":ws+[item]}
            decode_roll(data,symbol=symbol,launch=needed[symbol],start=start,end=end,as_of=as_of)
            result[symbol] = data
        return result
    except (DataGapError,DataValidationError,OSError,sqlite3.DatabaseError,ValueError,
            TypeError,KeyError,UnicodeError,OverflowError):
        return {}
