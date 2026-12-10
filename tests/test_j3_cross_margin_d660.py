"""Only synthetic functional checks; no market benchmark."""
from decimal import Decimal as D
import json
from pathlib import Path
from unittest import TestCase
from crypto_intelligence_agent.j3_cross_margin_d660 import (
    CrossAccount,CrossTerms,CostTerms,MarketBar,FIVE_MS,Terms)
from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig
from crypto_intelligence_agent.market_data import DataValidationError

T=1790000100000
T-=T%FIVE_MS
A="BTCUSDT";B="ETHUSDT"
def terms(bank="200",cost=False):
    return CrossTerms(D(bank),Terms(D(1),50,tuple(map(D,(150,300,500,1000))),tuple(map(D,(25,25,25,25))),D(50)),
        CostTerms(cost,D(6) if cost else D(0),D(6) if cost else D(0),D(0),D(0),
                  "observed_open_mark" if cost else "zero_assumption"))
def bar(at,lo="99.9",hi="100.1",cl="100",op="100",*,rate=None,covered=True,mark=None):
    trade=tuple(map(D,(op,hi,lo,cl)))
    return MarketBar(at,trade,trade if mark is None else tuple(map(D,mark)),None if rate is None else D(rate),covered)
def account(bank="200",stop=300,order="adverse_first",cost=False):
    return CrossAccount(terms(bank,cost),stop_bps=stop,order=order,start=T)
def signal(s,side="LONG"):return (s,side,"lateral")

