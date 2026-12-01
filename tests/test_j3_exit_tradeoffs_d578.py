"""D578 uses the existing D552/D542 full annual fixture."""
from copy import deepcopy
import io
import json
from contextlib import redirect_stdout
import unittest
from unittest.mock import patch

from crypto_intelligence_agent.j3_exit_tradeoffs_d578 import summarize_exit_tradeoffs
from crypto_intelligence_agent.j5_annual_research_d552 import project_annual_report
from crypto_intelligence_agent.market_data import DataValidationError
from scripts.summarize_j3_exit_tradeoffs_d578 import main
from test_j3_resolution_comparison_d550 import report, raw


class ExitTradeoffsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.complete = project_annual_report(raw(report("1h")), "1h")
        cls.partial = project_annual_report(raw(report("5m", matched=3)), "5m")

    def test_full_grid_is_counted_once_without_ranking(self):
        out = summarize_exit_tradeoffs(self.complete)
        self.assertEqual(len(out["contrasts"]), 15)
        self.assertEqual(sum(x["all_horizons"]["comparison_cells"] for x in out["contrasts"]), 600)
        self.assertEqual(out["source_report_sha256"], self.complete["source_report_sha256"])
        for c in out["contrasts"]:
            self.assertEqual(c["all_horizons"]["conditional_net"]["mixed_or_equal"], 40)
            self.assertEqual(c["all_horizons"]["realized_pre_funding"]["mixed_or_equal"], 40)
            self.assertEqual(c["all_horizons"]["stress_possible_breaches"]["150"]["mixed_or_equal"], 40)
            self.assertEqual(len(c["by_horizon"]), 5)
            self.assertEqual(len(c["by_strategy"]), 8)
        self.assertFalse(out["winner_selected"])
        self.assertFalse(out["liquidation_verified"])

    def test_missing_funding_and_partial_stress_are_not_ties(self):
        out = summarize_exit_tradeoffs(self.partial)
        for c in out["contrasts"]:
            self.assertEqual(c["all_horizons"]["conditional_net"]["unavailable"], 40)
            self.assertEqual(c["all_horizons"]["stress_possible_breaches"]["150"]["unavailable"], 40)
            self.assertEqual(c["all_horizons"]["joint_net_and_stress_improvement"]["150"],
                             {"left": 0, "right": 0})

    def test_direction_and_joint_counts_preserve_conflicting_orders(self):
        p = deepcopy(self.complete)
        pair = p["paired_exit_comparisons"][0]
        pair["left_minus_right_quote"] = ["1", "2"]
        a = next(x for x in p["rows"] if (x["strategy"], x["horizon_hours"], x["exit_variant"])
                 == (pair["strategy"], pair["horizon_hours"], pair["left_exit"]))
        b = next(x for x in p["rows"] if (x["strategy"], x["horizon_hours"], x["exit_variant"])
                 == (pair["strategy"], pair["horizon_hours"], pair["right_exit"]))
        for o in ("adverse_first", "favorable_first"):
            a["orders"][o]["stress"]["150"]["possible_breaches"] = 0
            b["orders"][o]["stress"]["150"]["possible_breaches"] = 1
        a["orders"]["adverse_first"]["pre_funding_realized_after_cost_quote"] = "99"
        a["orders"]["favorable_first"]["pre_funding_realized_after_cost_quote"] = "-99"
        out = summarize_exit_tradeoffs(p)
        c = next(x for x in out["contrasts"] if (x["left_exit"], x["right_exit"])
                 == (pair["left_exit"], pair["right_exit"]))
        h = next(x for x in c["by_horizon"] if x["horizon_hours"] == pair["horizon_hours"])
        self.assertEqual(h["conditional_net"]["left"], 1)
        self.assertEqual(h["stress_possible_breaches"]["150"]["left"], 1)
        self.assertEqual(h["realized_pre_funding"]["mixed_or_equal"], 8)
        self.assertEqual(h["joint_net_and_stress_improvement"]["150"]["left"], 1)

    def test_residual_is_not_realized_and_negative_realized_is_visible(self):
        p = deepcopy(self.complete)
        row = p["rows"][0]
        for o in ("adverse_first", "favorable_first"):
            row["orders"][o]["pre_funding_realized_after_cost_quote"] = "-1"
            row["orders"][o]["pre_funding_open_after_assumed_exit_cost_quote"] = "13"
        out = summarize_exit_tradeoffs(p)
        self.assertEqual(len(out["exit_profiles"]), 6)
        profile = next(x for x in out["exit_profiles"] if x["exit_variant"] == row["exit_variant"])
        self.assertEqual(profile["all_horizons"]["conditional_net_signs"]["positive"], 40)
        self.assertEqual(profile["all_horizons"]["positive_conditional_net_and_negative_realized_both_orders"], 1)
        self.assertEqual(profile["all_horizons"]["positive_net_negative_realized_and_positive_mark_both_orders"], 1)
        self.assertEqual(sum(x["all_horizons"]["scenario_count"] for x in out["exit_profiles"]), 240)

    def test_reject_duplicate_missing_or_wrong_contract(self):
        for mutate in (
            lambda p: p["paired_exit_comparisons"].__setitem__(1, p["paired_exit_comparisons"][0]),
            lambda p: p["paired_exit_comparisons"].pop(),
            lambda p: p["paired_exit_comparisons"][0].update(complete_trade_paths=999),
            lambda p: p["paired_exit_comparisons"][0].update(left_minus_right_quote=["2", "1"]),
            lambda p: p.update(partition="holdout"),
            lambda p: p.update(winner_selected=True),
        ):
            p = deepcopy(self.complete)
            mutate(p)
            with self.assertRaises(DataValidationError):
                summarize_exit_tradeoffs(p)

    def test_cli_uses_reader_and_refuses_unavailable_report(self):
        with patch("scripts.summarize_j3_exit_tradeoffs_d578.read_annual_results",
                   return_value=self.complete) as reader, redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--report-directory", ".", "--resolution", "1h"]), 0)
            self.assertEqual(json.loads(out.getvalue())["comparison_cells"], 600)
            reader.assert_called_once()
        with patch("scripts.summarize_j3_exit_tradeoffs_d578.read_annual_results",
                   side_effect=OSError), redirect_stdout(io.StringIO()) as out:
            self.assertEqual(main(["--report-directory", ".", "--resolution", "5m"]), 1)
            self.assertEqual(json.loads(out.getvalue())["status"], "d578_report_unavailable")


if __name__ == "__main__":
    unittest.main()
