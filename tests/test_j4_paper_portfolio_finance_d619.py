"""D619 cashflow, concurrent inventory, funding coverage and scenario tests."""
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
import unittest
from unittest.mock import patch
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import (
    PaperTrace,ExitFill,replay_portfolio,funding_coverage,
)
from crypto_intelligence_agent.market_data import DataValidationError

T=1700000000000

def trade(pid="one",side="LONG",opened=T,exits=None,remaining=D(0),symbol="BTCUSDT"):
    if exits is None:
        exits=(ExitFill(opened+1000,D("0.5"),D(110 if side=="LONG" else 90)),
               ExitFill(opened+3000,D("0.5"),D(120 if side=="LONG" else 80)))
    return PaperTrace(pid,symbol,side,opened,opened+4000,D(1),D(100),D(2),50,
                      D(98 if side=="LONG" else 102),D(6),D(6),D(3),D(3),
                      exits,remaining)

class FinanceTests(unittest.TestCase):
    def test_exact_partial_fees_symmetry(self):
        a=trade();b=trade("two","SHORT",T+5000)
        r=replay_portfolio((a,b),bankroll=D(200),alternate_fee_bps=(D(2),D(5.5)))
        self.assertEqual(D(r["gross_realized_quote"]),30)
        self.assertEqual(D(r["modeled_fees_quote"]),D("0.24"))
        self.assertEqual(D(r["modeled_slippage_quote"]),D("0.12"))
        self.assertEqual(D(r["cashflow_before_funding_quote"]),D("29.64"))
        self.assertEqual(D(r["reference_balance_before_funding_quote"]),D("229.64"))
        self.assertEqual(r["position_results"]["multiple_exit_fills"],2)
        self.assertEqual(D(r["alternate_same_fill_fee_scenario"]["modeled_fees_quote"]),D("0.15"))
        self.assertFalse(r["account_balance_verified"])

    def test_open_cost_debited_and_partial_releases_margin(self):
        a=trade(exits=(ExitFill(T+1000,D("0.25"),D(110)),),remaining=D("0.75"))
        r=replay_portfolio((a,),bankroll=D(200))
        self.assertEqual(D(r["remaining_requested_margin_pro_rata_quote"]),D("1.5"))
        self.assertEqual(D(r["remaining_entry_notional_quote"]),75)
        self.assertEqual(D(r["cashflow_before_funding_quote"]),D("2.38525"))
        self.assertEqual(D(r["reference_free_capital_before_funding_quote"]),D("200.88525"))
        self.assertFalse(r["mark_to_market_equity_available"])

    def test_concurrent_and_tied_time_conservative_upper_bound(self):
        a=trade(exits=(ExitFill(T+1000,D(1),D(100)),))
        b=trade("two",opened=T+1000,symbol="ETHUSDT")
        r=replay_portfolio((a,b),bankroll=D(3))
        self.assertEqual(r["peak_active_positions"],1)
        self.assertEqual(r["peak_active_positions_upper_bound"],2)
        self.assertEqual(D(r["peak_requested_margin_upper_bound_quote"]),4)
        self.assertEqual(r["same_ms_open_and_exit_groups"],1)
        c=trade("three",opened=T+500,symbol="SOLUSDT")
        r=replay_portfolio((a,c),bankroll=D(3))
        self.assertEqual(r["peak_active_positions"],2)
        self.assertGreater(r["capital_breach_timestamp_groups"],0)
        self.assertLess(D(r["minimum_reference_free_capital_quote"]),0)
        self.assertFalse(r["counterfactual_orders_simulated"])

    def test_negative_and_runner(self):
        a=replace(trade(exits=(ExitFill(T+1000,D("0.5"),D(90)),ExitFill(T+3000,D("0.5"),D(95)))),
                  runner_filled=D("0.5"))
        r=replay_portfolio((a,),bankroll=D(20),isolated_scenario_bps=(D(50),D("5.5")))
        self.assertEqual(r["position_results"]["loser"],1)
        self.assertEqual(r["position_results"]["runner_fill"],1)
        self.assertEqual(r["fixed_tier_isolated_scenario"]["initial_stop_relations"],
                         {"liquidation_at_or_before_stop":1})
        self.assertGreater(D(r["realized_cashflow_drawdown_quote"]),D("7.5"))
        self.assertFalse(r["liquidation_verified"])

    def test_reject_duplicate_overfill_unpriced_and_bad_chronology(self):
        a=trade()
        for ts in ((a,a),(replace(a,remaining=D(1)),),
                   (replace(a,exits=(ExitFill(T,D(1),D(100)),)),),
                   (replace(a,entry_price=None),),
                   (replace(a,exits=(ExitFill(T+1000,D(2),D(100)),)),)):
            with self.subTest(ts=ts),self.assertRaises(DataValidationError):
                replay_portfolio(ts,bankroll=D(200))

    def test_funding_missing_never_zero_and_merge_windows(self):
        a,b=trade(),trade("two",opened=T+1000)
        f=funding_coverage((a,b),paper_directory=Path("."),history_directory=None,resolution="5m")
        self.assertEqual(f["status_counts"],{"history_not_provided":2})
        self.assertIsNone(f["conditional_funding_cost_low_quote"])
        self.assertEqual(len(f["uncovered_symbol_windows"]),1)
        self.assertFalse(f["all_filled_positions_conditionally_covered"])
        self.assertEqual(f["public_gets"],0)

    @patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_closed_position_funding")
    def test_funding_credit_and_debit_bounds(self,reader):
        a,b=trade(),trade("two","SHORT",T+5000)
        def row(t,lo,hi):
            return {"symbol":t.symbol,"side":t.side,"opened_at_ms":t.opened_at_ms,
                    "checkpoint_ms":t.checkpoint_ms,"status":"observed_event_conditional_bounds",
                    "conditional_signed_funding_cost_low_quote":lo,
                    "conditional_signed_funding_cost_high_quote":hi}
        reader.side_effect=[row(a,"0.01","0.02"),row(b,"-0.03","-0.01")]
        f=funding_coverage((a,b),paper_directory=Path("."),history_directory=Path("."),resolution="5m")
        self.assertEqual(D(f["conditional_funding_cost_low_quote"]),D("-0.02"))
        self.assertEqual(D(f["conditional_funding_cost_high_quote"]),D("0.01"))
        self.assertFalse(f["funding_settlement_verified"])
        self.assertTrue(f["all_filled_positions_conditionally_covered"])

    def test_empty_funding_does_not_claim_coverage(self):
        f=funding_coverage((),paper_directory=Path("."),history_directory=None,resolution="5m")
        self.assertIsNone(f["conditional_funding_cost_low_quote"])
        self.assertFalse(f["all_filled_positions_conditionally_covered"])

    def test_bound_and_finite_amount_checks(self):
        a=trade()
        for candidate in (replace(a,checkpoint_ms=253402300800000),
                          replace(a,runner_filled=D("1e100")),
                          replace(a,remaining=D("NaN"))):
            with self.subTest(candidate=candidate),self.assertRaises(DataValidationError):
                replay_portfolio((candidate,),bankroll=D(200))

if __name__=="__main__":
    unittest.main()
