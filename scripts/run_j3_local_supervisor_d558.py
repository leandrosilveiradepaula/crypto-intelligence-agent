"""D558: owner-local scheduled acquisition using existing D543/D536 collectors.

The systemd timer owns scheduling. This process never starts/stops services,
changes profiles, fetches a new plan, or performs orders. The REST guard is
a read-only ExecCondition for the existing J1 REST/rotation services.
"""
from __future__ import annotations

import argparse
from contextlib import closing, contextmanager
from dataclasses import asdict, replace
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sqlite3
import stat
import sys
import time

# Absolute, root-controlled checkout also works for J1 ExecCondition with -I.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from crypto_intelligence_agent.bybit_public_j1_transport import (
    BoundedBybitPublicClient, J1BybitCaptureError,
)
from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import load_active_n50_ws_epoch
from crypto_intelligence_agent.j3_acquisition_permit_d551 import permit_for_campaign
from crypto_intelligence_agent.j3_derivatives_history_d536 import collect_derivatives, trade_coverage
from crypto_intelligence_agent.j3_exact_history_d543 import collect_exact_batch
from crypto_intelligence_agent.j3_gap_quarantine_d587 import TradeGapLedger
from crypto_intelligence_agent.j3_independent_mark_d592 import (
    read_review, effective_state, prove_trade_gaps,
)
from crypto_intelligence_agent.j3_long_history_d528 import load_plan
from crypto_intelligence_agent.j3_mark_campaign_d547 import replay_readiness
from crypto_intelligence_agent.j3_local_supervisor_d558 import (
    Coverage, STATE_FILE, claim, decode_state, halt, initial_state, next_action,
    rest_allowed, reviewed_progress_pause, settle, window, PAUSE_MS, HOUR_MS,
)
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import (
    _read_owner_bytes, _atomic_private_write,
)
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import (
    _owner_file, _private_directory,
)
from crypto_intelligence_agent.market_data import DataValidationError, MarketDataError
from scripts.run_j3_long_history_d528 import owner_lock

BASE=Path("/home/cia-probe/agent")
HISTORY=BASE/"d528-history-20261124"
LOCK=BASE/"d539-history.lock"
STATE=Path("/var/lib/cia-collection-supervisor")
SYSTEMCTL="/usr/bin/systemctl"
J1_WS="cia-j1-n50-ws"
J1_ROTATE="cia-j1-n50-ws-rotate"
J1_REST="cia-j1-rest-hourly"
J1_EPOCH=BASE/"j1-n50-ws-epochs/active"
EXPECTED_ROTATION_GUARD=(
    "{ path=/home/cia-probe/agent/ws-venv/bin/python ; argv[]="
    "/home/cia-probe/agent/ws-venv/bin/python -I -B "
    "/opt/cia-collection-supervisor/repo/scripts/run_j3_local_supervisor_d558.py rest-gate"
    " ; ignore_errors=no"
)
COMPETITORS=(
    "cia-j3-research@*.service", "cia-j3-history-*.service",
    J1_WS+".service", J1_ROTATE+".service", J1_REST+".service",
    "cia-j1-n50-managed.service", "agente-financeiro-admin-*.service",
)


def now_ms():
    return time.time_ns()//1_000_000


def emit(**fields):
    print(json.dumps({"kind":"d558_local_supervisor","public_orders":False,
                      "orders_sent":False,**fields},sort_keys=True,separators=(",",":")),
          flush=True)


def read_state():
    return decode_state(_read_owner_bytes(_private_directory(STATE), STATE_FILE, 8192))


def save_state(state):
    _atomic_private_write(_private_directory(STATE),STATE_FILE,state.encode())


def command(*args):
    result=subprocess.run([SYSTEMCTL,*args],check=True,timeout=10,
                          stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                          text=True)
    return result.stdout.strip()


