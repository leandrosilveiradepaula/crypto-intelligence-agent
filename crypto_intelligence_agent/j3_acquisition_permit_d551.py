"""D551: explicit, finite acquisition window for one frozen annual research plan.

This authorizes retrospective downloads only. It does not refresh the old
cohort or certify that a contract is currently trading. Default age limits
and all live-data paths remain unchanged. No quota/retry policy changes.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
import json
import os
from pathlib import Path
import tempfile

from .bybit_public_j1_transport import HOUR_MS
from .market_data import DataValidationError

DAY = 24 * HOUR_MS
ORIGINAL_AGE_MS = 30 * DAY
MAX_ACQUISITION_AGE_MS = 365 * DAY
PERMIT_FILE = "d551-acquisition-permit.json"
SCHEMA = "d551-annual-acquisition-permit-v1"
MAX_PERMIT_BYTES = 4096
DATASETS = ("trade-5m", "mark-5m")


def _require(ok):
    if not ok:
        raise DataValidationError("D551 invalid or expired historical acquisition permit")


def _canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True,
                      separators=(",", ":"), allow_nan=False).encode("ascii")


@dataclass(frozen=True)
class AcquisitionPermit:
    plan_sha256: str
    created_ms: int
    deadline_ms: int

    def payload(self):
        return {"plan_sha256": self.plan_sha256, "created_ms": self.created_ms,
                "deadline_ms": self.deadline_ms, "requested_days": 365,
                "datasets": list(DATASETS), "retrospective_only": True,
                "metadata_current_verified": False}

    @property
    def digest(self):
        return sha256(_canonical(self.payload())).hexdigest()

    def envelope(self):
        return {"schema": SCHEMA, "payload": self.payload(), "sha256": self.digest}

    def encode(self):
        return _canonical(self.envelope())


def validate_permit(plan, permit):
    _require(type(permit) is AcquisitionPermit
             and permit.plan_sha256 == plan.digest
             and type(permit.created_ms) is int
             and type(permit.deadline_ms) is int
             and plan.observed_at_ms <= permit.created_ms < permit.deadline_ms
             and plan.observed_at_ms + ORIGINAL_AGE_MS < permit.deadline_ms
             <= plan.observed_at_ms + MAX_ACQUISITION_AGE_MS
             and plan.source_mode in ("public_rest_observed_unverified",
                                      "injected_offline_protocol_replay"))
    return permit


def decode_permit(raw, plan):
    _require(type(raw) is bytes and 2 <= len(raw) <= MAX_PERMIT_BYTES)
    try:
        env = json.loads(raw)
        _require(type(env) is dict and set(env) == {"schema", "payload", "sha256"}
                 and env["schema"] == SCHEMA and type(env["payload"]) is dict)
        p = env["payload"]
        permit = validate_permit(plan, AcquisitionPermit(p["plan_sha256"],
                                      p["created_ms"], p["deadline_ms"]))
        # Exact canonical bytes reject extra/duplicate keys and alternate encodings.
        _require(raw == permit.encode())
        return permit
    except (ValueError, TypeError, KeyError, UnicodeError, RecursionError) as exc:
        raise DataValidationError("D551 malformed permit") from exc


def load_optional_permit(home, plan):
    from .j4_automatic_entry_materializer_d448 import _read_owner_bytes
    target = home / PERMIT_FILE
    if not target.exists() and not target.is_symlink():
        return None
    return decode_permit(_read_owner_bytes(home, PERMIT_FILE, MAX_PERMIT_BYTES), plan)


def publish_permit_once(home, plan, permit):
    """Caller holds the existing owner lock. No replacement or renewal in place."""
    raw = validate_permit(plan, permit).encode()
    fd, temp = tempfile.mkstemp(prefix=".d551-permit-", dir=home)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temp, home / PERMIT_FILE)
        d = os.open(home, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(d)
        finally:
            os.close(d)
    finally:
        os.unlink(temp)


def acquisition_deadline(plan, permit, *, dataset, days, now_ms,
                         max_gets, min_interval_seconds):
    """Check live acquisition scope, not the age of a previously saved page."""
    if permit is None:
        return plan.observed_at_ms + ORIGINAL_AGE_MS
    validate_permit(plan, permit)
    _require(dataset in DATASETS and type(days) is int and days == 365
             and type(now_ms) is int and permit.created_ms <= now_ms < permit.deadline_ms
             and type(max_gets) is int and 1 <= max_gets <= 50
             and 10 <= min_interval_seconds <= 12)
    return permit.deadline_ms


def permit_for_campaign(home, plan, *, dataset, days, now_ms):
    # The extension is deliberately unavailable to other datasets/durations.
    if days != 365 or dataset not in DATASETS:
        return None
    permit = load_optional_permit(home, plan)
    if permit is not None:
        acquisition_deadline(plan, permit, dataset=dataset, days=days,
                             now_ms=now_ms, max_gets=50, min_interval_seconds=10)
    return permit


def permit_evidence(permit):
    if permit is None:
        return {}
    return {"acquisition_permit_sha256": permit.digest,
            "acquisition_deadline_ms": permit.deadline_ms,
            "historical_cohort_observation_unchanged": True,
            "metadata_current_verified": False}
