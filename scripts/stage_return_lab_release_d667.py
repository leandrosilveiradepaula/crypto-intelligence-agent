"""Stage and verify D667 candidates as ordinary owner, without selecting them.

GitHub code fetch only. No root install, service restart, profile save,
new market work, queue writes or modification of historical results.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile

BASE = Path("/home/cia-probe/agent")
URL = "https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git"
PROFILE = BASE / "d487-profile-20261123/strategy.json"
TEST_REPO = BASE / "d666-candidate-6iqc3pgs/repo"
TEST_SHA = "8c3ad959e468cd1538c844aecb9c0a96f5059645"
CORE = {
    "crypto_intelligence_agent/j3_cross_margin_d660.py": "63b023997f0e4540105ae302ee8a11f3ddcd0b48",
    "crypto_intelligence_agent/j3_cross_benchmark_config_d660.py": "175598897148328d984c37c7e6e9a6a9cc65e329",
    "crypto_intelligence_agent/j3_cross_benchmark_queue_d660.py": "4bb049631fd85a549645062fea6f68ad4e64ee20",
    "crypto_intelligence_agent/j3_cross_followup_projection_d663.py": "9846ae281c167c90cfc917557e73539acf4a0638",
}
PANEL = {**CORE,
    "web/app/profile-lab.html": "51c8c05f0294bffc5b1e4f306a77443beb7f89d0",
    "web/app/profile-lab.js": "24708de81baa280f28141f90011c4e824dbd0048",
}
BACKUP = {"scripts/create_paper_recovery_d655.py": "e5c8587d7a9c4159731128d2f9a480145d587210"}
PINS = (
    ("panel", Path("/opt/cia-paper-product/d663-panel-repo"),
     "970f54d2cfe9e4b4449bba15b18ccf77f8d29e8e", "50d6e0166aebc632c1487b68318b8e1e579c27d6", PANEL),
    ("worker", Path("/opt/cia-cross-benchmark/d663-repo"),
     "ac2c1fb5a224e7381a1a2058afe0a711d84322d9", "79b7aa90770fa54523db95d93a7fdd84a10cf3e8", CORE),
    ("backup", Path("/opt/cia-paper-recovery-d655/d663-repo"),
     "889783a97a00f5c17f6ca92fce5bb23d4adf29d8", "4f62c4da3176b3d90defcfd8f3b14bedf30e06aa", BACKUP),
)
HISTORICAL = {
    "d660-70cbfa7a8482746c61bdd754b4c3e80f": 24,
    "d660-54cbdaacbc0879a65bf3d533545215cc": 6,
    "d660-d21a0d59c3f33144c1898cdec0357113": 6,
    "d660-8f132040f39d736f2c9eb1ab1ef7592a": 6,
    "d660-dc48c911bdb7ba71a96dc7ff7bc40fe0": 24,
    "d660-62b3226cc2a0b51068212209f02c6efa": 6,
    "d660-41e545999186cb5cfab686a734bea41c": 6,
    "d660-e168b0929d5490a8b10405eb6bbfb48b": 6,
}


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def git(path, *args, timeout=20):
    return subprocess.check_output(
        ["/usr/bin/git", "-c", "safe.directory="+str(path), "-C", str(path), *args],
        stderr=subprocess.STDOUT, timeout=timeout)


def tree_map(path):
    result = {}
    for entry in git(path, "ls-tree", "-r", "-z", "HEAD").split(b"\0"):
        if not entry:
            continue
        head, name = entry.split(b"\t", 1)
        mode, kind, oid = head.decode().split()
        require(kind == "blob", "unexpected Git object")
        result[name.decode()] = (mode, oid)
    return result


def exact_delta(before, after, blobs):
    changed = {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}
    require(changed == set(blobs) and before.keys() == after.keys()
            and all(before[k][0] == "100644" and after[k] == ("100644", v)
                    for k, v in blobs.items()), "candidate delta mismatch")


def code_blob(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()


def run_python(path, source, timeout=40):
    return subprocess.check_output([sys.executable, "-B", "-c", source],
                                   cwd=path, timeout=timeout, text=True)


def queue_snapshot(path):
    source = """
import hashlib,json
from pathlib import Path
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue
from scripts.run_j3_annual_lifecycle_d658 import digest
q=CrossBenchmarkQueue(Path(%r))
listing=q.list()
rows=[]
for d in listing["drafts"]:
    x=q.status(d["id"])
    rows.append({"id":d["id"],"completed":x["completed"],"expected":x["expected"],
                 "requested":x["run_request_sha256"] is not None,"status":x["status"],
                 "followup_pending":sum(v["followup_control"]["request"] is not None for v in x["rows"]),
                 "digest":digest(x)})
