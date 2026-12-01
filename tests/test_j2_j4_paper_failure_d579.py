"""D579 startup stage evidence, without changing underlying failure behavior."""
from pathlib import Path
import unittest
from unittest.mock import patch

from crypto_intelligence_agent.bybit_public_j1_transport import J1BybitCaptureError
from crypto_intelligence_agent.j2_j4_paper_failure_d579 import (
    PaperPrimaryProgress, classify_primary_failure, held_summary,
)
from crypto_intelligence_agent.j2_j4_dual_public_supervisor_d450 import (
    DualPaperLeaseBudget, run_dynamic_public_paper_lease_once,
)
from crypto_intelligence_agent.bybit_public_ticker_supervisor_d386 import TickerLeaseBudget
from crypto_intelligence_agent.bybit_ws_supervisor import WSRunBudget
from crypto_intelligence_agent.market_data import DataGapError, DataValidationError
from test_j2_j4_public_paper_cycle_d449 import SETTINGS


class PaperFailureTests(unittest.TestCase):
    def test_known_transport_only_and_unknown_messages_not_exported(self):
        self.assertEqual(classify_primary_failure(J1BybitCaptureError("provider_rate_limit_no_retry")),
                         "provider_rate_limit_no_retry")
        self.assertEqual(classify_primary_failure(J1BybitCaptureError("PRIVATE")),
                         "other_public_capture_failure")
        self.assertEqual(classify_primary_failure(RuntimeError("provider_rate_limit_no_retry")),
                         "internal_failure")
        self.assertEqual(classify_primary_failure(DataGapError("D461 cohort REST capture crossed UTC window")),
                         "warmup_clock_window")
        self.assertEqual(classify_primary_failure(PermissionError("PRIVATE")), "owner_permission_denied")

    def test_actual_dynamic_entry_marks_n50_capture_and_preserves_original_error(self):
        progress = PaperPrimaryProgress()
        error = J1BybitCaptureError("provider_rate_limit_no_retry")
        with patch("crypto_intelligence_agent.j2_dynamic_public_n50_d451.capture_dynamic_public_n50",
                   side_effect=error):
            with self.assertRaises(J1BybitCaptureError) as caught:
                run_dynamic_public_paper_lease_once(
                    private_j2_directory=Path("."), private_paper_directory=Path("."),
                    config=SETTINGS, budget=DualPaperLeaseBudget(
                        WSRunBudget(max_sessions=1, max_frames=200, max_seconds=2),
                        TickerLeaseBudget(max_sessions=1, max_frames=200, max_seconds=2)),
                    allow_public_network=True, allow_public_websocket=True,
                    confirm_personal_readonly_research=True, confirm_region_eligible=True,
                    confirm_public_data_rights=True, enable_hypothetical_paper_cycle=True,
                    primary_progress=progress)
        self.assertIs(caught.exception, error)
        self.assertEqual(progress.stage, "n50_capture")
        with self.assertRaises(DataValidationError):
            progress.enter("PRIVATE")

    def test_held_counts_do_not_invent_success(self):
        self.assertEqual(held_summary(None)["last_held_status"], "not_reported")
        out = held_summary({"status": "held_paper_lease_degraded", "orders_sent": False,
                            "held_financial_quote_callbacks": -1, "held_contract_count": 2,
                            "ticker_acks": True})
        self.assertIsNone(out["last_held_financial_quote_callbacks"])
        self.assertIsNone(out["last_held_ticker_acks"])
        self.assertEqual(out["last_held_contract_count"], 2)


if __name__ == "__main__":
    unittest.main()
