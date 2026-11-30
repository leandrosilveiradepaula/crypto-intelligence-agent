"""D560: offline annual development replay, then freeze (never open reserves).

Uses the installed, reviewed D555 executor and the existing D539 lock.
An external registration of the D549 digest is still required before validation.
"""
from __future__ import annotations

from hashlib import sha256
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from crypto_intelligence_agent.j3_frozen_validation_d549 import (
    MAX_CONTRACT_BYTES, MAX_REPORT_BYTES, validate_contract, decode_json,
)
from crypto_intelligence_agent.j3_resolution_comparison_d550 import compare_annual_reports
from crypto_intelligence_agent.j3_financial_evidence_d542 import summarize_financial_replay
from crypto_intelligence_agent.j3_long_history_d528 import load_plan
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from scripts.run_j3_frozen_validation_d549 import publish_once, read_private
from scripts.run_j3_local_supervisor_d558 import read_state, BASE, HISTORY

EXECUTOR = Path("/opt/cia-j3-research")
PIN = "6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec"
RUNNER_SHA = "189e5ba522e4c08d00802eab1c597d20a97f843afe7e4c356fd171473bb84727"
REPORTS = BASE / "d541-research-results"
POLICY = BASE / "d487-profile-20261123/strategy.json"
PY = BASE / "ws-venv/bin/python"
FINE = "annual5m-d547.json"
CONTRACT = "d549-contract.json"
REPLAY_CLAIM = "d560-development-claim.json"
FREEZE_CLAIM = "d560-freeze-claim.json"
FAILURE = "d560-preflight-failure.json"
DONE = "d560-frozen-receipt.json"


def require(condition):
    if not condition:
        raise DataValidationError("D560 post-collection contract mismatch")


def orchestrate(io):
    """Adapter boundary: no second acquisition or reserved replay is possible."""
    state = io.state()
    if state.mode != "complete":
        return {"status": "waiting_for_history", "acquisition_mode": state.mode}
    require(state.dataset is None and state.coverage.mark_gaps == 0
            and state.reason == "annual_acquisition_complete")
    io.verify_pin()
    if io.exists(DONE):
        return {"status": "frozen_receipt_exists_register_digest_externally"}
    if io.exists(FAILURE):
        return {"status": "stopped_evidence_requires_review"}
    if not io.exists(FINE):
        if io.exists(REPLAY_CLAIM) or io.exists(FREEZE_CLAIM) or io.exists(CONTRACT):
            return {"status": "stopped_incomplete_claim_requires_review"}
        io.verify_hourly(state.plan_sha256)
        code = io.task("preflight-annual-5m")
        if code == 75:
            return {"status": "deferred_history_lock_busy"}
        if code != 0:
            io.publish(FAILURE, {"plan_sha256": state.plan_sha256, "exit_code": code})
            return {"status": "stopped_preflight_requires_review"}
        io.publish(REPLAY_CLAIM, {"plan_sha256": state.plan_sha256, "executor_sha": PIN})
        # Existing D547 task reacquires the history lock, repeats offline
        # readiness and publishes only a validated new report, never replaces.
        code = io.task("replay-annual-5m")
        if code != 0 or not io.exists(FINE):
            return {"status": "stopped_development_claim_preserved", "exit_code": code}
    if not io.exists(CONTRACT) and io.exists(FREEZE_CLAIM):
        return {"status": "stopped_freeze_claim_preserved"}
    # The comparison validates both reports and the complete same-config grid.
    # It is not a paired effect or a reason to pick a winning strategy.
    try:
        evidence = io.compare(state.plan_sha256)
    except (DataValidationError, OSError, ValueError, TypeError, KeyError,
            ArithmeticError, RecursionError, MemoryError) as exc:
        io.publish(FAILURE, {"plan_sha256": state.plan_sha256,
                             "stage": "comparison", "error_type": type(exc).__name__})
        return {"status": "stopped_comparison_requires_review"}
    if not io.exists(CONTRACT):
        if io.exists(FREEZE_CLAIM):
            return {"status": "stopped_freeze_claim_preserved"}
        io.publish(FREEZE_CLAIM, evidence)
        code = io.freeze()
        if code != 0 or not io.exists(CONTRACT):
            return {"status": "stopped_freeze_claim_preserved", "exit_code": code}
    contract_digest = io.contract_digest(evidence)
    receipt = {**evidence, "contract_sha256": contract_digest,
               "status": "frozen_register_digest_before_validation"}
    io.publish(DONE, receipt)
    return receipt