def rotation_not_due_after_guard_skip():
    """Do not turn arbitrary exec-condition results into success.

    Rotation's own 36h policy does no GET while an epoch is young.
    Check the exact installed guard, live pointer/cache, and leave one hour
    of margin before renewal becomes due. This does not approve N50 signals
    or repair a failed, due, expired or ambiguous rotation.
    """
    raw=command("show","-P","ExecCondition",J1_ROTATE+".service")
    if ("\n" in raw or " } {" in raw
            or raw.split(" ; start_time=",1)[0]!=EXPECTED_ROTATION_GUARD
            or " ; start_time=" not in raw or not raw.endswith(" }")):
        return False
    exit_us=command("show","-P","ExecMainExitTimestampMonotonic",J1_WS+".service")
    if (not exit_us.isascii() or not exit_us.isdecimal()
            or len(exit_us)>20 or int(exit_us)==0):
        return False
    elapsed_us=time.monotonic_ns()//1000-int(exit_us)
    if not 0<=elapsed_us<=70*60*1_000_000:
        return False
    n=now_ms()
    epoch=load_active_n50_ws_epoch(state_directory=J1_EPOCH,current_at_ms=n,
                                   allow_private_pointer_read=True)
    return (epoch.status=="active_n50_ws_epoch_revalidated"
            and type(epoch.activated_at_ms) is int
            and 0<=n-epoch.activated_at_ms<35*HOUR_MS)


def _utc_systemd_ms(raw):
    """Only accept unambiguous UTC wall-clock evidence from the installed timers."""
    if not re.fullmatch(r"[A-Z][a-z]{2} [0-9]{4}-[0-9]{2}-[0-9]{2} "
                        r"[0-9]{2}:[0-9]{2}:[0-9]{2} UTC", raw):
        raise ValueError("ambiguous systemd timestamp")
    dt=datetime.strptime(raw[4:],"%Y-%m-%d %H:%M:%S UTC").replace(tzinfo=timezone.utc)
    return int(dt.timestamp())*1000


EXPECTED_REST_EXEC=(
    "{ path=/home/cia-probe/agent/ws-venv/bin/python ; argv[]="
    "/home/cia-probe/agent/ws-venv/bin/python -m scripts.run_j1_rest_hourly_once"
    " --frozen-directory /home/cia-probe/agent/j1-global-closed24h-private/run"
    " --output-directory /home/cia-probe/agent/j1-rest-m3-20261109/canary"
    " --max-assets 2 --allow-public-network --allow-private-storage"
    " --confirm-region-and-personal-research ; ignore_errors=no"
)


def _exact_systemd_command(raw, expected):
    return ("\n" not in raw and " } {" not in raw
            and raw.split(" ; start_time=",1)[0]==expected
            and " ; start_time=" in raw and raw.endswith(" }"))


# The legacy N2 canary observed on 02/12/2026 refuses catch-up beyond 48h
# before constructing the client. Verify the actual installed code, not a
# generic exit status 65. These are compatibility identities, not strategy knobs.
N2_CODE_PINS={
    "scripts/run_j1_rest_hourly_once.py":
        "0a6e70e21c7a962db4ef06fd915428b73da3e1730f170f3bea5190fafe57c5a7",
    "crypto_intelligence_agent/j1_rest_incremental_owner.py":
        "057abc90dd41c45a6d5e85211f9189bc834f7607293f3de4ef2775fdfd0f1d7d",
}
N2_DB="j1-rest-hourly-research.sqlite"
N2_LOCK=".j1-rest-hourly-research.lock"


def _n2_code_verified(repo):
    for rel,digest in N2_CODE_PINS.items():
        path=repo/rel
        info=path.lstat()
        if (path.resolve()!=path or not stat.S_ISREG(info.st_mode)
                or info.st_uid!=os.geteuid() or info.st_mode&0o022
                or info.st_size>64*1024):
            return False
        if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
            return False
    return True


