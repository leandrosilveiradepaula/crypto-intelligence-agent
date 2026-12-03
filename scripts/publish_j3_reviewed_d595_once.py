"""D596: publish the two reviewed D595 offline checkouts in one local transaction.

No new collector, provider requests, replay, profile write, service start/stop,
timer change or real order. Local root terminal and exact D595 pins only.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time

SHA = "3e81ad5661af2142b25aa972c9dce032a968d6f9"
TREE = "e6b6a6620fb590febae7f5abc730605d4bc60249"
ORIGIN = "https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git"
OWNER = "cia-probe"
BASE = Path("/home/cia-probe/agent")
PY = BASE / "ws-venv/bin/python"
EXEC = Path("/opt/cia-j3-research")
POST = Path("/opt/cia-post-collection")
UNIT = Path("/etc/systemd/system")
SERVICE = "cia-post-collection.service"
DROP_DIR = UNIT / (SERVICE + ".d")
DROP = DROP_DIR / "95-cia-d595-reviewed-development.conf"
LOCK_DIR = Path("/run/cia-d595-publication.lock")
OLD = {
    EXEC: ("6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec",
           "9616cc2ca12deeeb0e43df5741b87ac5fdedba81"),
    POST: ("b3878dc93a75949d9565f7f392c700fdcaaacfc3",
           "4640691eae959079d03c5d2cc7155005b85aac68"),
}
FILES = {
    EXEC / "run.sh": "189e5ba522e4c08d00802eab1c597d20a97f843afe7e4c356fd171473bb84727",
    UNIT / "cia-j3-research@.service": "76184f338e6bcf6a9053ebab5740ff00a4680d0c0c68f454cff48342a947b2af",
    UNIT / SERVICE: "61a5eb9ddf3d53624ef5a814f5fe5ffea66a6c758708d59824401032e9230b0f",
    UNIT / "cia-post-collection.timer": "9f812d01775dda0322a7584c431f289292e66aa532b1c67f972a444a4e825909",
    POST / "activated": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
}
TIMERS = ("cia-collection-supervisor.timer", "cia-post-collection.timer",
          "cia-j1-n50-ws.timer", "cia-j1-n50-ws-rotate.timer")
COMPETITORS = ("cia-collection-supervisor.service", SERVICE, "cia-j3-research@*.service",
               "cia-j3-history-*.service", "cia-j1-n50-ws.service",
               "cia-j1-n50-ws-rotate.service", "cia-j1-rest-hourly.service",
               "cia-j1-d594-reviewed-successor.service", "cia-j1-e02-reviewed-recovery.service",
               "agente-financeiro-admin-*.service")
ENV = {"PATH":"/usr/bin:/bin", "LC_ALL":"C", "HOME":"/root",
       "GIT_CONFIG_NOSYSTEM":"1", "GIT_CONFIG_GLOBAL":"/dev/null",
       "GIT_OPTIONAL_LOCKS":"0", "GIT_TERMINAL_PROMPT":"0"}
def override_for(sha):
    return ("[Service]\nExecStart=\nExecStart=" + str(PY)
            + " -I -B " + str(POST / "repo/scripts/run_j3_post_collection_d560.py")
            + " --approved-executor-sha " + sha + "\n").encode("ascii")


OVERRIDE = override_for(SHA)


def select_reviewed_pin(sha,tree):
    """Explicit local exact-release approval; staging checks the entire tree."""
    if not all(type(x) is str and re.fullmatch(r"[0-9a-f]{40}",x) for x in (sha,tree)):
        raise Denied("invalid_reviewed_pin")
    global SHA,TREE,OVERRIDE
    SHA,TREE,OVERRIDE=sha,tree,override_for(sha)


class Denied(RuntimeError):
    pass


def require(ok, reason):
    if not ok:
        raise Denied(reason)


def trusted(path, *, directory=False):
    s = path.lstat()
    require(path.resolve() == path and s.st_uid == 0 and not s.st_mode & 0o022
            and (stat.S_ISDIR(s.st_mode) if directory else
                 stat.S_ISREG(s.st_mode) and s.st_nlink == 1), "unsafe_root_path")
    return s


def exists(path):
    return path.exists() or path.is_symlink()


def digest_file(path):
    s = trusted(path)
    require(s.st_size <= 262144, "admin_file_size")
    return sha256(path.read_bytes()).hexdigest()


def fsync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def cmd(*argv, timeout=30):
    return subprocess.check_output(tuple(map(str, argv)), env=ENV, text=True,
                                   stderr=subprocess.STDOUT, timeout=timeout).strip()


def git(repo, *args, timeout=30):
    return cmd("/usr/bin/git", "-c", "core.hooksPath=/dev/null",
               "-C", repo, *args, timeout=timeout)


def prop(unit, key):
    return cmd("/usr/bin/systemctl", "show", "-P", key, unit)


def timer_clear(now, timestamps, minimum=90):
    """Check actual scheduled events, not a fixed hour/day cooldown."""
    require(type(now) in (int, float) and minimum >= 0, "clock")
    return bool(timestamps) and all(t >= now + minimum for t in timestamps)


def check_checkout(repo, sha, tree):
    trusted(repo, directory=True)
    require(git(repo, "rev-parse", "HEAD") == sha
            and git(repo, "rev-parse", "HEAD^{tree}") == tree
            and not git(repo, "status", "--porcelain"), "checkout_pin")


def check_units():
    for path, digest in FILES.items():
        require(digest_file(path) == digest, "installed_contract_changed")
    for unit, filename in (("cia-j3-research@probe.service", "cia-j3-research@.service"),
                           (SERVICE, SERVICE), ("cia-post-collection.timer", "cia-post-collection.timer")):
        require(prop(unit, "FragmentPath") == str(UNIT / filename), "unit_path_changed")
    require(not prop("cia-j3-research@probe.service", "DropInPaths")
            and not prop("cia-post-collection.timer", "DropInPaths"), "other_override")


def baseline():
    for d in (Path("/opt"), EXEC, POST, UNIT):
        trusted(d, directory=True)
    check_units()
    require(not prop(SERVICE, "DropInPaths") and not exists(DROP_DIR),
            "post_override_exists")
    for home, pins in OLD.items():
        check_checkout(home / "repo", *pins)


def idle():
    require(not cmd("/usr/bin/systemctl", "list-units", "--type=service",
                    "--state=active,activating,deactivating", "--no-legend",
                    "--plain", *COMPETITORS), "active_competitor")
    require(prop("cia-j1-rest-hourly.timer", "ActiveState") == "inactive",
            "fallback_not_retired")
    timestamps = []
    for timer in TIMERS:
        require(prop(timer, "ActiveState") == "active"
                and prop(timer, "UnitFileState") == "enabled", "timer_not_healthy")
        value = prop(timer, "NextElapseUSecRealtime")
        require(value.endswith(" UTC"), "timer_not_utc")
        timestamps.append(datetime.strptime(value, "%a %Y-%m-%d %H:%M:%S %Z")
                          .replace(tzinfo=timezone.utc).timestamp())
    require(timer_clear(time.time(), timestamps, minimum=180), "next_real_slot_too_close")


def stage_pair(stage):
    new = stage / "executor-new"
    new.mkdir()
    git(new, "init", "--quiet", "--template=")
    git(new, "remote", "add", "origin", ORIGIN)
    git(new, "fetch", "--quiet", "--depth", "1", "--no-tags", "origin", SHA, timeout=90)
    git(new, "checkout", "--quiet", "--detach", "FETCH_HEAD")
    check_checkout(new, SHA, TREE)
    for path in new.rglob("*"):
        s = path.lstat()
        require(s.st_uid == 0 and (stat.S_ISDIR(s.st_mode) or stat.S_ISREG(s.st_mode)),
                "staged_tree_unsafe")
    cmd("/bin/chmod", "-R", "a+rX,go-w", new)
    post = stage / "post-new"
    shutil.copytree(new, post, symlinks=True)
    check_checkout(post, SHA, TREE)
    return {EXEC:new, POST:post}


def history_fd():
    p = BASE / "d539-history.lock"
    uid = pwd.getpwnam(OWNER).pw_uid
    before = p.lstat()
    require(stat.S_ISREG(before.st_mode) and before.st_uid == uid
            and stat.S_IMODE(before.st_mode) == 0o600 and before.st_nlink == 1,
            "history_lock_identity")
    fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        s = os.fstat(fd)
        require((s.st_dev, s.st_ino, s.st_uid, s.st_mode, s.st_nlink) ==
                (before.st_dev, before.st_ino, before.st_uid, before.st_mode, before.st_nlink),
                "history_lock_changed")
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fd
    except BaseException:
        os.close(fd)
        raise


def owner_check():
    code = """import json,sys
