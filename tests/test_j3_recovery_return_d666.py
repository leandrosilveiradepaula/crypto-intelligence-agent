"""D666: strategy-return mode and 3X normal partials; no live orders."""
from dataclasses import replace
from decimal import Decimal as D
import json
from pathlib import Path
from unittest import TestCase

from crypto_intelligence_agent.j3_cross_margin_d660 import CrossAccount, RecoveryTerms
from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig
from crypto_intelligence_agent.market_data import DataValidationError
from test_j3_cross_margin_d660 import T,A,terms,bar,signal
from test_j3_cross_recovery_d661 import tick


def account(bank=None,cost=False,recovery=True,order="adverse_first"):
    t=replace(terms("200",cost),bankroll=None if bank is None else D(bank),
        recovery=RecoveryTerms(D(3),None,"normal_partials") if recovery else None)
    if cost:t=replace(t,costs=replace(t.costs,entry_slippage_bps=D(3),exit_slippage_bps=D(3)))
    return CrossAccount(t,stop_bps=None,order=order,start=T)


def restored(a):
    return CrossAccount.restore(a.terms,stop_bps=None,order=a.order,
        state=json.loads(json.dumps(a.state(),default=str)),
        closed=json.loads(json.dumps(a.closed,default=str)))


class ReturnResearch(TestCase):
    def test_long_no_exit_at_zero_then_four_targets(self):
        a=account()
        tick(a,side="LONG")
        tick(a,"80",side="SHORT")
        self.assertFalse(a.positions[A].reinforced)
        tick(a,"80",side="LONG")
        self.assertEqual(a.positions[A].remaining,D("4.75"))
        self.assertIsNone(a.positions[A].stop)
        tick(a,"80",hi="84.3",side="LONG")
        self.assertEqual(a.positions[A].hits,0)
        self.assertEqual(a.report()["recovery_reinforced"],1)
        tick(a,"80",hi="94",lo="60")
        r=a.report()
        self.assertEqual(r["closed_by"],{"tp4":1})
        self.assertEqual(r["closed_net_quote"],D("9.75"))
        self.assertEqual(r["post_reinforcement_target_hits"],[1,1,1,1])
        self.assertEqual(r["recovery_zero"],0)
        self.assertEqual(r["reinforced_closed"],1)
        self.assertEqual(r["reinforced_closed_net_quote"],D("9.75"))
        self.assertIsNone(r["bankroll_initial_quote"])
        self.assertIsNone(r["wallet_quote"])
        self.assertIsNone(r["equity_quote"])
        self.assertEqual(r["marked_net_pnl_quote"],D("9.75"))
        self.assertEqual(r["total_allocated_entry_margin_quote"],4)
        self.assertGreater(r["reference_capital_lower_bound_quote"],0)
        self.assertFalse(r["account_liquidation_modeled"])
        self.assertEqual(a.report(),restored(a).report())

    def test_crossed_post_targets_fill_at_observed_gap_open(self):
        a=account()
        tick(a,side="LONG")
        tick(a,"80",side="LONG")
        tick(a,"95")
        r=a.report()
        self.assertEqual(r["closed"],1)
        self.assertEqual(r["closed_net_quote"],D("25.625"))
        self.assertTrue(all(f["price_reference"]==95 for f in r["records"][0]["fills"]))

    def test_short_symmetric(self):
        a=account()
        tick(a,side="SHORT")
        tick(a,"120",side="SHORT")
        tick(a,"120",lo="114")
        self.assertEqual(a.positions[A].hits,0)
        tick(a,"120",lo="102")
        self.assertEqual(a.report()["closed_net_quote"],D("9.75"))
        self.assertEqual(a.report()["recovery_zero"],0)

    def test_prior_partial_rearm_and_checkpoint(self):
        a=account()
        tick(a,side="LONG",hi="102")
        self.assertEqual(a.positions[A].remaining,D(".75"))
        tick(a,"80",side="LONG")
        self.assertEqual(a.positions[A].post_partial_base,D("4.5"))
        self.assertEqual(a.positions[A].pre_reinforcement_hits,1)
        tick(a,"80",hi="85")
        self.assertEqual(a.positions[A].hits,1)
        b=restored(a)
        self.assertEqual(a.report(),b.report())
        for x in (a,b):tick(x,"80",hi="93",side="LONG")
        self.assertEqual(a.report(),b.report())
        r=a.report()
        self.assertEqual(r["closed_net_quote"],D("9.328125"))
        self.assertEqual(r["pre_reinforcement_target_hits"],[1,0,0,0])
        self.assertEqual(r["post_reinforcement_target_hits"],[1,1,1,1])
        fills=r["records"][0]["fills"]
        self.assertEqual(len(fills),5)
        self.assertEqual(sum((f["fraction"] for f in fills),D(0)),D("4.75"))
        self.assertEqual(a.report(),restored(a).report())

    def test_nonbinding_does_not_stop_negative_path_but_finite_risk_remains(self):
        a=account(recovery=False)
        tick(a,side="LONG")
        self.assertTrue(tick(a,"1"))
        r=a.report()
        self.assertEqual(r["status"],"running")
        self.assertEqual(r["marked_net_pnl_quote"],D("-49.5"))
        self.assertEqual(r["counts"].get("insufficient_capital",0),0)
        self.assertGreater(r["reference_capital_lower_bound_quote"],D("49.5"))
        b=account(bank="3")
        tick(b,side="LONG")
        self.assertFalse(tick(b,"80"))
        self.assertEqual(b.report()["status"],"account_stress_liquidated")

    def test_costs_funding_and_gap_are_not_removed(self):
        a=account(cost=True)
        tick(a,side="LONG")
        tick(a,"80",side="LONG",rate=".001")
        tick(a,"80",hi="94",rate="-.002")
        r=a.report()
        self.assertEqual(r["closed"],1)
        self.assertGreater(r["fees_quote"],0)
        self.assertGreater(r["slippage_quote"],0)
        self.assertNotEqual(r["funding_quote"],0)
        self.assertEqual(r["realized_net_pnl_quote"],r["gross_realized_quote"]-r["fees_quote"]-r["slippage_quote"]-r["funding_quote"])
        self.assertEqual(a.report(),restored(a).report())
        b=account()
        tick(b,side="LONG")
        self.assertFalse(b.advance(b.next_at,{},[]))
        self.assertEqual(b.report()["status"],"unresolved_data_gap")
        self.assertEqual(b.report()["open"],1)

    def test_config_legacy_and_explicit_new_mode(self):
        p=Path(__file__).resolve().parents[1]/"docs/examples/d660_cross_benchmark.json"
        d=json.loads(p.read_bytes())
        d.update(bankroll_quote=None,stops_price_pct=[None],
                 recovery={"multiplier":"3","post_stop_price_pct":None,"exit_mode":"normal_partials"})
        cfg=BenchmarkConfig.parse(json.dumps(d).encode())
        self.assertTrue(cfg.terms.capital_nonbinding)
        self.assertEqual(cfg.describe()["capital_mode"],"nonbinding_research")
        self.assertIsNone(cfg.describe()["bankroll_quote"])
        for bad in ({"multiplier":"3","post_stop_price_pct":None},
                    {"multiplier":"3","post_stop_price_pct":"5","exit_mode":"normal_partials"}):
            with self.assertRaises(DataValidationError):
                BenchmarkConfig.parse(json.dumps({**d,"recovery":bad}).encode())
        self.assertFalse(BenchmarkConfig.parse(p.read_bytes()).terms.capital_nonbinding)
