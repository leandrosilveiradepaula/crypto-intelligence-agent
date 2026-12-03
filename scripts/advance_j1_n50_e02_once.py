"""REC-01 E02: advance the reviewed single N50 recovery to the next window.

No general publisher, privileged request consumer or remote executor. The
administrator reviews and arms ONE earlier UTC event, using the installed D591
release, reviewed recovery code and the recorded expired cohort. A missed slot or failure is terminal
for this package. No PAPER restart, profile change, order, or extra retry.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import time
import tempfile

BASE = Path("/opt/cia-collection-supervisor")
CHECKOUT = BASE / "d591-repo"
RELEASE = "1b2fce0cbd5c564081fa38a9f8349f2cd4603bb5"
TREE = "e39f4688730f945f74cc86c469158bdf946d94d8"
LAUNCHER_BLOB = "4ec6905cc0cb338cc58d95dbde7c9083b29ccc33"
CUTOVER = CHECKOUT / "deploy/vps/recover_j1_n50_ws_d384_failed_state_once.sh"
CUTOVER_BLOB = "1ba31cd25ba5f8212fc6192a7742f662cfe795dd"
OLD_CODE = Path("/home/cia-probe/agent/j1-n50-ws-70dec97d0a39-code-20261113T014549Z")
OLD_PIN = "507e698bcf7ffbf55afd5b30bfa5a9f1e6ee900f"
OWNER = "cia-probe"
PY = "/home/cia-probe/agent/ws-venv/bin/python"
SELF = Path("/usr/local/sbin/cia-recover-n50-e02-advance")
ORIGINAL_SELF = Path("/usr/local/sbin/cia-recover-n50-e02")
ORIGINAL_BLOB = "122d72f9edfcef69defb6c7cc122955b47842264"
ORIGINAL_UNIT = "cia-j1-e02-advanced-recovery"
ORIGINAL_CALENDAR = "2026-12-03 00:01:20 UTC"
REVIEW_CODE = BASE / "e02-reviewed-rank-repo"
REVIEW_SHA = "9c53eb2a525d3923b558b58bdb9466641abd0bde"
REVIEW_FILES = {
    "scripts/rotate_j1_n50_ws_epoch_once.py": "abba98648aa9d013db3da2800f3313a1b5877723",
    "scripts/run_j1_auto_closed24h_rank_once.py": "3a3618d0655f37047249cb758e741314fb8172f7",
    "scripts/run_j1_current_ranked_epoch_once.py": "a0043de7a4ab4a0b40319acd76fa1554f69c38d1",
}
SC = "/usr/bin/systemctl"
UNIT = "cia-j1-e02-reviewed-recovery"
N2 = "cia-j1-rest-hourly"
WS = "cia-j1-n50-ws"
ROT = "cia-j1-n50-ws-rotate"
OLD = "cia-j1-n50-managed"
HISTORY = "cia-collection-supervisor"
CLAIM = "3558c62bc79411b4a0056e28768fe78309bd57f054309acea8ccd25dbacc8321"
POINTER = "11d8f0ea4012d7d54bcfc8aef45b0021f7022f9c11acbb887f8cd3fd06974d88"
TERMINAL_MS = 1796169683000  # Upper bound of journalled 00:01:22 UTC terminal.
HEALTH_AT_MS = 1796244408000  # Successful historical batch at 20:46:48 UTC.
HEALTH_TRADE_ROWS = 4818875
NOT_BEFORE = 1796244409000  # After observed successful market acquisition, not +24h.
HOUR = 3_600_000
TARGET = 1796248800000
CALENDAR = "2026-12-02 22:01:20 UTC"
MARKER = BASE / "e02-n50-recovery-inflight.json"
COMPETITORS = (
    HISTORY + ".service", "cia-j3-research@*.service", "cia-j3-history-*.service",
    N2 + ".service", WS + ".service", ROT + ".service", OLD + ".service",
    "agente-financeiro-admin-*.service",
)


class Denied(RuntimeError):
    pass


def require(condition, reason):
    if not condition:
        raise Denied(reason)


def now_ms():
    return time.time_ns() // 1_000_000


def start_window(now):
    return (type(now) is int and now >= NOT_BEFORE
            and TARGET + 60_000 <= now <= TARGET + 112_000)


def command(*argv, timeout=10):
    result = subprocess.run(argv, check=True, timeout=timeout,
                            text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    return result.stdout.strip()


def prop(unit, key):
    return command(SC, "show", "-P", key, unit)


def system(*args):
    return command(SC, *args, timeout=30)


def emit(status, **details):
    print(json.dumps({"schema": "cia-e02-reviewed-recovery-v1",
                      "status": status, "orders_sent": False, **details},
                     sort_keys=True), flush=True)


def root_file(path):
    info = path.lstat()
    require(path.resolve() == path and stat.S_ISREG(info.st_mode)
            and info.st_uid == 0 and not info.st_mode & 0o022
            and info.st_nlink == 1, "untrusted_root_file")


def owner(mode, timeout=30):
    return json.loads(command("/usr/sbin/runuser", "-u", OWNER, "--",
                              PY, "-I", "-B", str(SELF), mode,
                              timeout=timeout))


def root_directory(path):
    info = path.lstat()
    require(path.resolve() == path and stat.S_ISDIR(info.st_mode)
            and info.st_uid == 0 and not info.st_mode & 0o022,
            "untrusted_review_directory")


def git(*args, timeout=30):
    env = {"PATH": "/usr/bin:/bin", "LANG": "C",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
           "GIT_TERMINAL_PROMPT": "0"}
    result = subprocess.run(("/usr/bin/git", "-c", "core.hooksPath=/dev/null",
                             *args), check=True, timeout=timeout, env=env,
                            text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    return result.stdout.strip()


def verify_review_code(path):
    root_directory(BASE)
    root_directory(path)
    root_directory(path / ".git")
    require(git("-C", str(path), "rev-parse", "HEAD") == REVIEW_SHA
            and not git("-C", str(path), "status", "--porcelain",
                        "--untracked-files=all"), "review_code_pin_or_dirty_tree")
    for rel, blob in REVIEW_FILES.items():
        root_file(path / rel)
        require(git("hash-object", str(path / rel)) == blob,
                "review_component_changed")


def prepare_review_code():
    """Stage the immutable reviewed commit; do not publish the collector."""
    root_directory(BASE)
    if REVIEW_CODE.exists() or REVIEW_CODE.is_symlink():
        verify_review_code(REVIEW_CODE)
        return
    with tempfile.TemporaryDirectory(dir=BASE, prefix=".e02-review-") as work:
        stage = Path(work)/"repo"
        stage.mkdir(mode=0o755)
        old_umask = os.umask(0o022)
        try:
            git("-C", str(stage), "init", "--quiet")
            git("-C", str(stage), "fetch", "--quiet", "--depth", "1", "--no-tags",
                "https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git",
                REVIEW_SHA, timeout=90)
            git("-C", str(stage), "checkout", "--quiet", "--detach", "FETCH_HEAD")
            # Git verifies the immutable commit; check the changed file blobs
            # and root-controlled checkout before it can be imported as owner.
            verify_review_code(stage)
            stage.chmod(0o755)
            require(not REVIEW_CODE.exists() and not REVIEW_CODE.is_symlink(),
                    "review_checkout_already_exists")
            stage.rename(REVIEW_CODE)
        finally:
            os.umask(old_umask)
    verify_review_code(REVIEW_CODE)


def verify_original_schedule():
    root_file(ORIGINAL_SELF)
    require(git("hash-object", str(ORIGINAL_SELF)) == ORIGINAL_BLOB,
            "original_schedule_code_changed")
    require(prop(ORIGINAL_UNIT+".timer", "ActiveState") == "active"
            and prop(ORIGINAL_UNIT+".service", "ActiveState") == "inactive"
            and prop(ORIGINAL_UNIT+".timer", "TimersCalendar") ==
            "{ OnCalendar="+ORIGINAL_CALENDAR+
            " ; next_elapse=Thu 2026-12-03 00:01:20 UTC }",
            "original_schedule_changed")


def prior_history_health(state, runner, now):
    # The old rank terminal is unclassified. Do not label it a local or a
    # provider failure. Subsequent successful public batches are affirmative
    # evidence of restored connectivity, not a guarantee of future quota.
    # At execution the original D558 provider pause is still authoritative.
    return (state.mode in ("ready", "complete")
            and state.updated_ms >= HEALTH_AT_MS
            and state.coverage.trade_saved >= HEALTH_TRADE_ROWS
            and runner.rest_allowed(state, now))


def verify_release():
    for path in (SELF, BASE / "collector-release-v1.json",
                 BASE / "run_j3_stable_collector.py", CUTOVER):
        root_file(path)
    for path, blob in ((BASE / "run_j3_stable_collector.py", LAUNCHER_BLOB),
                       (CUTOVER, CUTOVER_BLOB)):
        require(command("/usr/bin/git", "hash-object", str(path)) == blob,
                "release_component_changed")
    result = json.loads(command("/usr/sbin/runuser", "-u", OWNER, "--",
                       PY, "-I", "-B", str(BASE / "run_j3_stable_collector.py"),
                       "inspect", timeout=45))
    require(result == {"status": "release_pin_verified", "commit": RELEASE,
                       "tree": TREE, "contract": "d558-local-history-supervisor-v1",
                       "orders_sent": False}, "wrong_installed_release")
    require(not MARKER.exists() and not MARKER.is_symlink(),
            "previous_recovery_requires_review")


def initial_units(*, runtime=True):
    require(prop(N2 + ".timer", "ActiveState") == "active"
            and prop(N2 + ".timer", "UnitFileState") == "enabled",
            "n2_fallback_not_active")
    for name in (WS, ROT, OLD):
        require(prop(name + ".timer", "ActiveState") == "inactive"
                and prop(name + ".timer", "UnitFileState") == "disabled",
                "unexpected_j1_timer")
    if not runtime:
        return
    for name in (N2, WS, ROT, OLD):
        service = name + ".service"
        require(prop(service, "ActiveState") in ("inactive", "failed")
                and prop(service, "MainPID") == "0"
                and prop(service, "ControlPID") == "0", "j1_service_not_quiescent")
    require(not command(SC, "list-units", "--type=service",
                        "--state=active,activating,deactivating",
                        "--no-legend", "--plain", *COMPETITORS),
            "competing_collector")
    require(command("/usr/bin/timedatectl", "show", "-p", "NTPSynchronized",
                    "--value") == "yes", "clock_not_synchronized")


def previous_n2_terminal(runner, *, target_ms=None):
    """Check the previous hour's actual local N2 terminal, not exit 65 alone."""
    target = TARGET if target_ms is None else target_ms
    if type(target) is not int or target <= 0 or target % HOUR:
        return False
    def get(unit, key):
        return runner.command("show", "-P", key, unit)
    timer, service = N2 + ".timer", N2 + ".service"
    try:
        expected = {"ActiveState": "active", "UnitFileState": "enabled",
                    "Unit": service, "AccuracyUSec": "1s",
                    "RandomizedDelayUSec": "0", "Persistent": "no"}
        if any(get(timer,k) != v for k,v in expected.items()):
            return False
        raw = get(timer, "NextElapseUSecRealtime")
        if (get(timer, "TimersCalendar") !=
                "{ OnCalendar=*-*-* *:02:00 UTC ; next_elapse=" + raw + " }"
                or runner._utc_systemd_ms(raw) != target + 120_000):
            return False
        last = runner._utc_systemd_ms(get(timer, "LastTriggerUSec"))
        if not target-HOUR+120_000 <= last <= target-HOUR+121_000:
            return False
        expected = {"User": OWNER, "WorkingDirectory": str(runner.BASE/"repo"),
                    "TimeoutStartUSec": "15min", "ExecMainCode": "1"}
        if any(get(service,k) != v for k,v in expected.items()):
            return False
        if (not runner._exact_systemd_command(get(service,"ExecCondition"),
                                               runner.EXPECTED_ROTATION_GUARD)
                or not runner._exact_systemd_command(get(service,"ExecStart"),
                                                     runner.EXPECTED_REST_EXEC)):
            return False
        start = runner._utc_systemd_ms(get(service,"ExecMainStartTimestamp"))
        end = runner._utc_systemd_ms(get(service,"ExecMainExitTimestamp"))
        if not (last <= start <= last+10_000 and start <= end <= last+900_000
                and end+10_000 <= now_ms()):
            return False
        terminal = (get(service,"ActiveState"),get(service,"Result"),
                    get(service,"ExecMainStatus"))
        if terminal == ("inactive","success","0"):
            return True
        return (terminal == ("failed","exit-code","65")
                and runner.stale_n2_local_no_get_proven(target-HOUR))
    except (OSError, ValueError, OverflowError, subprocess.SubprocessError):
        return False


