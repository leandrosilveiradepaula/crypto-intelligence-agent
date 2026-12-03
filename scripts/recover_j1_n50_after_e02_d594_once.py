"""D594 — one locally authorized successor to the two recorded E02 failures.

Reuses the verified D592 administrative helpers, original D321/D384 workflow,
D593 rank and original public transport. Never publishes a collector, consumes
a remote request queue, retries automatically, edits a claim, or sends orders.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from hashlib import sha1
import json
import os
from pathlib import Path
import re
import runpy
import signal
import stat
import subprocess
import sys
import time
from types import SimpleNamespace

BASE = Path("/opt/cia-collection-supervisor")
INSTALLED = BASE/"d592-repo"
CANDIDATE = BASE/"d594-repo"
SELF = Path("/usr/local/sbin/cia-recover-n50-d594")
UNIT = "cia-j1-d594-reviewed-successor"
MARKER = BASE/"d594-n50-recovery-inflight.json"
OLD_UNIT = "cia-j1-e02-reviewed-recovery"
HOUR = 3_600_000
OWNER = "cia-probe"
PY = "/home/cia-probe/agent/ws-venv/bin/python"
CLAIM = "3558c62bc79411b4a0056e28768fe78309bd57f054309acea8ccd25dbacc8321"
PREVIOUS = "cb3910d59c8cbd62eee40c144973575e8660a2f333deda16236d5b550ea75a5b"
POINTER = "11d8f0ea4012d7d54bcfc8aef45b0021f7022f9c11acbb887f8cd3fd06974d88"
ORIGINAL_TERMINAL = 1796169683000
PREVIOUS_TERMINAL = 1796256308000
# Actual successful historical batch after the second failure: 50 GETs,
# 5,202,675 trade rows at 01:46:28 UTC on 03 December. Not an elapsed wait.
HEALTH_MS = 1796262389000
HEALTH_ROWS = 5202675
CURRENT_RELEASE = "8afd7e6952ea33312f25c779397ae993cbbb5963"
CURRENT_TREE = "14bcaf717af048435d1ca3fb8c91884f1ad48e22"
ADMIN_FILES = {
    "scripts/advance_j1_n50_e02_once.py":"883c097e6b3867999a6fa4167606c799e9262b53",
    "scripts/publish_j3_collector_e01.py":"7eef077f16bf99f1977855985b48f1ebc271e5d5",
    "deploy/vps/recover_j1_n50_ws_d384_failed_state_once.sh":"1ba31cd25ba5f8212fc6192a7742f662cfe795dd",
}
HEX = re.compile(r"[0-9a-f]{40}\Z")


class Denied(RuntimeError):
    pass


def require(ok, reason):
    if not ok:
        raise Denied(reason)


def now_ms():
    return time.time_ns()//1_000_000


def next_target(now):
    # Earliest causal hourly window with 45 seconds to register the timer.
    require(type(now) is int and now > 0, "invalid_clock")
    target = now//HOUR*HOUR
    return target if now+45_000 < target+80_000 else target+HOUR


def in_window(target, now):
    return (type(target) is int and target>0 and target%HOUR==0
            and type(now) is int and target+60_000<=now<=target+112_000)


def emit(status, **kw):
    print(json.dumps({"schema":"cia-d594-reviewed-successor-v1","status":status,
                      "orders_sent":False, **kw},sort_keys=True),flush=True)


def root_path(p, *, directory=False):
    s = p.lstat()
    require(p.resolve()==p and s.st_uid==0 and not s.st_mode&0o022
            and (stat.S_ISDIR(s.st_mode) if directory else
                 stat.S_ISREG(s.st_mode) and s.st_nlink==1),
            "untrusted_admin_path")


def root_bytes(p, *, max_bytes=128_000):
    for parent in reversed(p.parents):
        root_path(parent,directory=True)
    root_path(p)
    raw=p.read_bytes()
    require(len(raw)<=max_bytes,"admin_file_bound")
    return raw


def blob(raw):
    return sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()


def helpers():
    # Only previous root-controlled, independently pinned admin programs run
    # as root. The new product candidate is NEVER imported as root.
    for rel,digest in ADMIN_FILES.items():
        require(blob(root_bytes(INSTALLED/rel))==digest,"admin_helper_blob_changed")
    a=runpy.run_path(str(INSTALLED/"scripts/advance_j1_n50_e02_once.py"))
    p=runpy.run_path(str(INSTALLED/"scripts/publish_j3_collector_e01.py"))
    return SimpleNamespace(**a),SimpleNamespace(**p)


def pin_for(commit,tree):
    require(type(commit) is str and HEX.fullmatch(commit)
            and type(tree) is str and HEX.fullmatch(tree),"invalid_candidate_pin")
    return {"schema":"cia-collector-release-v1","contract":"d558-local-history-supervisor-v1",
            "checkout":"d594-repo","commit":commit,"tree":tree}


def journal_messages(a,unit,since,until):
    text=a.command("/usr/bin/journalctl","-u",unit,"--since",since,"--until",until,
                   "--no-pager","-o","cat","-n","40",timeout=15)
    rows=[]
    for line in text.splitlines():
        if line.startswith("{"):
            row=json.loads(line)
            require(type(row) is dict,"journal_invalid")
            rows.append(row)
    return rows


def verified_terminal_and_health(a):
    require(a.prop(OLD_UNIT+".timer","ActiveState")=="inactive"
            and a.prop(OLD_UNIT+".service","ActiveState")=="failed"
            and a.prop(OLD_UNIT+".service","Result")=="exit-code"
            and a.prop(OLD_UNIT+".service","ExecMainStatus")=="65"
            and a.prop(OLD_UNIT+".service","MainPID")=="0"
            and a.prop(OLD_UNIT+".service","ControlPID")=="0"
            and a.prop(OLD_UNIT+".service","ExecMainExitTimestamp")==
                "Thu 2026-12-03 00:05:07 UTC","previous_recovery_terminal_changed")
    rows=journal_messages(a,OLD_UNIT+".service","2026-12-03 00:01:15 UTC",
                          "2026-12-03 00:05:09 UTC")
    def failed_rank(x,gets):
        return (x.get("status")=="n50_ws_rotation_rank_abstain_no_retry"
                and x.get("rank_network_requests")==gets
                and x.get("attempt_claimed") is True
                and x.get("new_epoch_activated") is False
                and x.get("orders_sent") is False)
    require(any(x.get("status")=="capture_returned"
                and type(x.get("recovery")) is dict and failed_rank(x["recovery"],112)
                for x in rows)
            and any(x.get("status")=="n2_fallback_restored" for x in rows)
            and any(x.get("reason")=="reviewed_rank_did_not_activate" for x in rows),
            "previous_recovery_journal_unproven")
    old=journal_messages(a,a.ROT+".service","2026-12-02 00:01:14 UTC",
                         "2026-12-02 00:01:24 UTC")
    require(any(failed_rank(x,4) for x in old),"original_rank_terminal_unproven")
    good=journal_messages(a,a.HISTORY+".service","2026-12-03 01:46:27 UTC",
                          "2026-12-03 01:46:30 UTC")
    require(any(x.get("status")=="ready" and x.get("reason")=="batch_progress"
                and x.get("dataset")=="trade-5m" and x.get("public_gets")==50
                and x.get("orders_sent") is False
                and type(x.get("coverage")) is dict
                and x["coverage"].get("trade_saved")==HEALTH_ROWS for x in good),
            "post_failure_public_progress_unproven")


def verify_installed(a,p):
    root_path(SELF)
    require(blob(root_bytes(BASE/"run_j3_stable_collector.py"))==a.LAUNCHER_BLOB,
            "stable_launcher_changed")
    manifest=p.read_pin(root_bytes(BASE/"collector-release-v1.json",max_bytes=4096))
    require(manifest["checkout"]=="d592-repo" and manifest["commit"]==CURRENT_RELEASE
            and manifest["tree"]==CURRENT_TREE,"installed_collector_changed")
    require(not MARKER.exists() and not MARKER.is_symlink(),"successor_already_consumed")


def owner(a,mode,pin,target,timeout=45):
    result=subprocess.run(("/usr/sbin/runuser","-u",OWNER,"--",PY,"-I","-B",str(SELF),
                    mode,"--approved-main-sha",pin["commit"],"--expected-tree",pin["tree"],
                    "--target-ms",str(target)),timeout=timeout,text=True,capture_output=True)
    require(len(result.stdout)<=65_536,"owner_result_bound")
    try:
        report=json.loads(result.stdout)
    except (ValueError,TypeError) as exc:
        raise Denied("owner_result_invalid") from exc
    require(type(report) is dict,"owner_result_invalid")
    if result.returncode!=0:
        reason=report.get("reason")
        if (report.get("schema")=="cia-d594-reviewed-successor-v1"
                and report.get("status")=="not_confirmed"
                and type(reason) is str and re.fullmatch(r"[A-Za-z0-9_]{1,100}",reason)):
            raise Denied("owner_"+reason)
        raise Denied("owner_command_failed")
    return report


def owner_mode(mode,pin,target):
    import pwd
    require(os.getuid()==os.geteuid()==pwd.getpwnam(OWNER).pw_uid
            and os.geteuid()!=0,"owner_required")
    # A fixed root-owned previous launcher verifies EVERY candidate blob as
    # the owner; no candidate code executes until the tree is verified.
    root_path(CANDIDATE,directory=True)
    launcher=BASE/"run_j3_stable_collector.py"
    require(blob(root_bytes(launcher))=="4ec6905cc0cb338cc58d95dbde7c9083b29ccc33",
            "stable_launcher_changed")
    checker=runpy.run_path(str(launcher))
    # Full verification at staging/preflight. Runtime check is also done
    # before disabling N2; avoid repeating it inside the narrow rank window.
    if mode in ("_owner_preflight","_owner_ready"):
        checker["verify_checkout"](CANDIDATE,pin,0)
    if mode=="_owner_verify_legacy":
        legacy="/home/cia-probe/agent/j1-n50-ws-70dec97d0a39-code-20261113T014549Z"
        def legacy_git(*args):
            return subprocess.check_output(("/usr/bin/git","-C",legacy,*args),
                                           text=True,timeout=10).strip()
        require(legacy_git("rev-parse","HEAD")=="507e698bcf7ffbf55afd5b30bfa5a9f1e6ee900f"
                and not legacy_git("status","--porcelain"),"legacy_code_changed")
        sys.path.insert(0,legacy)
        from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import (
            _OWNER_ROOT,_read_bytes,load_active_n50_ws_epoch)
        active=_OWNER_ROOT/"active"
        result=load_active_n50_ws_epoch(state_directory=active,current_at_ms=now_ms(),
                                       allow_private_pointer_read=True)
        require(_read_bytes(active)["pointer_sha256"]!=POINTER
                and result.status=="active_n50_ws_epoch_revalidated","legacy_reader_abstain")
        return {"status":"legacy_verified","orders_sent":False}
    sys.path.insert(0,str(CANDIDATE))
    from scripts import run_j3_local_supervisor_d558 as runner
    from scripts.advance_j1_n50_e02_once import previous_n2_terminal
    from scripts.rotate_j1_n50_ws_epoch_once import (
        _reviewed_prior_claim,_reviewed_previous_recovery,_SUCCESSOR_PREFIX,
        rotate_n50_ws_owner_epoch_once)
    from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import _OWNER_ROOT,_read_bytes
    from crypto_intelligence_agent.j3_independent_mark_d592 import read_review,effective_state
    active=_OWNER_ROOT/"active"
    with runner.history_lease():
        if mode=="_owner_quiescent":
            return {"status":"history_lease_free_no_get","orders_sent":False}
        now=now_ms()
        state=runner.read_state()
        review=read_review(runner.STATE,state)
        if review is not None:
            state=effective_state(review,state)
        require(state.mode in ("ready","complete") and state.updated_ms>=HEALTH_MS
                and state.coverage.trade_saved>=HEALTH_ROWS and runner.rest_allowed(state,now),
                "current_history_or_provider_pause")
        old=_read_bytes(active)
        require(old["pointer_sha256"]==POINTER,"pointer_changed")
        cohort=POINTER[:24]
        original=active/("rotation-attempt-"+cohort+".claim")
        previous=active/("rotation-reviewed-recovery-"+cohort+".claim")
        successor=active/(_SUCCESSOR_PREFIX+cohort+".claim")
        require(not successor.exists() and not successor.is_symlink()
                and _reviewed_prior_claim(original,old=old,now=now,expected_sha=CLAIM,
                      not_before=HEALTH_MS,terminal_ms=ORIGINAL_TERMINAL)
                and _reviewed_previous_recovery(previous,old=old,now=now,expected_sha=PREVIOUS,
                      original_sha=CLAIM,original_terminal_ms=ORIGINAL_TERMINAL,
                      terminal_ms=PREVIOUS_TERMINAL,not_before=HEALTH_MS),
                "prior_claims_unproven_or_consumed")
        if mode=="_owner_preflight":
            return {"status":"owner_preflight_no_get","orders_sent":False}
        if mode=="_owner_ready":
            require(previous_n2_terminal(runner,target_ms=target) and in_window(target,now_ms()),
                    "previous_n2_or_window_unproven")
            return {"status":"owner_ready_no_get","orders_sent":False}
        require(mode=="_owner_capture","invalid_owner_mode")
        from scripts.preflight_j1_n50_ws_systemd import n50_ws_systemd_isolation
        proof=n50_ws_systemd_isolation(require_old_collectors_quiesced=True)
        require(proof["status"]=="old_collectors_quiesced_preflight_only"
                and not runner.command("list-units","--type=service",
                        "--state=active,activating,deactivating","--no-legend","--plain",
                        "cia-collection-supervisor.service","cia-j3-research@*.service",
                        "cia-j3-history-*.service","cia-j1-rest-hourly.service",
                        "cia-j1-n50-ws.service","cia-j1-n50-ws-rotate.service",
                        "cia-j1-n50-managed.service","agente-financeiro-admin-*.service")
                and in_window(target,now_ms()),"capture_isolation_or_window")
        return rotate_n50_ws_owner_epoch_once(
            state_directory=active,epoch_root=_OWNER_ROOT,allow_private_rotation=True,
            allow_public_network=True,confirm_region_and_personal_research=True,
            allow_private_manifest_write=True,allow_private_ws_cache_write=True,
            reviewed_recovery_claim_sha256=CLAIM,recovery_not_before_ms=HEALTH_MS,
            reviewed_recovery_terminal_ms=ORIGINAL_TERMINAL,confirm_owner_reviewed_recovery=True,
            reviewed_previous_recovery_sha256=PREVIOUS,
            reviewed_previous_recovery_terminal_ms=PREVIOUS_TERMINAL,
            confirm_owner_reviewed_successor=True)


def fresh(a,result):
    return (a.fresh_epoch(result) and result.get("reviewed_successor") is True
            and result.get("prior_recovery_claim_preserved") is True)


def execute(a,p,pin,target):
    require(in_window(target,now_ms()),"missed_causal_window")
    inv=os.environ.get("INVOCATION_ID","")
    require(re.fullmatch(r"[0-9a-f]{32}",inv) is not None
            and a.prop(UNIT+".service","InvocationID")==inv,"local_scheduled_unit_required")
    verify_installed(a,p)
    verified_terminal_and_health(a)
    a.initial_units()
    require(owner(a,"_owner_ready",pin,target)["status"]=="owner_ready_no_get"
            and in_window(target,now_ms()),"owner_ready_or_window")
    with MARKER.open("x",encoding="ascii") as out:
        os.chmod(MARKER,0o600)
        json.dump({"candidate":pin,"target_ms":target,"prior_recovery_sha256":PREVIOUS,
                   "started_ms":now_ms()},out,sort_keys=True)
        out.flush()
        os.fsync(out.fileno())
    p.fsync_dir(BASE)
    emit("successor_started",commit=pin["commit"])
    attempted=False
    returned=False
    result=None
    try:
        a.system("disable","--now",a.N2+".timer")
        require(a.prop(a.N2+".timer","ActiveState")=="inactive"
                and a.prop(a.N2+".timer","UnitFileState")=="disabled","n2_isolation_failed")
        if a.prop(a.N2+".service","ActiveState")=="failed":
            a.system("reset-failed",a.N2+".service")
        require(a.prop(a.N2+".service","ActiveState")=="inactive"
                and in_window(target,now_ms()),"n2_or_window_changed")
        attempted=True
        result=owner(a,"_owner_capture",pin,target,timeout=1020)
        returned=True
        emit("capture_returned",recovery=result)
    finally:
        if attempted:
            require(returned or now_ms()>target+120_000,"capture_terminal_uncertain")
            require(owner(a,"_owner_quiescent",pin,target)==
                    {"status":"history_lease_free_no_get","orders_sent":False},"history_lease_busy")
        a.restore_n2()
        emit("n2_fallback_restored")
    require(fresh(a,result),"reviewed_successor_did_not_activate")
    # Existing D384 verifies its original installed WS pin and code integrity.
    require(owner(a,"_owner_verify_legacy",pin,target)["status"]=="legacy_verified",
            "legacy_reader_failed")
    cutover=INSTALLED/"deploy/vps/recover_j1_n50_ws_d384_failed_state_once.sh"
    require(blob(root_bytes(cutover))==ADMIN_FILES["deploy/vps/recover_j1_n50_ws_d384_failed_state_once.sh"],
            "cutover_blob_changed")
    result=a.command("/bin/bash",str(cutover),a.OLD_PIN,timeout=120)
    require("D384_WS_TIMERS_ENABLED_WITH_N2_PREFLIGHT_PASS_NO_ORDERS" in result,"cutover_unconfirmed")
    emit("n50_timers_reenabled",first_close_verified=False)


def arm(a,p,pin):
    require(sys.stdin.isatty(),"local_admin_terminal_required")
    verify_installed(a,p)
    verified_terminal_and_health(a)
    a.initial_units(runtime=False)
    for suffix in (".timer",".service"):
        require(a.prop(UNIT+suffix,"LoadState")=="not-found","successor_unit_exists")
    # Stage only, NOT a collector publication. Existing approved E01 code
    # fetches exact main, protects every path, and never imports product as root.
    with p.publication_lock():
        old_umask=os.umask(0o022)
        try:
            staged,_=p.stage("d594-repo",pin["commit"])
            require(staged==pin,"staged_tree_mismatch")
        finally:
            os.umask(old_umask)
    target=next_target(now_ms())
    require(owner(a,"_owner_preflight",pin,target)["status"]=="owner_preflight_no_get",
            "owner_preflight_failed")
    target=next_target(now_ms())
    event=datetime.fromtimestamp((target+80_000)/1000,timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    a.command("/usr/bin/systemd-run","--unit="+UNIT,"--on-calendar="+event,
              "--timer-property=AccuracySec=1s","--timer-property=RandomizedDelaySec=0",
              "--timer-property=Persistent=no","--property=Type=oneshot",
              "--property=TimeoutStartSec=1200","--property=KillMode=control-group",
              "--property=NoNewPrivileges=yes","/usr/bin/python3","-I","-B",str(SELF),
              "_execute","--approved-main-sha",pin["commit"],"--expected-tree",pin["tree"],
              "--target-ms",str(target),timeout=20)
    require(a.prop(UNIT+".timer","ActiveState")=="active","successor_timer_unconfirmed")
    emit("single_local_admin_recovery_armed",calendar_utc=event,commit=pin["commit"],
         capture_executed=False)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("arm","_execute","_owner_preflight","_owner_ready",
                                      "_owner_capture","_owner_quiescent","_owner_verify_legacy"))
    parser.add_argument("--approved-main-sha",required=True)
    parser.add_argument("--expected-tree",required=True)
    parser.add_argument("--target-ms",type=int)
    parser.add_argument("--confirm-local-admin-reviewed-successor",action="store_true")
    args=parser.parse_args(argv)
    try:
        pin=pin_for(args.approved_main_sha,args.expected_tree)
        if args.mode.startswith("_owner_"):
            print(json.dumps(owner_mode(args.mode,pin,args.target_ms),sort_keys=True))
            return 0
        require(os.getuid()==os.geteuid()==0,"local_admin_required")
        os.umask(0o077)
        a,p=helpers()
        if args.mode=="arm":
            require(args.confirm_local_admin_reviewed_successor and args.target_ms is None,
                    "explicit_local_review_required")
            arm(a,p,pin)
        else:
            def interrupted(_sig,_frame):
                raise Denied("interrupted_successor_requires_review")
            signal.signal(signal.SIGTERM,interrupted)
            signal.signal(signal.SIGINT,interrupted)
            execute(a,p,pin,args.target_ms)
        return 0
    except Exception as exc:
        emit("not_confirmed",reason=str(exc) if type(exc) is Denied else type(exc).__name__)
        return 65


if __name__=="__main__":
    raise SystemExit(main())
