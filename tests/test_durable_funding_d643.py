"""D643: capacity follows positions, with unchanged cumulative request budget."""
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import patch
import os

from crypto_intelligence_agent import j4_funding_cohorts_d635 as cohorts
from crypto_intelligence_agent import j4_rolling_funding_d640 as roll
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import _atomic_private_write
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import MAX_POSITIONS
from crypto_intelligence_agent.market_data import DataValidationError,DataGapError
from test_rolling_funding_d640 import ACT,BASES,NOW,A,B,C,D,F
from test_funding_cohorts_d635 import marker
from test_j4_paper_funding_protection_d621_d622 import closed,active
from test_product_panel_d637 import FinancePanelTests
from scripts.serve_paper_profile_lab_d487 import _paper_finance_read


def larger(n):
    return {**ACT,"rolling":{**ACT["rolling"],"max_new_cohorts":n,
        "max_new_positions":n,"max_public_gets":500}}


def batch(i):
    return sup.settle_batch(sup.claim_batch(sup.BatchState(format(i+1,"064x")),
        NOW+i*3600000),gets=1 if i<13 else 0,pending=0,resolved_complete=True)


class LimitsTests(TestCase):
    def test_legacy_and_position_scaled_policies(self):
        for n in (30,128,512,MAX_POSITIONS-2):
            a=larger(n)
            self.assertEqual(sup.decode_activation(canonical(a)),a)
        legacy_redundant={**ACT,"rolling":{**ACT["rolling"],"max_new_cohorts":30}}
        self.assertEqual(sup.decode_activation(canonical(legacy_redundant)),legacy_redundant)
        for a in (
            larger(MAX_POSITIONS-1),
            {**larger(128),"rolling":{**larger(128)["rolling"],"max_new_cohorts":129}},
            {**larger(128),"rolling":{**larger(128)["rolling"],
                                     "max_public_gets":roll.MAX_AUTHORIZED_GETS+1}},
        ):
            with self.assertRaises(DataValidationError):
                sup.decode_activation(canonical(a))
        with self.assertRaises(DataValidationError):
            sup.decode_activation(canonical(marker(*(format(i+1,"064x") for i in range(32)))))

    def test_more_than_old_ceiling_and_full_bound_roundtrip(self):
        for n in (128,512,MAX_POSITIONS-2):
            states=tuple(batch(i) for i in range(n))
            a=larger(n)
            raw=roll.encode_states(a,BASES,states)
            self.assertLessEqual(len(raw),roll.MAX_STATE_BYTES)
            self.assertEqual(roll.decode_states(raw,a,BASES),states)
            self.assertEqual(roll.remaining_gets(a,states),487)
            self.assertFalse(roll.can_append(a,states))
        with self.assertRaises(DataValidationError):
            roll.encode_states(larger(128),BASES,tuple(batch(i) for i in range(129)))

    def test_single_validated_index_for_many_cohorts(self):
        rows=tuple(replace(closed(),position_id="p"+str(i)) for i in range(128))
        pins=tuple(format(i+1,"064x") for i in range(len(rows)))
        plans=tuple(((row,),NOW,pin,F) for row,pin in zip(rows,pins))
        with patch.object(cohorts,"read_frozen_plan",side_effect=plans), \
             patch.object(cohorts,"_closed",wraps=cohorts._closed) as check:
            self.assertEqual(cohorts.read_cohorts(rows,evidence_directory=Path("."),
                plan_sha256s=pins),plans)
            check.assert_called_once_with(rows)
        with patch.object(cohorts,"read_frozen_plan",side_effect=plans):
            with self.assertRaises(DataValidationError):
                cohorts.read_cohorts(rows[:-1],evidence_directory=Path("."),plan_sha256s=pins)
        wrong=(*plans[:-1],((rows[0],),NOW,pins[-1],F))
        with patch.object(cohorts,"read_frozen_plan",side_effect=wrong):
            with self.assertRaises(DataValidationError):
                cohorts.read_cohorts(rows,evidence_directory=Path("."),plan_sha256s=pins)

    def test_capacity_never_overstates_available_after_failure(self):
        a=larger(128);state=batch(0)
        details=[{"plan_sha256":p,"frozen_positions":1} for p in (A,B,state.plan_sha256)]
        f={"cohorts":details}
        summary=roll.capacity_summary(a,(state,),f)
        self.assertEqual(summary,{"status":"available","batch_mode":"complete",
            "cohorts_used":1,"cohorts_limit":128,"positions_used":1,"positions_limit":128,
            "public_gets_used":1,"public_gets_limit":500})
        blocked=replace(state,mode="halted",reason="network_or_evidence_failure")
        self.assertEqual(roll.capacity_summary(a,(blocked,),f)["status"],"blocked")
        pending=sup.BatchState(state.plan_sha256)
        self.assertEqual(roll.capacity_summary(a,(pending,),f)["status"],"processing")
        small={**a,"rolling":{**a["rolling"],"max_public_gets":1}}
        self.assertEqual(roll.capacity_summary(small,(state,),f)["status"],"capacity_exhausted")
        for invalid in ([],[dict(x) for x in details[:-1]],
                        [*details[:-1],{**details[-1],"frozen_positions":True}]):
            with self.assertRaises(DataValidationError):
                roll.capacity_summary(a,(state,),{"cohorts":invalid})

    def test_closed_result_when_active_and_unknown_when_any_closed_gap(self):
        a=larger(128);state=batch(0)
        data=FinancePanelTests().report()
        data["positions"]=4;data["position_results"]={"closed":3,"winner":1,"loser":2,"open":1}
        data["funding"]={"resolved_closed_positions":3,"outside_frozen_cohort_closed":0,
            "pending_requests":0,"covered_subset_conditional_net_after_funding_low_quote":"-2.01",
            "covered_subset_conditional_net_after_funding_high_quote":"-2.00",
            "cohorts":[{"plan_sha256":x,"frozen_positions":1} for x in (A,B,state.plan_sha256)]}
        args=dict(directory=Path("paper"),bankroll=Decimal(200),funding_directory=Path("ev"))
        for gap in (False,True):
            f={**data["funding"],"pending_requests":1 if gap else 0,
                "resolved_closed_positions":2 if gap else 3}
            with patch.object(sup,"read_activation",return_value=a), \
                 patch.object(roll,"read_states",return_value=(state,)), \
                 patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_portfolio",
                       return_value={**data,"funding":f}):
                result=_paper_finance_read(**args)
                self.assertIsNone(result["conditional_cashflow_after_funding_low_quote"])
                self.assertEqual(result["closed_conditional_net_after_funding_low_quote"],
                    None if gap else "-2.01")
                self.assertEqual(result["funding_capacity"]["cohorts_used"],1)
        with patch.object(sup,"read_activation",return_value=a), \
             patch.object(roll,"read_states",side_effect=[(state,),(replace(state,public_gets=2),)]), \
             patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_portfolio",return_value=data):
            with self.assertRaises(DataGapError):
                _paper_finance_read(**args)