def owner_mode(mode):
    """Only original owner, fixed installed release, original data contracts."""
    import pwd
    require(os.getuid() == os.geteuid() == pwd.getpwnam(OWNER).pw_uid
            and os.geteuid() != 0, "owner_required")
    sys.path.insert(0, str(OLD_CODE if mode == "_owner_verify_old" else REVIEW_CODE))
    from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import (
        _OWNER_ROOT, _read_bytes, load_active_n50_ws_epoch,
    )
    active = _OWNER_ROOT / "active"
    if mode == "_owner_verify_old":
        require(command("/usr/bin/git", "-C", str(OLD_CODE),
                        "rev-parse", "HEAD") == OLD_PIN
                and not command("/usr/bin/git", "-C", str(OLD_CODE),
                                "status", "--porcelain"), "legacy_code_changed")
        pointer = _read_bytes(active)
        resolved = load_active_n50_ws_epoch(state_directory=active,
                    current_at_ms=now_ms(), allow_private_pointer_read=True)
        require(pointer["pointer_sha256"] != POINTER
                and resolved.status == "active_n50_ws_epoch_revalidated",
                "legacy_reader_cannot_verify_new_epoch")
        return {"status": "new_epoch_legacy_reader_verified", "orders_sent": False}
    from scripts import run_j3_local_supervisor_d558 as runner
    from scripts.rotate_j1_n50_ws_epoch_once import (
        _reviewed_prior_claim, rotate_n50_ws_owner_epoch_once,
    )
    def preflight(capture):
        state = runner.read_state()
        now = now_ms()
        if capture:
            require(prior_history_health(state, runner, now),
                    "history_or_provider_pause")
        old = _read_bytes(active)
        require(old["pointer_sha256"] == POINTER, "prior_pointer_changed")
        cohort = POINTER[:24]
        marker = active / ("rotation-attempt-" + cohort + ".claim")
        recovery = active / ("rotation-reviewed-recovery-" + cohort + ".claim")
        require(not recovery.exists() and not recovery.is_symlink(),
                "reviewed_attempt_already_consumed")
        # Future preflight proves the exact immutable prior claim, but never
        # supplies an artificial clock to the real capture.
        check_at = now if capture else max(now, NOT_BEFORE)
        require(_reviewed_prior_claim(marker, old=old, now=check_at,
                  expected_sha=CLAIM, not_before=NOT_BEFORE,
                  terminal_ms=TERMINAL_MS), "claim_not_eligible")
        if capture:
            from scripts.preflight_j1_n50_ws_systemd import n50_ws_systemd_isolation
            proof = n50_ws_systemd_isolation(require_old_collectors_quiesced=True)
            require(proof["status"] == "old_collectors_quiesced_preflight_only"
                    and not runner.command("list-units", "--type=service",
                        "--state=active,activating,deactivating",
                        "--no-legend", "--plain", *COMPETITORS)
                    and start_window(now_ms()), "capture_isolation_or_window")
        return now
    if mode in ("_owner_preflight", "_owner_ready"):
        preflight(False)
        if mode == "_owner_ready":
            state = runner.read_state()
            require(prior_history_health(state, runner, now_ms())
                    and previous_n2_terminal(runner)
                    and start_window(now_ms()), "history_or_previous_n2_terminal_unverified")
        return {"status": ("owner_ready_no_get" if mode == "_owner_ready"
                           else "owner_preflight_no_get"), "orders_sent": False}
    if mode == "_owner_quiescent":
        # A timed-out runuser is not proof that its descendant released the
        # lease. Never restore N2 while an owner acquisition may still run.
        with runner.history_lease():
            return {"status":"history_lease_free_no_get","orders_sent":False}
    require(mode == "_owner_capture", "invalid_owner_mode")
    with runner.history_lease():
        preflight(True)
        return rotate_n50_ws_owner_epoch_once(
            state_directory=active, epoch_root=_OWNER_ROOT,
            allow_private_rotation=True, allow_public_network=True,
            confirm_region_and_personal_research=True,
            allow_private_manifest_write=True, allow_private_ws_cache_write=True,
            reviewed_recovery_claim_sha256=CLAIM,
            recovery_not_before_ms=NOT_BEFORE,
            reviewed_recovery_terminal_ms=TERMINAL_MS,
            confirm_owner_reviewed_recovery=True,
        )


