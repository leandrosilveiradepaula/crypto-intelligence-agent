#!/usr/bin/env python3
"""D607: select D605 only for the existing N50 WS service, local admin only.

No timer changes, ranking, socket, market GET, profile, ledger or PAPER changes.
The old checkout remains intact; rollback removes only this release's drop-in.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time

HOST = "srv1319424"
PIN = "6444567e3e0e4fa82c4f8c0f05d0d429703171c4"
TREE = "78b8fd24fd3791b3e524c29c0c9fad7510d8dc29"
OLD_PIN = "507e698bcf7ffbf55afd5b30bfa5a9f1e6ee900f"
OLD_TREE = "baed1ba68a0220076eecd25123669e57c8e84c34"
OWNER = "cia-probe"
OLD = Path("/home/cia-probe/agent/j1-n50-ws-70dec97d0a39-code-20261113T014549Z")
NEW = Path("/opt/cia-n50-d605-repo")
PY = "/home/cia-probe/agent/ws-venv/bin/python"
UNIT = "cia-j1-n50-ws.service"
ROT = "cia-j1-n50-ws-rotate.service"
DROP_DIR = Path("/etc/systemd/system") / (UNIT + ".d")
DROP = DROP_DIR / "95-cia-d605-code-only.conf"
DROP_BYTES = ("[Service]\nWorkingDirectory=" + str(NEW) + "\n").encode("ascii")
LOCK = Path("/run/cia-n50-d607-publication.lock")
TIMERS = ("cia-j1-n50-ws.timer", "cia-j1-n50-ws-rotate.timer")
OLD_TIMERS = ("cia-j1-rest-hourly.timer", "cia-j1-n50-managed.timer")
SERVICES = (UNIT, ROT, "cia-j1-n50-ws-fallback.service",
            "cia-j1-rest-hourly.service", "cia-j1-n50-managed.service")
HASHES = {
    UNIT: "840543de24bf27025f062ce877502309b7ae42585e0729b22d7e2747f266d78b",
    TIMERS[0]: "7ea87467ea2d71d9667de4a28d63e90780e4f246549fdd57124e1825d6f4053c",
    ROT: "a0d746f7807652a6eac9f590719268676983c422faaa43b23a586ac73b71730b",
    TIMERS[1]: "80007a5a156b1d45d97e559f30c95521acf042c6cdea3b2c3077bcbe80f08ba0",
}
SERVICE_FIELDS = ("User", "Type", "ExecStartPre", "ExecStart", "OnFailure", "TimeoutStartUSec",
                  "NoNewPrivileges", "ProtectHome", "ProtectSystem",
                  "ReadWritePaths", "RestrictAddressFamilies", "FragmentPath")
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "TZ": "UTC",
       "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
       "GIT_TERMINAL_PROMPT": "0", "PYTHONDONTWRITEBYTECODE": "1"}

class Denied(RuntimeError):
    pass

def require(condition, reason):
    if not condition:
        raise Denied(reason)

def run(*argv, cwd=None, timeout=15, env=None):
    p = subprocess.run(argv, cwd=cwd, env=ENV if env is None else env,
                       capture_output=True, text=True, timeout=timeout, check=False)
    require(p.returncode == 0, "command_failed")
    return p.stdout.strip()

def prop(unit, key):
    return run("/usr/bin/systemctl", "show", unit, "-p", key, "--value", "--no-pager")

def trusted_dir(path):
    s = path.lstat()
    require(stat.S_ISDIR(s.st_mode) and s.st_uid == 0 and not s.st_mode & 0o022,
            "unsafe_root_directory")

def absent(path):
    return not os.path.lexists(path)

def exact_units():
    for unit, expected in HASHES.items():
        p = Path("/etc/systemd/system") / unit
        s = p.lstat()
        require(stat.S_ISREG(s.st_mode) and s.st_uid == 0 and not s.st_mode & 0o022,
                "unsafe_unit")
        require(hashlib.sha256(p.read_bytes()).hexdigest() == expected,
                "unit_bytes_changed")

def idle():
    require(run("/usr/bin/timedatectl", "show", "-p", "NTPSynchronized", "--value") == "yes",
            "clock_unsynchronized")
    for unit in SERVICES:
        require(prop(unit,"ActiveState") == "inactive" and prop(unit,"MainPID") == "0"
                and prop(unit,"ControlPID") == "0", "active_competitor")
    for timer in OLD_TIMERS:
        require(prop(timer,"ActiveState") == "inactive" and prop(timer,"UnitFileState") == "disabled",
                "old_timer_not_quiesced")
    for timer in TIMERS:
        require(prop(timer,"ActiveState") == "active" and prop(timer,"UnitFileState") == "enabled"
                and prop(timer,"SubState") == "waiting", "ws_timer_unhealthy")
        next_slot = prop(timer,"NextElapseUSecRealtime")
        epoch = int(run("/usr/bin/date", "-u", "-d", next_slot, "+%s"))
        require(epoch - time.time() >= 180, "next_real_slot_too_close")
    # Preserve the reviewed boundary rule as well as the actual timer slots.
    require(180 <= int(time.time()) % 3600 < 3480, "hour_boundary")

def owner_run(code, *args):
    return run("/usr/sbin/runuser", "-u", OWNER, "--", "/usr/bin/env",
               "HOME=/home/cia-probe", "PYTHONDONTWRITEBYTECODE=1", PY, "-B",
               *args, cwd=code, timeout=30)

def git(code, *args):
    return run("/usr/bin/git", "-c", "core.hooksPath=/dev/null", "-C", str(code),
               *args, timeout=90)

def old_pin():
    s = OLD.lstat()
    owner_uid = int(run("/usr/bin/id", "-u", OWNER))
    require(stat.S_ISDIR(s.st_mode) and s.st_uid == owner_uid and
            stat.S_IMODE(s.st_mode) == 0o700, "legacy_code_directory")
    g = ("/usr/sbin/runuser", "-u", OWNER, "--", "/usr/bin/git", "-C", str(OLD))
    require(run(*g,"rev-parse","HEAD","HEAD^{tree}").splitlines() == [OLD_PIN, OLD_TREE]
            and not run(*g,"status","--porcelain"), "legacy_pin_changed")

def contract():
    return {key: prop(UNIT,key) for key in SERVICE_FIELDS}

def baseline():
    exact_units()
    require(prop(UNIT,"WorkingDirectory") == str(OLD) and prop(ROT,"WorkingDirectory") == str(OLD),
            "legacy_workdir_changed")
    require(prop(UNIT,"User") == OWNER and prop(UNIT,"NeedDaemonReload") == "no"
            and not prop(UNIT,"DropInPaths") and absent(DROP_DIR), "legacy_override_exists")
    old_pin()

def stage():
    trusted_dir(NEW.parent)
    if absent(NEW):
        p = Path(tempfile.mkdtemp(prefix=".cia-n50-d605-", dir=NEW.parent))
        try:
            # All staged code is root-owned and read-only to the service user.
            git(p,"init","--quiet")
            git(p,"-c","http.sslVerify=true","fetch","--quiet","--depth","1","--no-tags",
                "https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git",PIN)
            git(p,"checkout","--quiet","--detach","FETCH_HEAD")
            require(git(p,"rev-parse","HEAD","HEAD^{tree}").splitlines() == [PIN,TREE]
                    and not git(p,"status","--porcelain"), "candidate_pin")
            # Checkout inherits the process umask (022); the staging root starts 0700.
            p.chmod(0o755)
            require(absent(NEW), "release_checkout_exists")
            p.rename(NEW)
        finally:
            if p.exists():
                shutil.rmtree(p)
    # A previously staged exact, clean tree can be reused after a transient
    # slot refusal, but never overwrite an existing path or accept drift.
    trusted_dir(NEW)
    for root, dirs, files in os.walk(NEW, followlinks=False):
        for name in dirs+files:
            st = (Path(root)/name).lstat()
            require(st.st_uid == 0 and not st.st_mode & 0o022
                    and (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode)),
                    "unsafe_staged_code")
    require(git(NEW,"rev-parse","HEAD","HEAD^{tree}").splitlines() == [PIN,TREE]
            and not git(NEW,"status","--porcelain"), "published_checkout_pin")
    p = json.loads(owner_run(NEW,"-m","scripts.preflight_j1_n50_ws_systemd",
                             "--require-old-collectors-quiesced"))
    require(p["status"] == "old_collectors_quiesced_preflight_only"
            and p["orders_sent"] is False and p["systemd_modified"] is False,
            "owner_preflight")
    # Read-only owner pointer check, no socket or market request.
    code = ("import time,json; from pathlib import Path; "
            "from crypto_intelligence_agent.j1_n50_ws_epoch_rotation import load_active_n50_ws_epoch; "
            "e=load_active_n50_ws_epoch(state_directory=Path('/home/cia-probe/agent/j1-n50-ws-epochs/active'),"
            "current_at_ms=time.time_ns()//1000000,allow_private_pointer_read=True); "
            "print(json.dumps(e.sanitized_report()))")
    e = json.loads(owner_run(NEW,"-c",code))
    require(e["status"] == "active_n50_ws_epoch_revalidated"
            and e["http_gets"] == 0 and e["rotation_performed"] is False
            and e["orders_sent"] is False, "epoch_preflight")

def select(before):
    created_dir = created_drop = False
    try:
        baseline()
        idle()
        trusted_dir(DROP_DIR.parent)
        DROP_DIR.mkdir(mode=0o755)
        created_dir = True
        fd, tmp = tempfile.mkstemp(prefix=".d607-",dir=DROP_DIR)
        try:
            with os.fdopen(fd,"wb") as f:
                os.fchmod(f.fileno(),0o644)
                f.write(DROP_BYTES)
                f.flush()
                os.fsync(f.fileno())
            os.link(tmp,DROP)
            created_drop = True
        finally:
            os.unlink(tmp)
        run("/usr/bin/systemctl","daemon-reload",timeout=30)
        require(prop(UNIT,"WorkingDirectory") == str(NEW)
                and prop(UNIT,"DropInPaths") == str(DROP)
                and prop(UNIT,"NeedDaemonReload") == "no"
                and contract() == before and prop(ROT,"WorkingDirectory") == str(OLD),
                "effective_contract_changed")
        exact_units()
        idle()
    except BaseException:
        # No timers or services are started/stopped, even on rollback.
        if created_drop:
            require(DROP.read_bytes() == DROP_BYTES, "rollback_drop_changed")
            DROP.unlink()
        if created_dir:
            DROP_DIR.rmdir()
        if created_drop:
            run("/usr/bin/systemctl","daemon-reload",timeout=30)
            require(prop(UNIT,"WorkingDirectory") == str(OLD)
                    and not prop(UNIT,"DropInPaths"), "rollback_unconfirmed")
            print("D607_ROLLBACK=PASS",file=sys.stderr,flush=True)
        raise

def main():
    require(sys.argv[1:] == ["--confirm-n50-code-only", HOST, PIN], "exact_confirmation_required")
    require(sys.platform == "linux" and os.getuid() == 0
            and os.geteuid() == 0 and sys.stdin.isatty(), "local_admin_terminal_required")
    require(run("/usr/bin/hostname") == HOST, "host_mismatch")
    os.umask(0o022)
    trusted_dir(LOCK.parent)
    LOCK.mkdir(mode=0o700)
    try:
        baseline()
        before = contract()
        idle()
        stage()
        select(before)
    finally:
        LOCK.rmdir()
    print(json.dumps({"status":"D607_N50_CODE_ONLY_RELEASE_PASS","sha":PIN,"tree":TREE,
                      "next_close_verified":False,"timer_changes":False,
                      "ranking_performed":False,"orders_sent":False},sort_keys=True),flush=True)

if __name__ == "__main__":
    try:
        main()
    except (Denied,OSError,ValueError,KeyError,subprocess.SubprocessError) as e:
        reason = str(e) if isinstance(e,Denied) else type(e).__name__
        print(json.dumps({"status":"D607_PUBLICATION_NOT_CONFIRMED","reason":reason,
                          "orders_sent":False},sort_keys=True),file=sys.stderr)
        raise SystemExit(65)