sys.path.insert(0,'/opt/cia-j3-research/repo')
from scripts import run_j3_local_supervisor_d558 as r
from crypto_intelligence_agent.j3_independent_mark_d592 import read_review
from crypto_intelligence_agent.j3_reviewed_development_gaps_d595 import verified_development_gaps
from scripts.run_j3_post_collection_d560 import Local
Local(sys.argv[1]).verify_pin()
state=r.read_state()
home,plan,permit=r.bind_plan(state)
with r.owner_lock(home):
    receipt=read_review(r.STATE,state)
    proof=verified_development_gaps(home,plan)
    assert receipt and proof['gap_ledger_sha256']==receipt.ledger_sha256
    assert (proof['trade_saved'],proof['trade_expected'])==(state.coverage.trade_saved,state.coverage.trade_expected)
print(json.dumps({'status':'owner_gap_proof_pass','evidence_sha256':proof['evidence_sha256'],
                  'public_gets':0,'reserved_market_data_read':False,'orders_sent':False},sort_keys=True))
"""
    raw = cmd("/usr/sbin/runuser", "-u", OWNER, "--", PY, "-I", "-B", "-c", code, SHA,
              timeout=30)
    result = json.loads(raw)
    require(result == {"status":"owner_gap_proof_pass",
                       "evidence_sha256":"f1834cc7d800f3e3f5838a7aab6a3addac761b0186b7b6ef18f77a08e73e6c84",
                       "public_gets":0, "reserved_market_data_read":False, "orders_sent":False},
            "owner_gap_proof")
    cmd("/usr/sbin/runuser", "-u", OWNER, "--", "/bin/bash", EXEC / "run.sh", "probe",
        timeout=30)
    cmd("/usr/sbin/runuser", "-u", OWNER, "--", PY, "-I", "-B",
        POST / "repo/scripts/run_j3_post_collection_d560.py", "--help", timeout=15)
    return result


def transaction(io):
    """Rollback both checkouts and the new override on any unsuccessful publish."""
    try:
        io.swap(EXEC)
        io.swap(POST)
        proof = io.probe()
        io.override()
        io.reload_verify()
        return proof
    except BaseException:
        io.rollback()
        raise


class Local:
    def __init__(self, stage, staged):
        self.stage = stage
        self.staged = staged
        self.drop_created = False
        self.dir_created = False

    def backup(self, home):
        return self.stage / (home.name + "-old")

    def swap(self, home):
        os.rename(home / "repo", self.backup(home))
        os.rename(self.staged[home], home / "repo")
        fsync_dir(home)

    def probe(self):
        for home in OLD:
            check_checkout(home / "repo", SHA, TREE)
        return owner_check()

    def override(self):
        # All existing unit files are pinned. The only new setting is ExecStart
        # with the explicit reviewed executor SHA; the offline sandbox remains.
        require(not exists(DROP_DIR), "post_override_exists")
        DROP_DIR.mkdir(mode=0o755)
        self.dir_created = True
        fd, tmp = tempfile.mkstemp(prefix=".d595-", dir=DROP_DIR)
        try:
            with os.fdopen(fd, "wb") as f:
                f.write(OVERRIDE)
                f.flush()
                os.fchmod(f.fileno(), 0o644)
                os.fsync(f.fileno())
            os.link(tmp, DROP)
            self.drop_created = True
        finally:
            os.unlink(tmp)
        fsync_dir(DROP_DIR)

    def reload_verify(self):
        check_units()
        cmd("/usr/bin/systemd-analyze", "verify", UNIT / SERVICE)
        cmd("/usr/bin/systemctl", "daemon-reload")
        require(prop(SERVICE, "DropInPaths") == str(DROP)
                and "--approved-executor-sha " + SHA in prop(SERVICE, "ExecStart"),
                "override_not_effective")
        require(prop(SERVICE, "ActiveState") == "inactive", "post_started_during_publish")
        for timer in TIMERS:
            require(prop(timer, "ActiveState") == "active"
                    and prop(timer, "UnitFileState") == "enabled", "timer_changed")
        for home in OLD:
            check_checkout(home / "repo", SHA, TREE)
        check_units()
        fsync_dir(self.stage)

    def rollback(self):
        if self.drop_created:
            require(trusted(DROP) and DROP.read_bytes() == OVERRIDE, "rollback_override_changed")
            DROP.unlink()
        if self.dir_created:
            DROP_DIR.rmdir()
        for home in (POST, EXEC):
            old = self.backup(home)
            if exists(old):
                if exists(home / "repo"):
                    os.rename(home / "repo", self.stage / (home.name + "-rejected"))
                os.rename(old, home / "repo")
                fsync_dir(home)
        cmd("/usr/bin/systemctl", "daemon-reload")
        baseline()


def publish(host, sha, tree):
    require(os.getuid() == os.geteuid() == 0 and sys.stdin.isatty()
            and host == os.uname().nodename and (sha, tree) == (SHA, TREE),
            "local_admin_and_exact_review_required")
    os.umask(0o077)
    baseline()
    LOCK_DIR.mkdir(mode=0o700)
    stage = None
    fd = None
    try:
        stage = Path(tempfile.mkdtemp(prefix=".cia-d595-publication-", dir="/opt"))
        staged = stage_pair(stage)
        # Expensive staging happens before the original history lock. Check
        # live units/timestamps again immediately before the short transaction.
        idle()
        fd = history_fd()
        baseline()
        idle()
        proof = transaction(Local(stage, staged))
        return {"status":"D595_OFFLINE_RESEARCH_PUBLISHED", "commit":SHA, "tree":TREE,
                "backup":str(stage), "owner_proof":proof, "collector_changed":False,
                "timers_changed":False, "replay_started":False, "orders_sent":False}
    finally:
        if fd is not None:
            os.close(fd)
        LOCK_DIR.rmdir()


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-offline-research-only", action="store_true")
    p.add_argument("--expected-host", required=True)
    p.add_argument("--approved-main-sha", required=True)
    p.add_argument("--expected-tree", required=True)
    a = p.parse_args(argv)
    try:
        require(a.confirm_offline_research_only, "explicit_scope_required")
        select_reviewed_pin(a.approved_main_sha,a.expected_tree)
        def interrupted(_signum, _frame):
            raise Denied("interrupted")
        signal.signal(signal.SIGTERM, interrupted)
        signal.signal(signal.SIGINT, interrupted)
        signal.signal(signal.SIGHUP, interrupted)
        result = publish(a.expected_host, a.approved_main_sha, a.expected_tree)
        print(json.dumps(result, sort_keys=True), flush=True)
        return 0
    except Exception as exc:
        print(json.dumps({"status":"D595_PUBLICATION_NOT_CONFIRMED",
                          "reason":str(exc) if type(exc) is Denied else type(exc).__name__,
                          "orders_sent":False}, sort_keys=True), flush=True)
        return 65


if __name__ == "__main__":
    raise SystemExit(main())
