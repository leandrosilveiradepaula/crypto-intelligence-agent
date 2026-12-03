"""D558 durable, bounded history supervision policy; no market I/O here."""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
import json
import re

from .market_data import DataValidationError

HOUR_MS = 3_600_000
PAUSE_MS = 24 * HOUR_MS  # Legacy/initial ceiling, not a venue requirement.
PROGRESS_PAUSE_MS = HOUR_MS  # D564: conservative next-slot cooldown.
STATE_FILE = "d558-state.json"
SCHEMA = "d558-local-history-supervisor-v1"
_DIGEST = re.compile(r"[0-9a-f]{64}\Z")
MODES = ("ready", "inflight", "halted", "complete")
REASONS = ("initialized", "batch_claimed", "batch_progress", "phase_complete",
           "rate_limit_progress", "rate_limit_no_progress", "no_progress",
           "ambiguous_interrupted_batch", "unclassified_failure", "coverage_changed",
           "window_elapsed_no_get", "competing_service", "preflight_incomplete",
           "annual_acquisition_complete")


def _require(ok):
    if not ok:
        raise DataValidationError("D558 invalid supervisor state or progress")


@dataclass(frozen=True)
class Coverage:
    trade_saved: int
    trade_expected: int
    mark_saved: int
    mark_expected: int
    mark_gaps: int = 0

    def validate(self):
        values = asdict(self)
        _require(all(type(n) is int for n in values.values())
                 and 0 <= self.trade_saved <= self.trade_expected
                 and 0 <= self.mark_saved <= self.mark_expected
                 and self.trade_expected > 0 and self.mark_expected > 0
                 and self.mark_gaps >= 0)
        return self


@dataclass(frozen=True)
class State:
    plan_sha256: str
    permit_sha256: str
    coverage: Coverage
    mode: str
    reason: str
    updated_ms: int
    not_before_ms: int
    last_slot_ms: int
    block_rest: bool

    @property
    def dataset(self):
        if self.coverage.trade_saved < self.coverage.trade_expected:
            return "trade-5m"
        if self.coverage.mark_saved < self.coverage.mark_expected:
            return "mark-5m"
        return None

    def validate(self):
        _require(type(self.plan_sha256) is str and _DIGEST.fullmatch(self.plan_sha256)
                 and type(self.permit_sha256) is str and _DIGEST.fullmatch(self.permit_sha256)
                 and type(self.coverage) is Coverage)
        self.coverage.validate()
        _require(self.mode in MODES and self.reason in REASONS
                 and all(type(x) is int and x >= 0 for x in
                         (self.updated_ms, self.not_before_ms, self.last_slot_ms))
                 and self.updated_ms >= self.last_slot_ms
                 and type(self.block_rest) is bool
                 and (self.mode != "inflight" or self.block_rest)
                 and (self.mode not in ("ready", "complete") or not self.block_rest)
                 and (self.mode != "complete" or self.dataset is None)
                 and (self.mode not in ("ready", "complete") or self.coverage.mark_gaps == 0))
        return self

    def encode(self):
        self.validate()
        return json.dumps({"schema": SCHEMA, "state": asdict(self)}, sort_keys=True,
                          separators=(",", ":"), allow_nan=False).encode("ascii")


def decode_state(raw):
    _require(type(raw) is bytes and 0 < len(raw) <= 8192)
    try:
        env = json.loads(raw)
        p = env["state"]
        coverage = Coverage(**p["coverage"])
        state = State(**{**p, "coverage": coverage}).validate()
        # Exact canonical bytes reject duplicate, unknown and noncanonical fields.
        _require(raw == state.encode())
        return state
    except (ValueError, TypeError, KeyError, UnicodeError, RecursionError) as exc:
        raise DataValidationError("D558 malformed state") from exc


def initial_state(plan, permit, coverage, now_ms, not_before_ms):
    _require(type(now_ms) is int and type(not_before_ms) is int
             and 0 <= not_before_ms <= now_ms+PAUSE_MS and coverage.mark_gaps == 0)
    return State(plan, permit, coverage, "ready", "initialized",
                 now_ms, not_before_ms, 0, False).validate()


def window(now_ms):
    """Two fixed slots after J1's close/rank windows; cutoff before next close."""
    _require(type(now_ms) is int and now_ms > 0)
    hour = now_ms//HOUR_MS*HOUR_MS
    phase = now_ms-hour
    for start_min, last_min, end_min in ((18, 21, 34), (36, 39, 52)):
        if start_min*60_000 <= phase < last_min*60_000:
            return hour+start_min*60_000, hour+end_min*60_000
    return None


def rest_allowed(state, now_ms):
    state.validate()
    provider_pause = state.reason in ("initialized", "rate_limit_progress", "rate_limit_no_progress")
    return (type(now_ms) is int and now_ms >= state.updated_ms
            and (not provider_pause or now_ms >= state.not_before_ms)
            and not state.block_rest and state.mode != "inflight")