def stale_n2_local_no_get_proven(decision):
    """Reconstruct the pinned canary's pre-I/O refusal from its private journal.

    This does not reset, update or recover N2. Both stale cursors must pass
    the original row validator, the scope must be intact and unlatched, and
    the database must have no pending WAL/journal. A provider halt or missing
    evidence cannot use this branch. The existing N2 lock excludes a writer.
    """
    from fcntl import LOCK_EX, LOCK_NB, flock
    from crypto_intelligence_agent.j1_rest_incremental_owner import (
        MAX_CATCHUP_HOURS, _validate_cursor,
    )
    try:
        if not _n2_code_verified(BASE/"repo"):
            return False
        home=_private_directory(BASE/"j1-rest-m3-20261109/canary")
        lock_fd=_owner_file(home,N2_LOCK)
        try:
            flock(lock_fd,LOCK_EX|LOCK_NB)
            db_path=home/N2_DB
            aux=[home/(N2_DB+s) for s in ("-wal","-shm","-journal")]
            if any(p.exists() or p.is_symlink() for p in aux):
                return False
            fd=_owner_file(home,N2_DB)
            try:
                before=os.fstat(fd)
                if not 0<before.st_size<=4*1024*1024:
                    return False
                with closing(sqlite3.connect(db_path.as_uri()+"?mode=ro&immutable=1",
                                             uri=True,timeout=.1)) as db:
                    db.execute("PRAGMA query_only=ON")
                    db.execute("PRAGMA trusted_schema=OFF")
                    if db.execute("PRAGMA integrity_check").fetchall()!=[("ok",)]:
                        return False
                    rows=db.execute("SELECT scope_digest,members_json,initial_end_ms,"
                                    "halted_reason FROM scope").fetchall()
                    if len(rows)!=1:
                        return False
                    digest,members,initial,halted=rows[0]
                    symbols=json.loads(members)
                    if (type(digest) is not str or not re.fullmatch(r"[0-9a-f]{64}",digest)
                            or type(symbols) is not list or len(symbols)!=2
                            or not all(type(x) is str and re.fullmatch(r"[A-Z0-9]{1,28}USDT",x)
                                       for x in symbols) or len(set(symbols))!=2
                            or json.dumps(symbols,ensure_ascii=True,separators=(",",":"))!=members
                            or halted is not None or type(initial) is not int
                            or initial%HOUR_MS or not 24*HOUR_MS<initial<=decision):
                        return False
                    if {r[0] for r in db.execute("SELECT symbol FROM cursor")}!=set(symbols):
                        return False
                    if any(decision-_validate_cursor(db,x,initial,decision)
                           <=MAX_CATCHUP_HOURS*HOUR_MS for x in symbols):
                        return False
                after=os.fstat(fd)
                named=db_path.lstat()
                signature=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
                return (signature(before)==signature(after)==signature(named)
                        and not any(p.exists() or p.is_symlink() for p in aux))
            finally:
                os.close(fd)
        finally:
            os.close(lock_fd)
    except (OSError,ValueError,TypeError,OverflowError,sqlite3.Error,MarketDataError):
        return False


