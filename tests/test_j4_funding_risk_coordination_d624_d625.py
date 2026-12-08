"""D624/D625: shared lease, durable batch claims, exact tier evidence."""
from contextlib import nullcontext
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
from unittest import TestCase,skipUnless
from unittest.mock import patch
import json
import os
import tempfile

from crypto_intelligence_agent import j4_shared_rest_lease_d624 as lease
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent.bybit_public_j1_transport import BoundedBybitPublicClient,J1BybitCaptureError,risk_limit_url,tickers_url
from crypto_intelligence_agent.j3_local_supervisor_d558 import Coverage,initial_state
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.j4_public_risk_tiers_d625 import (
    parse_snapshot,decode_snapshot,archive_snapshot,read_latest_snapshots,reference_public_tier_risk,
    FIXTURE,PUBLIC,
)
from crypto_intelligence_agent.j4_paper_protection_finance_d622 import MarkWitness
from crypto_intelligence_agent.market_data import DataValidationError
from test_j4_paper_funding_protection_d621_d622 import active,closed,E,BAR

START=500_000*3_600_000+18*60_000
PLAN="a"*64
ACT={"schema":sup.ACTIVATION_SCHEMA,"plan_sha256":PLAN,"motor_commit":"b"*40}

class ClaimTests(TestCase):
    def test_activation_and_claim_roundtrip_and_no_duplicate_slot(self):
        self.assertEqual(sup.decode_activation(canonical(ACT)),ACT)
        with self.assertRaises(DataValidationError):
            sup.decode_activation(canonical(ACT)+b"\n")
        initial=sup.BatchState(PLAN)
        self.assertIsNone(sup.claim_batch(initial,START-1000))
        claim=sup.claim_batch(initial,START)
        self.assertEqual(sup.decode_batch(claim.encode()),claim)
        self.assertEqual(claim.mode,"inflight")
        ready=sup.settle_batch(claim,gets=47,pending=2,resolved_complete=False)
        self.assertEqual(ready.public_gets,47)
        self.assertIsNone(sup.claim_batch(ready,START+1000))
        next_claim=sup.claim_batch(ready,START+18*60_000)
        final=sup.settle_batch(next_claim,gets=2,pending=0,resolved_complete=True)
        self.assertEqual(final.mode,"complete")
        self.assertEqual(final.public_gets,49)
        self.assertIsNone(sup.claim_batch(final,START+3_600_000))
        gaps=sup.settle_batch(next_claim,gets=2,pending=0,resolved_complete=False)
        self.assertEqual(gaps.mode,"complete_with_gaps")

    def test_guard_missing_activation_and_stale_claim(self):
        self.assertTrue(sup.rest_guard_allows(Path("."),None,START))
        pending=sup.claim_batch(sup.BatchState(PLAN),START)
        with patch.object(sup,"load_batch",return_value=pending):
            self.assertFalse(sup.rest_guard_allows(Path("."),ACT,START+10))
            with patch.object(lease,"motor_rest_lease",return_value=nullcontext()):
                self.assertTrue(sup.rest_guard_allows(Path("."),ACT,pending.deadline_ms+1))
            with patch.object(lease,"motor_rest_lease",side_effect=J1BybitCaptureError("busy")):
                self.assertFalse(sup.rest_guard_allows(Path("."),ACT,pending.deadline_ms+1))

    def test_only_real_coordinated_client_and_no_get_when_busy(self):
        with self.assertRaises(ValueError):
            BoundedBybitPublicClient(transport=lambda u,n:b"{}",serialize_with_history=True)
        c=BoundedBybitPublicClient(serialize_with_history=True)
        with patch.object(lease,"motor_rest_lease",side_effect=J1BybitCaptureError("busy")), \
             patch("crypto_intelligence_agent.bybit_public_j1_transport._network_get") as network:
            with self.assertRaises(J1BybitCaptureError):
                c.get(tickers_url())
            network.assert_not_called()
        self.assertEqual(c.requests_attempted,0)

    def test_interrupted_claim_is_latched_not_retried(self):
        pending=sup.claim_batch(sup.BatchState(PLAN),START)
        saved=[];events=[]
        with patch.object(sup,"load_batch",return_value=pending), \
             patch.object(sup,"save_batch",side_effect=lambda home,state:saved.append(state)), \
             patch.object(sup,"advance_recent_funding") as get:
            code=sup.tick_recent(activation=ACT,annual_state=None,state_home=Path("."),
                 evidence_home=Path("."),paper_home=Path("."),now_ms=lambda:START,
                 j1_gate=lambda:True,interlock_verified=lambda:True,
                 emit=lambda **v:events.append(v))
            self.assertEqual(code,0)
            get.assert_not_called()
        self.assertEqual(saved[-1].mode,"halted")
        self.assertEqual(saved[-1].reason,"interrupted_claim")

    def test_existing_annual_active_or_missing_interlock_no_get(self):
        initial=initial_state("a"*64,"b"*64,Coverage(1,2,1,2),START-1,0)
        final=replace(initial,coverage=Coverage(2,2,2,2),mode="complete",reason="annual_acquisition_complete")
        for annual,gate in ((initial,True),(final,False)):
            with patch.object(sup,"load_batch",return_value=sup.BatchState(PLAN)), \
                 patch.object(sup,"read_frozen_plan") as plan,patch.object(sup,"advance_recent_funding") as get:
                self.assertEqual(sup.tick_recent(activation=ACT,annual_state=annual,state_home=Path("."),
                   evidence_home=Path("."),paper_home=Path("."),now_ms=lambda:START,
                   j1_gate=lambda:True,interlock_verified=lambda:gate,emit=lambda **v:None),0)
                plan.assert_not_called();get.assert_not_called()

    def test_claim_written_before_network_and_annual_unchanged(self):
        initial=initial_state("a"*64,"b"*64,Coverage(2,2,2,2),START-1,0)
        annual=replace(initial,mode="complete",reason="annual_acquisition_complete")
        saved=[];events=[]
        def collect(**kw):
            self.assertEqual(saved[-1].mode,"inflight")
            self.assertTrue(kw["guard"]())
            self.assertEqual(kw["max_gets"],50)
            kw["client"].requests_attempted=3
            return {"pending_requests":0,"all_filled_positions_conditionally_covered":True}
        a=closed()
        with patch.object(sup,"load_batch",return_value=sup.BatchState(PLAN)), \
             patch.object(sup,"save_batch",side_effect=lambda h,s:saved.append(s)), \
             patch.object(sup,"read_frozen_plan",return_value=((a,),E+2*BAR,PLAN,"f"*64)), \
             patch.object(sup,"read_traces",return_value=((a,),"f"*64)), \
             patch.object(sup,"assess_recent_funding",return_value=({},("one",))), \
             patch.object(sup,"advance_recent_funding",side_effect=collect):
            code=sup.tick_recent(activation=ACT,annual_state=annual,state_home=Path("."),
                 evidence_home=Path("."),paper_home=Path("."),now_ms=lambda:START,
                 j1_gate=lambda:True,interlock_verified=lambda:True,emit=lambda **v:events.append(v))
        self.assertEqual(code,0);self.assertEqual(saved[-1].mode,"complete")
        self.assertEqual(saved[-1].public_gets,3)
        self.assertTrue(events[-1]["annual_state_unchanged"])

