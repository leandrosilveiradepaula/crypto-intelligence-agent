"""D656 genuine no-stop path, explicit research-only and unchanged legacy default."""
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from crypto_intelligence_agent.j3_observed_exit_scenarios_d517 import compare_exit_scenarios,ResearchStopManagement
from crypto_intelligence_agent.j3_long_replay_d529 import run_long_replay
from crypto_intelligence_agent.synthetic_intrabar_barriers import ResearchDirection
from crypto_intelligence_agent.market_data import DataValidationError
from test_j3_observed_exit_scenarios_d517 import bar,END,HOUR,MARGIN,POLICY
from test_j3_long_replay_d529 import PLAN,OWNER
from test_j3_combination_research_d520 import matrix,row

class StopStudyTests(TestCase):
    def args(self,side=ResearchDirection.LONG):
        return dict(direction=side,decision_end_ms=END,now_ms=END+12*HOUR,margin=MARGIN,
                    policy=replace(POLICY,stop_distance_bps=D(400)),separate_open_mark=True,trace_exposure=True)

    def test_true_no_stop_even_beyond_maximum_stop_then_recovery(self):
        for side,path in ((ResearchDirection.LONG,(bar(0,high="100",low="80",close="90"),bar(1,opening="90",high="103",low="80",close="101"))),
                          (ResearchDirection.SHORT,(bar(0,high="125",low="100",close="110"),bar(1,opening="110",high="125",low="97",close="99")))):
            fixed=compare_exit_scenarios(path,**self.args(side))
            free=compare_exit_scenarios(path,**self.args(side),disable_stop=True)
            for order in fixed:
                self.assertEqual(fixed[order].stopped_fraction,D(1))
                self.assertEqual(free[order].stopped_fraction,D(0))
                self.assertEqual(free[order].targets_reached,2)
                self.assertEqual(free[order].horizon_residual_fraction,D(".375"))
                self.assertEqual(free[order].target_fraction+free[order].horizon_residual_fraction,D(1))
                self.assertEqual(free[order].open_mark.realized_after_incurred_cost_quote+
                                 free[order].open_mark.open_after_assumed_exit_cost_quote,
                                 free[order].conditional_before_funding_quote)

    def test_no_stop_rejects_managed_stop_and_nonstrict_flag(self):
        for kw in ({"disable_stop":True,"management":ResearchStopManagement(protect_after_targets=1)},
                   {"disable_stop":1}):
            with self.assertRaises(DataValidationError):
                compare_exit_scenarios((bar(0),),**self.args(),**kw)

    def test_legacy_default_identical(self):
        path=(bar(0),)
        self.assertEqual(compare_exit_scenarios(path,**self.args()),
                         compare_exit_scenarios(path,**self.args(),disable_stop=False))

    @patch("crypto_intelligence_agent.j3_long_replay_d529.read_window")
    def test_research_guard_before_data(self,read):
        base=dict(home=Path("."),plan=PLAN,owner_policy=OWNER,matrix_raw=matrix([row("sma_fast")]),
                  include_no_stop=True,stops=(400,500,600),days=90,resolution="5m",strategy_names=("breakout",),
                  separate_open_mark=True,target_diagnostics=True,observed_funding=True,maintenance_stress_bps=(50,))
        for changes in ({"partition":"holdout"},{"partition":"validation"},{"observed_funding":False},
                        {"maintenance_stress_bps":()},{"resolution":"1h"},{"separate_open_mark":False},
                        {"days":365},{"annual_stop_retrospective":True},
                        {"annual_stop_retrospective":True,"days":365,"partition":"holdout"},
                        {"annual_stop_retrospective":True,"days":365,"preserve_recent_90d":True},
                        {"annual_stop_retrospective":True,"days":365,"confirm_frozen_hypotheses":True},
                        {"exit_experiments_raw":b"{}"},{"stop_study_symbols":["BTCUSDT"]},
                        {"stop_study_symbols":["UNKNOWNUSDT"]},{"confirm_frozen_hypotheses":True}):
            with self.assertRaises(DataValidationError):run_long_replay(**{**base,**changes})
        read.assert_not_called()

    @patch("crypto_intelligence_agent.j3_long_replay_d529.read_window")
    def test_explicit_annual_start_and_end(self,read):
        # Stop at first read: verify the original plan and full-year bounds
        # before touching historical data, without reopening frozen protocol.
        from crypto_intelligence_agent.j3_long_history_d528 import DAY
        read.side_effect=RuntimeError("first read")
        with self.assertRaisesRegex(RuntimeError,"first read"):
            run_long_replay(home=Path("."),plan=PLAN,owner_policy=OWNER,matrix_raw=matrix([row("sma_fast")]),
                include_no_stop=True,annual_stop_retrospective=True,stops=(400,500,600),days=365,
                resolution="5m",strategy_names=("breakout",),separate_open_mark=True,
                target_diagnostics=True,observed_funding=True,maintenance_stress_bps=(50,))
        self.assertEqual(read.call_args.args[2:6],("BTCUSDT","1h",PLAN.cutoff_ms-365*DAY,PLAN.cutoff_ms))