def scheduled_rest_fallback_quiescent():
    """Permit historical research in the existing slots, not N50 signals.

    Only the explicitly observed N2 fallback schedule is supported. Require
    both WS timers disabled, the guarded REST timer and a completed
    current-hour REST run (success or independently proven local no-GET refusal). The original shared latch, double competition
    checks, quotas, cooldowns and request deadlines remain unchanged.
    """
    def prop(unit,key):
        return command("show","-P",key,unit)
    try:
        now=now_ms()
        slot=window(now)
        if slot is None:
            return False
        hour=now//HOUR_MS*HOUR_MS
        for name in (J1_WS,J1_ROTATE):
            timer=name+".timer"
            if (prop(timer,"ActiveState")!="inactive"
                    or prop(timer,"UnitFileState")!="disabled"):
                return False
        timer=J1_REST+".timer"
        service=J1_REST+".service"
        expected={"ActiveState":"active","UnitFileState":"enabled",
                  "Unit":service,"AccuracyUSec":"1s","RandomizedDelayUSec":"0",
                  "Persistent":"no"}
        if any(prop(timer,k)!=v for k,v in expected.items()):
            return False
        next_raw=prop(timer,"NextElapseUSecRealtime")
        if prop(timer,"TimersCalendar")!=(
                "{ OnCalendar=*-*-* *:02:00 UTC ; next_elapse="+next_raw+" }"):
            return False
        last=_utc_systemd_ms(prop(timer,"LastTriggerUSec"))
        next_at=_utc_systemd_ms(next_raw)
        if (not hour+120_000<=last<=hour+121_000
                or next_at!=hour+HOUR_MS+120_000
                or next_at-slot[1]<9*60_000):
            return False
        expected={"User":"cia-probe","WorkingDirectory":str(BASE/"repo"),
                  "TimeoutStartUSec":"15min","ExecMainCode":"1"}
        if any(prop(service,k)!=v for k,v in expected.items()):
            return False
        if (not _exact_systemd_command(prop(service,"ExecCondition"),EXPECTED_ROTATION_GUARD)
                or not _exact_systemd_command(prop(service,"ExecStart"),EXPECTED_REST_EXEC)):
            return False
        start=_utc_systemd_ms(prop(service,"ExecMainStartTimestamp"))
        end=_utc_systemd_ms(prop(service,"ExecMainExitTimestamp"))
        # Same hourly run, bounded duration, and at least 10s since its exit.
        if not (last<=start<=last+10_000 and start<=end<=last+900_000
                and end+10_000<=now):
            return False
        terminal=(prop(service,"ActiveState"),prop(service,"Result"),
                  prop(service,"ExecMainStatus"))
        if terminal==("inactive","success","0"):
            return True
        if terminal==("failed","exit-code","65") and stale_n2_local_no_get_proven(hour):
            emit(status="rest_n2_stale_local_no_get_proven",public_gets=0)
            return True
        return False
    except (OSError,ValueError,OverflowError,subprocess.SubprocessError):
        return False


def j1_quiescent_and_healthy():
    def deny(reason):
        emit(status="j1_gate_deferred",gate_reason=reason,public_gets=0)
        return False
    if command("list-units","--type=service","--state=active,activating,deactivating",
               "--no-legend","--plain",*COMPETITORS):
        return deny("competing_service")
    timer_states=tuple(command("show","-P","ActiveState",name+".timer")
                       for name in (J1_WS,J1_ROTATE))
    if timer_states==("inactive","inactive"):
        if scheduled_rest_fallback_quiescent():
            emit(status="scheduled_rest_fallback_quiescent",public_gets=0)
            return True
        return deny("rest_fallback_schedule_or_result_unverified")
    if timer_states!=("active","active"):
        return deny("required_timer_inactive")
    if command("show","-P","Result",J1_WS+".service")!="success":
        return deny("ws_result_not_success")
    if command("show","-P","ActiveState",J1_REST+".timer")!="inactive":
        return deny("rest_fallback_active")
    rotation=command("show","-P","Result",J1_ROTATE+".service")
    if rotation=="success":
        return True
    if rotation=="exec-condition" and rotation_not_due_after_guard_skip():
        emit(status="rotation_not_due_epoch_validated",public_gets=0)
        return True
    return deny("rotation_not_healthy_or_due")


