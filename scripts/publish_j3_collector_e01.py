"""E01: local administrator publication of an explicitly reviewed CIA release.

Never invoked from the MCP request queue. The administrator owns this program,
approves each exact main SHA and runs it locally. It does not execute repository
install scripts, recover collector state, invoke a collection tick or send orders.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile

BASE = Path("/opt/cia-collection-supervisor")
DROP_DIR = Path("/etc/systemd/system/cia-collection-supervisor.service.d")
PRIOR = DROP_DIR / "92-cia-d564-code-only.conf"
DROP = DROP_DIR / "96-cia-stable-release.conf"
MANIFEST = BASE / "collector-release-v1.json"
LAUNCHER = BASE / "run_j3_stable_collector.py"
RECEIPT = BASE / "collector-publication-receipt.json"
STATE = Path("/var/lib/cia-collection-supervisor/d558-state.json")
LOCK = Path("/run/cia-collection-supervisor-install.lock")
HISTORY_LOCK = Path("/home/cia-probe/agent/d539-history.lock")
OWNER = "cia-probe"
PY = "/home/cia-probe/agent/ws-venv/bin/python"
SERVICE = "cia-collection-supervisor.service"
TIMER = "cia-collection-supervisor.timer"
LEGACY = BASE / "d564-repo"
LEGACY_SHA = "39db10b61dd320195d63ef4e40ace44a4c0878b9"
LAUNCHER_BLOB = "4ec6905cc0cb338cc58d95dbde7c9083b29ccc33"
LAUNCHER_SOURCE = "scripts/run_j3_stable_collector_d588.py"
ENTRY = "scripts/run_j3_local_supervisor_d558.py"
ORIGIN = "https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git"
CONTRACT = "d558-local-history-supervisor-v1"
HEX = re.compile(r"[0-9a-f]{40}\Z")
NAME = re.compile(r"d[0-9]{3,6}-repo\Z")
GUARDS = (
    PRIOR,
    Path("/etc/systemd/system/cia-j1-rest-hourly.service.d/93-cia-collection-supervisor.conf"),
    Path("/etc/systemd/system/cia-j1-n50-ws-rotate.service.d/93-cia-collection-supervisor.conf"),
)
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "HOME": "/root",
       "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
       "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"}


class Denied(ValueError):
    pass


def require(ok, reason):
    if not ok:
        raise Denied(reason)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii") + b"\n"


def trusted(path, uid=0, directory=False):
    s = path.lstat()
    require(s.st_uid == uid and not s.st_mode & 0o022
            and (stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode)),
            "unsafe_path")
    return s


def read(path, uid=0, cap=16384):
    before = trusted(path, uid)
    require(before.st_size <= cap, "file_too_large")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as f:
        opened = os.fstat(f.fileno())
        require((opened.st_dev, opened.st_ino, opened.st_uid, opened.st_mode)
                == (before.st_dev, before.st_ino, before.st_uid, before.st_mode),
                "file_replaced")
        data = f.read(cap + 1)
        after = os.fstat(f.fileno())
        require(len(data) == before.st_size and after.st_size == before.st_size
                and after.st_mtime_ns == before.st_mtime_ns
                and after.st_ctime_ns == before.st_ctime_ns, "file_changed")
    return data


def blob(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def optional(path):
    if not path.exists() and not path.is_symlink():
        return None
    return read(path)


def fsync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic(path, data, mode=0o644):
    trusted(path.parent, directory=True)
    if path.exists() or path.is_symlink():
        trusted(path)
    if data is None:
        if path.exists():
            path.unlink()
            fsync_dir(path.parent)
        return
    fd, name = tempfile.mkstemp(prefix=".cia-release-", dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as f:
            os.fchmod(f.fileno(), mode)
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
        fsync_dir(path.parent)
    finally:
        if temp.exists():
            temp.unlink()


def run(*argv, timeout=25):
    r = subprocess.run(argv, env=ENV, stdin=subprocess.DEVNULL, capture_output=True,
                       text=True, check=True, timeout=timeout)
    require(len(r.stdout) <= 65536, "command_output_limit")
    return r.stdout.strip()


def git(repo, *args, timeout=25):
    return run("/usr/bin/git", "-c", "core.hooksPath=/dev/null",
               "-c", "protocol.file.allow=never", "-c", "protocol.ext.allow=never",
               "-C", str(repo), *args, timeout=timeout)


def system(*args):
    return run("/usr/bin/systemctl", *args)


def prop(unit, key):
    return system("show", "-P", key, unit)


def verify_pin(pin):
    require(type(pin) is dict and set(pin) == {"schema", "contract", "checkout", "commit", "tree"}
            and pin["schema"] == "cia-collector-release-v1" and pin["contract"] == CONTRACT
            and all(type(pin[k]) is str for k in ("checkout", "commit", "tree"))
            and NAME.fullmatch(pin["checkout"]) and HEX.fullmatch(pin["commit"])
            and HEX.fullmatch(pin["tree"]), "invalid_pin")
    return pin


def read_pin(raw):
    require(raw is not None, "missing_manifest")
    pin = verify_pin(json.loads(raw))
    require(canonical(pin) == raw, "noncanonical_manifest")
    return pin


def state_digest():
    import pwd
    uid = pwd.getpwnam(OWNER).pw_uid
    trusted(STATE.parent, uid, directory=True)
    require(stat.S_IMODE(trusted(STATE, uid).st_mode) == 0o600, "unsafe_state_mode")
    return hashlib.sha256(read(STATE, uid, 8192)).hexdigest()


def guard_digests():
    return tuple(hashlib.sha256(read(p)).hexdigest() for p in GUARDS)


def quiet():
    # No dependency on WS health or the enabled state of the REST fallback.
    # This is code publication, not permission to consume Bybit requests.
    require(not system("list-units", "--type=service",
                       "--state=active,activating,deactivating", "--no-legend", "--plain",
                       SERVICE, "cia-j3-research@*.service", "cia-j3-history-*.service",
                       "cia-post-collection.service"), "collector_or_research_busy")


def verify_unit(stable):
    require(prop(SERVICE, "User") == OWNER and prop(SERVICE, "Group") == OWNER
            and prop(SERVICE, "NoNewPrivileges") == "yes"
            and prop(SERVICE, "ProtectSystem") == "strict"
            and prop(SERVICE, "ProtectHome") == "read-only"
            and prop(SERVICE, "StateDirectory") == "cia-collection-supervisor"
            and prop(SERVICE, "ReadWritePaths") ==
            "/home/cia-probe/agent/d528-history-20261124 /home/cia-probe/agent/d539-history.lock",
            "service_sandbox_changed")
    paths = str(PRIOR) + (" " + str(DROP) if stable else "")
    work = BASE if stable else LEGACY
    entry = LAUNCHER if stable else LEGACY / ENTRY
    raw = prop(SERVICE, "ExecStart")
    require(prop(SERVICE, "DropInPaths") == paths
            and prop(SERVICE, "WorkingDirectory") == str(work)
            and " } {" not in raw and "\n" not in raw
            and raw.startswith("{ path=" + PY + " ; argv[]=" + PY + " -I -B " +
                               str(entry) + " tick ; ignore_errors=no ;"),
            "service_command_changed")


def make_pin(checkout, commit, tree):
    return verify_pin({"schema": "cia-collector-release-v1", "contract": CONTRACT,
                       "checkout": checkout, "commit": commit, "tree": tree})


def protected_checkout(repo, normalize=False):
    trusted(repo, directory=True)
    trusted(repo / ".git", directory=True)
    for parent, dirs, files in os.walk(repo, followlinks=False,
                                       onerror=lambda exc: (_ for _ in ()).throw(exc)):
        for d in dirs:
            p = Path(parent) / d
            trusted(p, directory=True)
            if normalize:
                p.chmod(0o755)
        for f in files:
            p = Path(parent) / f
            st = trusted(p)
            if normalize:
                p.chmod(0o755 if st.st_mode & 0o111 else 0o644)


def stage(checkout, approved):
    require(NAME.fullmatch(checkout) and HEX.fullmatch(approved), "invalid_release")
    target = BASE / checkout
    if target.exists() or target.is_symlink():
        # A failed code-only switch may leave an immutable staged checkout.
        # Reuse it only for the same reviewed main pin; inspect() still verifies all bytes.
        protected_checkout(target)
        require(read(target / ".git" / "HEAD", cap=128) == (approved + "\n").encode("ascii"),
                "existing_checkout_pin_mismatch")
        remote = git(target, "ls-remote", "--exit-code", ORIGIN, "refs/heads/main", timeout=30)
        require(remote == approved + "\trefs/heads/main", "approved_main_changed")
        tree = git(target, "rev-parse", "HEAD^{tree}")
        launcher = read(target / LAUNCHER_SOURCE, cap=32768)
        require(blob(launcher) == LAUNCHER_BLOB, "launcher_contract_changed")
        return make_pin(checkout, approved, tree), launcher
    # Fetch ONLY main and require the independently approved exact head.
    # No hook or repository program runs as root. No submodule is initialized.
    with tempfile.TemporaryDirectory(prefix=".e01-stage-", dir=BASE) as tmp:
        repo = Path(tmp) / "repo"
        repo.mkdir(mode=0o755)
        git(repo, "init", "--quiet", "--template=")
        git(repo, "remote", "add", "origin", ORIGIN)
        git(repo, "fetch", "--quiet", "--depth=1", "--no-tags",
            "--no-recurse-submodules", "origin", "refs/heads/main", timeout=90)
        require(git(repo, "rev-parse", "FETCH_HEAD") == approved, "approved_main_changed")
        # Checkout without hooks or submodules; protected-path walk and D588 reject
        # symlinks, unsupported Git tree modes, and extras before publication.
        tree = git(repo, "rev-parse", "FETCH_HEAD^{tree}")
        git(repo, "checkout", "--quiet", "--detach", "FETCH_HEAD", timeout=30)
        require(git(repo, "rev-parse", "HEAD") == approved, "checkout_commit_mismatch")
        launcher = read(repo / LAUNCHER_SOURCE, cap=32768)
        require(blob(launcher) == LAUNCHER_BLOB, "launcher_contract_changed")
        # D588 verifies every tracked blob and rejects extra paths as cia-probe
        # before a unit can be switched. Root never imports candidate Python.
        protected_checkout(repo, normalize=True)
        os.rename(repo, target)
        fsync_dir(BASE)
    return make_pin(checkout, approved, tree), launcher


@contextmanager
def publication_lock():
    # Same fixed administrative exclusion as D587; do not delete stale locks.
    LOCK.mkdir(mode=0o700)
    try:
        yield
    finally:
        LOCK.rmdir()


@contextmanager
def history_lock():
    import fcntl
    import pwd
    uid = pwd.getpwnam(OWNER).pw_uid
    before = trusted(HISTORY_LOCK, uid)
    fd = os.open(HISTORY_LOCK, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        after = os.fstat(fd)
        require((after.st_dev, after.st_ino, after.st_uid)
                == (before.st_dev, before.st_ino, before.st_uid), "history_lock_changed")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def inspect(pin):
    output = run("/usr/sbin/runuser", "-u", OWNER, "--",
                 PY, "-I", "-B", str(LAUNCHER), "inspect", timeout=45)
    result = json.loads(output)
    require(result == {"status": "release_pin_verified", "commit": pin["commit"],
                       "tree": pin["tree"], "contract": CONTRACT, "orders_sent": False},
            "launcher_readback_mismatch")


def drop_bytes():
    return ("[Service]\nWorkingDirectory=" + str(BASE) + "\nExecStart=\nExecStart="
            + PY + " -I -B " + str(LAUNCHER) + " tick\n").encode("ascii")


def receipt(pin, prior, status):
    return canonical({"schema": "cia-collector-publication-receipt-v1",
                      "status": status, "commit": pin["commit"], "tree": pin["tree"],
                      "checkout": pin["checkout"], "previous_commit": prior,
                      "utc": datetime.now(timezone.utc).isoformat(),
                      "code_only": True, "orders_sent": False})


def apply(pin, launcher, expected_current):
    verify_pin(pin)
    require(HEX.fullmatch(expected_current), "invalid_current_pin")
    require(blob(launcher) == LAUNCHER_BLOB, "launcher_contract_changed")
    previous = {p: optional(p) for p in (LAUNCHER, MANIFEST, DROP, RECEIPT)}
    stable = previous[DROP] is not None
    if stable:
        prior = read_pin(previous[MANIFEST])["commit"]
        require(previous[DROP] == drop_bytes() and previous[LAUNCHER] == launcher,
                "stable_contract_changed")
    else:
        require(previous[MANIFEST] is None and previous[LAUNCHER] is None
                and previous[RECEIPT] is None, "partial_bootstrap_requires_review")
        prior = git(LEGACY, "rev-parse", "HEAD")
        require(prior == LEGACY_SHA, "legacy_pin_changed")
    require(prior == expected_current and prior != pin["commit"], "current_pin_mismatch")
    verify_unit(stable)
    require(prop(TIMER, "ActiveState") == "active"
            and prop(TIMER, "UnitFileState") == "enabled", "timer_contract_changed")
    quiet()
    guards = guard_digests()
    # Durable private backup before touching the manifest or unit.
    backup = Path(tempfile.mkdtemp(prefix=".e01-backup-", dir=BASE))
    backup.chmod(0o700)
    for path, data in previous.items():
        if data is not None:
            atomic(backup / path.name, data, mode=0o600)
    atomic(backup / "previous.json",
           canonical({"previous_commit": prior, "present": [p.name for p, d in previous.items()
                                                             if d is not None]}), 0o600)
    paused = False
    restore_timer = True
    committed = False
    changed = False
    try:
        # Pause only the collector timer. Never stop an active data worker.
        paused = True
        system("stop", TIMER)
        quiet()
        with history_lock():
            before = state_digest()
            try:
                changed = True
                atomic(LAUNCHER, launcher)
                atomic(MANIFEST, canonical(pin))
                inspect(pin)
                if not stable:
                    atomic(DROP, drop_bytes())
                    run("/usr/bin/systemd-analyze", "verify", "/etc/systemd/system/" + SERVICE,
                        "/etc/systemd/system/" + TIMER)
                    system("daemon-reload")
                verify_unit(True)
                quiet()
                require(state_digest() == before and guard_digests() == guards,
                        "state_or_guards_changed")
                atomic(RECEIPT, receipt(pin, prior, "installed_pending_timer"))
                committed = True
            except BaseException:
                if changed and not committed:
                    # Keep the timer stopped if even restoration fails.
                    restore_timer = False
                    for p, old in previous.items():
                        atomic(p, old)
                    system("daemon-reload")
                    verify_unit(stable)
                    restore_timer = True
                raise
    finally:
        if paused and restore_timer:
            # Do not hold the data lock while resuming the timer.
            # Once the new unit may run, never automatically revert its code.
            system("start", TIMER)
    require(prop(TIMER, "ActiveState") == "active", "timer_restore_failed")
    atomic(RECEIPT, receipt(pin, prior, "published"))
    return json.loads(read(RECEIPT))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--approved-main-sha", required=True)
    p.add_argument("--expected-current-sha", required=True)
    p.add_argument("--checkout", required=True)
    p.add_argument("--confirm-admin-reviewed-code-only", action="store_true")
    a = p.parse_args(argv)
    try:
        require(os.getuid() == os.geteuid() == 0 and a.confirm_admin_reviewed_code_only
                and sys.stdin.isatty(), "local_administrator_approval_required")
        require(HEX.fullmatch(a.approved_main_sha) and HEX.fullmatch(a.expected_current_sha)
                and NAME.fullmatch(a.checkout), "invalid_release_arguments")
        for path in (Path("/"), Path("/opt"), BASE, Path("/etc"), Path("/etc/systemd"),
                     Path("/etc/systemd/system"), DROP_DIR):
            trusted(path, directory=True)
        os.umask(0o022)
        with publication_lock():
            pin, launcher = stage(a.checkout, a.approved_main_sha)
            result = apply(pin, launcher, a.expected_current_sha)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (Denied, OSError, subprocess.SubprocessError, ValueError) as exc:
        print(json.dumps({"status": "publication_not_confirmed",
                          "reason": str(exc) if isinstance(exc, Denied) else type(exc).__name__,
                          "orders_sent": False}))
        return 65


if __name__ == "__main__":
    raise SystemExit(main())
