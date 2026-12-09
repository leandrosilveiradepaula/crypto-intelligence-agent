"""D640 rolling funding: exact prior pins, bounded claims and persistence."""
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch
import os

from crypto_intelligence_agent import j4_rolling_funding_d640 as roll
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent import j4_funding_cohorts_d635 as cohorts
from crypto_intelligence_agent.j3_local_supervisor_d558 import Coverage, initial_state
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import (
    frozen_plan, decode_frozen_plan, persist_frozen_plan, _window,
)
from crypto_intelligence_agent.market_data import DataValidationError, DataGapError
from test_funding_cohorts_d635 import A,B,C,START,PRIMARY,terminal,marker
from test_j4_paper_funding_protection_d621_d622 import closed,active,E,BAR

D="d"*64
F="f"*64
BASE_B=terminal(B)
BASES=(PRIMARY,BASE_B)
NOW=START+3_600_000
POLICY={"base_supplemental_batch_sha256s":[sha256(BASE_B.encode()).hexdigest()],
        "max_new_cohorts":2,"max_positions_per_cohort":2,
        "max_new_positions":3,"max_public_gets":4}
ACT={**marker(B),"schema":sup.ROLLING_ACTIVATION_SCHEMA,"rolling":POLICY}


class ContractTests(TestCase):
    def test_marker_exact_and_no_implicit_limits(self):
        self.assertEqual(sup.decode_activation(canonical(ACT)),ACT)
        for key,value in (("max_new_cohorts",31),("max_public_gets",0),
                          ("max_new_positions",True),("max_positions_per_cohort",4),
                          ("base_supplemental_batch_sha256s",[])):
            with self.subTest(key=key),self.assertRaises(DataValidationError):
                sup.decode_activation(canonical({**ACT,"rolling":{**POLICY,key:value}}))
        self.assertEqual(sup.decode_activation(canonical(marker(B))),marker(B))

    def test_state_order_and_total_quota(self):
        c=sup.settle_batch(sup.claim_batch(sup.BatchState(C),NOW),gets=3,
                           pending=0,resolved_complete=True)
        d=sup.claim_batch(sup.BatchState(D),NOW+18*60_000)
        states=(c,d)
        raw=roll.encode_states(ACT,BASES,states)
        self.assertEqual(roll.decode_states(raw,ACT,BASES),states)
        for bad in (raw+b"\n",raw.replace(b'"public_gets":3',b'"public_gets":5')):
            with self.assertRaises(DataValidationError):
                roll.decode_states(bad,ACT,BASES)
        for bad in ((sup.BatchState(B),),(sup.BatchState(C),d),
                    (c,sup.claim_batch(sup.BatchState(D),NOW)),
                    (c,replace(d,public_gets=2))):
            with self.assertRaises(DataValidationError):
                roll.encode_states(ACT,BASES,bad)
        self.assertEqual(roll.remaining_gets(ACT,states),1)
        self.assertFalse(roll.can_append(ACT,states))
        successor={**ACT,"motor_commit":"f"*40}
        self.assertEqual(roll.state_name(ACT),roll.state_name(successor))
        self.assertEqual(roll.decode_states(raw,successor,BASES),states)
        different={**ACT,"rolling":{**POLICY,"max_public_gets":5}}
        self.assertNotEqual(roll.state_name(ACT),roll.state_name(different))
        with self.assertRaises(DataValidationError):
            roll.decode_states(raw,different,BASES)

    def test_proposal_excludes_existing_active_and_unclosed_windows(self):
        a=closed();b=replace(closed("SHORT"),position_id="old2")
        n1=replace(closed(),position_id="new1")
        n2=replace(closed(),position_id="new2")
        n3=replace(closed(),position_id="new3")
        live=replace(active(),position_id="live")
        late=replace(closed(),position_id="late",checkpoint_ms=E+600000,
                     exits=(*closed().exits[:-1],replace(closed().exits[-1],at_ms=E+600000)))
        cutoff=_window(n1)[1]
        plans=(((a,),cutoff,A,F),((b,),cutoff,B,F))
        raw=roll.propose((n3,live,n2,a,late,n1,b),F,activation=ACT,states=(),
                         cohorts=plans,cutoff=cutoff)
        fixed,_,digest,_=decode_frozen_plan(raw)
        self.assertEqual(tuple(x.position_id for x in fixed),("new1","new2"))
        c=replace(sup.BatchState(digest),mode="complete",reason="no_pending_requests")
        raw2=roll.propose((a,b,n1,n2,n3,live,late),F,activation=ACT,states=(c,),
                          cohorts=(*plans,(fixed,cutoff,digest,F)),cutoff=cutoff)
        self.assertEqual(tuple(x.position_id for x in decode_frozen_plan(raw2)[0]),("new3",))
        with self.assertRaises(DataValidationError):
            roll.validate_cohort_sizes(ACT,(c,),(*plans,((n1,n2,n3),cutoff,digest,F)))

    def test_panel_reads_dynamic_chain_and_rejects_changed_chain(self):
        from scripts.serve_paper_profile_lab_d487 import _paper_finance_read
        from test_product_panel_d637 import FinancePanelTests
        report=FinancePanelTests().report()
        report["funding"]["outside_frozen_cohort_closed"]=1
        report["funding"]["cohorts"]=[{"plan_sha256":x,"frozen_positions":1} for x in (A,B,C)]
        states=(sup.BatchState(C),)
        args=dict(directory=Path("paper"),bankroll=Decimal(200),funding_directory=Path("evidence"))
        with patch.object(sup,"read_activation",return_value=ACT), \
             patch.object(roll,"read_states",return_value=states), \
             patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_portfolio",
                   return_value=report) as read:
            result=_paper_finance_read(**args)
            self.assertEqual(read.call_args.kwargs["recent_funding_supplemental_plan_sha256s"],(B,C))
            self.assertIsNone(result["conditional_cashflow_after_funding_low_quote"])
            self.assertTrue(result["funding_rolling_enabled"])
            self.assertEqual(result["funding_outside_frozen_cohort_closed"],1)
        with patch.object(sup,"read_activation",return_value=ACT), \
             patch.object(roll,"read_states",side_effect=[states,(sup.claim_batch(states[0],NOW),)]), \
             patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_portfolio",
                   return_value=report):
            with self.assertRaises(DataGapError):
                _paper_finance_read(**args)