def _funding_retry_slot(at_ms):
    """A read-only hint to retry LOCK_NB, never permission for a market GET."""
    slot=window(at_ms)
    if slot is None:
        return None
    from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import (
        read_activation,active_funding_batch,ROLLING_ACTIVATION_SCHEMA,
    )
    try:
        activation=read_activation()
        if activation is None:
            return None
        if activation.get("schema")==ROLLING_ACTIVATION_SCHEMA:
            from crypto_intelligence_agent import j4_rolling_funding_d640 as rolling
            states=rolling.read_states(STATE,activation)
            batch,_,prior_slot=rolling.active(STATE,activation,states=states)
            # A complete last batch may be followed by a new closed cohort.
            # This is only a bounded lock-wait hint, not a funding claim.
            # The locked tick still checks eligibility and every network gate.
            eligible=(batch.mode=="ready" and rolling.remaining_gets(activation,states)>0
                      or batch.mode=="complete" and rolling.can_append(activation,states))
        else:
            batch,_,prior_slot=active_funding_batch(STATE,activation)
            eligible=batch.mode=="ready"
        if eligible and max(batch.last_slot_ms,prior_slot)<slot[0]:
            return slot
    except (MarketDataError,OSError,ValueError,TypeError,KeyError):
        pass
    return None


def _acquire_history_fd(fd, *, retry_funding=False, acquire=None,
                        wall_ms=None, monotonic=None, sleeper=None):
    """Use the rest of the existing start slot, not a new timer or GET.

    Only initial lock acquisition can retry. The normal locked tick still
    validates annual state, claim, exact runtime, J1, quota and deadline.
    An interrupted body is never retried.
    """
    from fcntl import LOCK_EX,LOCK_NB,flock
    acquire=flock if acquire is None else acquire
    wall_ms=now_ms if wall_ms is None else wall_ms
    monotonic=time.monotonic if monotonic is None else monotonic
    sleeper=time.sleep if sleeper is None else sleeper
    try:
        acquire(fd,LOCK_EX|LOCK_NB)
        return
    except BlockingIOError:
        slot=_funding_retry_slot(wall_ms()) if retry_funding else None
        if slot is None:
            raise
    # D558 starts claims only inside its three-minute start window.
    # Bound monotonic waiting independently of the wall clock.
    deadline=monotonic()+180
    while window(wall_ms())==slot and monotonic()<deadline:
        sleeper(min(.25,max(0,deadline-monotonic())))
        if window(wall_ms())!=slot or monotonic()>=deadline:
            break
        try:
            acquire(fd,LOCK_EX|LOCK_NB)
            return
        except BlockingIOError:
            continue
    raise BlockingIOError("D632 funding start slot closed or lock still busy")


@contextmanager
def history_lease(*,retry_funding=False):
    # Never create or replace the existing cross-executor lock.
    fd=_owner_file(LOCK.parent,LOCK.name)
    try:
        _acquire_history_fd(fd,retry_funding=retry_funding)
        yield
    finally:
        os.close(fd)


def bind_plan(state=None):
    home=_private_directory(HISTORY)
    plan=load_plan(home)
    if plan.source_mode!="public_rest_observed_unverified":
        raise DataValidationError("D558 original public research plan required")
    permit=permit_for_campaign(home,plan,dataset="trade-5m",days=365,now_ms=now_ms())
    if permit is None:
        raise DataValidationError("D558 explicit original annual permit required")
    if state is not None and (plan.digest,permit.digest)!=(state.plan_sha256,state.permit_sha256):
        raise DataValidationError("D558 plan or permit changed")
    return home,plan,permit


def mark_offline(home,plan,kind="mark-5m"):
    return collect_derivatives(home=home,plan=plan,days=365,kind=kind,
                               wall_ms=now_ms,budget=50)


def snapshot(home,plan):
    t=trade_coverage(home,plan,365,"5m")
    m=mark_offline(home,plan)
    if t["public_gets"]!=0 or m["public_gets"]!=0 or m["plan_sha256"]!=plan.digest:
        raise DataValidationError("D558 offline identity mismatch")
    return Coverage(t["saved_candles"],t["expected_candles"],
                    m["saved_rows"],m["expected_mark_rows"],m["mark_gap_windows"]).validate()


def update_dataset(home,plan,before,dataset):
    # Offline reconciliation after a rate limit; never request provider pages.
    if dataset=="trade-5m":
        t=trade_coverage(home,plan,365,"5m")
        return replace(before,trade_saved=t["saved_candles"],trade_expected=t["expected_candles"])
    m=mark_offline(home,plan)
    return replace(before,mark_saved=m["saved_rows"],mark_expected=m["expected_mark_rows"],
                   mark_gaps=m["mark_gap_windows"])