class CrossTests(TestCase):
    def test_requested_three_percent_stop_is_loss_150_not_one_dollar(self):
        a=account()
        self.assertTrue(a.advance(T,{A:bar(T,lo="96.9",cl="97")},[signal(A)]))
        r=a.report()
        self.assertEqual(r["closed_net_quote"],D("-1.5"))
        self.assertEqual(r["wallet_quote"],D("198.5"))
        self.assertEqual(r["closed_by"],{"stop":1})
        self.assertIsNone(r["account_breach"])
        self.assertEqual(r["records"][0]["return_realized_on_initial_invested_pct"],D(-150))

    def test_cross_does_not_liquidate_after_two_percent_with_available_balance(self):
        a=account(stop=None)
        self.assertTrue(a.advance(T,{A:bar(T,lo="95",cl="95")},[signal(A)]))
        r=a.report()
        self.assertEqual(r["open"],1);self.assertEqual(r["wallet_quote"],200)
        self.assertEqual(r["unrealized_quote"],D("-2.5"))
        self.assertEqual(r["equity_quote"],D("197.5"))
        self.assertEqual(r["maintenance_margin_quote"],D(".2375"))

    def test_cross_loss_uses_shared_wallet_for_next_entry(self):
        a=account(bank="2",stop=300)
        a.advance(T,{A:bar(T,lo="97",cl="97")},[signal(A)])
        self.assertEqual(a.wallet,D(".5"))
        a.advance(T+FIVE_MS,{B:bar(T+FIVE_MS)},[signal(B)])
        self.assertEqual(a.counts["insufficient_capital"],1);self.assertEqual(a.report()["open"],0)

    def test_simultaneous_positions_joint_maintenance(self):
        a=account(bank="3",stop=None)
        a.advance(T,{A:bar(T),B:bar(T)},[signal(B),signal(A)])
        self.assertEqual(a.report()["open"],2)
        self.assertFalse(a.advance(T+FIVE_MS,{A:bar(T+FIVE_MS,lo="97",cl="97"),B:bar(T+FIVE_MS,lo="97",cl="97")},[]))
        r=a.report()
        self.assertEqual(r["status"],"account_stress_liquidated")
        self.assertEqual(r["account_breach"]["equity_quote"],0)
        self.assertEqual(r["account_breach"]["maintenance_margin_quote"],D(".485"))
        self.assertEqual(r["wallet_quote"],0)
        self.assertEqual(r["closed_by"],{"account_stress_close":2})

    def test_short_three_percent_loss(self):
        a=account()
        a.advance(T,{A:bar(T,hi="103.1",cl="103")},[signal(A,"SHORT")])
        self.assertEqual(a.report()["closed_net_quote"],D("-1.5"))

    def test_four_partials_and_no_time_limit(self):
        a=account(stop=None)
        a.advance(T,{A:bar(T)},[signal(A)])
        for i in range(1,22*24*12):
            t=T+i*FIVE_MS
            a.advance(t,{A:bar(t)},[])
        t=a.next_at
        a.advance(t,{A:bar(t,hi="111",cl="110")},[])
        r=a.report()
        self.assertEqual(r["closed_net_quote"],D("2.4375"))
        self.assertEqual(r["target_hits"],[1,1,1,1])
        self.assertGreater(r["longest_closed_ms"],22*86400000)

    def test_partial_releases_margin_and_stop_only_remaining(self):
        a=account()
        a.advance(T,{A:bar(T,hi="102",cl="102")},[signal(A)])
        r=a.report()
        self.assertEqual(r["open_realized_net_quote"],D(".1875"))
        self.assertEqual(r["initial_margin_quote"],D(".765"))
        t=a.next_at
        a.advance(t,{A:bar(t,op="102",hi="102",lo="96",cl="97")},[])
        r=a.report()
        self.assertEqual(r["closed_net_quote"],D("-.9375"))
        self.assertEqual(r["wallet_quote"],D("199.0625"))

    def test_open_gain_not_counted_as_closed_win_and_missing_mark_stops_account(self):
        a=account(stop=None)
        a.advance(T,{A:bar(T,hi="101.4",cl="101")},[signal(A)])
        self.assertFalse(a.advance(a.next_at,{},[signal(B)]))
        r=a.report()
        self.assertEqual(r["status"],"unresolved_data_gap")
        self.assertEqual(r["wins"],0);self.assertEqual(r["open"],1)
        self.assertEqual(r["equity_quote"],D("200.5"))
        self.assertEqual(r["reason"]["symbols"],[A,B])

    def test_cost_switch_preserves_gross_and_reconciles_funding(self):
        a=account(cost=True,stop=300);b=account(cost=False,stop=300)
        for x in (a,b):
            x.advance(T,{A:bar(T)},[signal(A)])
            x.advance(x.next_at,{A:bar(x.next_at,lo="96",cl="97",rate=".001")},[])
        gross=b.report();net=a.report()
        self.assertEqual(net["gross_realized_quote"],gross["gross_realized_quote"])
        self.assertEqual(net["gross_realized_quote"],D("-1.5"))
        self.assertEqual(net["fees_quote"],D(".0591"))
        self.assertEqual(net["funding_quote"],D(".05"))
        self.assertEqual(net["closed_net_quote"],D("-1.6091"))
        self.assertEqual(gross["fees_quote"],0)
        self.assertEqual(gross["funding_quote"],0)

    def test_cost_on_uncovered_funding_not_zero(self):
        a=account(cost=True)
        self.assertFalse(a.advance(T,{A:bar(T,covered=False)},[signal(A)]))
        self.assertEqual(a.report()["status"],"unresolved_data_gap")
        self.assertEqual(a.report()["open"],0)

    def test_deterministic_simultaneous_capital_admission(self):
        a=account(bank="1",stop=None)
        a.advance(T,{A:bar(T),B:bar(T)},[signal(B),signal(A)])
        self.assertEqual(set(a.positions),{A})
        self.assertEqual(a.counts["insufficient_capital"],1)

    def test_example_contract_and_explicit_cross_guard(self):
        p=Path(__file__).resolve().parents[1]/"docs/examples/d660_cross_benchmark.json"
        c=BenchmarkConfig.parse(p.read_bytes())
        self.assertEqual(c.terms.bankroll,D(200))
        self.assertEqual(c.stops,(400,500,600,None))
        self.assertEqual(c.terms.position.nominal,D(50))
        self.assertFalse(c.terms.costs.enabled)
        doc=json.loads(p.read_bytes())
        for field,val in (("margin_mode","isolated"),("bankroll_quote","0.5"),("days",54)):
            with self.assertRaises(DataValidationError):
                BenchmarkConfig.parse(json.dumps({**doc,field:val}).encode())
