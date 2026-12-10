"""D649 checked trade projection, exact costs and funding conservation."""
from dataclasses import replace
from decimal import Decimal as D
import json
from unittest import TestCase

from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import replay_portfolio
from crypto_intelligence_agent.paper_trade_dashboard_d649 import build_trade_dashboard
from crypto_intelligence_agent.market_data import DataValidationError
from test_j4_paper_portfolio_finance_d619 import trade,T,ExitFill


def report(rows):
    return replay_portfolio(rows,bankroll=D(1))


class TradeDashboardTests(TestCase):
    def test_longs_shorts_and_open_costs_exact(self):
        a=trade("private-a")
        b=trade("private-b","SHORT",T+5000,exits=(ExitFill(T+7000,D(1),D(105)),))
        c=trade("private-c",opened=T+10000,exits=(ExitFill(T+11000,D(".25"),D(110)),),remaining=D(".75"))
        traces=(a,b,c)
        r=report(traces)
        d=build_trade_dashboard(traces,r,{}, {})
        self.assertEqual((d["positions"],d["closed"],d["open"],d["winner"],d["loser"]),(3,2,1,1,1))
        self.assertEqual(d["rows"][0]["status"],"PARTIAL")
        self.assertEqual(D(d["active_cashflow_before_funding_quote"]),D("2.38525"))
        gross=d["gross_view"]
        self.assertEqual((gross["winner"],gross["loser"],gross["flat"]),(1,1,0))
        self.assertEqual(D(gross["closed_profit_quote"]),D(15))
        self.assertEqual(D(gross["closed_loss_quote"]),D(-5))
        self.assertEqual(D(gross["closed_result_quote"]),D(10))
        self.assertEqual(D(gross["active_realized_quote"]),D("2.5"))
        self.assertEqual(D(gross["curve"][-1]["closed_gross_quote"]),D(10))
        self.assertEqual(D(gross["assets"][0]["gross_quote"]),D(10))
        self.assertEqual(D(d["cashflow_before_funding_quote"]),D(r["cashflow_before_funding_quote"]))
        self.assertEqual(D(d["closed_profit_before_funding_quote"]),D("14.8065"))
        self.assertEqual(D(d["closed_loss_before_funding_quote"]),D("-5.1845"))
        self.assertEqual(D(d["curve"][-1]["closed_net_before_funding_quote"]),D(d["closed_net_before_funding_quote"]))
        self.assertEqual(D(d["assets"][0]["net_before_funding_quote"]),D(d["closed_net_before_funding_quote"]))
        self.assertEqual(D(next(x for x in d["rows"] if x["outcome_before_funding"]=="winner")["average_exit_price"]),D(115))
        self.assertTrue(all(x["net_after_funding_low_quote"] is None for x in d["rows"]))
        self.assertFalse(d["orders_sent"])
        self.assertNotIn("private-a",json.dumps(d))
        self.assertNotIn("reference_bankroll_quote",d)

    def test_per_position_funding_debit_credit_and_pending(self):
        a=trade();b=trade("two","SHORT",T+5000)
        ts=(a,b);r=report(ts)
        net=D(r["cashflow_before_funding_quote"])
        bounds={a.position_id:(D(".01"),D(".02")),b.position_id:(D("-.03"),D("-.01"))}
        coverage={"resolved_closed_positions":2,"covered_subset_cost_low_quote":"-.02",
                  "covered_subset_cost_high_quote":".01","covered_subset_cashflow_before_funding_quote":str(net)}
        d=build_trade_dashboard(ts,r,bounds,coverage)
        self.assertEqual(D(d["closed_net_after_funding_low_quote"]),net-D(".01"))
        self.assertEqual(D(d["closed_net_after_funding_high_quote"]),net+D(".02"))
        long=next(x for x in d["rows"] if x["side"]=="LONG")
        short=next(x for x in d["rows"] if x["side"]=="SHORT")
        self.assertEqual(D(long["net_after_funding_low_quote"]),D(long["net_before_funding_quote"])-D(".02"))
        self.assertEqual(D(short["net_after_funding_high_quote"]),D(short["net_before_funding_quote"])+D(".03"))
        partial=build_trade_dashboard(ts,r,{a.position_id:bounds[a.position_id]},
            {"resolved_closed_positions":1,"covered_subset_cost_low_quote":".01",
             "covered_subset_cost_high_quote":".02","covered_subset_cashflow_before_funding_quote":long["net_before_funding_quote"]})
        self.assertIsNone(partial["closed_net_after_funding_low_quote"])
        self.assertEqual(next(x for x in partial["rows"] if x["side"]=="SHORT")["funding_status"],"pending")
        for invalid in ({**coverage,"covered_subset_cost_low_quote":"0"},
                        {**coverage,"resolved_closed_positions":1}):
            with self.assertRaises(DataValidationError):
                build_trade_dashboard(ts,r,bounds,invalid)

    def test_empty_is_verified_without_invented_funding(self):
        d=build_trade_dashboard((),report(()),{}, {})
        self.assertEqual(d["positions"],0)
        self.assertEqual(d["curve"],[])
        self.assertIsNone(d["closed_net_after_funding_low_quote"])
        self.assertEqual(D(d["closed_net_before_funding_quote"]),0)

    def test_reject_aggregate_mismatch_and_unknown_funding_id(self):
        a=trade();r=report((a,))
        with self.assertRaises(DataValidationError):
            build_trade_dashboard((a,),{**r,"cashflow_before_funding_quote":"100"}, {}, {})
        with self.assertRaises(DataValidationError):
            build_trade_dashboard((a,),r,{"other":(D(0),D(0))}, {})

    def test_gross_win_can_be_net_loss_and_zero_cost_view_is_not_mutation(self):
        a=trade("small-gross-win",exits=(ExitFill(T+1000,D(1),D("100.01")),))
        r=report((a,))
        d=build_trade_dashboard((a,),r,{}, {})
        self.assertEqual((d["winner"],d["loser"]),(0,1))
        self.assertEqual((d["gross_view"]["winner"],d["gross_view"]["loser"]),(1,0))
        self.assertEqual(D(d["gross_view"]["closed_result_quote"]),D(".01"))
        self.assertEqual(d["rows"][0]["gross_outcome"],"winner")
        self.assertEqual(d["rows"][0]["outcome_before_funding"],"loser")
        self.assertGreater(D(d["rows"][0]["fees_quote"]),D(0))