def acquisition_dataset(state, *, mark_after_trade_gaps=False):
    """An independently reviewed mark phase never changes trade coverage."""
    _require(type(mark_after_trade_gaps) is bool)
    if mark_after_trade_gaps:
        _require(state.coverage.trade_saved < state.coverage.trade_expected)
        return "mark-5m" if state.coverage.mark_saved < state.coverage.mark_expected else None
    return state.dataset


def next_action(state, now_ms, *, mark_after_trade_gaps=False):
    state.validate()
    if now_ms < state.updated_ms:
        return "clock_regressed"
    if state.mode == "inflight":
        return "interrupted"
    if state.mode in ("halted", "complete"):
        return state.mode
    if now_ms < state.not_before_ms:
        return "cooldown"
    dataset = acquisition_dataset(state, mark_after_trade_gaps=mark_after_trade_gaps)
    if dataset is None:
        return "preflight"
    slot = window(now_ms)
    if slot is None or slot[0] <= state.last_slot_ms:
        return "outside_slot"
    return dataset


def claim(state, now_ms, *, mark_after_trade_gaps=False):
    _require(next_action(state, now_ms, mark_after_trade_gaps=mark_after_trade_gaps)
             in ("trade-5m", "mark-5m"))
    return replace(state, mode="inflight", reason="batch_claimed", block_rest=True,
                   updated_ms=now_ms, last_slot_ms=window(now_ms)[0]).validate()


def halt(state, now_ms, reason, *, block_rest=True):
    return replace(state, mode="halted", reason=reason, block_rest=block_rest,
                   updated_ms=max(now_ms, state.updated_ms)).validate()


def reviewed_progress_pause(quota):
    """Only called after a genuine 10006. No quota header is a known case.

    Existing transport observes only reset deltas in 0..10 minutes.
    A present but unavailable/invalid reset is ambiguous: never shorten it.
    This is local pacing policy, not a promised venue quota or reset time.
    """
    _require(type(quota) is dict and type(quota.get("provider_quota_headers_present")) is bool)
    delta = quota.get("provider_reset_header_delta_ms")
    if not quota["provider_quota_headers_present"]:
        _require(set(quota) == {"provider_quota_headers_present"})
        return PROGRESS_PAUSE_MS
    if type(delta) is int and 0 <= delta <= 600_000:
        return max(PROGRESS_PAUSE_MS, delta + 60_000)
    return None


def settle(state, after, now_ms, *, outcome, gets, rate_limit_pause_ms=PAUSE_MS,
           mark_after_trade_gaps=False):
    """Only a complete, validated observation can consume an in-flight claim."""
    state.validate()
    after.validate()
    before = state.coverage
    _require(state.mode=="inflight" and type(now_ms) is int and now_ms>=state.updated_ms
             and type(gets) is int and 0<=gets<=50
             and type(rate_limit_pause_ms) is int
             and rate_limit_pause_ms in (PAUSE_MS, PROGRESS_PAUSE_MS)
             and (outcome=="rate_limit" or rate_limit_pause_ms==PAUSE_MS)
             and outcome in ("ok", "rate_limit", "window_elapsed_no_get", "competing_service")
             and (before.trade_expected, before.mark_expected)==(after.trade_expected, after.mark_expected)
             and before.trade_saved<=after.trade_saved and before.mark_saved<=after.mark_saved
             and after.mark_gaps==0)
    dataset = acquisition_dataset(state, mark_after_trade_gaps=mark_after_trade_gaps)
    if dataset=="trade-5m":
        _require(after.mark_saved==before.mark_saved)
        gain=after.trade_saved-before.trade_saved
    elif dataset=="mark-5m":
        _require(after.trade_saved==before.trade_saved)
        gain=after.mark_saved-before.mark_saved
    else:
        raise DataValidationError("D558 no remaining dataset")
    _require(gain<=gets*1000)
    common=replace(state, coverage=after, updated_ms=now_ms, block_rest=False)
    if outcome=="rate_limit":
        _require(gets>=1)
        return replace(common, mode="ready" if gain else "halted",
                       reason="rate_limit_progress" if gain else "rate_limit_no_progress",
                       # No-progress remains latched; do not shorten its REST guard.
                       not_before_ms=now_ms+(rate_limit_pause_ms if gain else PAUSE_MS)).validate()
    if outcome in ("window_elapsed_no_get", "competing_service"):
        _require(gets==0 and gain==0)
        return replace(common, mode="ready", reason=outcome).validate()
    if not gain or not gets:
        return replace(common, mode="halted", reason="no_progress").validate()
    reason=("phase_complete" if acquisition_dataset(common, mark_after_trade_gaps=mark_after_trade_gaps)!=dataset
            else "batch_progress")
    return replace(common, mode="ready", reason=reason,
                   # Preserve at least the established five-minute inter-batch pause.
                   not_before_ms=max(state.not_before_ms, now_ms+300_000)).validate()