@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class OwnerLifecycleTests(TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory(prefix="cia-d640-fixture-")
        self.addCleanup(self.tmp.cleanup)
        self.home=Path(self.tmp.name);self.home.chmod(0o700)
        self.state=self.home/"state";self.state.mkdir(mode=0o700)
        self.ev=self.home/"evidence";self.ev.mkdir(mode=0o700)
        self.a=closed();self.b=replace(closed("SHORT"),position_id="old2")
        self.n1=replace(closed(),position_id="new1")
        self.n2=replace(closed(),position_id="new2")
        self.n3=replace(closed(),position_id="new3")
        self.live=replace(active(),position_id="live")
        self.traces=(self.a,self.b,self.n1,self.n2,self.n3,self.live)
        plans=[]
        for row in (self.a,self.b):
            raw=frozen_plan((row,),inventory_sha256=F,closed_before_ms=_window(row)[1])
            plans.append(persist_frozen_plan(self.ev,raw)[0])
        self.a_pin,self.b_pin=plans
        old_a=replace(PRIMARY,plan_sha256=self.a_pin)
        old_b=replace(BASE_B,plan_sha256=self.b_pin)
        sup.save_batch(self.state,old_a)
        old_marker={**marker(self.b_pin),"plan_sha256":self.a_pin,
                    "primary_batch_sha256":sha256(old_a.encode()).hexdigest()}
        # Explicitly initialize legacy supplemental file before its marker.
        v1={"schema":sup.ACTIVATION_SCHEMA,"plan_sha256":self.a_pin,"motor_commit":"a"*40}
        with patch.object(sup,"read_activation",return_value=v1):
            sup.initialize_supplemental_batch(self.state,self.b_pin,activation=v1)
        sup.save_batch(self.state,old_b,supplemental=True)
        self.old=old_marker
        self.act={**old_marker,"schema":sup.ROLLING_ACTIVATION_SCHEMA,"motor_commit":"e"*40,
                  "rolling":{**POLICY,"base_supplemental_batch_sha256s":[sha256(old_b.encode()).hexdigest()]}}
        self.legacy={p.name:p.read_bytes() for p in self.state.glob("*.json")}
        with patch.object(sup,"read_activation",return_value=self.old):
            self.assertEqual(roll.initialize(self.state,self.act,predecessor=self.old),())
            with self.assertRaises(FileExistsError):
                roll.initialize(self.state,self.act,predecessor=self.old)
        self.annual=replace(initial_state(A,C,Coverage(2,2,2,2),NOW-1,0),
                            mode="complete",reason="annual_acquisition_complete")
        self.events=[]
        self.args=dict(activation=self.act,annual_state=self.annual,state_home=self.state,
                       evidence_home=self.ev,paper_home=self.home,j1_gate=lambda:True,
                       interlock_verified=lambda:True,emit=lambda **x:self.events.append(x))

    def check_legacy(self):
        self.assertEqual({n:(self.state/n).read_bytes() for n in self.legacy},self.legacy)

    def test_full_tick_restart_two_cohorts_and_global_get_limit(self):
        complete={"all_filled_positions_conditionally_covered":True,"pending_requests":0}
        pending={"all_filled_positions_conditionally_covered":False,"pending_requests":1}
        seen=[]
        def assess(rows,**kw):
            if rows[0].position_id in (self.a.position_id,self.b.position_id) or len(rows)==2 and seen:
                return complete,()
            return pending,("request",)
        def collect(**kw):
            current=roll.read_states(self.state,self.act)[-1]
            self.assertEqual(current.mode,"inflight")
            seen.append(tuple(x.position_id for x in kw["traces"]))
            self.assertEqual(kw["max_gets"],4 if len(seen)==1 else 1)
            self.assertFalse(sup.rest_guard_allows(self.state,self.act,kw["wall_ms"]()))
            kw["client"].requests_attempted=3 if len(seen)==1 else 1
            return complete if len(seen)==1 else pending
        with patch.object(sup,"read_activation",return_value=self.act), \
             patch.object(sup,"read_traces",return_value=(self.traces,F)), \
             patch.object(roll,"assess_recent_funding",side_effect=assess), \
             patch.object(sup,"assess_recent_funding",side_effect=assess), \
             patch.object(sup,"advance_recent_funding",side_effect=collect):
            self.assertEqual(sup.tick_recent(**self.args,now_ms=lambda:NOW),0)
            states=roll.read_states(self.state,self.act)
            self.assertEqual(states[-1].mode,"complete")
            self.assertEqual(sup.tick_recent(**self.args,now_ms=lambda:NOW+1),0)
            self.assertEqual(len(seen),1)
            self.assertEqual(sup.tick_recent(**self.args,now_ms=lambda:NOW+18*60_000),0)
            self.assertEqual(sup.tick_recent(**self.args,now_ms=lambda:NOW+3_600_000),0)
        self.assertEqual(seen,[("new1","new2"),("new3",)])
        states=roll.read_states(self.state,self.act)
        self.assertEqual(sum(x.public_gets for x in states),4)
        self.assertEqual(states[-1].mode,"ready")
        self.assertEqual(self.events[-1]["status"],"d640_public_get_budget_exhausted")
        self.assertEqual(len(roll.plan_chain(self.state,self.act)),4)
        self.check_legacy()

    def test_interrupted_claim_never_retried_and_missing_state_not_recreated(self):
        raw=frozen_plan((self.n1,),inventory_sha256=F,closed_before_ms=NOW)
        pin,_=persist_frozen_plan(self.ev,raw)
        with patch.object(sup,"read_activation",return_value=self.act):
            states=roll._write(self.state,self.act,(),(sup.BatchState(pin),))
            states=roll.save_current(self.state,self.act,states,sup.claim_batch(states[-1],NOW))
            with patch.object(sup,"advance_recent_funding") as get:
                self.assertEqual(sup.tick_recent(**self.args,now_ms=lambda:NOW+1),0)
                self.assertEqual(sup.tick_recent(**self.args,now_ms=lambda:NOW+3_600_000),0)
                get.assert_not_called()
            self.assertEqual(roll.read_states(self.state,self.act)[-1].reason,"interrupted_claim")
            path=self.state/roll.state_name(self.act)
            path.unlink()
            with self.assertRaises((DataValidationError,OSError)):
                roll.read_states(self.state,self.act)
            with self.assertRaises(DataValidationError):
                roll.initialize(self.state,self.act,predecessor=self.old)
            self.assertFalse(path.exists())
        self.check_legacy()

    def test_previous_gap_prevents_append_even_with_complete_batch(self):
        with patch.object(sup,"read_activation",return_value=self.act), \
             patch.object(sup,"read_traces",return_value=(self.traces,F)), \
             patch.object(roll,"assess_recent_funding",return_value=(
                 {"all_filled_positions_conditionally_covered":False},("missing",))), \
             patch.object(sup,"advance_recent_funding") as get:
            with self.assertRaises(DataValidationError):
                sup.tick_recent(**self.args,now_ms=lambda:NOW)
            get.assert_not_called()
        self.assertEqual(roll.read_states(self.state,self.act),())
        self.assertEqual(len(tuple(self.ev.glob("d621-plan-*.json"))),2)
        self.check_legacy()

    def test_open_position_progress_does_not_force_flat_inventory(self):
        latest=(*self.traces[:-1],replace(self.live,checkpoint_ms=self.live.checkpoint_ms+1))
        with patch.object(sup,"read_activation",return_value=self.act), \
             patch.object(sup,"read_traces",side_effect=[(self.traces,F),(latest,"9"*64)]), \
             patch.object(roll,"assess_recent_funding",return_value=(
                 {"all_filled_positions_conditionally_covered":True},())):
            states=roll.prepare_next(self.state,self.act,(),evidence_home=self.ev,
                                      paper_home=self.home,cutoff=NOW)
        self.assertEqual(len(states),1)
        self.assertEqual(states[0].mode,"ready")
        self.check_legacy()

    def test_preflight_denied_and_orphan_plan_no_claim(self):
        complete={"all_filled_positions_conditionally_covered":True}
        with patch.object(sup,"read_activation",return_value=self.act), \
             patch.object(sup,"read_traces",return_value=(self.traces,F)), \
             patch.object(roll,"assess_recent_funding",return_value=(complete,())), \
             patch.object(sup,"advance_recent_funding") as get:
            args={**self.args,"interlock_verified":lambda:False}
            self.assertEqual(sup.tick_recent(**args,now_ms=lambda:NOW),0)
            self.assertEqual(roll.read_states(self.state,self.act),())
            with patch.object(roll,"_write",side_effect=OSError("simulated crash before append")):
                with self.assertRaises(OSError):
                    sup.tick_recent(**self.args,now_ms=lambda:NOW)
            self.assertEqual(roll.read_states(self.state,self.act),())
            self.assertEqual(len(tuple(self.ev.glob("d621-plan-*.json"))),3)
            get.assert_not_called()
        self.check_legacy()
