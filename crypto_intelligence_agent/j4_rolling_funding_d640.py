"""D640: bounded, explicitly authorized rolling PAPER funding cohorts.

Existing completed batches are immutable anchors. The existing D539 lease is
the sole writer; the root marker must pin a preinitialized private state.
A cohort's content-addressed plan is durable before its state is appended.
A crash before append leaves an unused plan, never a network authorization.
No new timer, trading authority, market source, or reset.
"""
from dataclasses import asdict, replace
from hashlib import sha256
import json
import os
from pathlib import Path

from . import j4_recent_funding_supervision_d624 as sup
from .j3_long_history_d528 import canonical
from .j4_automatic_entry_materializer_d448 import _atomic_private_write, _read_owner_bytes
from .j4_funding_cohorts_d635 import (
    LEGACY_MAX_COHORTS, MAX_COHORTS, read_cohorts, validate_plan_chain,
)
from .j4_paper_recent_funding_d621 import (
    MAX_POSITIONS, _closed, _window, assess_recent_funding, confirm_frozen_inventory,
    decode_frozen_plan, frozen_plan, persist_frozen_plan,
)
from .j4_private_paper_ws_operator_d425 import _private_directory
from .market_data import DataValidationError

STATE_HOME = Path("/var/lib/cia-collection-supervisor")
SCHEMA = "d640-rolling-funding-state-v1"
MAX_STATE_BYTES = 2*1024*1024
# Keep the former authorization ceiling; changing chain capacity cannot
# implicitly increase the number of public requests permitted.
MAX_AUTHORIZED_GETS = LEGACY_MAX_COHORTS*sup.MAX_BATCHES*50


def require(ok):
    if not ok:
        raise DataValidationError("D640 rolling funding contract mismatch")


def base_plans(activation):
    plans=(activation["plan_sha256"], *activation["supplemental_plan_sha256s"])
    require(len(plans)<=LEGACY_MAX_COHORTS)
    return validate_plan_chain(plans)


def validate_policy(activation):
    policy = activation["rolling"]
    base = base_plans(activation)
    require(type(policy) is dict and set(policy) == {
        "base_supplemental_batch_sha256s", "max_new_cohorts",
        "max_positions_per_cohort", "max_new_positions", "max_public_gets"})
    hashes = policy["base_supplemental_batch_sha256s"]
    require(type(hashes) is list and len(hashes) == len(base)-1 and
            all(type(x) is str and sup._SHA.fullmatch(x) for x in hashes))
    # Read old v3 policies unchanged, including any redundant legacy cap.
    # Above the previous ceiling, a cohort cap cannot exceed the approved
    # position budget (one position is the minimum size of a cohort).
    positions=policy["max_new_positions"]
    require(type(positions) is int and 1<=positions<=MAX_POSITIONS)
    cohort_limit=min(MAX_COHORTS-len(base),
                     max(LEGACY_MAX_COHORTS-len(base),positions))
    for key, limit in (
        ("max_new_cohorts", cohort_limit),
        ("max_positions_per_cohort", MAX_POSITIONS),
        ("max_new_positions", MAX_POSITIONS),
        ("max_public_gets", MAX_AUTHORIZED_GETS),
    ):
        value = policy[key]
        require(type(value) is int and 1 <= value <= limit)
    require(policy["max_positions_per_cohort"] <= policy["max_new_positions"])
    return policy


def authorization_digest(activation):
    validate_policy(activation)
    # The executable pin is checked separately by the live interlock.
    # A reviewed code-only successor must preserve this same state.
    stable = {key: value for key, value in activation.items() if key != "motor_commit"}
    return sha256(canonical(stable)).hexdigest()


def state_name(activation):
    return "d640-rolling-"+authorization_digest(activation)+".json"


def base_states(home, activation):
    policy = validate_policy(activation)
    plans = base_plans(activation)
    hashes = (activation["primary_batch_sha256"], *policy["base_supplemental_batch_sha256s"])
    states = tuple(sup.load_batch(home, plan, supplemental=i!=0) for i,plan in enumerate(plans))
    prior = 0
    for state, digest in zip(states, hashes):
        require(state.mode == "complete" and sha256(state.encode()).hexdigest() == digest)
        if state.batches:
            require(state.last_slot_ms > prior)
            prior = state.last_slot_ms
    return states


def _validate_states(activation, bases, states):
    policy = validate_policy(activation)
    require(type(states) is tuple and len(states) <= policy["max_new_cohorts"])
    validate_plan_chain((*base_plans(activation), *(s.plan_sha256 for s in states)))
    prior = max(s.last_slot_ms for s in bases)
    for i, state in enumerate(states):
        require(type(state) is sup.BatchState)
        state.encode()
        if state.batches:
            require(state.last_slot_ms > prior)
            prior = state.last_slot_ms
        else:
            require(state == sup.BatchState(state.plan_sha256) or
                    (state.mode in ("complete", "complete_with_gaps")
                     and state.reason == "no_pending_requests" and state.public_gets == 0))
        require(state.mode == "complete" or i == len(states)-1)
    require(sum(s.public_gets for s in states) <= policy["max_public_gets"])
    return states


