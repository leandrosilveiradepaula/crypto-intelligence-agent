"""D653 summary must not mistake a no-trade gate for a profitable strategy."""
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from crypto_intelligence_agent.j3_entry_quality_summary_d653 import compare_quality_report
from crypto_intelligence_agent.j3_funding_replay_d537 import ObservedFundingHistory
from crypto_intelligence_agent.j3_long_replay_d529 import run_long_replay
from crypto_intelligence_agent.market_data import DataValidationError
from test_j3_long_replay_d529 import PLAN,OWNER,bars
from test_j3_combination_research_d520 import matrix,row
from test_j3_entry_quality_d653 import raw


class QualitySummaryTests(TestCase):
    @patch("crypto_intelligence_agent.j3_long_replay_d529.ObservedFundingHistory.load")
    @patch("crypto_intelligence_agent.j3_long_replay_d529.evaluate_observed_bybit_research")
    @patch("crypto_intelligence_agent.j3_long_replay_d529.read_window")
    def test_real_engine_report_and_fail_closed_comparison(self,read,evaluate,funding):
        read.side_effect=lambda home,plan,symbol,interval,start,end,**kw:bars(symbol,start,end,interval)
        evaluate.side_effect=lambda series,**kw:SimpleNamespace(hypotheses=tuple(
            SimpleNamespace(earliest_research_at_ms=b.close_time_ms+1,
                            side=SimpleNamespace(value="LONG")) for b in series.candles))
        funding.side_effect=lambda home,plan,symbol,start,end,resolution:ObservedFundingHistory(
            start=start,end=end,resolution=resolution,
            funding={"query_coverage_complete":True,"rows":()},
            mark={"query_coverage_complete":True,"rows":()})
        q=raw()
        result=run_long_replay(home=Path("."),plan=PLAN,owner_policy=OWNER,
            matrix_raw=matrix([row("sma_fast")]),days=30,horizons=(1,),stops=(100,),
            strategy_names=("breakout",),entry_quality_raw=q,observed_funding=True)
        report=json.loads(json.dumps(result,default=str))
        summary=compare_quality_report(report,q)
        self.assertFalse(summary["cohort_pilot_only"])
        self.assertEqual(summary["scenario_count"],3)
        self.assertEqual(summary["gate_comparison_count"],2)
        self.assertEqual(summary["no_accepted_complete_paths"],1)
        self.assertEqual(summary["mean_improved_both_orders_count"],0)
        items={r["gate"]:r for r in summary["comparisons"]}
        self.assertEqual(items["q_all"]["accepted_complete"],items["q_all"]["parent_complete"])
        self.assertFalse(items["q_all"]["mean_improved_in_both_orders"])
        self.assertIsNone(items["q_none"]["mean_improved_in_both_orders"])
        self.assertIsNone(items["q_none"]["orders"]["adverse_first"]["accepted_total_pre_funding_quote"])
        self.assertIsNone(items["q_none"]["accepted_conditional_funding_range_quote"])
        self.assertFalse(summary["winner_selected"])
        for mutate in (
            lambda r:r["entry_quality"].update(evaluated_non_btc_member_count=2),
            lambda r:r["entry_quality"].update(cohort_pilot_only=True),
            lambda r:r["scenarios"][0]["rows"][1]["entry_quality"].update(rejected=999),
            lambda r:r["scenarios"][0]["rows"][0]["by_side"]["LONG"].update(complete_path_count=999),
            lambda r:r["manifest"].update(entry_quality_sha256="a"*64),
            lambda r:r.update(partition="holdout"),
        ):
            d=deepcopy(report);mutate(d)
            with self.assertRaises(DataValidationError):compare_quality_report(d,q)
