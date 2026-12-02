"""Stable, unprivileged entry point for the existing D558 collection timer.

No release is downloaded or approved here. An administrator must publish an
immutable reviewed checkout and an atomic root-controlled manifest through
the existing release gate. This program never installs or changes services.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import subprocess
import sys
import time

BASE = Path("/opt/cia-collection-supervisor")
MANIFEST = "activated/collector-release-v1.json"
ENTRY = "scripts/run_j3_local_supervisor_d558.py"
CONTRACT = "d558-local-history-supervisor-v1"
MAX_FILES = 20000
MAX_BYTES = 128 * 1024 * 1024
MAX_SECONDS = 30
HEX = re.compile(r"[0-9a-f]{40}\Z")
CHECKOUT = re.compile(r"d[0-9]{3,6}-repo\Z")


class ReleaseError(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise ReleaseError(reason)


def trusted(path, uid, directory=False):
    st = path.lstat()
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    require(expected(st.st_mode) and st.st_uid == uid
            and not st.st_mode & 0o022, "unsafe_release_path")
    return st


def read_regular(path, uid, cap):
    before = trusted(path, uid)
    require(before.st_size <= cap, "release_file_too_large")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as handle:
        st = os.fstat(handle.fileno())
        require((st.st_dev, st.st_ino, st.st_uid, st.st_mode, st.st_size)
                == (before.st_dev, before.st_ino, before.st_uid,
                    before.st_mode, before.st_size), "release_file_changed")
        data = handle.read(cap + 1)
        after = os.fstat(handle.fileno())
        require(len(data) == before.st_size
                and after.st_mtime_ns == before.st_mtime_ns
                and after.st_ctime_ns == before.st_ctime_ns, "release_file_changed")
    return data


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii") + b"\n"


def decode_manifest(raw):
    require(type(raw) is bytes and 0 < len(raw) <= 4096, "invalid_manifest_size")
    try:
        obj = json.loads(raw)
        require(type(obj) is dict and set(obj) == {
            "schema", "contract", "checkout", "commit", "tree"
        } and raw == canonical(obj), "invalid_manifest_shape")
        require(obj["schema"] == "cia-collector-release-v1"
                and obj["contract"] == CONTRACT
                and all(type(obj[k]) is str for k in ("checkout", "commit", "tree"))
                and CHECKOUT.fullmatch(obj["checkout"])
                and HEX.fullmatch(obj["commit"]) and HEX.fullmatch(obj["tree"]),
                "invalid_manifest_pin")
    except (TypeError, KeyError, UnicodeError, RecursionError, ValueError) as exc:
        raise ReleaseError("invalid_manifest") from exc
    return obj


def git(repo, *args):
    result = subprocess.run(
        ["/usr/bin/git", "-c", "safe.directory=" + str(repo),
         "-C", str(repo), *args],
        env={"PATH": "/usr/bin:/bin", "LC_ALL": "C",
             "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
             "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"},
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        check=True, timeout=10,
    )
    require(len(result.stdout) <= 4 * 1024 * 1024, "git_output_too_large")
    return result.stdout


def check_deadline(start):
    require(time.monotonic() - start <= MAX_SECONDS, "release_check_timeout")


def verify_checkout(repo, pin, uid):
    start = time.monotonic()
    trusted(repo, uid, directory=True)
    metadata = repo / ".git"
    trusted(metadata, uid, directory=True)
    require(read_regular(metadata / "HEAD", uid, 128) == (
        pin["commit"] + "\n").encode("ascii"), "not_detached_at_approved_commit")
    # Verify protected directories and metadata before allowing Git to read them.
    actual = set()
    total = 0
    count = 0
    for directory, dirs, files in os.walk(repo, followlinks=False,
                                           onerror=lambda exc: (_ for _ in ()).throw(exc)):
        check_deadline(start)
        parent = Path(directory)
        for name in dirs:
            trusted(parent / name, uid, directory=True)
        for name in files:
            path = parent / name
            st = trusted(path, uid)
            count += 1
            total += st.st_size
            require(count <= MAX_FILES and total <= MAX_BYTES,
                    "release_tree_too_large")
            rel = path.relative_to(repo).as_posix()
            if not rel.startswith(".git/"):
                actual.add(rel)
    require(git(repo, "rev-parse", "--verify", "HEAD^{commit}").strip()
            == pin["commit"].encode("ascii"), "commit_mismatch")
    require(git(repo, "rev-parse", "--verify", "HEAD^{tree}").strip()
            == pin["tree"].encode("ascii"), "tree_mismatch")
    raw = git(repo, "ls-tree", "-r", "-z", "--full-tree", pin["commit"])
    expected = set()
    for item in raw.split(b"\0"):
        if not item:
            continue
        check_deadline(start)
        meta, path = item.split(b"\t", 1)
        mode, kind, digest = meta.split(b" ")
        rel = path.decode("utf-8", "strict")
        parts = PurePosixPath(rel).parts
        require(parts and not rel.startswith("/") and ".." not in parts
                and ".git" not in parts and PurePosixPath(rel).as_posix() == rel
                and mode in (b"100644", b"100755") and kind == b"blob"
                and rel not in expected and rel in actual, "unsupported_release_tree")
        data = read_regular(repo / rel, uid, MAX_BYTES)
        blob = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
        require(blob.encode("ascii") == digest, "release_blob_mismatch")
        expected.add(rel)
    require(expected == actual and ENTRY in expected, "unexpected_or_missing_release_files")
    require(read_regular(metadata / "HEAD", uid, 128) == (
        pin["commit"] + "\n").encode("ascii"), "release_changed_during_check")
    check_deadline(start)
    return repo / ENTRY


def select_release(base, uid=0):
    trusted(base, uid, directory=True)
    trusted(base / "activated", uid, directory=True)
    pin = decode_manifest(read_regular(base / MANIFEST, uid, 4096))
    repo = base / pin["checkout"]
    return pin, verify_checkout(repo, pin, uid)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("inspect", "tick"))
    args = parser.parse_args(argv)
    try:
        require(os.getuid() == os.geteuid() != 0, "nonroot_required")
        for ancestor in reversed(BASE.parents):
            trusted(ancestor, 0, directory=True)
        pin, entry = select_release(BASE)
        # This is identity evidence, not completion of a collection batch.
        print(json.dumps({"status": "release_pin_verified",
                          "commit": pin["commit"], "tree": pin["tree"],
                          "contract": pin["contract"], "orders_sent": False},
                         sort_keys=True), flush=True)
        if args.mode == "tick":
            os.chdir(entry.parents[1])
            os.execv(sys.executable, [sys.executable, "-I", "-B", str(entry), "tick"])
        return 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "release_blocked",
                          "error_type": type(exc).__name__,
                          "reason": str(exc) if isinstance(exc, ReleaseError) else "verification_failed",
                          "public_gets": 0, "orders_sent": False}), flush=True)
        return 65


if __name__ == "__main__":
    raise SystemExit(main())
