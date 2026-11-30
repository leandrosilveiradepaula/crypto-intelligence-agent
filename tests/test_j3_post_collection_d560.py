"""D560 unit tests: no provider, private file, replay engine or service needed."""
from types import SimpleNamespace
import unittest
from pathlib import Path

from scripts.run_j3_post_collection_d560 import (
    orchestrate, execute_reserved, registration_record, FINE, CONTRACT,
    REPLAY_CLAIM, FREEZE_CLAIM, FAILURE, DONE, REGISTRATION, RESERVED_DONE,
    RESERVED_FAILURE,
)


class Fake:
    def __init__(self, mode="complete"):
        self.s = SimpleNamespace(mode=mode, dataset=None,
            reason="annual_acquisition_complete", plan_sha256="a"*64,
            coverage=SimpleNamespace(mark_gaps=0))
        self.files = {}
        self.calls = []
        self.codes = {}
    def state(self):
        return self.s
    def verify_pin(self):
        self.calls.append("pin")
    def exists(self, name):
        return name in self.files
    def publish(self, name, data):
        assert name not in self.files
        self.files[name] = data
        self.calls.append(name)
    def verify_hourly(self, digest):
        self.calls.append("hourly")
    def task(self, name):
        self.calls.append(name)
        code = self.codes.get(name, 0)
        if name == "replay-annual-5m":
            assert REPLAY_CLAIM in self.files
            if not code:
                self.files[FINE] = {}
        return code
    def compare(self, digest):
        self.calls.append("compare")
        return {"plan_sha256": digest, "five_minute_report_sha256": "b"*64,
                "hourly_report_sha256": "c"*64, "scenario_count": 240}
    def freeze(self):
        self.calls.append("freeze")
        assert FREEZE_CLAIM in self.files
        code = self.codes.get("freeze", 0)
        if not code:
            self.files[CONTRACT] = {}
        return code
    def contract_digest(self, evidence):
        return "d"*64
    def read_record(self, name):
        return self.files[name]
    def run_registered(self, state):
        record = self.files[REGISTRATION]
        return execute_reserved(self, record["contract_sha256"], record["github_comment_id"])
    def reserved_report(self, part, digest):
        return self.files.get("reserved-" + part)
    def reserved(self, part, digest):
        self.calls.append(part)
        code = self.codes.get(part, 0)
        self.files["reserved-" + part] = ("interrupted" if code else
            {"report_sha256": "e"*64, "scenario_count": 96,
             "fully_matched_scenario_count": 0})
        return code


