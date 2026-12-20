import json
import os
from pathlib import Path
import tempfile
import unittest

from crypto_intelligence_agent.j4_durable_paper_risk_d452 import D639_RISK_COUNTERS
from scripts.audit_paper_risk_details_once import audit


@unittest.skipUnless(os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() != 0,
                     "owner-only POSIX evidence")
class AuditPaperRiskDetailTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.home.chmod(0o700)
        self.file = self.home / "paper-last-public-lease-d459.json"
        self.metrics = dict.fromkeys(D639_RISK_COUNTERS, 0)
        self.metrics["admission_held_mark_missing"] = 3
        self.receipt = {"schema_version": "d459-operator-public-lease-diagnostic-v1",
                        "observed_at_ms": 1_795_529_200_000,
                        "primary_result": "returned", "real_orders_sent": False,
                        "protected_positions_at_venue": False,
                        "private_unrelated_field": "NEVER_EXPOSE",
                        "risk_diagnostics_d639": self.metrics}

    def write(self):
        self.file.write_text(json.dumps(self.receipt), encoding="ascii")
        self.file.chmod(0o600)

    def test_opt_in_and_valid_read_are_safe_and_read_only(self):
        self.assertEqual(audit(self.home)["status"], "private_audit_not_confirmed")
        self.write()
        before = self.file.read_bytes()
        result = audit(self.home, confirmed=True)
        self.assertEqual(result["status"], "risk_detail_available")
        self.assertEqual(result["risk_diagnostics_d639"], self.metrics)
        self.assertNotIn("NEVER_EXPOSE", json.dumps(result))
        self.assertEqual(self.file.read_bytes(), before)
        self.assertFalse(result["orders_sent"])

    def test_missing_and_untrusted_details_abstain(self):
        self.write()
        self.receipt["risk_diagnostics_d639"] = {**self.metrics, "secret": "do-not-print"}
        self.write()
        result = audit(self.home, confirmed=True)
        self.assertEqual(result["status"], "risk_detail_not_recorded_or_invalid")
        self.assertNotIn("do-not-print", json.dumps(result))
        self.file.chmod(0o644)
        self.assertEqual(audit(self.home, confirmed=True)["status"], "private_audit_unavailable")
        self.file.unlink()
        self.file.symlink_to(self.home / "missing")
        self.assertEqual(audit(self.home, confirmed=True)["status"], "private_audit_unavailable")