@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class RealLockTests(TestCase):
    def test_same_existing_lock_excludes_and_releases(self):
        import fcntl
        with tempfile.TemporaryDirectory(prefix="cia-d624-lock-") as tmp:
            p=Path(tmp)/"existing.lock"
            p.touch(mode=0o600)
            p.chmod(0o600)
            with patch.object(lease,"HISTORY_LOCK",p):
                fd=os.open(p,os.O_RDONLY)
                try:
                    fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
                    with self.assertRaises(J1BybitCaptureError):
                        with lease.motor_rest_lease():
                            self.fail("overlap")
                finally:
                    os.close(fd)
                with lease.motor_rest_lease():
                    self.assertTrue(p.exists())

def payload(symbol="BTCUSDT",time=E-100):
    return {"retCode":0,"time":time,"result":{"category":"linear","nextPageCursor":"",
        "list":[{"symbol":symbol,"id":1,"riskLimitValue":"1000","maintenanceMargin":"0.005",
                 "initialMargin":"0.01","maxLeverage":"100","mmDeduction":"0","isLowestRisk":1},
                {"symbol":symbol,"id":2,"riskLimitValue":"2000","maintenanceMargin":D("0.01"),
                 "initialMargin":"0.02","maxLeverage":"50","mmDeduction":"5","isLowestRisk":0}]}}

