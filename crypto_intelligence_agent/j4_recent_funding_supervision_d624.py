"""D624: recent funding within the existing D558 tick and shared D539 lease.

Root-controlled activation, exact frozen D621 plan, terminal annual state,
matching deployed J1 guard and PAPER motor interlock are prerequisites.
The module never starts services, reuses the existing timer and writes
only private funding evidence and a separate durable progress state.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess

from .bybit_public_j1_transport import BoundedBybitPublicClient, J1BybitCaptureError
from .j3_local_supervisor_d558 import rest_allowed, window
from .j3_long_history_d528 import canonical
from .j4_automatic_entry_materializer_d448 import _read_owner_bytes, _atomic_private_write
from .j4_paper_portfolio_finance_d619 import read_traces
from .j4_paper_recent_funding_d621 import (
    read_frozen_plan, confirm_frozen_inventory, assess_recent_funding, advance_recent_funding,
)
from .j4_private_paper_ws_operator_d425 import _private_directory
from .j4_shared_rest_lease_d624 import HISTORY_LOCK
from .market_data import DataValidationError

ACTIVATION=Path("/opt/cia-collection-supervisor/d624-funding-activation.json")
GUARD_REPO=Path("/opt/cia-collection-supervisor/repo")
STATE_NAME="d624-recent-funding-state.json"
SCHEMA="d624-recent-funding-state-v1"
ACTIVATION_SCHEMA="d624-reviewed-recent-funding-v1"
COHORT_ACTIVATION_SCHEMA="d635-reviewed-funding-cohorts-v2"
ROLLING_ACTIVATION_SCHEMA="d640-reviewed-rolling-funding-v3"
PAPER_SERVICE="cia-paper-research-d498.service"
_SHA=re.compile(r"[a-f0-9]{64}\Z")
_GIT=re.compile(r"[a-f0-9]{40}\Z")
MAX_BATCHES=64


def _require(ok):
    if not ok:
        raise DataValidationError("D624 reviewed funding coordination contract mismatch")


def _root_bytes(path,limit):
    _require(isinstance(path,Path) and path.is_absolute())
    for parent in reversed(path.parents):
        s=parent.lstat()
        _require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022)
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    with os.fdopen(fd,"rb") as f:
        s=os.fstat(f.fileno())
        _require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1
                 and not s.st_mode&0o022 and 0<s.st_size<=limit)
        raw=f.read(limit+1)
        _require(len(raw)==s.st_size)
        return raw


def decode_activation(raw):
    try:
        _require(type(raw) is bytes and 0<len(raw)<=4096)
        p=json.loads(raw)
        _require(type(p) is dict
                 and type(p["plan_sha256"]) is str and _SHA.fullmatch(p["plan_sha256"])
                 and type(p["motor_commit"]) is str and _GIT.fullmatch(p["motor_commit"])
                 and raw==canonical(p))
        if p["schema"]==ACTIVATION_SCHEMA:
            _require(set(p)=={"schema","plan_sha256","motor_commit"})
        elif p["schema"] in (COHORT_ACTIVATION_SCHEMA,ROLLING_ACTIVATION_SCHEMA):
            keys={"schema","plan_sha256","motor_commit","primary_batch_sha256","supplemental_plan_sha256s"}
            if p["schema"]==ROLLING_ACTIVATION_SCHEMA:
                keys.add("rolling")
            _require(set(p)==keys
                     and type(p["primary_batch_sha256"]) is str
                     and _SHA.fullmatch(p["primary_batch_sha256"])
                     and type(p["supplemental_plan_sha256s"]) is list
                     and bool(p["supplemental_plan_sha256s"]))
            from .j4_funding_cohorts_d635 import LEGACY_MAX_COHORTS,validate_plan_chain
            _require(1+len(p["supplemental_plan_sha256s"])<=LEGACY_MAX_COHORTS)
            validate_plan_chain((p["plan_sha256"],*p["supplemental_plan_sha256s"]))
            if p["schema"]==ROLLING_ACTIVATION_SCHEMA:
                from .j4_rolling_funding_d640 import validate_policy
                validate_policy(p)
        else:
            _require(False)
        return p
    except (TypeError,ValueError,KeyError,UnicodeError,RecursionError) as exc:
        raise DataValidationError("D624 invalid activation") from exc


def read_activation():
    if not ACTIVATION.exists() and not ACTIVATION.is_symlink():
        return None
    return decode_activation(_root_bytes(ACTIVATION,4096))


@dataclass(frozen=True)
class BatchState:
    plan_sha256: str
    mode: str="ready"
    last_slot_ms: int=0
    deadline_ms: int=0
    batches: int=0
    public_gets: int=0
    reason: str="initialized"

    def encode(self):
        _require(type(self.plan_sha256) is str and _SHA.fullmatch(self.plan_sha256)
                 and self.mode in ("ready","inflight","halted","complete","complete_with_gaps")
                 and self.reason in ("initialized","batch_claimed","batch_completed","no_pending_requests",
                                     "interrupted_claim","network_or_evidence_failure","batch_cap")
                 and all(type(x) is int and x>=0 for x in
                         (self.last_slot_ms,self.deadline_ms,self.batches,self.public_gets))
                 and 0<=self.batches<=MAX_BATCHES and self.public_gets<=self.batches*50
                 and (self.last_slot_ms==self.deadline_ms==0 if self.batches==0
                      else self.last_slot_ms<self.deadline_ms<=self.last_slot_ms+20*60_000)
                 and (self.mode!="inflight" or self.reason=="batch_claimed"))
        return canonical({"schema":SCHEMA,"state":asdict(self)})


def decode_batch(raw):
    try:
        _require(type(raw) is bytes and 0<len(raw)<=8192)
        obj=json.loads(raw)
        state=BatchState(**obj["state"])
        _require(obj["schema"]==SCHEMA and raw==state.encode())
        return state
    except (ValueError,TypeError,KeyError,UnicodeError,RecursionError) as exc:
        raise DataValidationError("D624 invalid batch state") from exc


def _batch_name(plan, *, supplemental=False):
    _require(type(plan) is str and _SHA.fullmatch(plan) and type(supplemental) is bool)
    return "d635-funding-state-"+plan+".json" if supplemental else STATE_NAME


def load_batch(home,plan,*,supplemental=False):
    home=_private_directory(home)
    name=_batch_name(plan,supplemental=supplemental)
    p=home/name
    if not p.exists() and not p.is_symlink():
        # An approved supplemental cohort MUST be initialized before its
        # root marker is published. Missing progress is never a reset.
        _require(not supplemental)
        return BatchState(plan)
    state=decode_batch(_read_owner_bytes(home,name,8192))
    _require(state.plan_sha256==plan)
    return state


def save_batch(home,state,*,supplemental=False):
    home=_private_directory(home)
    name=_batch_name(state.plan_sha256,supplemental=supplemental)
    if supplemental:
        load_batch(home,state.plan_sha256,supplemental=True)
    _atomic_private_write(home,name,state.encode())


def initialize_supplemental_batch(home,plan,*,activation):
    """Before root approval, under the existing history lease; no market GET.

    An already approved pin cannot be reinitialized, even when its file is
    missing. An unapproved existing file is never overwritten.
    """
    home=_private_directory(home)
    _require(activation==read_activation() and type(activation) is dict)
    _require(plan not in (activation["plan_sha256"],*activation.get("supplemental_plan_sha256s",[])))
    primary=load_batch(home,activation["plan_sha256"])
    _require(primary.mode=="complete")
    if activation.get("schema")==COHORT_ACTIVATION_SCHEMA:
        current,_,_=active_funding_batch(home,activation)
        _require(current.mode=="complete")
    name=_batch_name(plan,supplemental=True)
    raw=BatchState(plan).encode()
    fd=os.open(home/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb") as f:
        f.write(raw);f.flush();os.fsync(f.fileno())
    dfd=os.open(home,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(dfd)
    finally:os.close(dfd)
    return load_batch(home,plan,supplemental=True)


def active_funding_batch(home,activation):
    """One selected claim stream for all cohorts; preserve prior terminal state.

    In v2 the original completed batch is pinned byte-for-byte, and all
    additional batches are separate, mandatory files. Never skip a halted
    or incomplete prior cohort or claim twice in the same global start slot.
    """
    if activation.get("schema")==ROLLING_ACTIVATION_SCHEMA:
        from .j4_rolling_funding_d640 import active
        return active(home,activation)
    primary=load_batch(home,activation["plan_sha256"])
    if activation.get("schema")!=COHORT_ACTIVATION_SCHEMA:
        return primary,False,0
    _require(primary.mode=="complete" and sha256(primary.encode()).hexdigest()==
             activation["primary_batch_sha256"])
    selected=None
    prior=primary.last_slot_ms
    for plan in activation["supplemental_plan_sha256s"]:
        state=load_batch(home,plan,supplemental=True)
        if state.batches:
            _require(selected is None and state.last_slot_ms>prior)
        if selected is not None:
            _require(state==BatchState(plan))
            continue
        if state.mode!="complete":
            selected=(state,True,prior)
        else:
            prior=max(prior,state.last_slot_ms)
    return selected if selected is not None else (state,True,prior)


def rest_guard_allows(home,activation,now):
    """Defer J1 during the durable funding claim. A terminal stale claim
    cannot strand J1 after its bounded slot and release of the D539 lease.
    Never authorize another funding attempt from this read-only guard.
    """
    if activation is None:
        return True
    state,_,_=active_funding_batch(home,activation)
    if state.mode!="inflight":
        return True
    if now<state.deadline_ms:
        return False
    # Even after a clock/deadline overrun, never waive an actually held lock.
    from .j4_shared_rest_lease_d624 import motor_rest_lease
    try:
        with motor_rest_lease():
            return True
    except J1BybitCaptureError:
        return False


def claim_batch(state,now):
    state.encode()
    slot=window(now)
    if (state.mode!="ready" or slot is None or slot[0]<=state.last_slot_ms
            or state.batches>=MAX_BATCHES):
        return None
    return replace(state,mode="inflight",reason="batch_claimed",
                   last_slot_ms=slot[0],deadline_ms=slot[1],batches=state.batches+1)


def settle_batch(state,*,gets,pending,resolved_complete):
    state.encode()
    _require(state.mode=="inflight" and type(gets) is int and 0<=gets<=50
             and type(pending) is int and pending>=0 and type(resolved_complete) is bool)
    if pending:
        mode,reason=("halted","batch_cap") if state.batches>=MAX_BATCHES else ("ready","batch_completed")
    else:
        mode,reason=("complete" if resolved_complete else "complete_with_gaps","no_pending_requests")
    result=replace(state,mode=mode,reason=reason,public_gets=state.public_gets+gets)
    result.encode()
    return result


def verify_installed_interlock(activation,command,expected_guard,*,current_repo):
    """Refuse new GETs until the coordinated administrative release exists."""
    from scripts.run_j3_local_supervisor_d558 import _exact_systemd_command
    for unit in ("cia-j1-rest-hourly.service","cia-j1-n50-ws-rotate.service"):
        _require(_exact_systemd_command(command("show","-P","ExecCondition",unit),expected_guard))
    guard_paths=("scripts/run_j3_local_supervisor_d558.py",
                 "crypto_intelligence_agent/j4_recent_funding_supervision_d624.py",
                 "crypto_intelligence_agent/j4_shared_rest_lease_d624.py")
    if activation.get("schema") in (COHORT_ACTIVATION_SCHEMA,ROLLING_ACTIVATION_SCHEMA):
        guard_paths+=("crypto_intelligence_agent/j4_funding_cohorts_d635.py",)
    if activation.get("schema")==ROLLING_ACTIVATION_SCHEMA:
        _require(read_activation()==activation)
        guard_paths+=("crypto_intelligence_agent/j4_rolling_funding_d640.py",
                      "crypto_intelligence_agent/j4_paper_recent_funding_d621.py",)
    for rel in guard_paths:
        a=_root_bytes(GUARD_REPO/rel,1_000_000)
        b=_root_bytes(current_repo/rel,1_000_000)
        _require(sha256(a).digest()==sha256(b).digest())
    # An old service with only a new checkout on disk cannot authorize GETs.
    work=Path(command("show","-P","WorkingDirectory",PAPER_SERVICE))
    _require(work.is_absolute() and work.parent==Path("/opt/cia-paper-product"))
    s=work.lstat()
    _require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022)
    args=command("show","-P","ExecStart",PAPER_SERVICE)
    _require("--serialize-rest-with-history" in args.split())
    actual=subprocess.run(["/usr/bin/git","-c","safe.directory="+str(work),"-C",str(work),
                           "rev-parse","--verify","HEAD"],capture_output=True,text=True,check=True,timeout=10).stdout.strip()
    _require(actual==activation["motor_commit"])
    for rel in ("crypto_intelligence_agent/bybit_public_j1_transport.py",
                "crypto_intelligence_agent/j4_shared_rest_lease_d624.py"):
        _require(sha256(_root_bytes(work/rel,1_000_000)).digest()
                 ==sha256(_root_bytes(current_repo/rel,1_000_000)).digest())
    return observed_motor_runtime(command,work,args)


def _process_runtime(pid):
    proc=Path("/proc")/pid
    return proc.joinpath("cwd").resolve(strict=True),proc.joinpath("cmdline").read_bytes()


def observed_motor_runtime(command,work,args):
    """Read-only proof of a live exact motor, independent of on-disk pin."""
    # A root-approved selection can precede the natural rollover. Merely
    # loading the new unit, an inactive motor, or a PID from the old lease
    # is never sufficient authorization to begin a funding GET.
    if command("show","-P","ActiveState",PAPER_SERVICE)!="active":
        return False
    pid=command("show","-P","MainPID",PAPER_SERVICE)
    started=command("show","-P","ExecMainStartTimestampMonotonic",PAPER_SERVICE)
    if (not pid.isascii() or not pid.isdecimal() or not 0<int(pid)<=2**31-1
            or not started.isascii() or not started.isdecimal() or int(started)<=0):
        return False
    try:
        cwd,cmd=_process_runtime(pid)
        if cwd!=work:
            return False
        expected=args.split(" ; argv[]=",1)[1].split(" ; ignore_errors=no",1)[0]
        # These reviewed arguments contain no spaces within individual
        # tokens; require the full live argv, not just a flag on disk.
        if cmd!=b"\0".join(x.encode("ascii") for x in expected.split())+b"\0":
            return False
    except (OSError,IndexError,UnicodeError):
        return False
    return (command("show","-P","MainPID",PAPER_SERVICE)==pid
            and command("show","-P","ExecMainStartTimestampMonotonic",PAPER_SERVICE)==started
            and command("show","-P","ActiveState",PAPER_SERVICE)=="active")


def tick_recent(*,activation,annual_state,state_home,evidence_home,paper_home,
                now_ms,j1_gate,interlock_verified,emit):
    """Called ONLY from the existing tick inside its D539 history lease."""
    rolling_enabled=activation.get("schema")==ROLLING_ACTIVATION_SCHEMA
    rolling_states=()
    if rolling_enabled:
        from . import j4_rolling_funding_d640 as rolling
        rolling_states=rolling.read_states(state_home,activation)
        state,supplemental,prior_slot=rolling.active(state_home,activation,states=rolling_states)
    else:
        state,supplemental,prior_slot=active_funding_batch(state_home,activation)
    def save(value):
        nonlocal rolling_states
        if rolling_enabled:
            rolling_states=rolling.save_current(state_home,activation,rolling_states,value)
        elif supplemental:
            save_batch(state_home,value,supplemental=True)
        else:
            save_batch(state_home,value)
    if state.mode=="inflight":
        state=replace(state,mode="halted",reason="interrupted_claim")
        save(state)
    if state.mode!="ready" and not (rolling_enabled and state.mode=="complete"):
        emit(status="d624_"+state.mode,reason=state.reason,public_gets=0)
        return 0
    now=now_ms()
    # Do not alter or reinterpret annual coverage/terminal state.
    if (annual_state.mode not in ("complete","halted") or not rest_allowed(annual_state,now)
            or annual_state.reason not in ("annual_acquisition_complete","preflight_incomplete","no_progress")):
        emit(status="d624_deferred_annual_state",public_gets=0)
        return 0
    if rolling_enabled and state.mode=="complete":
        slot=window(now)
        if slot is None or slot[0]<=prior_slot:
            emit(status="d624_outside_slot_or_already_claimed",public_gets=0)
            return 0
        if not rolling.can_append(activation,rolling_states):
            emit(status="d640_policy_capacity_reached",public_gets=0)
            return 0
        if interlock_verified() is not True or j1_gate() is not True:
            emit(status="d624_deferred_shared_guard",public_gets=0)
            return 0
        added=rolling.prepare_next(state_home,activation,rolling_states,
                                   evidence_home=evidence_home,paper_home=paper_home,cutoff=now)
        if added is None:
            emit(status="d640_no_eligible_cohort_or_position_capacity",public_gets=0)
            return 0
        rolling_states=added
        state,supplemental,prior_slot=rolling.active(state_home,activation,states=rolling_states)
        now=now_ms()
    plan=state.plan_sha256
    max_gets=min(50,rolling.remaining_gets(activation,rolling_states)) if rolling_enabled else 50
    if max_gets<=0:
        emit(status="d640_public_get_budget_exhausted",public_gets=0)
        return 0
    claim=claim_batch(state,now)
    if claim is None or claim.last_slot_ms<=prior_slot:
        emit(status="d624_outside_slot_or_already_claimed",public_gets=0)
        return 0
    if interlock_verified() is not True or j1_gate() is not True:
        emit(status="d624_deferred_shared_guard",public_gets=0)
        return 0
    if supplemental:
        from .j4_funding_cohorts_d635 import read_cohorts
        current,_=read_traces(paper_home)
        chain=(rolling.plan_chain(state_home,activation,states=rolling_states) if rolling_enabled else
               (activation["plan_sha256"],*activation["supplemental_plan_sha256s"]))
        cohorts=read_cohorts(current,evidence_directory=evidence_home,plan_sha256s=chain)
        if rolling_enabled:
            rolling.validate_cohort_sizes(activation,rolling_states,cohorts)
        fixed=cutoff=None
        for rows,end,digest,_ in cohorts:
            if digest==plan:
                fixed,cutoff=rows,end
                break
            previous,pending=assess_recent_funding(rows,evidence_directory=evidence_home,
                                                   closed_before_ms=end)
            _require(previous["all_filled_positions_conditionally_covered"] and not pending)
        _require(fixed is not None and cutoff is not None)
    else:
        fixed,cutoff,digest,_=read_frozen_plan(evidence_home,plan)
        _require(digest==plan)
        current,_=read_traces(paper_home)
        confirm_frozen_inventory(fixed,current)
    before,pending=assess_recent_funding(fixed,evidence_directory=evidence_home,closed_before_ms=cutoff)
    if not pending:
        result=replace(state,mode="complete" if before["all_filled_positions_conditionally_covered"]
                       else "complete_with_gaps",reason="no_pending_requests")
        save(result)
        emit(status="d624_"+result.mode,public_gets=0,report=before)
        return 0
    # Recheck immediately before the durable claim and any real GET.
    if interlock_verified() is not True or j1_gate() is not True:
        emit(status="d624_deferred_shared_guard",public_gets=0)
        return 0
    now=now_ms()
    if window(now)!=window(claim.last_slot_ms) or now>=claim.deadline_ms-30_000:
        emit(status="d624_deferred_slot_elapsed",public_gets=0)
        return 0
    save(claim)
    client=BoundedBybitPublicClient(min_interval_seconds=10,allow_derivatives_history_research=True)
    try:
        report=advance_recent_funding(traces=fixed,evidence_directory=evidence_home,
               closed_before_ms=cutoff,client=client,max_gets=max_gets,wall_ms=now_ms,
               deadline_ms=claim.deadline_ms,guard=lambda:interlock_verified() and j1_gate(),
               supervisor_network_authorized=True)
        after=settle_batch(claim,gets=client.requests_attempted,pending=report["pending_requests"],
                          resolved_complete=report["all_filled_positions_conditionally_covered"])
    except (DataValidationError,J1BybitCaptureError,OSError,ValueError,TypeError,ArithmeticError,
            RuntimeError,subprocess.SubprocessError) as exc:
        after=replace(claim,mode="halted",reason="network_or_evidence_failure",
                      public_gets=claim.public_gets+client.requests_attempted)
        save(after)
        emit(status="d624_halted",reason=after.reason,error_type=type(exc).__name__,
             public_gets=client.requests_attempted,automatic_retry=False,committed_pages_preserved=True)
        return 1
    save(after)
    emit(status="d624_"+after.mode,reason=after.reason,report=report,
         public_gets=client.requests_attempted,annual_state_unchanged=True)
    return 0