print(json.dumps({"list_digest":digest(listing),"rows":rows}))
""" % str(PROFILE)
    return json.loads(run_python(path, source, 65))


def tests(path, pattern):
    env = {**os.environ, "PYTHONPATH": str(TEST_REPO / "tests")}
    subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s",
                    str(TEST_REPO / "tests"), "-p", pattern],
                   cwd=path, env=env, check=True, timeout=45)


def verify_backup(path):
    source = """
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from scripts import create_paper_recovery_d655 as b
from scripts import run_j3_local_supervisor_d558 as s
from crypto_intelligence_agent.market_data import DataValidationError
for motor,panel,md,pd,valid in (
 (b.CONTINUITY_MOTOR,b.CONTINUITY_PANEL,"d663-motor-repo","d663-panel-repo",True),
 (b.CONTINUITY_MOTOR,b.RETURN_PANEL,"d663-motor-repo","d667-panel-repo",True),
 (b.CONTINUITY_MOTOR,"0"*40,"d663-motor-repo","d667-panel-repo",False),
 (b.CROSS_MOTOR,b.RETURN_PANEL,"d661-motor-repo","d667-panel-repo",False)):
    def command(*args):
        return str(Path("/opt/cia-paper-product")/(pd if args[-1]=="cia-paper-config-d498.service" else md)) if args[-2]=="WorkingDirectory" else "argv"
    with patch.object(s,"command",side_effect=command),patch.object(b.sup,"verify_installed_interlock",return_value=True),patch.object(b.subprocess,"run",return_value=SimpleNamespace(stdout=panel+"\\n")),patch.object(b.sup,"observed_motor_runtime",return_value=True):
        try:got=b.runtime_pair({"motor_commit":motor})
        except DataValidationError:
            if valid:raise
        else:
            if not valid or got!=(motor,panel):raise RuntimeError("unexpected runtime pair")
print("D667_BACKUP_PAIR_FIXTURES_PASS")
"""
    print(run_python(path, source), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-private-staging", action="store_true")
    p.add_argument("--reuse", type=Path)
    args = p.parse_args()
    require(args.confirm_private_staging and os.name == "posix"
            and os.getuid() == os.geteuid() != 0
            and socket.gethostname() == "srv1319424", "private staging only")
    os.umask(0o077)
    require(shutil.disk_usage(BASE).free > 3*1024**3, "disk reserve")
    require(git(TEST_REPO, "rev-parse", "HEAD").decode().strip() == TEST_SHA
            and not git(TEST_REPO, "status", "--porcelain").strip(), "frozen test source")
    profile_before = hashlib.sha256(PROFILE.read_bytes()).hexdigest()
    work = args.reuse or Path(tempfile.mkdtemp(prefix="d667-stage-", dir=BASE))
    require(work.resolve(strict=True)==work and work.parent==BASE and work.name.startswith("d667-stage-")
            and work.is_dir() and work.stat().st_uid==os.getuid() and not work.stat().st_mode&0o077,
            "private candidate stage")
    print("D667_STAGE", work, flush=True)
    trees = {}
    for name, old, old_sha, new_sha, blobs in PINS:
        require(git(old, "rev-parse", "HEAD").decode().strip() == old_sha, "installed predecessor moved")
        dest = work/name
        if args.reuse is None:
            dest.mkdir(mode=0o700)
            git(dest, "init", "--quiet")
            git(dest, "remote", "add", "origin", URL)
            git(dest, "fetch", "--quiet", "--no-tags", "--depth=1", "origin", new_sha, timeout=60)
            git(dest, "checkout", "--quiet", "--detach", "FETCH_HEAD")
        require(dest.resolve(strict=True)==dest and dest.is_dir() and dest.stat().st_uid==os.getuid()
                and not dest.stat().st_mode&0o077,"private component checkout")
        require(git(dest, "rev-parse", "HEAD").decode().strip() == new_sha
                and not git(dest, "status", "--porcelain").strip(), "candidate commit mismatch")
        exact_delta(tree_map(old), tree_map(dest), blobs)
        require(all(code_blob(dest/path) == oid for path,oid in blobs.items()), "candidate bytes mismatch")
        trees[name] = {"commit": new_sha, "tree": git(dest,"rev-parse","HEAD^{tree}").decode().strip()}
        print("D667_PIN", name, json.dumps(trees[name],sort_keys=True),flush=True)

    old = queue_snapshot(PINS[0][1])
    for name in ("panel", "worker"):
        require(queue_snapshot(work/name) == old, "historical queue projection changed")
        print("D667_QUEUE_COMPATIBILITY", name, flush=True)
    rows = {r["id"]:r for r in old["rows"]}
    require(all(k in rows and rows[k]["completed"] == rows[k]["expected"] == n
                and rows[k]["status"] == "finished_scenarios"
                for k,n in HISTORICAL.items()), "historical result missing")
    blocked = [r["id"] for r in rows.values() if (r["requested"] and r["status"]!="finished_scenarios")
               or r["followup_pending"]]
    print("D667_LEGACY_RESULTS",sum(HISTORICAL.values()),"PENDING_QUEUE",json.dumps(blocked),flush=True)

    for name in ("panel", "worker"):
        tests(work/name, "test_j3_recovery_return_d666.py")
    # The intentionally minimal panel pin does not contain the worker module.
    # Run its storage test only; the worker gets the complete dispatch suite.
    subprocess.run([sys.executable,"-B","-m","unittest",
        "test_j3_cross_benchmark_queue_d660.DraftTests.test_explicit_config_frozen_idempotent_no_active_write"],
        cwd=work/"panel",env={**os.environ,"PYTHONPATH":str(TEST_REPO/"tests")},check=True,timeout=45)
    tests(work/"worker", "test_j3_cross_benchmark_queue_d660.py")
    tests(work/"worker", "test_j3_cross_benchmark_pipeline_d660.py")
    verify_backup(work/"backup")
    require(hashlib.sha256(PROFILE.read_bytes()).hexdigest() == profile_before, "profile changed")
    print("D667_STAGE_PASS",json.dumps({"trees":trees,"historical_results":84,
          "queue_digest":old["list_digest"],"pending_queue":blocked,
          "profile_sha256":profile_before,"selected":False,"orders_sent":False},sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
