"""D635: ordered disjoint funding cohorts, no market network in tests."""
from dataclasses import replace
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import os
import tempfile
from unittest import TestCase,skipUnless
from unittest.mock import patch

from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent import j4_funding_cohorts_d635 as cohort
from crypto_intelligence_agent.j3_local_supervisor_d558 import Coverage,initial_state
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.market_data import DataValidationError
from test_j4_paper_funding_protection_d621_d622 import active,closed,E,BAR

A="a"*64
B="b"*64
C="c"*64
START=500_000*3_600_000+18*60_000
OLD_ACT={"schema":sup.ACTIVATION_SCHEMA,"plan_sha256":A,"motor_commit":"d"*40}
PRIMARY=sup.settle_batch(sup.claim_batch(sup.BatchState(A),START),
    gets=50,pending=0,resolved_complete=True)

def marker(*plans):
    return {"schema":sup.COHORT_ACTIVATION_SCHEMA,"plan_sha256":A,"motor_commit":"e"*40,
            "primary_batch_sha256":sha256(PRIMARY.encode()).hexdigest(),
            "supplemental_plan_sha256s":list(plans)}

def load_with(states):
    def load(home,plan,*,supplemental=False):
        if plan==A:
            assert not supplemental
            return states.get(A,PRIMARY)
        assert supplemental
        return states[plan]
    return patch.object(sup,"load_batch",side_effect=load)

def terminal(plan,slot=START+18*60_000,mode="complete"):
    s=sup.claim_batch(sup.BatchState(plan),slot)
    return replace(s,mode=mode,reason="no_pending_requests" if mode.startswith("complete") else
                   "network_or_evidence_failure",public_gets=3)


