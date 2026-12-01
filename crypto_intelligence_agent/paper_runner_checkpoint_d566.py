"""D566 bounded-state PAPER trailing over fresh observed marks.

Unlike legacy RUNNER2 this opt-in checkpoint stores first, favorable extreme,
latest and trigger witnesses plus a rolling digest and exact counters. It
does NOT retain all raw marks or prove unobserved intrabar chronology. The
ratchet is never reset at a reconnect; a gap is counted and the next fresh
observed price alone drives the decision. A trigger is immutable, but a later
fresh quote may re-confirm a latched intent after a crash before reservation.
The existing AUTO4 ledger is the only financial writer.
"""
from __future__ import annotations

from decimal import Decimal, localcontext
from hashlib import sha256
import json
import re

from .market_data import DataValidationError
from .paper_runner_trailing import (
    CONTINUOUS_CHECKPOINT, PaperRunnerMark, PaperRunnerTrailPolicy,
    PaperRunnerTrailReport, PaperRunnerTrailState,
    continuous_runner_policy_payload, inspect_paper_runner_trail,
)
from .synthetic_manual_exit_replay import _EXACT_CONTEXT, _utc_ms
from .synthetic_position_state import SyntheticSide

_BPS = Decimal(10000)
_MAX_COUNT = 2**63-1
_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
_FIELDS = {"fingerprint", "policy", "first", "best", "last", "trigger",
           "trigger_number", "count", "gap_count", "max_gap_ms", "chain_sha256"}


def _canonical(value) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")


def _row(mark: PaperRunnerMark) -> list:
    if type(mark) is not PaperRunnerMark:
        raise DataValidationError("D566 typed runner mark required")
    return [mark.symbol, mark.at_ms, str(mark.mark_price_quote)]


def _mark(raw) -> PaperRunnerMark:
    try:
        if type(raw) is not list or len(raw) != 3 or type(raw[2]) is not str:
            raise ValueError("row")
        value = PaperRunnerMark(raw[0], raw[1], Decimal(raw[2]))
        if _row(value) != raw:
            raise ValueError("noncanonical")
        return value
    except (ValueError, TypeError, ArithmeticError) as exc:
        raise DataValidationError("D566 invalid checkpoint mark") from exc


def _next_hash(previous: str, mark: PaperRunnerMark) -> str:
    return sha256(previous.encode("ascii") + b"|" + _canonical(_row(mark))).hexdigest()


def checkpoint_start(fingerprint: str, policy: PaperRunnerTrailPolicy,
                     mark: PaperRunnerMark) -> dict:
    if type(fingerprint) is not str or _DIGEST.fullmatch(fingerprint) is None:
        raise DataValidationError("D566 exact position fingerprint required")
    row = _row(mark)
    return {"fingerprint": fingerprint, "policy": continuous_runner_policy_payload(policy),
            "first": row, "best": list(row), "last": list(row), "trigger": None,
            "trigger_number": None, "count": 1, "gap_count": 0, "max_gap_ms": 0,
            "chain_sha256": _next_hash("0"*64, mark)}


def checkpoint_last_mark(data: dict) -> PaperRunnerMark:
    if type(data) is not dict or set(data) != _FIELDS:
        raise DataValidationError("D566 invalid checkpoint fields")
    return _mark(data["last"])


def _stop(first, best, side, policy):
    with localcontext(_EXACT_CONTEXT):
        if side is SyntheticSide.LONG:
            active = best >= first * (_BPS + policy.activation_bps) / _BPS
            stop = best * (_BPS-policy.trail_distance_bps) / _BPS if active else None
        elif side is SyntheticSide.SHORT:
            active = best <= first * (_BPS-policy.activation_bps) / _BPS
            stop = best * (_BPS+policy.trail_distance_bps) / _BPS if active else None
        else:
            raise DataValidationError("D566 invalid runner side")
    return active, stop


def _crossed(price, stop, side):
    return stop is not None and (price <= stop if side is SyntheticSide.LONG else price >= stop)