def collect_one(home,plan,permit,state,deadline, *, dataset=None):
    dataset=state.dataset if dataset is None else dataset
    if dataset not in ("trade-5m", "mark-5m"):
        raise DataValidationError("D558 invalid acquisition dataset")
    client=BoundedBybitPublicClient(
        allow_long_history_research=dataset=="trade-5m",
        allow_derivatives_history_research=dataset=="mark-5m",
        min_interval_seconds=10,
    )
    try:
        if dataset=="trade-5m":
            ledger=TradeGapLedger(home,plan)
            d=collect_exact_batch(home=home,plan=plan,days=365,interval="5m",
                client=client,wall_ms=now_ms,max_gets=50,oldest_first=False,
                acquisition_permit=permit,request_deadline_ms=deadline,stop_on_gap=False,
                gap_ledger=ledger)
            if d["plan_sha256"]!=plan.digest:
                raise DataValidationError("D558 trade plan mismatch")
            if d["observed_deferred_ranges"]:
                emit(status="trade_gap_evidence_preserved",public_gets=d["public_gets"],
                     **ledger.summary())
            after=replace(state.coverage,trade_saved=d["saved_candles"],
                          trade_expected=d["expected_candles_after_launch"])
        else:
            d=collect_derivatives(home=home,plan=plan,days=365,kind="mark-5m",
                client=client,wall_ms=now_ms,budget=50,acquisition_permit=permit,
                request_deadline_ms=deadline,stop_on_gap=True,quarantine_mark_gap=True)
            if d["plan_sha256"]!=plan.digest:
                raise DataValidationError("D558 mark plan mismatch")
            if d["deferred_mark_windows"]:
                emit(status="mark_gap_evidence_preserved",public_gets=d["public_gets"],
                     deferred_mark_windows=d["deferred_mark_windows"],
                     deferred_mark_observed_rows=d["deferred_mark_observed_rows"],
                     deferred_mark_missing_rows=d["deferred_mark_missing_rows"])
            after=replace(state.coverage,mark_saved=d["saved_rows"],
                          mark_expected=d["expected_mark_rows"],mark_gaps=d["mark_gap_windows"])
        outcome="ok"
        if client.requests_attempted==0 and after==state.coverage and now_ms()>=deadline-30_000:
            outcome="window_elapsed_no_get"
        return after,outcome,client.requests_attempted,None
    except J1BybitCaptureError as exc:
        # Only the documented 10006 with evidence of persisted progress qualifies.
        # Any other network/access/region/integrity failure stays latched.
        if str(exc)!="provider_rate_limit_no_retry" or client.last_provider_retcode!=10006:
            raise
        after=update_dataset(home,plan,state.coverage,dataset)
        return after,"rate_limit",client.requests_attempted,client.sanitized_quota_fields()