class ActivationTests(TestCase):
    def test_v1_unchanged_v2_exact_and_duplicate_rejected(self):
        self.assertEqual(sup.decode_activation(canonical(OLD_ACT)),OLD_ACT)
        a=marker(B,C)
        self.assertEqual(sup.decode_activation(canonical(a)),a)
        for bad in (marker(),marker(A),marker(B,B),marker("X"*64),
                    {**a,"primary_batch_sha256":"0"*63},
                    {**a,"supplemental_plan_sha256s":None},
                    {**a,"unknown":1}):
            with self.subTest(bad=bad),self.assertRaises(DataValidationError):
                sup.decode_activation(canonical(bad))

    def test_primary_bytes_pinned_and_prior_failure_cannot_be_skipped(self):
        a=marker(B,C)
        with load_with({B:sup.BatchState(B),C:sup.BatchState(C)}):
            self.assertEqual(sup.active_funding_batch(Path("."),a),
                             (sup.BatchState(B),True,PRIMARY.last_slot_ms))
        for bad in (replace(PRIMARY,mode="halted"),
                    replace(PRIMARY,public_gets=49)):
            with load_with({A:bad,B:sup.BatchState(B),C:sup.BatchState(C)}):
                with self.assertRaises(DataValidationError):
                    sup.active_funding_batch(Path("."),a)
        for mode in ("halted","complete_with_gaps"):
            stop=terminal(B,mode=mode)
            with load_with({B:stop,C:sup.BatchState(C)}):
                self.assertEqual(sup.active_funding_batch(Path("."),a)[0],stop)
            with load_with({B:stop,C:terminal(C,START+3_600_000)}):
                with self.assertRaises(DataValidationError):
                    sup.active_funding_batch(Path("."),a)
        with load_with({B:terminal(B),C:sup.BatchState(C)}):
            state,supplemental,prior=sup.active_funding_batch(Path("."),a)
            self.assertEqual(state.plan_sha256,C)
            self.assertTrue(supplemental)
            self.assertEqual(prior,terminal(B).last_slot_ms)
        with load_with({B:terminal(B),C:terminal(C)}):
            with self.assertRaises(DataValidationError):
                sup.active_funding_batch(Path("."),a)

    def test_shared_guard_and_interrupted_supplement_claim(self):
        a=marker(B)
        inflight=sup.claim_batch(sup.BatchState(B),START+18*60_000)
        saved=[]
        with load_with({B:inflight}),patch.object(sup,"save_batch",side_effect=lambda h,s,**kw:saved.append((s,kw))), \
             patch.object(sup,"advance_recent_funding") as get:
            self.assertFalse(sup.rest_guard_allows(Path("."),a,inflight.last_slot_ms+1))
            self.assertEqual(sup.tick_recent(activation=a,annual_state=None,state_home=Path("."),
                evidence_home=Path("."),paper_home=Path("."),now_ms=lambda:START,
                j1_gate=lambda:True,interlock_verified=lambda:True,emit=lambda **kw:None),0)
            get.assert_not_called()
        self.assertEqual(saved[0][0].mode,"halted")
        self.assertEqual(saved[0][0].reason,"interrupted_claim")
        self.assertEqual(saved[0][1],{"supplemental":True})

    def test_single_slot_across_cohorts_and_separate_durable_claim(self):
        a=marker(B)
        row=closed();other=replace(row,position_id="other")
        annual=replace(initial_state(A,C,Coverage(2,2,2,2),START-1,0),
            mode="complete",reason="annual_acquisition_complete")
        args=dict(activation=a,annual_state=annual,state_home=Path("."),
            evidence_home=Path("."),paper_home=Path("."),j1_gate=lambda:True,
            interlock_verified=lambda:True,emit=lambda **kw:None)
        saved=[]
        def collect(**kw):
            self.assertEqual(saved[-1][0].mode,"inflight")
            self.assertEqual(saved[-1][0].plan_sha256,B)
            self.assertEqual(saved[-1][1],{"supplemental":True})
            self.assertEqual(kw["traces"],(other,))
            self.assertEqual(kw["max_gets"],50)
            self.assertTrue(kw["guard"]())
            kw["client"].requests_attempted=2
            return {"pending_requests":0,"all_filled_positions_conditionally_covered":True}
        plans=(((row,),E+2*BAR,A,C),((other,),E+3*BAR,B,C))
        with load_with({B:sup.BatchState(B)}), \
             patch.object(sup,"save_batch",side_effect=lambda h,s,**kw:saved.append((s,kw))), \
             patch.object(sup,"read_traces",return_value=((row,other),C)), \
             patch.object(cohort,"read_cohorts",return_value=plans) as read, \
             patch.object(sup,"assess_recent_funding",side_effect=[
                 ({"all_filled_positions_conditionally_covered":True},()),
                 ({},("pending",))]), \
             patch.object(sup,"advance_recent_funding",side_effect=collect) as get:
            self.assertEqual(sup.tick_recent(**args,now_ms=lambda:START),0)
            read.assert_not_called();get.assert_not_called()
            self.assertEqual(saved,[])
            self.assertEqual(sup.tick_recent(**args,now_ms=lambda:START+18*60_000),0)
            self.assertEqual(get.call_count,1)
        self.assertEqual(saved[-1][0].mode,"complete")
        self.assertEqual(saved[-1][0].public_gets,2)
        self.assertTrue(all(s.plan_sha256==B and kw["supplemental"] for s,kw in saved))
        self.assertEqual(PRIMARY.public_gets,50)

    def test_old_evidence_missing_prevents_new_claim(self):
        a=marker(B);row=closed();other=replace(row,position_id="other")
        annual=replace(initial_state(A,C,Coverage(2,2,2,2),START-1,0),
            mode="complete",reason="annual_acquisition_complete")
        with load_with({B:sup.BatchState(B)}), \
             patch.object(sup,"save_batch") as save,patch.object(sup,"advance_recent_funding") as get, \
             patch.object(sup,"read_traces",return_value=((row,other),C)), \
             patch.object(cohort,"read_cohorts",return_value=(((row,),E+2*BAR,A,C),((other,),E+3*BAR,B,C))), \
             patch.object(sup,"assess_recent_funding",return_value=(
                 {"all_filled_positions_conditionally_covered":False},("missing",))):
            with self.assertRaises(DataValidationError):
                sup.tick_recent(activation=a,annual_state=annual,state_home=Path("."),
                   evidence_home=Path("."),paper_home=Path("."),now_ms=lambda:START+18*60_000,
                   j1_gate=lambda:True,interlock_verified=lambda:True,emit=lambda **kw:None)
            save.assert_not_called();get.assert_not_called()


