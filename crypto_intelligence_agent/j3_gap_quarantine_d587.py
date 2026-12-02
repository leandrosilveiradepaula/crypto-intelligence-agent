"""D587: preserve genuine partial historical responses and defer exact holes.

Only the existing D543 annual trade collector opts in. No new transport,
synthetic candles, denominator change, automatic retry or relaxed preflight.
"""
from __future__ import annotations

import json
import os
from hashlib import sha256
from pathlib import Path
import re

from .bybit_linear_candle_research import stage_bybit_linear_kline
from .j4_automatic_entry_materializer_d448 import _read_owner_bytes, _atomic_private_write
from .j4_private_paper_ws_operator_d425 import _private_directory
from .market_data import DataValidationError, interval_duration_ms

FILE_NAME = "d587-trade-gap-evidence.json"
SCHEMA = "d587-observed-trade-gap-ledger-v1"
MAX_BYTES = 32768
MAX_RECORDS = 128
_SHA = re.compile(r"[0-9a-f]{64}\Z")
_SYMBOL = re.compile(r"[A-Z0-9]{1,28}USDT\Z")


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


def partial_page(payload, **kwargs):
    """After an exact parser DataGapError, admit only valid descending runs.

    Callers must have already validated the requested window via the strict
    parser. Reject extra rows, duplicates, reorder, off-grid/out-of-range
    rows, invalid prices/volume and symbol/category mismatch, not gaps.
    """
    start, end = kwargs["start_open_ms"], kwargs["end_open_ms"]
    dt = interval_duration_ms(kwargs["interval"])
    result = payload.get("result") if type(payload) is dict else None
    if (type(payload) is not dict or type(payload.get("retCode")) is not int
            or payload["retCode"] != 0 or type(result) is not dict
            or result.get("symbol") != kwargs["symbol"]
            or result.get("category") != "linear" or type(result.get("list")) is not list
            or not 0 < start < end or start % dt or end % dt
            or not 1 <= (end-start)//dt <= 1000):
        raise DataValidationError("D587 invalid partial page identity")
    rows = result["list"]
    if len(rows) > (end-start)//dt:
        raise DataValidationError("D587 extra provider rows")
    prev = end
    groups = []
    current = []
    for row in rows:
        if (type(row) is not list or len(row) != 7
                or any(type(v) is not str for v in row)
                or not 1 <= len(row[0]) <= 16 or not row[0].isascii()
                or not row[0].isdecimal()):
            raise DataValidationError("D587 invalid partial provider row")
        t = int(row[0])
        if not start <= t < prev or t % dt:
            raise DataValidationError("D587 invalid descending partial UTC grid")
        if current and prev-t != dt:
            groups.append(current)
            current = []
        current.append(row)
        prev = t
    if current:
        groups.append(current)
    # Each accepted run uses the original full parser, not a weaker OHLC path.
    accepted = []
    cursor = start
    holes = []
    for group in reversed(groups):
        a, b = int(group[-1][0]), int(group[0][0])+dt
        page = stage_bybit_linear_kline(
            {**payload, "result": {**result, "list": group}},
            **{**kwargs, "start_open_ms": a, "end_open_ms": b},
        )
        if a > cursor:
            holes.append((cursor, a))
        accepted.append(page.candles)
        cursor = b
    if cursor < end:
        holes.append((cursor, end))
    if not holes:
        raise DataValidationError("D587 no genuine missing interval")
    if sum(len(run) for run in accepted)+sum((b-a)//dt for a,b in holes)!=(end-start)//dt:
        raise DataValidationError("D587 inconsistent partial coverage")
    return tuple(accepted), tuple(holes), sha256(canonical(payload)).hexdigest()


class TradeGapLedger:
    """Owner-only bounded evidence. Caller holds the existing D528 lock."""
    def __init__(self, home: Path, plan):
        self.home = _private_directory(home)
        self.plan = plan
        self.digest = plan.digest
        self.rows = []
        p = home / FILE_NAME
        if p.exists() or p.is_symlink():
            raw = _read_owner_bytes(home, FILE_NAME, MAX_BYTES)
            try:
                data = json.loads(raw)
                if (type(data) is not dict or set(data)!={"schema","plan_sha256","records"}
                        or data["schema"] != SCHEMA or data["plan_sha256"] != self.digest
                        or type(data["records"]) is not list or len(data["records"]) > MAX_RECORDS
                        or raw != canonical(data)):
                    raise ValueError("D587 malformed gap ledger")
                for row in data["records"]:
                    self._validate(row)
                    if any(row["symbol"]==old["symbol"] and
                           row["start_ms"]<old["end_ms"] and old["start_ms"]<row["end_ms"]
                           for old in self.rows):
                        raise ValueError("D587 overlapping gap evidence")
                    self.rows.append(row)
            except (ValueError, TypeError, KeyError, UnicodeError) as exc:
                raise DataValidationError("D587 invalid persisted gap ledger") from exc

    def _validate(self, r):
        if type(r) is not dict or set(r)!={"symbol","start_ms","end_ms","request_start_ms",
                                          "request_end_ms","observed_at_ms","response_sha256"}:
            raise DataValidationError("D587 invalid gap record shape")
        symbol = r["symbol"]
        launch = dict(self.plan.members).get(symbol) if type(symbol) is str else None
        fields = ("start_ms","end_ms","request_start_ms","request_end_ms","observed_at_ms")
        if (launch is None or not _SYMBOL.fullmatch(symbol)
                or any(type(r[k]) is not int for k in fields)
                or any(r[k]%300000 for k in fields[:-1])
                or not max(launch,self.plan.cutoff_ms-365*86400000)<=r["request_start_ms"]<=r["start_ms"]
                <r["end_ms"]<=r["request_end_ms"]<=self.plan.cutoff_ms
                or not 1<= (r["request_end_ms"]-r["request_start_ms"])//300000<=1000
                or r["observed_at_ms"]<self.plan.observed_at_ms
                or type(r["response_sha256"]) is not str or not _SHA.fullmatch(r["response_sha256"])):
            raise DataValidationError("D587 gap outside original annual scope")

    def remaining_ranges(self, symbol, start, end):
        cursor = start
        out = []
        for r in sorted((x for x in self.rows if x["symbol"]==symbol),
                        key=lambda x:x["start_ms"]):
            a,b = r["start_ms"],r["end_ms"]
            if b<=cursor or a>=end:
                continue
            if a>cursor:
                out.append((cursor,min(a,end)))
            cursor=max(cursor,b)
            if cursor>=end:
                break
        if cursor<end:
            out.append((cursor,end))
        return tuple(out)

    def record(self, symbol, request_start, request_end, holes, observed_at, digest):
        rows = list(self.rows)
        for a,b in holes:
            r={"symbol":symbol,"start_ms":a,"end_ms":b,"request_start_ms":request_start,
               "request_end_ms":request_end,"observed_at_ms":observed_at,"response_sha256":digest}
            self._validate(r)
            if any(symbol==old["symbol"] and a<old["end_ms"] and old["start_ms"]<b for old in rows):
                raise DataValidationError("D587 overlapping observed missing interval")
            rows.append(r)
        if len(rows)>MAX_RECORDS:
            raise DataValidationError("D587 gap evidence capacity reached; review required")
        raw=canonical({"schema":SCHEMA,"plan_sha256":self.digest,"records":rows})
        if len(raw)>MAX_BYTES:
            raise DataValidationError("D587 gap evidence size exceeded")
        _atomic_private_write(self.home,FILE_NAME,raw)
        self.rows=rows

    def summary(self):
        return {"observed_deferred_ranges":len(self.rows),
                "observed_deferred_rows_at_capture":sum((x["end_ms"]-x["start_ms"])//300000 for x in self.rows),
                "gap_ledger_sha256":sha256(canonical({"schema":SCHEMA,"plan_sha256":self.digest,
                                                    "records":self.rows})).hexdigest(),
                "automatic_gap_retry":False}