@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class AtomicStateTests(TestCase):
    def test_large_state_writer_without_relaxing_legacy_manifest_bound(self):
        with TemporaryDirectory() as d:
            home=Path(d);home.chmod(0o700)
            a=larger(512);states=tuple(batch(i) for i in range(512))
            raw=roll.encode_states(a,BASES,states)
            self.assertGreater(len(raw),32768)
            with self.assertRaises(DataValidationError):
                _atomic_private_write(home,"legacy.json",raw)
            name=roll.state_name(a)
            _atomic_private_write(home,name,raw,max_bytes=roll.MAX_STATE_BYTES)
            with patch.object(roll,"base_states",return_value=BASES):
                self.assertEqual(roll.read_states(home,a),states)
                with patch.object(sup,"read_activation",return_value=a):
                    self.assertEqual(roll._write(home,a,states,states),states)
            self.assertFalse((home/"legacy.json").exists())
            self.assertEqual((home/name).stat().st_mode&0o777,0o600)
            with self.assertRaises(DataValidationError):
                _atomic_private_write(home,"bad.json",b"{}",max_bytes=roll.MAX_STATE_BYTES+1)


@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class MigrationTests(TestCase):
    def setUp(self):
        from scripts import preflight_funding_capacity_d643 as w
        from test_funding_cohorts_d635 import PRIMARY,terminal,START
        from crypto_intelligence_agent.j4_paper_recent_funding_d621 import frozen_plan,persist_frozen_plan,_window
        self.w=w
        tmp=TemporaryDirectory(prefix="d643-migration-")
        self.addCleanup(tmp.cleanup)
        home=Path(tmp.name)
        self.home=home/"state";self.home.mkdir(mode=0o700)
        self.ev=home/"evidence";self.ev.mkdir(mode=0o700)
        self.traces=tuple(replace(closed(),position_id="d643-"+str(i)) for i in range(5))
        pins=[]
        for row in self.traces:
            raw=frozen_plan((row,),inventory_sha256=F,closed_before_ms=_window(row)[1])
            pins.append(persist_frozen_plan(self.ev,raw)[0])
        a,b,c,d,e=pins
        primary=replace(PRIMARY,plan_sha256=a);secondary=terminal(b)
        self.bases=(primary,secondary)
        sup.save_batch(self.home,primary)
        v1={"schema":sup.ACTIVATION_SCHEMA,"plan_sha256":a,"motor_commit":"a"*40}
        with patch.object(sup,"read_activation",return_value=v1):
            sup.initialize_supplemental_batch(self.home,b,activation=v1)
        sup.save_batch(self.home,secondary,supplemental=True)
        v2={**marker(b),"plan_sha256":a,"primary_batch_sha256":sha256(primary.encode()).hexdigest()}
        self.old8={**v2,"schema":sup.ROLLING_ACTIVATION_SCHEMA,"motor_commit":w.PREDECESSOR,
                   "rolling":{**w.OLD_LIMITS,"base_supplemental_batch_sha256s":[sha256(secondary.encode()).hexdigest()]}}
        self.old30={**self.old8,"rolling":{**self.old8["rolling"],"max_new_cohorts":30}}
        self.target="d"*40
        self.new=w.target_marker(self.old30,self.target)
        first=terminal(c,START+3_600_000)
        second=terminal(d,START+7_200_000)
        self.prior=(first,);self.states=(first,second)
        self.extra=sup.BatchState(e)
        with patch.object(sup,"read_activation",return_value=v2):
            roll.initialize(self.home,self.old8,predecessor=v2)
        raw8=roll.encode_states(self.old8,self.bases,self.prior)
        raw30prefix=roll.encode_states(self.old30,self.bases,self.prior)
        self.file8=self.home/roll.state_name(self.old8);self.file8.write_bytes(raw8)
        self.file30=self.home/roll.state_name(self.old30)
        self.file30.write_bytes(roll.encode_states(self.old30,self.bases,self.states));self.file30.chmod(0o600)
        self.newfile=self.home/roll.state_name(self.new)
        self.legacy={p.name:p.read_bytes() for p in self.home.iterdir()}
        self.receipt={"schema":"d642-cohort-capacity-v1","commit":w.PREDECESSOR,"tree":w.TREE,
                      "orders_sent":False,"profile_modified":False,"old_marker":self.old8,
                      "new_marker":self.old30,"proof":{"prefix_preserved":True,
                      "preserved_cohorts":1,"preserved_positions":1,
                      "preserved_gets":first.public_gets,"old_state_sha256":sha256(raw8).hexdigest(),
                      "prepared_state_sha256":sha256(raw30prefix).hexdigest()}}
        for q in (patch.multiple(w.original,STATE=self.home,PAPER=home,EVIDENCE=self.ev),
                  patch.object(sup,"read_traces",return_value=(self.traces,F)),
                  patch.object(w,"assess_recent_funding",return_value=(
                      {"all_filled_positions_conditionally_covered":True},())),
                  patch.object(sup,"_root_bytes",side_effect=lambda *args:canonical(self.receipt))):
            q.start();self.addCleanup(q.stop)

    def check(self,mode):
        with patch.object(sup,"read_activation",return_value=self.new if mode=="verify" else self.old30):
            return self.w.check(target_commit=self.target,mode=mode)

    def unchanged(self):
        self.assertEqual({n:(self.home/n).read_bytes() for n in self.legacy},self.legacy)

    def test_migration_preserves_both_earlier_authorizations(self):
        p=self.check("inspect")
        self.assertEqual(p["marker"]["rolling"]["max_new_cohorts"],128)
        self.assertFalse(p["initial_state_present"])
        self.assertFalse(self.newfile.exists())
        prepared=self.check("prepare")
        self.assertTrue(prepared["initial_state_present"])
        self.assertFalse(prepared["read_only"])
        self.assertEqual(self.check("prepare"),prepared)
        self.assertEqual(roll.read_states(self.home,self.new),self.states)
        verified=self.check("verify")
        self.assertTrue(verified["prefix_preserved"])
        self.newfile.write_bytes(roll.encode_states(self.new,self.bases,(*self.states,self.extra)))
        later=self.check("verify")
        self.assertEqual(later["prepared_state_sha256"],verified["prepared_state_sha256"])
        self.assertEqual(later["preserved_gets"],verified["preserved_gets"])
        self.assertEqual(later["current_positions_in_cohorts"],3)
        self.unchanged()

    def test_missing_selected_state_and_conflicting_orphan_are_never_reset(self):
        with self.assertRaises(DataValidationError):
            self.check("verify")
        self.assertFalse(self.newfile.exists())
        self.newfile.write_bytes(b"conflicting orphan");self.newfile.chmod(0o600)
        with self.assertRaises(DataValidationError):
            self.check("prepare")
        self.assertEqual(self.newfile.read_bytes(),b"conflicting orphan")
        self.unchanged()

    def test_receipt_evidence_or_prefix_changes_refuse_migration(self):
        original=self.receipt
        for corrupt in ({**original,"tree":"0"*40},
                        {**original,"proof":{**original["proof"],"preserved_gets":999}},
                        {**original,"new_marker":{**self.old30,
                         "rolling":{**self.old30["rolling"],"max_public_gets":501}}}):
            self.receipt=corrupt
            with self.assertRaises(DataValidationError):
                self.check("prepare")
            self.assertFalse(self.newfile.exists())
        self.receipt=original
        self.file30.write_bytes(roll.encode_states(self.old30,self.bases,()))
        with self.assertRaises(DataValidationError):
            self.check("prepare")
        self.assertFalse(self.newfile.exists())

    def test_reconciliation_gap_prevents_preparation(self):
        with patch.object(self.w,"assess_recent_funding",return_value=(
                {"all_filled_positions_conditionally_covered":False},("missing",))):
            with self.assertRaises(DataValidationError):
                self.check("prepare")
        self.assertFalse(self.newfile.exists())
        self.unchanged()