class AggregateTests(TestCase):
    def setUp(self):
        self.a=closed();self.b=replace(closed("SHORT"),position_id="two")
        self.plans=(((self.a,),E+2*BAR,A,C),((self.b,),E+3*BAR,B,C))

    def read(self,plan):
        return self.plans[0 if plan==A else 1]

    def test_disjoint_exact_trace_and_duplicate_plan(self):
        with patch.object(cohort,"read_frozen_plan",side_effect=lambda h,p:self.read(p)):
            self.assertEqual(cohort.read_cohorts((self.a,self.b),evidence_directory=Path("."),
                                                plan_sha256s=(A,B)),self.plans)
            for plans,traces in (((A,A),(self.a,self.b)),((A,B),(self.a,))):
                with self.assertRaises(DataValidationError):
                    cohort.read_cohorts(traces,evidence_directory=Path("."),plan_sha256s=plans)
        with patch.object(cohort,"read_frozen_plan",side_effect=[
                self.plans[0],((self.a,),E+3*BAR,B,C)]):
            with self.assertRaisesRegex(DataValidationError,"overlapping"):
                cohort.read_cohorts((self.a,self.b),evidence_directory=Path("."),plan_sha256s=(A,B))

    def test_aggregate_exact_cost_bounds_and_unresolved_not_zero(self):
        def report(lo,hi,cash):
            return {"resolved_closed_positions":1,"observed_exposed_events":1,
                "status_counts":{"observed_event_conditional_bounds":1},
                "covered_subset_cost_low_quote":lo,"covered_subset_cost_high_quote":hi,
                "covered_subset_cashflow_before_funding_quote":cash,
                "pending_requests":0,"all_filled_positions_conditionally_covered":True}
        ready=(report(".01",".02","10"),report("-.03","-.01","-2"))
        missing={"resolved_closed_positions":0,"observed_exposed_events":0,
            "status_counts":{"published_rate_query_pending":1},"pending_requests":1,
            "all_filled_positions_conditionally_covered":False}
        for second,pending,traces,full in ((ready[1],(),(self.a,self.b),True),
                (ready[1],(),(self.a,self.b,replace(active(),position_id="active")),False),
                (missing,("request",),(self.a,self.b),False)):
            with patch.object(cohort,"read_frozen_plan",side_effect=lambda h,p:self.read(p)), \
                 patch.object(cohort,"assess_recent_funding",side_effect=[(ready[0],()),(second,pending)]):
                r=cohort.assess_frozen_cohorts(traces,evidence_directory=Path("."),plan_sha256s=(A,B))
            self.assertEqual(r["all_filled_positions_conditionally_covered"],full)
            self.assertFalse(r["funding_settlement_verified"])
            self.assertEqual(r["public_gets"],0)
            if full:
                self.assertEqual(D(r["conditional_funding_cost_low_quote"]),D("-.02"))
                self.assertEqual(D(r["conditional_funding_cost_high_quote"]),D(".01"))
                self.assertEqual(D(r["conditional_net_after_funding_low_quote"]),D("7.99"))
                self.assertEqual(D(r["conditional_net_after_funding_high_quote"]),D("8.02"))
            else:
                self.assertIsNone(r["conditional_funding_cost_low_quote"])
                self.assertIsNone(r["conditional_net_after_funding_high_quote"])


@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class StateFileTests(TestCase):
    def test_supplement_state_exists_before_approval_and_never_reset(self):
        with tempfile.TemporaryDirectory(prefix="cia-d635-") as tmp:
            home=Path(tmp);home.chmod(0o700)
            sup.save_batch(home,PRIMARY)
            original=(home/sup.STATE_NAME).read_bytes()
            with self.assertRaises(DataValidationError):
                sup.load_batch(home,B,supplemental=True)
            with patch.object(sup,"read_activation",return_value=OLD_ACT):
                self.assertEqual(sup.initialize_supplemental_batch(home,B,activation=OLD_ACT),
                                 sup.BatchState(B))
                with self.assertRaises(FileExistsError):
                    sup.initialize_supplemental_batch(home,B,activation=OLD_ACT)
            claim=sup.claim_batch(sup.BatchState(B),START+18*60_000)
            sup.save_batch(home,claim,supplemental=True)
            self.assertEqual(sup.load_batch(home,B,supplemental=True),claim)
            self.assertEqual((home/sup.STATE_NAME).read_bytes(),original)
            (home/sup._batch_name(B,supplemental=True)).unlink()
            with patch.object(sup,"read_activation",return_value=marker(B)):
                with self.assertRaises(DataValidationError):
                    sup.initialize_supplemental_batch(home,B,activation=marker(B))
                with self.assertRaises(DataValidationError):
                    sup.active_funding_batch(home,marker(B))
            self.assertEqual((home/sup.STATE_NAME).read_bytes(),original)