def checkpoint_report(data: dict, balance, fingerprint: str,
                      policy: PaperRunnerTrailPolicy, as_of_ms: int) -> PaperRunnerTrailReport:
    last = checkpoint_last_mark(data)
    cutoff = _utc_ms(as_of_ms, "D566 checkpoint cutoff")
    if (data["fingerprint"] != fingerprint
            or type(fingerprint) is not str or _DIGEST.fullmatch(fingerprint) is None
            or data["policy"] != continuous_runner_policy_payload(policy)
            or type(data["chain_sha256"]) is not str
            or _DIGEST.fullmatch(data["chain_sha256"]) is None):
        raise DataValidationError("D566 checkpoint position or policy changed")
    first, best = _mark(data["first"]), _mark(data["best"])
    count, gaps, max_gap = data["count"], data["gap_count"], data["max_gap_ms"]
    number = data["trigger_number"]
    trigger = None if data["trigger"] is None else _mark(data["trigger"])
    if (any(type(x) is not int for x in (count, gaps, max_gap))
            or not 1 <= count <= _MAX_COUNT or not 0 <= gaps < count
            or not 0 <= max_gap <= last.at_ms-first.at_ms
            or (count == 1 and (first != last or first != best or max_gap != 0
                or data["chain_sha256"] != _next_hash("0"*64, first)))
            or (count > 1 and (last.at_ms <= first.at_ms or max_gap <= 0
                or count-1 > last.at_ms-first.at_ms))
            or (gaps == 0 and max_gap > policy.max_tick_gap_ms)
            or (gaps > 0 and max_gap <= policy.max_tick_gap_ms)
            or first.symbol != balance.symbol or best.symbol != first.symbol
            or last.symbol != first.symbol or not first.at_ms <= best.at_ms <= last.at_ms
            or last.at_ms > cutoff or cutoff-last.at_ms > policy.max_last_tick_age_ms):
        raise DataValidationError("D566 invalid or stale checkpoint provenance")
    # Reuse RUNNER1's exact financial eligibility and conservation checks.
    initial = inspect_paper_runner_trail(balance, (first,), policy=policy,
                                       as_of_ms=first.at_ms)
    if initial.state is PaperRunnerTrailState.WAITING_FOR_CONFIRMED_RUNNER:
        raise DataValidationError("D566 runner no longer fully confirmed")
    side = balance.side
    active, stop = _stop(first.mark_price_quote, best.mark_price_quote, side, policy)
    reference = last if trigger is None else trigger
    if (reference.symbol != first.symbol
            or (side is SyntheticSide.LONG and best.mark_price_quote <
                max(first.mark_price_quote, reference.mark_price_quote))
            or (side is SyntheticSide.SHORT and best.mark_price_quote >
                min(first.mark_price_quote, reference.mark_price_quote))):
        raise DataValidationError("D566 checkpoint favorable witness invalid")
    if trigger is None:
        if number is not None or _crossed(last.mark_price_quote, stop, side):
            raise DataValidationError("D566 missing checkpoint trigger")
    elif (type(number) is not int or not 2 <= number <= count
            or trigger.symbol != first.symbol or not best.at_ms < trigger.at_ms <= last.at_ms
            or (number == count and trigger != last)
            or not active or not _crossed(trigger.mark_price_quote, stop, side)):
        raise DataValidationError("D566 invalid latched trigger")
    state = (PaperRunnerTrailState.TRIGGERED_HYPOTHETICAL_ONLY if trigger is not None
             else PaperRunnerTrailState.TRACKING if active
             else PaperRunnerTrailState.NOT_ACTIVATED)
    return PaperRunnerTrailReport(
        state, count, balance.runner_floor_units, active, number, stop,
        sha256(_canonical(data)).hexdigest(), CONTINUOUS_CHECKPOINT, gaps, max_gap,
    )


def checkpoint_advance(data: dict, previous: PaperRunnerTrailReport,
                       policy: PaperRunnerTrailPolicy, mark: PaperRunnerMark,
                       *, side: SyntheticSide | None = None) -> dict:
    last = checkpoint_last_mark(data)
    _row(mark)
    if (previous.journal_mode != CONTINUOUS_CHECKPOINT
            or previous.digest_sha256 != sha256(_canonical(data)).hexdigest()
            or previous.observed_tick_count != data["count"]):
        raise DataValidationError("D566 exact previous checkpoint report required")
    if mark.symbol != last.symbol or mark.at_ms < last.at_ms:
        raise DataValidationError("D566 noncausal checkpoint mark")
    if mark.at_ms == last.at_ms:
        if mark != last:
            raise DataValidationError("D566 conflicting duplicate mark")
        return data
    if data["count"] >= _MAX_COUNT:
        raise DataValidationError("D566 checkpoint counter exhausted")
    # Side is provided from the same validated immutable AUTO4 balance.
    if side not in (SyntheticSide.LONG, SyntheticSide.SHORT):
        raise DataValidationError("D566 exact position direction required")
    gap = mark.at_ms-last.at_ms
    result = {**data, "last": _row(mark), "count": data["count"]+1,
              "gap_count": data["gap_count"]+int(gap>policy.max_tick_gap_ms),
              "max_gap_ms": max(data["max_gap_ms"], gap),
              "chain_sha256": _next_hash(data["chain_sha256"],mark)}
    if data["trigger"] is not None:
        # Recovery before AUTO4 reservation: keep original trigger and stop,
        # refresh only the actual observed quote; no historical fill inferred.
        return result
    if _crossed(mark.mark_price_quote, previous.last_stop_mark_quote, side):
        result["trigger"] = _row(mark)
        result["trigger_number"] = result["count"]
        return result
    best = _mark(data["best"])
    if ((side is SyntheticSide.LONG and mark.mark_price_quote > best.mark_price_quote)
            or (side is SyntheticSide.SHORT and mark.mark_price_quote < best.mark_price_quote)):
        result["best"] = _row(mark)
    return result