def fresh_epoch(report):
    return (type(report) is dict
            and report.get("status") == "n50_ws_epoch_rotation_complete"
            and all(report.get(k) is True for k in (
                "reviewed_recovery", "prior_rotation_claim_preserved",
                "new_epoch_activated", "attempt_claimed"))
            and all(report.get(k) is False for k in (
                "orders_sent", "live_trading_authorized", "systemd_modified",
                "rest_database_modified")))


def restore_n2():
    # Recovery itself never starts WS. D384 owns rollback of its own cutover.
    for name in (WS, ROT):
        require(prop(name + ".timer", "ActiveState") == "inactive"
                and prop(name + ".timer", "UnitFileState") == "disabled",
                "unexpected_ws_state_during_restore")
    system("enable", "--now", N2 + ".timer")
    require(prop(N2 + ".timer", "ActiveState") == "active"
            and prop(N2 + ".timer", "UnitFileState") == "enabled",
            "n2_restore_not_confirmed")


def execute():
    require(start_window(now_ms()), "missed_fixed_recovery_window")
    inv = os.environ.get("INVOCATION_ID", "")
    require(re.fullmatch(r"[0-9a-f]{32}", inv) is not None
            and prop(UNIT + ".service", "InvocationID") == inv,
            "local_scheduled_unit_required")
    verify_release()
    verify_review_code(REVIEW_CODE)
    require(prop(ORIGINAL_UNIT+".timer","ActiveState") == "inactive"
            and prop(ORIGINAL_UNIT+".service","ActiveState") == "inactive",
            "original_schedule_not_disarmed")
    initial_units()
    require(owner("_owner_ready")["status"] == "owner_ready_no_get"
            and start_window(now_ms()), "preflight_or_window")
    # Durable marker: do not repeat the transaction after an abrupt kill.
    with MARKER.open("x", encoding="ascii") as f:
        os.chmod(MARKER, 0o600)
        json.dump({"commit": RELEASE, "prior_claim": CLAIM,
                   "started_ms": now_ms()}, f, sort_keys=True)
        f.flush()
        os.fsync(f.fileno())
    emit("reviewed_recovery_started", release=RELEASE)
    report = None
    restored = False
    capture_started = False
    capture_returned = False
    try:
        system("disable", "--now", N2 + ".timer")
        require(prop(N2 + ".timer", "ActiveState") == "inactive"
                and prop(N2 + ".timer", "UnitFileState") == "disabled",
                "n2_isolation_not_confirmed")
        if prop(N2 + ".service", "ActiveState") == "failed":
            system("reset-failed", N2 + ".service")
        require(prop(N2 + ".service", "ActiveState") == "inactive"
                and start_window(now_ms()), "n2_service_or_window")
        # Actual rank and metadata capture, under the existing owner history
        # lease and existing rotation claim. No extra public GET or retry.
        capture_started = True
        report = owner("_owner_capture", timeout=1020)
        capture_returned = True
        emit("capture_returned", recovery=report)
    finally:
        if capture_started:
            # During the causal window an interrupted subprocess may not yet
            # have acquired its lease. A late start is otherwise impossible
            # because the capture preflight uses the real wall clock.
            require(capture_returned or now_ms() > TARGET+120_000,
                    "capture_terminal_uncertain_in_causal_window")
            require(owner("_owner_quiescent") ==
                    {"status":"history_lease_free_no_get","orders_sent":False},
                    "capture_termination_not_proven")
        restore_n2()
        restored = True
        emit("n2_fallback_restored")
    require(restored and fresh_epoch(report), "reviewed_rank_did_not_activate")
    require(owner("_owner_verify_old")["status"] == "new_epoch_legacy_reader_verified",
            "legacy_reader_abstained")
    # D384 is an already-reviewed, separate administrative cutover. Do not
    # rewrite units or bypass its time/old-collector/pin preflight.
    result = command("/bin/bash", str(CUTOVER), OLD_PIN, timeout=120)
    require("D384_WS_TIMERS_ENABLED_WITH_N2_PREFLIGHT_PASS_NO_ORDERS" in result,
            "d384_cutover_not_confirmed")
    emit("n50_timers_reenabled", release=RELEASE, first_close_verified=False)
    # Keep the durable marker as a single-attempt receipt, even on success.


