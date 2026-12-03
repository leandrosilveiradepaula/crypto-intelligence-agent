"""D560: offline annual development, freeze, and explicitly registered reserves.

Uses the installed, reviewed D555 executor and the existing D539 lock.
A separate external digest registration is required before either reserve.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
import re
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
from scripts.run_j3_local_supervisor_d558 import read_state, history_lease, BASE, HISTORY, STATE
from scripts.run_j3_long_history_d528 import owner_lock
from crypto_intelligence_agent.j3_independent_mark_d592 import read_review
from crypto_intelligence_agent.j3_reviewed_development_gaps_d595 import (
    evidence_applies, verified_development_gaps, reviewed_preflight_from_disk, READY,
)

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
REGISTRATION = "d560-external-registration.json"
RESERVED_DONE = "d560-reserved-receipt.json"
RESERVED_FAILURE = "d560-reserved-failure.json"
PARTS = ("validation", "holdout")


def require(condition):
    if not condition:
        raise DataValidationError("D560 post-collection contract mismatch")


def acquisition_eligible(io, state):
    if state.mode == "complete":
        require(state.dataset is None and state.coverage.mark_gaps == 0
                and state.reason == "annual_acquisition_complete")
        return True
    # D592 keeps the old complete predicate truthful. Only its exact terminal
    # after exhausting mark may enter the reviewed D595 path. No generic halt.
    if (state.mode == "halted" and state.reason == "preflight_incomplete"
            and state.dataset == "trade-5m" and not state.block_rest
            and state.coverage.mark_gaps == 0
            and state.coverage.mark_saved == state.coverage.mark_expected):
        return io.reviewed_history_ready(state)
    # D589 leaves entire partial pages out of canonical counts. At the
    # exact no-progress terminal, an offline proof may establish that the
    # annual mark interval is complete even though 390d archival coverage
    # is not. Rate-limit/error halts and actual annual gaps are never waived.
    if (state.mode=="halted" and state.reason=="no_progress"
            and state.dataset=="trade-5m" and not state.block_rest
            and state.coverage.mark_gaps==0
            and state.coverage.mark_saved<state.coverage.mark_expected):
        return io.reviewed_history_ready(state,allow_preperiod=True)
    return False


def orchestrate(io):
    """Adapter boundary: no second acquisition or reserved replay is possible."""
    state = io.state()
    try:
        eligible = acquisition_eligible(io, state)
    except BlockingIOError:
        return {"status": "deferred_history_lock_busy"}
    if not eligible:
        return {"status": "waiting_for_history", "acquisition_mode": state.mode}
    io.verify_pin()
    if io.exists(DONE):
        if io.exists(REGISTRATION):
            return io.run_registered(state)
        return {"status": "frozen_receipt_exists_register_digest_externally"}
    if io.exists(FAILURE):
        return {"status": "stopped_evidence_requires_review"}
    if not io.exists(FINE):
        if io.exists(REPLAY_CLAIM) or io.exists(FREEZE_CLAIM) or io.exists(CONTRACT):
            return {"status": "stopped_incomplete_claim_requires_review"}
        try:
            io.verify_hourly(state.plan_sha256)
        except (DataValidationError, OSError, ValueError, TypeError, KeyError,
                ArithmeticError, RecursionError, MemoryError) as exc:
            io.publish(FAILURE, {"plan_sha256": state.plan_sha256,
                                 "stage": "hourly", "error_type": type(exc).__name__})
            return {"status": "stopped_hourly_contract_requires_review"}
        code = io.task("preflight-annual-5m")
        if code == 75:
            return {"status": "deferred_history_lock_busy"}
        if code != 0:
            io.publish(FAILURE, {"plan_sha256": state.plan_sha256, "exit_code": code})
            return {"status": "stopped_preflight_requires_review"}
        io.publish(REPLAY_CLAIM, {"plan_sha256": state.plan_sha256,
                                  "executor_sha": getattr(io, "pin", PIN)})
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


def registration_record(digest, comment_id):
    require(type(digest) is str and re.fullmatch(r"[0-9a-f]{64}", digest)
            and type(comment_id) is int and 0 < comment_id < 10**16)
    return {"contract_sha256": digest, "github_issue": 4,
            "github_comment_id": comment_id,
            "external_registration_attested_by_operator": True}


def execute_reserved(io, digest, comment_id):
    """No ranking or PnL gate. D549 owns the per-partition durable claims.

    Called only under the existing D539 cross-executor lease. The external
    GitHub receipt is an explicit operator attestation, not verified online.
    """
    registration = registration_record(digest, comment_id)
    require(io.read_record(REGISTRATION) == registration)
    if io.exists(RESERVED_DONE):
        receipt = io.read_record(RESERVED_DONE)
        require(receipt["contract_sha256"] == digest
                and receipt["github_comment_id"] == comment_id
                and receipt["status"] == "reserved_conditional_reports_completed"
                and set(receipt["partitions"]) == set(PARTS))
        return {**receipt, "reserved_market_data_read": False}
    if io.exists(RESERVED_FAILURE):
        return {"status": "stopped_reserved_requires_review"}
    evidence = {}
    started = False
    for part in PARTS:
        prior = io.reserved_report(part, digest)
        if prior == "interrupted":
            return {"status": "stopped_reserved_claim_preserved", "partition": part}
        if prior is None:
            started = True
            try:
                code = io.reserved(part, digest)
            except (OSError, subprocess.SubprocessError, RuntimeError) as exc:
                io.publish(RESERVED_FAILURE, {"contract_sha256": digest,
                           "partition": part, "error_type": type(exc).__name__})
                return {"status": "stopped_reserved_requires_review", "partition": part,
                        "reserved_market_data_read": "unknown"}
            if code != 0:
                io.publish(RESERVED_FAILURE, {"contract_sha256": digest,
                           "partition": part, "exit_code": code})
                return {"status": "stopped_reserved_requires_review",
                        "partition": part, "exit_code": code,
                        "reserved_market_data_read": "unknown"}
            prior = io.reserved_report(part, digest)
            require(type(prior) is dict)
        require(type(prior) is dict and prior["scenario_count"] == 96)
        evidence[part] = prior
    receipt = {"status": "reserved_conditional_reports_completed",
               "contract_sha256": digest, "github_comment_id": comment_id,
               "partitions": evidence, "scenario_count": 192,
               "out_of_sample_results_validated": False,
               "independent_data_access_attested": False}
    io.publish(RESERVED_DONE, receipt)
    return {**receipt, "reserved_market_data_read": started}


class Local:
    def __init__(self, approved_executor_sha=None):
        # Only a separately reviewed local systemd configuration may opt in to
        # the new executor. The legacy installation stays on its exact PIN.
        self.pin = PIN if approved_executor_sha is None else approved_executor_sha
        require(type(self.pin) is str and re.fullmatch(r"[0-9a-f]{40}", self.pin))
        self.reviewed_proof = None
        self.reviewed_mark = None

    def reviewed_history_ready(self, state, *, allow_preperiod=False):
        if self.pin == PIN:
            return False
        self.verify_pin()
        with history_lease():
            require(read_state() == state)
            home = _private_directory(HISTORY)
            with owner_lock(home):
                plan = load_plan(home)
                require(plan.digest == state.plan_sha256 and evidence_applies(plan))
                review = read_review(STATE, state)
                require(review is not None)
                proof = verified_development_gaps(home, plan)
                require((proof["trade_saved"], proof["trade_expected"], proof["gap_ledger_sha256"],
                         proof["reviewed_development_missing_rows"]) ==
                        (state.coverage.trade_saved, state.coverage.trade_expected,
                         review.ledger_sha256, review.missing))
                if allow_preperiod:
                    readiness=reviewed_preflight_from_disk(home,plan,lambda:0)
                    if (readiness["status"]!=READY or
                            readiness.get("reviewed_preperiod_mark_evidence") is None):
                        return False
                    require(readiness["reviewed_trade_gap_evidence"]==proof
                            and readiness["mark_saved"]==state.coverage.mark_saved
                            and readiness["mark_expected_390d"]==state.coverage.mark_expected)
                    self.reviewed_mark=readiness["reviewed_preperiod_mark_evidence"]
                self.reviewed_proof = proof
        return True

    def verify_development_review(self, report):
        if self.reviewed_proof is not None:
            require(report.get("reviewed_trade_gap_evidence") == self.reviewed_proof
                    and report.get("reviewed_preperiod_mark_evidence")==self.reviewed_mark)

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
                                        timeout=10).strip() == self.pin)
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

    def read_record(self, name):
        raw = read_private(self.home, name, MAX_CONTRACT_BYTES)
        value = decode_json(raw, MAX_CONTRACT_BYTES)
        require(type(value) is dict and raw == json.dumps(
            value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii"))
        return value

    def verified_frozen(self, state):
        receipt = self.read_record(DONE)
        if self.reviewed_proof is not None:
            self.verify_development_review(decode_json(
                read_private(self.home, FINE, MAX_REPORT_BYTES), MAX_REPORT_BYTES))
        require(receipt["status"] == "frozen_register_digest_before_validation"
                and receipt["plan_sha256"] == state.plan_sha256
                and receipt["scenario_count"] == 240
                and sha256(read_private(self.home, FINE, MAX_REPORT_BYTES)).hexdigest()
                    == receipt["five_minute_report_sha256"]
                and self.contract_digest(receipt) == receipt["contract_sha256"])
        return receipt

    def register(self, digest, comment_id):
        state = self.state()
        require(acquisition_eligible(self, state) and not self.exists(FAILURE))
        self.verify_pin()
        with history_lease():
            receipt = self.verified_frozen(state)
            record = registration_record(digest, comment_id)
            require(receipt["contract_sha256"] == digest)
            if self.exists(REGISTRATION):
                require(self.read_record(REGISTRATION) == record)
                return {"status": "external_registration_already_recorded", **record}
            require(not any(self.exists("d549-" + part + suffix)
                            for part in PARTS for suffix in ("-claim.json", ".json")))
            self.publish(REGISTRATION, record)
            return {"status": "external_registration_recorded", **record}

    def reserved_report(self, part, digest):
        require(part in PARTS)
        claim = "d549-" + part + "-claim.json"
        name = "d549-" + part + ".json"
        if not self.exists(claim):
            require(not self.exists(name))
            return None
        require(self.read_record(claim) == {"partition": part, "contract_sha256": digest})
        if not self.exists(name):
            return "interrupted"
        raw = read_private(self.home, name, MAX_REPORT_BYTES)
        report = decode_json(raw, MAX_REPORT_BYTES)
        summary = summarize_financial_replay(report)
        require(summary["partition"] == part
                and summary["financial_validation_contract_sha256"] == digest
                and summary["scenario_count"] == 96)
        return {"report_sha256": sha256(raw).hexdigest(),
                "scenario_count": summary["scenario_count"],
                "fully_matched_scenario_count": summary["fully_matched_scenario_count"]}

    def run_registered(self, state):
        try:
            with history_lease():
                record = self.read_record(REGISTRATION)
                digest, comment_id = record["contract_sha256"], record["github_comment_id"]
                require(record == registration_record(digest, comment_id))
                if not self.exists(RESERVED_DONE) and not self.exists(RESERVED_FAILURE):
                    require(self.verified_frozen(state)["contract_sha256"] == digest)
                return execute_reserved(self, digest, comment_id)
        except BlockingIOError:
            return {"status": "deferred_history_lock_busy"}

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
        fine = read_private(self.home, FINE, MAX_REPORT_BYTES)
        if self.reviewed_proof is not None:
            self.verify_development_review(decode_json(fine, MAX_REPORT_BYTES))
        result = compare_annual_reports(self.hourly(), fine)
        require(result["plan_sha256"] == plan_digest and result["scenario_count"] == 240)
        return {k: result[k] for k in ("plan_sha256", "hourly_report_sha256",
                                      "five_minute_report_sha256", "scenario_count")}

    def d549(self, action, digest=None):
        require(action in ("freeze", *PARTS))
        args = [str(PY), "-B", "-m", "scripts.run_j3_frozen_validation_d549",
                "--action", action, "--directory", str(HISTORY),
                "--report-directory", str(REPORTS), "--policy-file", str(POLICY),
                "--confirm-reserved-protocol"]
        if action != "freeze":
            require(type(digest) is str and re.fullmatch(r"[0-9a-f]{64}", digest))
            args += ["--expected-contract-sha256", digest]
        else:
            require(digest is None)
        return subprocess.run(args, cwd=EXECUTOR / "repo", check=False).returncode

    def freeze(self):
        # Same engine and same outer lease as the historic executor.
        try:
            with history_lease():
                return self.d549("freeze")
        except BlockingIOError:
            return 75

    def reserved(self, part, digest):
        require(part in PARTS)
        return self.d549(part, digest)

    def contract_digest(self, evidence):
        raw = read_private(self.home, CONTRACT, MAX_CONTRACT_BYTES)
        digest = sha256(raw).hexdigest()
        c = validate_contract(raw, digest)
        require(c["source_report_sha256"] == evidence["five_minute_report_sha256"]
                and c["plan_sha256"] == evidence["plan_sha256"])
        return digest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--register-contract-sha256")
    parser.add_argument("--registered-github-comment-id", type=int)
    parser.add_argument("--confirm-external-registration", action="store_true")
    parser.add_argument("--approved-executor-sha", help="Separately reviewed local executor publication")
    args = parser.parse_args(argv)
    os.umask(0o077)
    try:
        require(os.getuid() == os.geteuid() != 0)
        local = Local(args.approved_executor_sha)
        if (args.register_contract_sha256 is not None or
                args.registered_github_comment_id is not None or
                args.confirm_external_registration):
            require(args.confirm_external_registration)
            result = local.register(args.register_contract_sha256,
                                    args.registered_github_comment_id)
        else:
            result = orchestrate(local)
        code = 1 if result["status"].startswith("stopped") else 0
    except (DataValidationError, OSError, ValueError, TypeError, KeyError,
            ArithmeticError, RuntimeError, subprocess.SubprocessError, MemoryError) as exc:
        result = {"status": "stopped_requires_review", "error_type": type(exc).__name__,
                  "reserved_market_data_read": "unknown"}
        code = 1
    print(json.dumps({"kind": "d560_post_collection", "public_gets": 0,
                      "orders_sent": False, "reserved_market_data_read": False,
                      "winner_selected": False, "profile_modified": False, **result},
                     sort_keys=True), flush=True)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