def encode_states(activation, bases, states):
    _validate_states(activation, bases, states)
    raw=canonical({"schema": SCHEMA, "authorization_sha256": authorization_digest(activation),
                   "batches": [asdict(s) for s in states]})
    require(len(raw)<=MAX_STATE_BYTES)
    return raw


def decode_states(raw, activation, bases):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_STATE_BYTES)
    try:
        data = json.loads(raw)
        require(type(data) is dict and type(data["batches"]) is list)
        states = tuple(sup.BatchState(**item) for item in data["batches"])
        require(raw == encode_states(activation, bases, states))
        return states
    except (ValueError, KeyError, TypeError, AttributeError, UnicodeError, RecursionError) as exc:
        raise DataValidationError("D640 invalid rolling funding state") from exc


def read_states(home, activation):
    home = _private_directory(home)
    bases = base_states(home, activation)
    return decode_states(_read_owner_bytes(home, state_name(activation), MAX_STATE_BYTES),
                         activation, bases)


def initialize(home, activation, *, predecessor):
    """Explicit prepublication step only, under the existing admin/owner locks.

    Require the current v2 marker, exact old batch pins, and an exclusive new
    file. No automatic initialization under the v3 marker or from tick().
    """
    require(sup.read_activation() == predecessor and
            sup.decode_activation(canonical(predecessor)) == predecessor and
            sup.decode_activation(canonical(activation)) == activation and
            predecessor["schema"] == sup.COHORT_ACTIVATION_SCHEMA and
            activation["schema"] == sup.ROLLING_ACTIVATION_SCHEMA)
    require(all(activation[k] == predecessor[k] for k in (
        "plan_sha256", "primary_batch_sha256", "supplemental_plan_sha256s")))
    home = _private_directory(home)
    raw = encode_states(activation, base_states(home, activation), ())
    fd = os.open(home/state_name(activation), os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    dfd = os.open(home, os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)
    return read_states(home, activation)


def active(home, activation, *, states=None):
    bases = base_states(home, activation)
    if states is None:
        states = read_states(home, activation)
    _validate_states(activation, bases, states)
    prior = max(s.last_slot_ms for s in bases)
    for state in states:
        if state.mode != "complete":
            return state, True, prior
        prior = max(prior, state.last_slot_ms)
    return (states or bases)[-1], True, prior


def plan_chain(home, activation, *, states=None):
    if states is None:
        states = read_states(home, activation)
    return validate_plan_chain((*base_plans(activation), *(s.plan_sha256 for s in states)))


def remaining_gets(activation, states):
    return validate_policy(activation)["max_public_gets"] - sum(s.public_gets for s in states)


def can_append(activation, states):
    return (len(states) < validate_policy(activation)["max_new_cohorts"]
            and remaining_gets(activation, states) > 0
            and all(s.mode == "complete" for s in states))


def validate_cohort_sizes(activation, states, cohorts):
    policy = validate_policy(activation)
    n = len(base_plans(activation))
    require(tuple(x[2] for x in cohorts) ==
            (*base_plans(activation), *(s.plan_sha256 for s in states)))
    counts = tuple(len(x[0]) for x in cohorts[n:])
    require(all(1 <= x <= policy["max_positions_per_cohort"] for x in counts)
            and sum(counts) <= policy["max_new_positions"])
    return sum(counts)


def propose(traces, inventory, *, activation, states, cohorts, cutoff):
    """Deterministic oldest eligible closed fills; no writes or GET."""
    used = validate_cohort_sizes(activation, states, cohorts)
    policy = validate_policy(activation)
    known = {t.position_id for rows,_,_,_ in cohorts for t in rows}
    available = min(policy["max_positions_per_cohort"], policy["max_new_positions"]-used)
    if available <= 0 or not can_append(activation, states):
        return None
    eligible = sorted((t for t in _closed(traces)
                       if t.position_id not in known and _window(t)[1] <= cutoff),
                      key=lambda t: (t.exits[-1].at_ms, t.position_id))
    if not eligible:
        return None
    return frozen_plan(tuple(eligible[:available]), inventory_sha256=inventory,
                       closed_before_ms=cutoff)


def _write(home, activation, previous, states):
    home = _private_directory(home)
    require(sup.read_activation() == activation and read_states(home, activation) == previous)
    raw = encode_states(activation, base_states(home, activation), states)
    _atomic_private_write(home, state_name(activation), raw, max_bytes=MAX_STATE_BYTES)
    return read_states(home, activation)


def prepare_next(home, activation, states, *, evidence_home, paper_home, cutoff):
    """Called only by the supervisor under the existing D539 history lease."""
    if not can_append(activation, states):
        return None
    current, inventory = sup.read_traces(paper_home)
    cohorts = read_cohorts(current, evidence_directory=evidence_home,
                           plan_sha256s=plan_chain(home, activation, states=states))
    raw = propose(current, inventory, activation=activation, states=states,
                  cohorts=cohorts, cutoff=cutoff)
    if raw is None:
        return None
    # The new cohort cannot follow missing or incomplete prior evidence.
    for rows, end, _, _ in cohorts:
        report, pending = assess_recent_funding(rows, evidence_directory=evidence_home,
                                               closed_before_ms=end)
        require(report["all_filled_positions_conditionally_covered"] and not pending)
    selected, _, digest, _ = decode_frozen_plan(raw)
    # The original inventory digest is provenance, not a freeze of open
    # positions. Recheck immutable closed traces even if other positions
    # advanced. The normal tick rechecks the entire chain before any GET.
    latest, _ = sup.read_traces(paper_home)
    confirm_frozen_inventory(tuple(t for rows,_,_,_ in cohorts for t in rows)+selected,latest)
    require(sup.read_activation() == activation and read_states(home, activation) == states)
    persisted, _ = persist_frozen_plan(evidence_home, raw)
    require(persisted == digest)
    return _write(home, activation, states, (*states, sup.BatchState(digest)))


def save_current(home, activation, states, value):
    require(bool(states) and states[-1].plan_sha256 == value.plan_sha256)
    before = states[-1]
    # Only the existing D624 claim/settle/latch transitions are legal.
    if before.mode == "ready":
        if value.mode == "inflight":
            require(value == sup.claim_batch(before, value.last_slot_ms))
        else:
            require(value.mode in ("complete", "complete_with_gaps") and
                    value == replace(before, mode=value.mode, reason="no_pending_requests"))
    elif before.mode == "inflight":
        delta = value.public_gets-before.public_gets
        require(0 <= delta <= min(50, remaining_gets(activation, states)))
        if value.reason == "interrupted_claim":
            require(value == replace(before, mode="halted", reason="interrupted_claim"))
        elif value.reason == "network_or_evidence_failure":
            require(value == replace(before, mode="halted", reason=value.reason,
                                     public_gets=value.public_gets))
        else:
            pending = 1 if value.mode in ("ready", "halted") else 0
            require(value == sup.settle_batch(before, gets=delta, pending=pending,
                                              resolved_complete=value.mode=="complete"))
    else:
        require(False)
    return _write(home, activation, states, (*states[:-1], value))


def authorized_plan_chain(activation, *, home=STATE_HOME):
    if activation["schema"] == sup.ROLLING_ACTIVATION_SCHEMA:
        return plan_chain(home, activation)
    return validate_plan_chain((activation["plan_sha256"], *activation.get("supplemental_plan_sha256s", ())))


def capacity_summary(activation, states, funding):
    """Read-only quota projection from the *same* checked finance cohort chain.

    Caller compares the exact activation and state before/after the report.
    No plan IDs, authorization hashes or private paths are returned.
    """
    policy=validate_policy(activation)
    plans=(*base_plans(activation),*(x.plan_sha256 for x in states))
    details=funding.get("cohorts")
    require(type(details) is list and len(details)==len(plans)
            and all(type(x) is dict for x in details)
            and tuple(x.get("plan_sha256") for x in details)==plans)
    counts=tuple(x.get("frozen_positions") for x in details[len(base_plans(activation)):])
    require(all(type(n) is int and 1<=n<=policy["max_positions_per_cohort"] for n in counts))
    used=sum(counts)
    require(used<=policy["max_new_positions"])
    mode=states[-1].mode if states else "complete"
    left_cohorts=policy["max_new_cohorts"]-len(states)
    left_positions=policy["max_new_positions"]-used
    left_gets=remaining_gets(activation,states)
    require(left_cohorts>=0 and left_gets>=0)
    if mode in ("halted","complete_with_gaps"):
        status="blocked"
    elif left_gets==0 and mode in ("ready","complete"):
        status="capacity_exhausted"
    elif mode!="complete":
        status="processing"
    elif min(left_cohorts,left_positions,left_gets)==0:
        status="capacity_exhausted"
    else:
        status="available"
    return {"status":status,"batch_mode":mode,
            "cohorts_used":len(states),"cohorts_limit":policy["max_new_cohorts"],
            "positions_used":used,"positions_limit":policy["max_new_positions"],
            "public_gets_used":policy["max_public_gets"]-left_gets,
            "public_gets_limit":policy["max_public_gets"]}
