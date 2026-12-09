from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
import json
import os
import tempfile

from test_j4_paper_portfolio_finance_d619 import trade, T, ExitFill
from crypto_intelligence_agent.bybit_public_j1_transport import BoundedBybitPublicClient
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import (
    BAR, FIXTURE, PUBLIC, Request, build_funding_plan, assess_recent_funding, advance_recent_funding,
)
from crypto_intelligence_agent.j4_paper_protection_finance_d622 import (
    MarkWitness, protective_ratchet, reference_mark_risk, audit_winner_management,
)
from crypto_intelligence_agent.market_data import DataValidationError

E=(T//BAR+1)*BAR

def closed(side="LONG"):
    return replace(trade(side=side,opened=E-60000),
        exits=(ExitFill(E-10000,D(".5"),D(110 if side=="LONG" else 90)),
               ExitFill(E+60000,D(".5"),D(115 if side=="LONG" else 85))),
        checkpoint_ms=E+60000)

def active(side="LONG"):
    return replace(trade(side=side,opened=E-60000),
        exits=(ExitFill(E-10000,D(".5"),D(100.5 if side=="LONG" else 99.5)),),
        remaining=D(".5"),checkpoint_ms=E-10000)

class FinancialProtectionTests(TestCase):
    def test_longs_shorts_monotonic_candidate_and_preserved_stop(self):
        for side in ("LONG","SHORT"):
            a=active(side)
            p=protective_ratchet(a,tick_size=D(".01"))
            s=D(p["tightened_reference_stop_price_quote"])
            self.assertTrue(s>=a.stop if side=="LONG" else s<=a.stop)
            self.assertGreaterEqual(D(p["conditional_total_at_reference_stop_quote"]),
                                    D(p["conditional_total_at_original_stop_quote"]))
            self.assertFalse(p["stop_changed"])
            self.assertEqual(p["partial_checkpoint_tightenings"],1)
            self.assertGreaterEqual(D(p["conditional_total_at_reference_stop_quote"]),0)

    def test_no_partial_no_ratchet_and_closed_no_stop(self):
        a=replace(active(),exits=(),remaining=D(1))
        p=protective_ratchet(a)
        self.assertEqual(D(p["tightened_reference_stop_price_quote"]),a.stop)
        self.assertEqual(p["partial_checkpoint_tightenings"],0)
        self.assertIsNone(protective_ratchet(closed())["tightened_reference_stop_price_quote"])

    def test_mark_risk_fresh_vs_missing_future_and_stale(self):
        a=active()
        now=E
        w=MarkWitness(a.symbol,D(101),now-100,now-50)
        r=reference_mark_risk((a,),witnesses=(w,),as_of_ms=now,max_age_ms=3000,
                              bankroll=D(200),isolated_scenario_bps=(D(50),D("5.5")))
        self.assertEqual(D(r["gross_mark_exposure_quote"]),D("50.5"))
        self.assertEqual(D(r["unrealized_reference_quote"]),D(".5"))
        self.assertTrue(r["mark_coverage_complete"])
        for marks in ((),(replace(w,exchange_ms=now-4000),)):
            q=reference_mark_risk((a,),witnesses=marks,as_of_ms=now,max_age_ms=3000,bankroll=D(200))
            self.assertIsNone(q["reference_equity_before_funding_quote"])
        with self.assertRaises(DataValidationError):
            reference_mark_risk((a,),witnesses=(replace(w,received_ms=now+1),),
                                as_of_ms=now,max_age_ms=3000,bankroll=D(200))

    def test_winner_giveback_after_partial(self):
        a=replace(closed(),exits=(ExitFill(E-10000,D(".5"),D(110)),
                                  ExitFill(E+60000,D(".5"),D(85))))
        r=audit_winner_management((a,replace(active(),position_id="active")))
        self.assertEqual(r["closed_positive_then_nonpositive"],1)
        self.assertEqual(r["active_with_partial"],1)
        self.assertGreater(D(r["positive_peak_to_final_giveback_quote"]),0)

class RecentFundingTests(TestCase):
    def test_plan_frozen_closed_only_and_absence_unknown(self):
        a=closed()
        b=replace(a,position_id="two",side="SHORT")
        plan=build_funding_plan((a,b,replace(active(),position_id="active")),closed_before_ms=E+2*BAR)
        self.assertEqual(len(plan),1)
        report,pending=assess_recent_funding((a,b),evidence_directory=None,closed_before_ms=E+2*BAR)
        self.assertEqual(len(pending),1)
        self.assertIsNone(report["conditional_funding_cost_low_quote"])
        self.assertEqual(report["status_counts"]["published_rate_query_pending"],2)

    def test_real_client_requires_supervisor_before_any_io(self):
        c=BoundedBybitPublicClient(allow_derivatives_history_research=True)
        with self.assertRaises(DataValidationError):
            advance_recent_funding(traces=(closed(),),evidence_directory=Path("."),
                closed_before_ms=E+2*BAR,client=c,max_gets=1,wall_ms=lambda:E+3*BAR,
                deadline_ms=E+4*BAR,guard=lambda:True)
        self.assertEqual(c.requests_attempted,0)

    def test_owner_fixture_resume_rate_then_mark_and_credit_debit(self):
        if os.name!="posix" or not hasattr(os,"geteuid") or os.geteuid()==0:
            self.skipTest("owner-only archive")
        from urllib.parse import urlsplit,parse_qs
        a=closed();b=replace(closed("SHORT"),position_id="short")
        seen=[]
        def transport(url,limit):
            seen.append(url)
            parsed=urlsplit(url);q=parse_qs(parsed.query)
            if parsed.path.endswith("/funding/history"):
                rows=[{"symbol":a.symbol,"fundingRateTimestamp":str(E),"fundingRate":"0.001"}]
            else:
                start=int(q["start"][0]);end=int(q["end"][0])+1
                rows=[[str(t),"100","101","99","100"] for t in range(start,end,BAR)]
            return json.dumps({"retCode":0,"result":{"category":"linear","symbol":a.symbol,"list":rows}}).encode()
        with tempfile.TemporaryDirectory(prefix="cia-d621-") as tmp:
            home=Path(tmp)
            home.chmod(0o700)
            c=BoundedBybitPublicClient(transport=transport,allow_derivatives_history_research=True)
            args=dict(traces=(a,b),evidence_directory=home,closed_before_ms=E+2*BAR,
                      client=c,max_gets=1,wall_ms=lambda:E+3*BAR,deadline_ms=E+4*BAR,guard=lambda:True)
            first=advance_recent_funding(**args)
            self.assertEqual(first["injected_gets"],1)
            self.assertIsNone(first["conditional_funding_cost_low_quote"])
            second=advance_recent_funding(**args)
            self.assertEqual(second["injected_gets"],1)
            self.assertEqual(second["resolved_closed_positions"],2)
            self.assertEqual(second["observed_exposed_events"],2)
            self.assertEqual(D(second["conditional_funding_cost_low_quote"]),D("-.001"))
            self.assertEqual(D(second["conditional_funding_cost_high_quote"]),D(".001"))
            from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import replay_portfolio
            cash=D(replay_portfolio((a,b),bankroll=D(200))["cashflow_before_funding_quote"])
            self.assertEqual(D(second["covered_subset_cashflow_before_funding_quote"]),cash)
            self.assertEqual(D(second["conditional_net_after_funding_low_quote"]),cash-D(".001"))
            self.assertEqual(D(second["conditional_net_after_funding_high_quote"]),cash+D(".001"))
            position_funding={}
            partial,_=assess_recent_funding((a,b,replace(active(),position_id="active")),
                    evidence_directory=home,closed_before_ms=E+2*BAR,source_mode=FIXTURE,
                    position_funding=position_funding)
            self.assertEqual(set(position_funding),{a.position_id,b.position_id})
            self.assertGreater(position_funding[a.position_id][0],D(0))
            self.assertLess(position_funding[b.position_id][1],D(0))
            self.assertEqual(sum(x[0] for x in position_funding.values()),D("-.001"))
            self.assertEqual(sum(x[1] for x in position_funding.values()),D(".001"))
            self.assertIsNone(partial["conditional_net_after_funding_low_quote"])
            self.assertEqual(D(partial["covered_subset_conditional_net_after_funding_low_quote"]),cash-D(".001"))
            self.assertFalse(second["funding_settlement_verified"])
            self.assertEqual(advance_recent_funding(**args)["injected_gets"],0)
            self.assertEqual(len(seen),2)
            with self.assertRaises(DataValidationError):
                assess_recent_funding((a,b),evidence_directory=home,closed_before_ms=E+2*BAR,source_mode=PUBLIC)

    def test_incomplete_mark_preserved_and_not_retried(self):
        if os.name!="posix" or not hasattr(os,"geteuid") or os.geteuid()==0:
            self.skipTest("owner-only archive")
        from urllib.parse import urlsplit
        seen=[]
        a=closed()
        def transport(url,limit):
            seen.append(url)
            rows=[{"symbol":a.symbol,"fundingRateTimestamp":str(E),"fundingRate":"0.001"}] if urlsplit(url).path.endswith("/funding/history") else []
            return json.dumps({"retCode":0,"result":{"category":"linear","symbol":a.symbol,"list":rows}}).encode()
        with tempfile.TemporaryDirectory(prefix="cia-d621-gap-") as tmp:
            home=Path(tmp)
            home.chmod(0o700)
            c=BoundedBybitPublicClient(transport=transport,allow_derivatives_history_research=True)
            args=dict(traces=(a,),evidence_directory=home,closed_before_ms=E+2*BAR,
                      client=c,max_gets=5,wall_ms=lambda:E+3*BAR,deadline_ms=E+4*BAR,guard=lambda:True)
            first=advance_recent_funding(**args)
            self.assertEqual(first["injected_gets"],2)
            self.assertEqual(first["status_counts"]["incomplete_mark_page_encountered"],1)
            self.assertIsNone(first["conditional_funding_cost_low_quote"])
            self.assertEqual(advance_recent_funding(**args)["injected_gets"],0)
            self.assertEqual(len(seen),2)

    def test_guard_false_prevents_fixture_get(self):
        if os.name!="posix" or not hasattr(os,"geteuid") or os.geteuid()==0:
            self.skipTest("owner-only archive")
        with tempfile.TemporaryDirectory(prefix="cia-d621-guard-") as tmp:
            c=BoundedBybitPublicClient(transport=lambda url,limit:self.fail("unexpected GET"),
                                        allow_derivatives_history_research=True)
            r=advance_recent_funding(traces=(closed(),),evidence_directory=Path(tmp),
                closed_before_ms=E+2*BAR,client=c,max_gets=1,wall_ms=lambda:E+3*BAR,
                deadline_ms=E+4*BAR,guard=lambda:False)
            self.assertEqual(r["injected_gets"],0)
            self.assertEqual(r["pending_requests"],1)


    def test_frozen_plan_resume_and_tamper_detection(self):
        from crypto_intelligence_agent.j4_paper_recent_funding_d621 import (
            frozen_plan,decode_frozen_plan,confirm_frozen_inventory,
        )
        a=closed()
        b=replace(active(),position_id="active")
        raw=frozen_plan((a,b),inventory_sha256="a"*64,closed_before_ms=E+2*BAR)
        traces,cutoff,digest,inventory=decode_frozen_plan(raw)
        self.assertEqual(traces,(a,))
        self.assertEqual(cutoff,E+2*BAR)
        self.assertEqual(inventory,"a"*64)
        self.assertTrue(confirm_frozen_inventory(traces,(a,b)))
        with self.assertRaises(DataValidationError):
            confirm_frozen_inventory(traces,(replace(a,entry_price=D(101)),b))
        with self.assertRaises(DataValidationError):
            decode_frozen_plan(raw.replace(b'"100"',b'"101"',1))


    def test_immutable_private_plan_resume(self):
        if os.name!="posix" or not hasattr(os,"geteuid") or os.geteuid()==0:
            self.skipTest("owner-only plan")
        from crypto_intelligence_agent.j4_paper_recent_funding_d621 import (
            frozen_plan,persist_frozen_plan,read_frozen_plan,
        )
        a=closed()
        raw=frozen_plan((a,),inventory_sha256="a"*64,closed_before_ms=E+2*BAR)
        with tempfile.TemporaryDirectory(prefix="cia-d621-plan-") as tmp:
            home=Path(tmp)
            digest,written=persist_frozen_plan(home,raw)
            self.assertTrue(written)
            self.assertEqual(read_frozen_plan(home,digest)[0],(a,))
            self.assertEqual(persist_frozen_plan(home,raw),(digest,False))

    def test_losing_partial_does_not_tighten_winner_stop(self):
        a=replace(active(),exits=(ExitFill(E-10000,D(".5"),D(95)),))
        result=protective_ratchet(a)
        self.assertEqual(result["partial_checkpoint_tightenings"],0)
        self.assertEqual(D(result["tightened_reference_stop_price_quote"]),a.stop)