def arm():
    require(sys.stdin.isatty() and now_ms() < TARGET + 60_000,
            "local_admin_terminal_before_event_required")
    verify_release()
    verify_original_schedule()
    prepare_review_code()
    require(now_ms() < TARGET+60_000, "missed_earlier_arm_window")
    initial_units(runtime=False)
    require(owner("_owner_preflight")["status"] == "owner_preflight_no_get",
            "owner_preflight_failed")
    for suffix in (".timer", ".service"):
        require(prop(UNIT + suffix, "LoadState") == "not-found",
                "recovery_unit_already_exists")
    # This is a single local-admin-authorized task, not a daemon or remotely
    # accessible publication capability. Persistent=no forbids late catch-up.
    command("/usr/bin/systemd-run", "--unit=" + UNIT,
            "--on-calendar=" + CALENDAR,
            "--timer-property=AccuracySec=1s",
            "--timer-property=RandomizedDelaySec=0",
            "--timer-property=Persistent=no",
            "--property=Type=oneshot", "--property=TimeoutStartSec=1200",
            "--property=KillMode=control-group", "--property=NoNewPrivileges=yes",
            "/usr/bin/python3", "-I", "-B", str(SELF), "_execute",
            timeout=20)
    require(prop(UNIT + ".timer", "ActiveState") == "active",
            "timer_not_confirmed")
    # Arm first. If cancellation fails, the early service refuses to capture
    # while the original timer remains active. Never schedule two attempts.
    system("stop", ORIGINAL_UNIT+".timer")
    require(prop(ORIGINAL_UNIT+".timer","ActiveState") == "inactive"
            and prop(UNIT+".timer","ActiveState") == "active",
            "schedule_switch_not_confirmed")
    emit("single_local_admin_recovery_advanced", calendar_utc=CALENDAR,
         original_calendar_utc=ORIGINAL_CALENDAR, review_sha=REVIEW_SHA,
         release=RELEASE, capture_executed=False)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("arm", "_execute", "_owner_preflight",
                                     "_owner_capture", "_owner_verify_old", "_owner_ready", "_owner_quiescent"))
    p.add_argument("--confirm-local-admin-reviewed-once", action="store_true")
    a = p.parse_args(argv)
    try:
        if a.mode.startswith("_owner_"):
            print(json.dumps(owner_mode(a.mode), sort_keys=True))
        else:
            require(os.getuid() == os.geteuid() == 0, "local_admin_required")
            os.umask(0o077)
            if a.mode == "arm":
                require(a.confirm_local_admin_reviewed_once, "explicit_local_review_required")
                arm()
            else:
                def interrupted(_sig, _frame):
                    raise Denied("interrupted_recovery_requires_review")
                signal.signal(signal.SIGTERM, interrupted)
                signal.signal(signal.SIGINT, interrupted)
                execute()
        return 0
    except (Denied, OSError, ValueError, KeyError, TypeError,
            subprocess.SubprocessError) as exc:
        emit("not_confirmed", reason=str(exc) if isinstance(exc, Denied)
             else type(exc).__name__)
        return 65


if __name__ == "__main__":
    raise SystemExit(main())