class Local:
    def state(self):
        return read_state()

    def verify_pin(self):
        for path in (EXECUTOR, EXECUTOR / "repo", EXECUTOR / "run.sh"):
            info = path.lstat()
            require(info.st_uid == 0 and not stat.S_ISLNK(info.st_mode)
                    and not info.st_mode & 0o022)
        require(sha256((EXECUTOR / "run.sh").read_bytes()).hexdigest() == RUNNER_SHA)
        git = ["/usr/bin/git", "-c", "safe.directory=" + str(EXECUTOR / "repo"),
               "-C", str(EXECUTOR / "repo")]
        require(subprocess.check_output(git + ["rev-parse", "HEAD"], text=True,
                                        timeout=10).strip() == PIN)
        require(not subprocess.check_output(
            git + ["--no-optional-locks", "status", "--porcelain", "--untracked-files=no"],
            text=True, timeout=30).strip())

    def exists(self, name):
        p = self.home / name
        return p.exists() or p.is_symlink()

    @property
    def home(self):
        return _private_directory(REPORTS)

    def publish(self, name, data):
        publish_once(self.home, name, json.dumps(
            data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii"))

    def hourly(self):
        import re
        names = [p.name for p in self.home.iterdir()
                 if re.fullmatch(r"annual-[0-9]{8}T[0-9]{6}-[0-9]{1,12}\.json", p.name)]
        require(len(names) == 1)
        return read_private(self.home, names[0], MAX_REPORT_BYTES)

    def verify_hourly(self, plan_digest):
        report = decode_json(self.hourly(), MAX_REPORT_BYTES)
        require(load_plan(_private_directory(HISTORY)).digest == plan_digest)
        summary = summarize_financial_replay(report)
        require(summary["scenario_count"] == 240)
        for key, name in (("matrix_sha256", "d530_entry_controls_matrix.json"),
                          ("entry_experiments_sha256", "d532_squeeze_optimization.json"),
                          ("exit_experiments_sha256", "d533_runner_experiments.json")):
            require(sha256((EXECUTOR / "repo/docs/examples" / name).read_bytes()).hexdigest()
                    == report["manifest"][key])
        require(report.get("partition") == "development"
                and report.get("resolution") == "1h"
                and report.get("scenario_count") == 240
                and report["manifest"]["plan_sha256"] == plan_digest
                and report["profile_revision"] == snapshot(POLICY)["revision"])

    def task(self, name):
        require(name in ("preflight-annual-5m", "replay-annual-5m"))
        return subprocess.run(["/bin/bash", str(EXECUTOR / "run.sh"), name],
                              cwd=EXECUTOR / "repo", check=False).returncode

    def compare(self, plan_digest):
        result = compare_annual_reports(
            self.hourly(), read_private(self.home, FINE, MAX_REPORT_BYTES))
        require(result["plan_sha256"] == plan_digest and result["scenario_count"] == 240)
        return {k: result[k] for k in ("plan_sha256", "hourly_report_sha256",
                                      "five_minute_report_sha256", "scenario_count")}

    def freeze(self):
        # Run D549 from the SAME installed engine used for development.
        # Its owner lock, private files, config checks and publish-once remain.
        return subprocess.run([str(PY), "-B", "-m", "scripts.run_j3_frozen_validation_d549",
                               "--action", "freeze", "--directory", str(HISTORY),
                               "--report-directory", str(REPORTS), "--policy-file", str(POLICY),
                               "--confirm-reserved-protocol"],
                              cwd=EXECUTOR / "repo", check=False).returncode

    def contract_digest(self, evidence):
        raw = read_private(self.home, CONTRACT, MAX_CONTRACT_BYTES)
        digest = sha256(raw).hexdigest()
        c = validate_contract(raw, digest)
        require(c["source_report_sha256"] == evidence["five_minute_report_sha256"]
                and c["plan_sha256"] == evidence["plan_sha256"])
        return digest


def main():
    os.umask(0o077)
    try:
        require(os.getuid() == os.geteuid() != 0)
        # Only one D560 process can own the scheduler's service. File publication
        # is exclusive even if an operator erroneously invokes it concurrently.
        result = orchestrate(Local())
        code = 1 if result["status"].startswith("stopped") else 0
    except (DataValidationError, OSError, ValueError, TypeError, KeyError,
            ArithmeticError, RuntimeError, subprocess.SubprocessError, MemoryError) as exc:
        result = {"status": "stopped_requires_review", "error_type": type(exc).__name__}
        code = 1
    print(json.dumps({"kind": "d560_post_collection", "public_gets": 0,
                      "orders_sent": False, "reserved_market_data_read": False,
                      "winner_selected": False, "profile_modified": False, **result},
                     sort_keys=True), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
