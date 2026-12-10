"""Synthetic functional acceptance for the 3X option, no market benchmark."""
from dataclasses import replace
from decimal import Decimal as D
import json
from pathlib import Path
from unittest import TestCase

from crypto_intelligence_agent.j3_cross_margin_d660 import (
    CrossAccount,RecoveryTerms,FIVE_MS,CTX
)
from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig
from crypto_intelligence_agent.market_data import DataValidationError
from test_j3_cross_margin_d660 import T,A,B,bar,terms,signal


def account(bank="200",cost=False,stop=500,order="adverse_first"):
    return CrossAccount(replace(terms(bank,cost),recovery=RecoveryTerms(D(3),stop)),
                        stop_bps=None,order=order,start=T)


def tick(a,price="100",lo=None,hi=None,side=None,rate=None):
    at=a.next_at
    return a.advance(at,{A:bar(at,op=price,lo=lo or price,hi=hi or price,cl=price,rate=rate)},
                     [] if side is None else [signal(A,side)])


class RecoveryTests(TestCase):
    def test_new_same_side_signal_only_and_weighted_cost_basis(self):
        a=account()
        tick(a,side="LONG")
        tick(a,"80")
        self.assertEqual(a.report()["unrealized_quote"],D(-10))
        tick(a,"80",side="SHORT")
        self.assertEqual(a.report()["recovery_reinforced"],0)
        tick(a,"80",side="LONG")
        p=a.positions[A]
        self.assertEqual(p.remaining,D("4.75"))
        self.assertAlmostEqual(p.average_entry,D("84.210526315789473684"),places=17)
        self.assertEqual(p.reinforcement_nominal,D(150))
        self.assertEqual(a.report()["unrealized_quote"],D(-10))
        self.assertEqual(a.report()["equity_quote"],190)
        self.assertEqual(p.stop,D(76))
        tick(a,"80",side="LONG")
        self.assertEqual(a.report()["recovery_reinforced"],1)
        tick(a,"80",hi="85")
        r=a.report()
        self.assertEqual(r["closed_by"],{"recovery_zero":1})
        self.assertEqual(r["closed_net_quote"],0)
        self.assertEqual(r["wallet_quote"],200)
        self.assertEqual(r["records"][0]["total_invested_quote"],4)
        self.assertEqual(r["records"][0]["total_entry_nominal_quote"],200)

    def test_short_symmetry(self):
        a=account()
        tick(a,side="SHORT")
        tick(a,"120",side="SHORT")
        p=a.positions[A]
        self.assertEqual(p.remaining,D("3.5"))
        self.assertAlmostEqual(p.average_entry,D("114.285714285714285714"),places=17)
        self.assertEqual(p.stop,D(126))
        self.assertEqual(a.report()["unrealized_quote"],D(-10))
        tick(a,"120",lo="114")
        self.assertEqual(a.report()["closed_net_quote"],0)
        self.assertEqual(a.report()["recovery_zero"],1)

    def test_after_reinforcement_stop_and_gap(self):
        for gap in (False,True):
            with self.subTest(gap=gap):
                a=account()
                tick(a,side="LONG")
                tick(a,"80",side="LONG")
                tick(a,"75" if gap else "80",lo="75")
                r=a.report()
                self.assertEqual(r["closed_by"],{"recovery_stop":1})
                self.assertEqual(r["closed_net_quote"],D("-21.875" if gap else "-19.5"))

    def test_insufficient_shared_capital_no_implicit_deposit(self):
        a=account(bank="13")
        tick(a,side="LONG")
        tick(a,"80",side="LONG")
        self.assertEqual(a.report()["counts"]["recovery_rejected_capital"],1)
        self.assertEqual(a.positions[A].remaining,1)
        self.assertEqual(a.wallet,13)
        self.assertEqual(a.report()["equity_quote"],3)
        self.assertIsNone(a.positions[A].stop)

    def test_partial_realized_before_reinforcement_changes_zero(self):
        a=account()
        tick(a,side="LONG",hi="102")
        self.assertEqual(a.positions[A].hits,1)
        self.assertEqual(a.positions[A].remaining,D(".75"))
        self.assertEqual(a.wallet,D("200.1875"))
        tick(a,"80",side="LONG")
        p=a.positions[A]
        self.assertEqual(p.remaining,D("4.5"))
        self.assertAlmostEqual(p.average_entry,D("83.333333333333333333"),places=17)
        tick(a,"80",hi="84")
        r=a.report()
        self.assertEqual(r["closed_net_quote"],0)
        self.assertEqual(r["target_hits"],[1,0,0,0])
        self.assertEqual(r["records"][0]["fills"][-1]["fraction"],D("4.5"))

    def test_costs_and_funding_recovery_target_is_cycle_net(self):
        a=account(cost=True)
        tick(a,side="LONG")
        tick(a,"80",side="LONG",rate=".001")
        p=a.positions[A]
        self.assertGreater(p.break_even(a.terms.costs),p.average_entry)
        tick(a,"80",hi="84.22")
        self.assertEqual(a.report()["open"],1)
        tick(a,"80",hi="86",rate="-.002")
        r=a.report()
        self.assertEqual(r["recovery_zero"],1)
        self.assertGreaterEqual(r["closed_net_quote"],0)
        self.assertLess(r["closed_net_quote"],D("0.00000000001"))
        self.assertNotEqual(r["funding_quote"],0)
        self.assertGreater(r["fees_quote"],0)

    def test_no_initial_stop_in_recovery_and_mark_account_stress(self):
        a=account(bank="3")
        tick(a,side="LONG")
        self.assertFalse(tick(a,"94",side="LONG"))
        self.assertEqual(a.report()["status"],"account_stress_liquidated")
        self.assertEqual(a.report()["recovery_reinforced"],0)

    def test_checkpoint_roundtrip_preserves_reinforcement(self):
        a=account(cost=True)
        tick(a,side="LONG",hi="102")
        tick(a,"80",side="LONG",rate=".001")
        state=json.loads(json.dumps(a.state(),default=str))
        b=CrossAccount.restore(a.terms,stop_bps=None,order=a.order,state=state,closed=[])
        self.assertEqual(a.report(),b.report())
        for x in (a,b):
            tick(x,"80",hi="87",side="LONG")
        self.assertEqual(a.report(),b.report())
        self.assertEqual(a.report()["recovery_reinforced"],1)
        self.assertEqual(a.report()["recovery_zero"],1)
        # Include the closed record in a second persisted checkpoint.
        c=CrossAccount.restore(a.terms,stop_bps=None,order=a.order,
                state=json.loads(json.dumps(a.state(),default=str)),
                closed=json.loads(json.dumps(a.closed,default=str)))
        self.assertEqual(a.report(),c.report())

    def test_explicit_config_and_no_initial_stop_guard(self):
        path=Path(__file__).resolve().parents[1]/"docs/examples/d660_cross_benchmark.json"
        original=json.loads(path.read_bytes())
        d={**original,"stops_price_pct":[None],
           "recovery":{"multiplier":"3","post_stop_price_pct":"5"}}
        cfg=BenchmarkConfig.parse(json.dumps(d).encode())
        self.assertEqual(cfg.terms.recovery,RecoveryTerms(D(3),500))
        self.assertEqual(cfg.describe()["recovery"],d["recovery"])
        with self.assertRaises(DataValidationError):
            BenchmarkConfig.parse(json.dumps({**d,"stops_price_pct":["4",None]}).encode())
        with self.assertRaises(DataValidationError):
            BenchmarkConfig.parse(json.dumps({**d,"recovery":{"multiplier":"3","post_stop_price_pct":"0"}}).encode())
        self.assertIsNone(BenchmarkConfig.parse(path.read_bytes()).terms.recovery)

    def test_intrabar_order_does_not_hide_post_reinforcement_stop(self):
        for order,kind in (("adverse_first","recovery_stop"),("favorable_first","recovery_zero")):
            a=account(order=order)
            tick(a,side="LONG")
            tick(a,"80",lo="75",hi="86",side="LONG")
            self.assertEqual(a.report()["closed_by"],{kind:1})