class PostCollectionTests(unittest.TestCase):
    def test_waiting_does_not_touch_reports(self):
        for mode in ("ready", "inflight", "halted"):
            io = Fake(mode)
            self.assertEqual(orchestrate(io)["status"], "waiting_for_history")
            self.assertEqual(io.calls, [])
            self.assertEqual(io.files, {})

    def test_development_then_freeze_never_reserved(self):
        io = Fake()
        out = orchestrate(io)
        self.assertEqual(out["contract_sha256"], "d"*64)
        self.assertEqual(io.calls, ["pin", "hourly", "preflight-annual-5m",
            REPLAY_CLAIM, "replay-annual-5m", "compare", FREEZE_CLAIM, "freeze", DONE])
        self.assertEqual(orchestrate(io)["status"],
                         "frozen_receipt_exists_register_digest_externally")
        self.assertEqual(io.calls.count("replay-annual-5m"), 1)
        self.assertEqual(io.calls.count("freeze"), 1)

    def test_busy_preflight_can_defer_without_claim(self):
        io = Fake()
        io.codes["preflight-annual-5m"] = 75
        self.assertEqual(orchestrate(io)["status"], "deferred_history_lock_busy")
        self.assertEqual(io.files, {})

    def test_preflight_failure_latches(self):
        io = Fake()
        io.codes["preflight-annual-5m"] = 2
        self.assertIn("stopped", orchestrate(io)["status"])
        self.assertIn(FAILURE, io.files)
        orchestrate(io)
        self.assertEqual(io.calls.count("preflight-annual-5m"), 1)

    def test_replay_failure_cannot_repeat_or_freeze(self):
        io = Fake()
        io.codes["replay-annual-5m"] = 1
        self.assertIn("stopped", orchestrate(io)["status"])
        self.assertIn(REPLAY_CLAIM, io.files)
        self.assertIn("stopped", orchestrate(io)["status"])
        self.assertEqual(io.calls.count("replay-annual-5m"), 1)
        self.assertNotIn("freeze", io.calls)

    def test_existing_report_is_not_replayed(self):
        io = Fake()
        io.files[FINE] = {}
        orchestrate(io)
        self.assertNotIn("replay-annual-5m", io.calls)
        self.assertIn(CONTRACT, io.files)

    def test_freeze_failure_does_not_retry(self):
        io = Fake()
        io.codes["freeze"] = 1
        self.assertIn("stopped", orchestrate(io)["status"])
        self.assertIn(FREEZE_CLAIM, io.files)
        self.assertIn("stopped", orchestrate(io)["status"])
        self.assertEqual(io.calls.count("freeze"), 1)

    def test_failed_comparison_latches_no_reserved_actions(self):
        from crypto_intelligence_agent.market_data import DataValidationError
        io = Fake()
        io.files[FINE] = {}
        def bad(_):
            raise DataValidationError("incompatible")
        io.compare = bad
        self.assertEqual(orchestrate(io)["status"], "stopped_comparison_requires_review")
        self.assertIn(FAILURE, io.files)
        self.assertNotIn("freeze", io.calls)
        self.assertEqual(orchestrate(io)["status"], "stopped_evidence_requires_review")

    def test_reserved_runs_only_after_registration_and_no_pnl_gate(self):
        io = Fake()
        orchestrate(io)
        orchestrate(io)
        self.assertNotIn("validation", io.calls)
        io.files[REGISTRATION] = registration_record("d"*64, 123)
        out = orchestrate(io)
        self.assertEqual(out["scenario_count"], 192)
        self.assertEqual(io.calls[-3:], ["validation", "holdout", RESERVED_DONE])
        self.assertFalse(out["out_of_sample_results_validated"])
        orchestrate(io)
        self.assertEqual(io.calls.count("validation"), 1)
        self.assertEqual(io.calls.count("holdout"), 1)

    def test_reserved_interruption_never_retries_or_opens_holdout(self):
        io = Fake()
        orchestrate(io)
        io.files[REGISTRATION] = registration_record("d"*64, 123)
        io.codes["validation"] = 1
        self.assertIn("stopped", orchestrate(io)["status"])
        self.assertIn("stopped", orchestrate(io)["status"])
        self.assertIn(RESERVED_FAILURE, io.files)
        self.assertEqual(io.calls.count("validation"), 1)
        self.assertNotIn("holdout", io.calls)

    def test_reserved_failure_before_claim_is_not_retried(self):
        io = Fake()
        orchestrate(io)
        io.files[REGISTRATION] = registration_record("d"*64, 123)
        def fail_without_claim(part, digest):
            io.calls.append(part)
            return 1
        io.reserved = fail_without_claim
        orchestrate(io)
        self.assertIn(RESERVED_FAILURE, io.files)
        orchestrate(io)
        self.assertEqual(io.calls.count("validation"), 1)
        self.assertNotIn("holdout", io.calls)

    def test_reserved_resume_only_missing_partition(self):
        io = Fake()
        orchestrate(io)
        io.files[REGISTRATION] = registration_record("d"*64, 123)
        io.files["reserved-validation"] = {"report_sha256": "a"*64,
            "scenario_count": 96, "fully_matched_scenario_count": 0}
        out = orchestrate(io)
        self.assertEqual(out["scenario_count"], 192)
        self.assertNotIn("validation", io.calls)
        self.assertIn("holdout", io.calls)

    def test_registration_requires_digest_and_explicit_comment(self):
        from crypto_intelligence_agent.market_data import DataValidationError
        for digest, comment in (("x"*64, 123), ("d"*64, 0), ("d"*64, True)):
            with self.assertRaises(DataValidationError):
                registration_record(digest, comment)

    def test_systemd_is_offline_and_separate(self):
        root = Path(__file__).resolve().parents[1] / "deploy/vps/research/post_collection"
        service = (root / "cia-post-collection.service").read_text()
        for line in ("PrivateNetwork=yes", "RestrictAddressFamilies=AF_UNIX",
                     "User=cia-probe", "RuntimeMaxSec=24h", "Restart=no"):
            self.assertIn(line, service)
        self.assertIn("Persistent=true", (root / "cia-post-collection.timer").read_text())
        install = (root.parent / "install_post_collection_d560_once.sh").read_text()
        self.assertIn("systemctl enable --now \"$TIMER\"", install)
        self.assertNotIn("systemctl restart", install)
        self.assertNotIn("systemctl start \"$SERVICE\"", install)