def snap(p=None,source=FIXTURE,at=E-50):
    return parse_snapshot(payload() if p is None else p,symbol="BTCUSDT",
            received_at_ms=at,source_mode=source,raw_sha256="a"*64)

class TierTests(TestCase):
    def test_public_endpoint_optin_origin_and_exact_decimal(self):
        url=risk_limit_url("BTCUSDT")
        for c in (BoundedBybitPublicClient(transport=lambda u,l:b"{}"),
                  BoundedBybitPublicClient(transport=lambda u,l:b"{}",allow_risk_tier_research=True)):
            with self.assertRaises(J1BybitCaptureError):
                c.get(url+"&cursor=bad")
            self.assertEqual(c.requests_attempted,0)
        c=BoundedBybitPublicClient(transport=lambda u,l:json.dumps(payload(),default=str).encode(),
                                   allow_risk_tier_research=True)
        _,p=c.get(url)
        self.assertEqual(snap(p).tiers[0].maintenance_ratio,D(".005"))
        self.assertEqual(c.requests_attempted,1)
        s=snap()
        self.assertEqual(decode_snapshot(s.encode()),s)

    def test_malformed_or_incomplete_schedule_never_accepted(self):
        for alter in (
            lambda p:p["result"].update(nextPageCursor="more"),
            lambda p:p["result"]["list"][0].update(symbol="ETHUSDT"),
            lambda p:p["result"]["list"][0].update(maintenanceMargin=0.005),
            lambda p:p["result"]["list"][0].update(maintenanceMargin="0.5"),
            lambda p:p["result"]["list"][1].update(riskLimitValue="1000"),
        ):
            p=payload();alter(p)
            with self.assertRaises(DataValidationError):
                snap(p)

    def test_piecewise_and_missing_data_do_not_claim_liquidation(self):
        t=active()
        w=MarkWitness(t.symbol,D(101),E-100,E-50)
        args=dict(traces=(t,),witnesses=(w,),snapshots=(snap(),),as_of_ms=E,source_mode=FIXTURE)
        q=reference_public_tier_risk(**args)
        self.assertEqual(q["positions_with_threshold"],1)
        self.assertGreater(D(q["minimum_conditional_distance_pct"]),0)
        self.assertFalse(q["liquidation_verified"])
        for change in ({"witnesses":()},{"snapshots":()},{"witnesses":(replace(w,exchange_ms=E-4000),)}):
            self.assertIsNone(reference_public_tier_risk(**{**args,**change})["minimum_conditional_distance_pct"])
        # D631: missing fields remain absent in evidence; documented
        # deductions are a labeled calculation, never a published value.
        p=payload();p["result"]["list"][0]["mmDeduction"]=""
        missing=snap(p);raw=missing.encode()
        q2=reference_public_tier_risk(**{**args,"snapshots":(missing,)})
        self.assertEqual(q2["positions_with_threshold"],1)
        self.assertEqual(q2["minimum_conditional_distance_pct"],q["minimum_conditional_distance_pct"])
        self.assertEqual(q2["positions_using_formula_reconciled_schedule"],1)
        self.assertEqual(q2["positions_threshold_deduction_derived"],1)
        self.assertEqual(q2["positions_threshold_deduction_published"],0)
        self.assertFalse(q2["derived_deductions_are_published"])
        self.assertEqual(missing.encode(),raw)
        self.assertIsNone(decode_snapshot(raw).tiers[0].mm_deduction_quote)
        p["result"]["list"][1]["mmDeduction"]="4"
        conflict=reference_public_tier_risk(**{**args,"snapshots":(snap(p),)})
        self.assertEqual(conflict["deduction_published_conflict"],1)
        self.assertIsNone(conflict["minimum_conditional_distance_pct"])
        with self.assertRaises(DataValidationError):
            reference_public_tier_risk(**{**args,"source_mode":PUBLIC})
        outside=replace(w,price=D(5000))
        self.assertEqual(reference_public_tier_risk(**{**args,"witnesses":(outside,)})["outside_public_limit"],1)

    def test_d631_progressive_deduction_upper_tier_and_conflict(self):
        from crypto_intelligence_agent.j4_public_risk_tiers_d625 import formula_deduction_reference
        p=payload()
        p["result"]["list"][0].pop("mmDeduction")
        p["result"]["list"][1].pop("mmDeduction")
        p["result"]["list"].append({
            "symbol":"BTCUSDT","id":3,"riskLimitValue":"3000",
            "maintenanceMargin":"0.015","initialMargin":"0.025",
            "maxLeverage":"40","mmDeduction":"15","isLowestRisk":0})
        s=snap(p)
        self.assertEqual(formula_deduction_reference(s),((D(0),D(5),D(15)),2))
        self.assertEqual([x.mm_deduction_quote for x in s.tiers],[None,None,D(15)])
        # A sizeable LONG in tier 2; liquidation threshold remains in tier 2.
        original=active()
        t=replace(original,units=D(15),exits=(),remaining=D(15),margin=D(30),
                  leverage=50)
        w=MarkWitness(t.symbol,D(100),E-100,E-50)
        args=dict(traces=(t,),witnesses=(w,),snapshots=(s,),as_of_ms=E,source_mode=FIXTURE)
        r=reference_public_tier_risk(**args)
        self.assertEqual(r["positions_with_threshold"],1)
        self.assertEqual(r["positions_threshold_deduction_derived"],1)
        self.assertEqual(sum(r["original_stop_relations"].values()),1)
        p["result"]["list"][0]["mmDeduction"]="0"
        p["result"]["list"][1]["mmDeduction"]="5"
        complete=reference_public_tier_risk(**{**args,"snapshots":(snap(p),)})
        self.assertEqual(r["minimum_conditional_distance_pct"],complete["minimum_conditional_distance_pct"])
        self.assertEqual(complete["positions_threshold_deduction_published"],1)
        self.assertEqual(complete["positions_using_formula_reconciled_schedule"],0)
        # Contradiction in a tier not used by the position still invalidates
        # the entire schedule; no silently corrected publication.
        p["result"]["list"][2]["mmDeduction"]="14"
        bad=snap(p)
        self.assertEqual(formula_deduction_reference(bad)[0],None)
        result=reference_public_tier_risk(**{**args,"snapshots":(bad,)})
        self.assertEqual(result["deduction_published_conflict"],1)
        self.assertFalse(result["complete_active_reference_coverage"])

    @skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
    def test_private_archive_causal_and_no_fixture_promotion(self):
        with tempfile.TemporaryDirectory(prefix="cia-d625-") as tmp:
            home=Path(tmp)
            s=snap()
            archive_snapshot(home,s)
            self.assertEqual(read_latest_snapshots(home,symbols=(s.symbol,),as_of_ms=E,source_mode=FIXTURE),(s,))
            self.assertEqual(read_latest_snapshots(home,symbols=(s.symbol,),as_of_ms=E-100,source_mode=FIXTURE),())
            with self.assertRaises(DataValidationError):
                read_latest_snapshots(home,symbols=(s.symbol,),as_of_ms=E,source_mode=PUBLIC)
