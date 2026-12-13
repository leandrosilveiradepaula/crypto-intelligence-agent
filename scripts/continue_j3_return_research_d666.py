"""Resume the two explicitly authorized D666 offline workspaces.

The candidate runtime is frozen independently of this coordinator. Run as the
ordinary owner from an audited VPS admin job, never from a public HTTP handler.
No market acquisition, service changes, PAPER writes or parallel replay.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import time

RUNTIME = "8c3ad959e468cd1538c844aecb9c0a96f5059645"
POLICY = "e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb"
BASE = Path("/home/cia-probe/agent")
HISTORY = BASE / "d528-history-20261124"
LEGACY = BASE / "d487-profile-20261123/cross-benchmarks-d660"
CONTRACTS = (
    ("net", "6ae6554047d5f69db509335691f81504c9ffd34196a4d873bac2a8ecc6b53943",
     "d660-41e545999186cb5cfab686a734bea41c"),
    ("gross", "e08de2fd4c23e4d92ac4bc12eb18ab7529d759e9b88e2c16363bd56b72994928",
     "d660-d21a0d59c3f33144c1898cdec0357113"),
)
ADMIN = re.compile(r"agente-financeiro-admin-[a-f0-9]{32}[.]service\Z")
META = ("hourly_sha256", "trade_sha256", "mark_sha256", "btc_sha256", "fine_bars",
        "mark_bars", "corroborated_hours", "eligible_hours", "mark_query_complete",
        "funding_sha256", "funding_query_complete", "bars", "signals")


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def own_admin_unit(cgroup):
    names = {part for line in cgroup.splitlines() for part in line.split("/")
             if ADMIN.fullmatch(part)}
    require(len(names) == 1, "one audited admin unit required")
    return names.pop()


def other_admin_units(raw, own):
    """Remove only the current proven systemd unit, not competing jobs."""
    rows = raw.splitlines()
    matched = [line for line in rows if line.split() and line.split()[0] == own]
    require(len(matched) == 1, "own audited unit not uniquely active")
    return "\n".join(line for line in rows if line not in matched)


def system_read(own, *args):
    raw = subprocess.check_output(
        ["/usr/bin/systemctl", *args],
        env={**os.environ, "LC_ALL": "C", "TZ": "UTC", "SYSTEMD_COLORS": "0"},
        text=True, timeout=5).strip()
    if args[0] == "list-units":
        return other_admin_units(raw, own)
    return raw


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--workspace", type=Path, required=True)
    p.add_argument("--confirm-d666-offline-resume", action="store_true")
    a = p.parse_args(argv)
    require(a.confirm_d666_offline_resume and os.name == "posix"
            and os.getuid() == os.geteuid() != 0, "explicit non-root consent")
    os.umask(0o077)
    repo = a.repo.resolve(strict=True)
    work = a.workspace.resolve(strict=True)
    require(repo == a.repo and work == a.workspace and repo.name == "repo"
            and work == repo.parent / "research-d666"
            and repo.parent.parent == BASE
            and re.fullmatch(r"d666-candidate-[a-z0-9]+", repo.parent.name),
            "exact private D666 workspace")
    os.chdir(repo)
    sys.path.insert(0, str(repo))
    from scripts.run_j3_cross_benchmark_worker_d661 import collection_budget
    from scripts.run_j3_cross_benchmark_d660 import file_digest, scenario_name, validate_stage
    from scripts.run_j3_annual_lifecycle_d658 import read, publish, digest
    from scripts.run_j3_long_history_d528 import owner_lock
    from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig
    from crypto_intelligence_agent.j3_cross_margin_d660 import ORDERS
    from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory

    _private_directory(work)
    require(subprocess.check_output(["/usr/bin/git", "rev-parse", "HEAD"], text=True).strip() == RUNTIME
            and not subprocess.check_output(["/usr/bin/git", "status", "--porcelain"], text=True).strip(),
            "immutable candidate code")
    own = own_admin_unit(Path("/proc/self/cgroup").read_text())
    def budget():
        if system_read(own, "show", "-p", "ActiveState", "--value",
                       "cia-cross-benchmark-d661.service") != "inactive":
            return 0
        # Reuse every production timer/stale-collection guard. Only our
        # own verified admin unit is removed from the competing-unit check.
        return collection_budget(720, read=lambda *args: system_read(own, *args))
    first = budget()
    if not first:
        print("D666_DEFERRED_PROTECTED_WINDOW", flush=True)
        return 0
    deadline = time.monotonic() + first - 25

    def paired(root, oldid):
        c, ch = read(root / "contract.json")
        m, mh = read(root / "observations.json")
        old = _private_directory(LEGACY / oldid)
        oc, oh = read(old / "contract.json")
        om, omh = read(old / "observations.json")
        require(c["code_sha"] == RUNTIME and c["profile_revision"] == POLICY
                and m["contract_sha256"] == ch and om["contract_sha256"] == oh
                and c["plan"] == oc["plan"] and c["start_ms"] == oc["start_ms"]
                and c["end_ms"] == oc["end_ms"] and c["members"] == oc["members"]
                and set(m["symbols"]) == set(om["symbols"]) == set(c["members"])
                and len(m["symbols"]) == 49, "paired source identity")
        subset = lambda x: {symbol: {k: meta[k] for k in META}
                            for symbol, meta in x["symbols"].items()}
        require(subset(m) == subset(om), "paired market metadata")
        receipt = {"schema": "d666-paired-source-proof-v1", "contract_sha256": ch,
                   "manifest_sha256": mh, "historical_manifest_sha256": omh,
                   "common_metadata_sha256": digest(subset(m)),
                   "code_sha": RUNTIME, "orders_sent": False}
        out = root / "paired-source-proof.json"
        if out.exists() or out.is_symlink():
            saved, _ = read(out)
            require(saved == receipt, "paired source receipt changed")
            return
        for symbol, meta in m["symbols"].items():
            stage = root / "observations" / (symbol + ".sqlite")
            prior = old / "observations" / (symbol + ".sqlite")
            require(validate_stage(stage, ch, symbol) == meta
                    and file_digest(prior) == om["symbols"][symbol]["sqlite_sha256"],
                    "stage hash or integrity")
            with sqlite3.connect(stage.as_uri()+"?mode=ro&immutable=1", uri=True) as db, \
                    sqlite3.connect(prior.as_uri()+"?mode=ro&immutable=1", uri=True) as before:
                sql = "SELECT strategy,at,side,regime FROM signals ORDER BY strategy,at"
                require(db.execute(sql).fetchall() == before.execute(sql).fetchall(),
                        "paired signal mismatch")
        print("D666_PAIRED", root.name, publish(out, receipt), flush=True)

    def completed(root, cfg):
        expected = [root/"scenarios"/scenario_name(n, stop, order)/"summary.json"
                    for n in cfg.strategies for stop in cfg.stops for order in ORDERS]
        return sum(x.is_file() and not x.is_symlink() for x in expected), len(expected)

    def run_slice(root, action):
        remaining = min(int(deadline - time.monotonic()) - 25, budget() - 25, 600)
        if remaining < 180:
            return False
        print("D666_SLICE", root.name, action, remaining, flush=True)
        subprocess.run([sys.executable, "-B", "-m", "scripts.run_j3_cross_benchmark_d660",
                        action, "--config", str(root/"config.json"), "--directory", str(HISTORY),
                        "--policy-file", str(root/"policy.json"), "--workspace", str(root),
                        "--expected-profile-revision", POLICY, "--budget-seconds", str(remaining),
                        "--confirm-market-benchmark"], cwd=repo, check=True, timeout=remaining+15)
        return True

    with owner_lock(work):
        for mode, config_sha, oldid in CONTRACTS:
            root = _private_directory(work / ("d660-d666-" + mode))
            raw = (root/"config.json").read_bytes()
            require(sha256(raw).hexdigest() == config_sha
                    and sha256((root/"policy.json").read_bytes()).hexdigest() == POLICY,
                    "frozen D666 configuration")
            cfg = BenchmarkConfig.parse(raw)
            require(cfg.describe()["scenario_count"] == 6 and cfg.terms.capital_nonbinding,
                    "six capital-independent scenarios")
            done, expected = completed(root, cfg)
            if done == expected:
                print("D666_ALREADY_FINISHED", mode, done, flush=True)
                continue
            if not (root/"observations.json").is_file():
                if not run_slice(root, "prepare"):
                    break
            if not (root/"observations.json").is_file():
                break
            paired(root, oldid)
            if not run_slice(root, "replay"):
                break
            done, expected = completed(root, cfg)
            print("D666_PROGRESS", mode, done, expected, flush=True)
            if done != expected:
                break
    print("D666_BOUNDED_RESUME_FINISHED", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