def initialize(a):
    if not a.confirm_reviewed_terminal:
        raise DataValidationError("D558 explicit reviewed terminal authorization required")
    target=_private_directory(STATE)/STATE_FILE
    if target.exists() or target.is_symlink():
        raise DataValidationError("D558 state already exists; never reinitialize")
    # This offline initialization runs only after the administrator has reviewed
    # the prior terminal/coverage and stopped all other acquisition schedulers.
    with history_lease():
        home,plan,permit=bind_plan()
        with owner_lock(home):
            if (plan.digest,permit.digest)!=(a.plan_sha256,a.permit_sha256):
                raise DataValidationError("D558 initial identity mismatch")
            coverage=snapshot(home,plan)
            if (coverage.trade_saved,coverage.mark_saved)!=(a.trade_saved,a.mark_saved):
                raise DataValidationError("D558 reviewed baseline differs from disk")
            state=initial_state(plan.digest,permit.digest,coverage,now_ms(),a.not_before_ms)
            # Exclusive initialization while the original lock is held.
            fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
            with os.fdopen(fd,"wb") as out:
                out.write(state.encode())
                out.flush()
                os.fsync(out.fileno())
            dfd=os.open(STATE,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
    emit(status="initialized",coverage=asdict(coverage),not_before_ms=state.not_before_ms)


def tick():
    # Reading state and all mutations are serialized by the original history lock.
    try:
        with history_lease(retry_funding=True):
            state=read_state()
            review=read_review(STATE,state)
            independent_mark=review is not None
            if independent_mark:
                state=effective_state(review,state)
            action=next_action(state,now_ms(),mark_after_trade_gaps=independent_mark)
            if action in ("interrupted","clock_regressed"):
                state=halt(state,now_ms(),"ambiguous_interrupted_batch")
                save_state(state)
                emit(status=state.mode,reason=state.reason,public_gets=0)
                return 0
            if action in ("halted","complete"):
                from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import (
                    read_activation,tick_recent,verify_installed_interlock,
                )
                activation=read_activation()
                if activation is not None:
                    return tick_recent(activation=activation,annual_state=state,
                        state_home=STATE,evidence_home=BASE/"d621-recent-paper-funding",
                        paper_home=BASE/"d487-profile-20261123/paper_live",
                        now_ms=now_ms,j1_gate=j1_quiescent_and_healthy,emit=emit,
                        interlock_verified=lambda:verify_installed_interlock(
                            activation,command,EXPECTED_ROTATION_GUARD,
                            current_repo=Path(__file__).resolve().parents[1]))
            if action in ("halted","complete","cooldown","outside_slot"):
                emit(status=action,reason=state.reason,not_before_ms=state.not_before_ms,
                     coverage=asdict(state.coverage),public_gets=0)
                return 0
            if not j1_quiescent_and_healthy():
                emit(status="deferred_j1_or_competing_service",public_gets=0)
                return 0
            try:
                home,plan,permit=bind_plan(state)
            except (MarketDataError,OSError,ValueError,TypeError,ArithmeticError) as exc:
                state=halt(state,now_ms(),"unclassified_failure",block_rest=False)
                save_state(state)
                emit(status="halted",reason=state.reason,error_type=type(exc).__name__,public_gets=0)
                return 1
            with owner_lock(home):
                actual=snapshot(home,plan)
                if actual!=state.coverage:
                    state=halt(state,now_ms(),"coverage_changed")
                    save_state(state)
                    emit(status="halted",reason=state.reason,public_gets=0)
                    return 0
                if independent_mark:
                    try:
                        proof=prove_trade_gaps(home,plan,actual,review)
                    except (MarketDataError,OSError,ValueError,TypeError,sqlite3.Error) as exc:
                        state=halt(state,now_ms(),"coverage_changed",block_rest=False)
                        save_state(state)
                        emit(status="halted",reason=state.reason,error_type=type(exc).__name__,public_gets=0)
                        return 1
                    emit(status="independent_mark_review_verified",public_gets=0,
                         replay_authorized=False,**proof)
                if action=="preflight":
                    ready=replay_readiness(digest=plan.digest,
                        trade=trade_coverage(home,plan,365,"5m"),
                        mark=mark_offline(home,plan),funding=mark_offline(home,plan,"funding"))
                    state=(replace(state,mode="complete",reason="annual_acquisition_complete",
                                   updated_ms=now_ms(),block_rest=False).validate()
                           if state.dataset is None and ready["status"]=="ready" else
                           halt(state,now_ms(),"preflight_incomplete",block_rest=False))
                    save_state(state)
                    emit(status=state.mode,reason=state.reason,coverage=asdict(actual),
                         replay_preflight=ready,public_gets=0)
                    return 0
                start=now_ms()
                slot=window(start)
                if slot is None or next_action(state,start,mark_after_trade_gaps=independent_mark)!=action:
                    emit(status="deferred_window_elapsed",public_gets=0)
                    return 0
                # Durable claim BEFORE any GET. J1 REST ExecCondition now defers.
                pending=claim(state,start,mark_after_trade_gaps=independent_mark)
                save_state(pending)
                quota=None
                try:
                    if not j1_quiescent_and_healthy():
                        result=settle(pending,actual,now_ms(),outcome="competing_service",gets=0,
                                      mark_after_trade_gaps=independent_mark)
                        gets=0
                    elif now_ms()>=slot[1]-30_000:
                        result=settle(pending,actual,now_ms(),outcome="window_elapsed_no_get",gets=0,
                                      mark_after_trade_gaps=independent_mark)
                        gets=0
                    else:
                        after,outcome,gets,quota=(collect_one(home,plan,permit,pending,slot[1],dataset=action)
                                                  if independent_mark else collect_one(home,plan,permit,pending,slot[1]))
                        pause=reviewed_progress_pause(quota) if outcome=="rate_limit" else PAUSE_MS
                        result=settle(pending,after,now_ms(),outcome=outcome,gets=gets,
                                      rate_limit_pause_ms=PAUSE_MS if pause is None else pause,
                                      mark_after_trade_gaps=independent_mark)
                        if outcome=="rate_limit" and pause is None:
                            # Preserve reconciled progress but latch uncertain provider metadata.
                            result=halt(result,now_ms(),"unclassified_failure")
                except (MarketDataError,J1BybitCaptureError,OSError,ValueError,TypeError,
                        ArithmeticError,RuntimeError,sqlite3.Error,subprocess.SubprocessError) as exc:
                    result=halt(pending,now_ms(),"unclassified_failure")
                    save_state(result)
                    emit(status="halted",reason=result.reason,error_type=type(exc).__name__,
                         public_gets_unknown=True,completed_pages_preserved=True)
                    return 1
                save_state(result)
                emit(status=result.mode,reason=result.reason,dataset=action,
                     coverage=asdict(result.coverage),not_before_ms=result.not_before_ms,
                     public_gets=gets,automatic_retry=False,
                     **({"provider_retcode":10006,**quota} if quota is not None else {}))
                return 0
    except BlockingIOError:
        emit(status="deferred_history_lock_busy",public_gets=0)
        return 0


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("initialize","tick","rest-gate","inspect"))
    p.add_argument("--confirm-reviewed-terminal",action="store_true")
    p.add_argument("--plan-sha256")
    p.add_argument("--permit-sha256")
    p.add_argument("--trade-saved",type=int)
    p.add_argument("--mark-saved",type=int)
    p.add_argument("--not-before-ms",type=int)
    a=p.parse_args(argv)
    os.umask(0o077)
    try:
        if os.getuid()!=os.geteuid() or os.geteuid()==0:
            raise DataValidationError("D558 nonroot owner required")
        if a.mode=="initialize":
            initialize(a)
            return 0
        if a.mode=="rest-gate":
            allowed=rest_allowed(read_state(),now_ms())
            if allowed:
                from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import (
                    read_activation,rest_guard_allows,
                )
                allowed=rest_guard_allows(STATE,read_activation(),now_ms())
            emit(status="rest_allowed" if allowed else "rest_deferred",public_gets=0)
            return 0 if allowed else 1
        if a.mode=="inspect":
            d=read_state()
            emit(status=d.mode,reason=d.reason,coverage=asdict(d.coverage),
                 not_before_ms=d.not_before_ms,block_rest=d.block_rest,public_gets=0)
            return 0
        return tick()
    except (MarketDataError,J1BybitCaptureError,OSError,ValueError,TypeError,
            ArithmeticError,RuntimeError,subprocess.SubprocessError) as exc:
        emit(status="stopped",error_type=type(exc).__name__,public_gets_unknown=True)
        return 1


if __name__=="__main__":
    raise SystemExit(main())
