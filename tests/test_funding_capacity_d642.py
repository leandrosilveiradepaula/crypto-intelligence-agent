"""D642 migration preserves exact counters and never reinitializes history."""
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import Mock,patch
from contextlib import redirect_stdout
import io

from test_incremental_release_d636 import load,old
from test_funding_cohorts_d635 import A,B,C,START,PRIMARY,terminal,marker
from test_j4_paper_funding_protection_d621_d622 import closed
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent import j4_rolling_funding_d640 as roll
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import (
    frozen_plan,persist_frozen_plan,_window,
)
from scripts import preflight_coordinated_paper_d627 as original

m=load("d642","deploy/vps/extend_d641_funding_cohorts_d642.py")
NS={"__name__":"d642_owner_fixture"}
exec(m.OWNER_CODE,NS)
D="d"*64
F="f"*64


@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class OwnerTests(TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory(prefix="d642-fixture-")
        self.addCleanup(self.tmp.cleanup)
        self.home=Path(self.tmp.name);self.home.chmod(0o700)
        self.state=self.home/"state";self.state.mkdir(mode=0o700)
        self.ev=self.home/"evidence";self.ev.mkdir(mode=0o700)
        self.traces=tuple(replace(closed(),position_id="d642-"+str(i)) for i in range(4))
        self.pins=[]
        for row in self.traces:
            raw=frozen_plan((row,),inventory_sha256=F,closed_before_ms=_window(row)[1])
            self.pins.append(persist_frozen_plan(self.ev,raw)[0])
        a,b,c,d=self.pins
        primary=replace(PRIMARY,plan_sha256=a)
        secondary=terminal(b)
        self.bases=(primary,secondary)
        sup.save_batch(self.state,primary)
        v1={"schema":sup.ACTIVATION_SCHEMA,"plan_sha256":a,"motor_commit":"a"*40}
        with patch.object(sup,"read_activation",return_value=v1):
            sup.initialize_supplemental_batch(self.state,b,activation=v1)
        sup.save_batch(self.state,secondary,supplemental=True)
        v2={**marker(b),"plan_sha256":a,"primary_batch_sha256":sha256(primary.encode()).hexdigest()}
        self.old={**v2,"schema":sup.ROLLING_ACTIVATION_SCHEMA,"rolling":{
            **m.OLD_LIMITS,"base_supplemental_batch_sha256s":[sha256(secondary.encode()).hexdigest()]}}
        self.new={**self.old,"rolling":{**self.old["rolling"],"max_new_cohorts":30}}
        with patch.object(sup,"read_activation",return_value=v2):
            roll.initialize(self.state,self.old,predecessor=v2)
        first=terminal(c,START+3_600_000)
        self.states=(first,)
        self.oldfile=self.state/roll.state_name(self.old)
        self.oldfile.write_bytes(roll.encode_states(self.old,self.bases,self.states))
        self.newfile=self.state/roll.state_name(self.new)
        self.legacy={p.name:p.read_bytes() for p in self.state.iterdir()}
        for q in (patch.multiple(original,STATE=self.state,PAPER=self.home,EVIDENCE=self.ev),
                  patch.object(sup,"read_traces",return_value=(self.traces,F)),
                  patch.dict(NS,{"assess_recent_funding":Mock(return_value=(
                      {"all_filled_positions_conditionally_covered":True},()))})):
            q.start();self.addCleanup(q.stop)

    def check(self,mode):
        marker=self.new if mode=="verify" else self.old
        with patch.object(sup,"read_activation",return_value=marker):
            return NS["check"](self.old,self.new,mode)

    def unchanged(self):
        self.assertEqual({n:(self.state/n).read_bytes() for n in self.legacy},self.legacy)

    def test_inspect_prepare_verify_with_progressed_prefix(self):
        before=self.check("inspect")
        self.assertFalse(before["new_state_present"])
        self.assertFalse(self.newfile.exists())
        prepared=self.check("prepare")
        self.assertTrue(prepared["new_state_present"])
        self.assertEqual({**before,"new_state_present":True},prepared)
        self.assertEqual(self.check("prepare"),prepared)
        self.assertEqual(roll.read_states(self.state,self.new),self.states)
        self.assertEqual(self.check("verify"),prepared)
        next_batch=sup.BatchState(self.pins[3])
        self.newfile.write_bytes(roll.encode_states(self.new,self.bases,(*self.states,next_batch)))
        self.assertEqual(self.check("verify"),prepared)
        self.unchanged()

    def test_conflicting_orphan_never_overwritten(self):
        self.newfile.write_bytes(b"conflicting orphan");self.newfile.chmod(0o600)
        with self.assertRaises(RuntimeError):
            self.check("prepare")
        self.assertEqual(self.newfile.read_bytes(),b"conflicting orphan")
        self.unchanged()

    def test_missing_or_changed_prefix_not_recreated_after_selection(self):
        with self.assertRaises(RuntimeError):
            self.check("verify")
        self.assertFalse(self.newfile.exists())
        self.check("prepare")
        self.newfile.write_bytes(roll.encode_states(self.new,self.bases,()))
        with self.assertRaises(RuntimeError):
            self.check("verify")
        self.unchanged()

    def test_old_halted_or_unresolved_evidence_never_migrated(self):
        with patch.dict(NS,{"assess_recent_funding":Mock(return_value=(
                {"all_filled_positions_conditionally_covered":False},("missing",)))}):
            with self.assertRaises(RuntimeError):
                self.check("prepare")
        self.assertFalse(self.newfile.exists())
        self.unchanged()
        stopped=replace(self.states[0],mode="halted",reason="network_or_evidence_failure")
        self.oldfile.write_bytes(roll.encode_states(self.old,self.bases,(stopped,)))
        with self.assertRaises(RuntimeError):
            self.check("prepare")
        self.assertFalse(self.newfile.exists())


class TransactionTests(TestCase):
    def fixture(self,home):
        h=Mock();h.canonical=old.canonical;h.sha=old.sha
        h.ACTIVATION=home/"marker";h.GUARD=home/"guard"
        h.root_bytes.side_effect=lambda path:path.read_bytes()
        h.atomic_file.side_effect=lambda path,raw,**kw:path.write_bytes(raw)
        d641=Mock();d641.RECEIPT=home/"d641"
        act={**marker(B),"schema":sup.ROLLING_ACTIVATION_SCHEMA,"motor_commit":m.COMMIT,
            "rolling":{**m.OLD_LIMITS,"base_supplemental_batch_sha256s":[sha256(terminal(B).encode()).hexdigest()]}}
        d641.RECEIPT.write_bytes(old.canonical({"commit":m.COMMIT,"tree":m.TREE,
            "marker":act,"orders_sent":False,"funding_reset":False}))
        h.ACTIVATION.write_bytes(old.canonical(act))
        obj=m.Migration(h,d641);obj.pins=Mock()
        proof={"legacy_positions":242,"legacy_gets":95,"preserved_cohorts":7,
            "preserved_positions":12,"preserved_gets":12,"prefix_preserved":True,
            "old_state_sha256":"a"*64,"prepared_state_sha256":"b"*64,
            "old_authorization_sha256":roll.authorization_digest(obj.old),
            "new_authorization_sha256":roll.authorization_digest(obj.new),
            "public_gets":0,"orders_sent":False}
        obj.owner=Mock(side_effect=lambda mode:{**proof,"new_state_present":mode!="inspect"})
        return h,obj,proof

    def test_only_marker_and_receipts_changed_idempotent(self):
        with TemporaryDirectory() as d,redirect_stdout(io.StringIO()):
            home=Path(d)
            with patch.multiple(m,INTENT=home/"intent",RECEIPT=home/"receipt"):
                h,obj,proof=self.fixture(home)
                obj.publish()
                self.assertEqual(h.ACTIVATION.read_bytes(),obj.new_raw)
                self.assertEqual(m.INTENT.read_bytes(),m.RECEIPT.read_bytes())
                self.assertEqual([c.args[0] for c in h.atomic_file.call_args_list],
                                 [m.INTENT,h.ACTIVATION,m.RECEIPT])
                self.assertEqual(obj.old["rolling"]["max_new_positions"],obj.new["rolling"]["max_new_positions"])
                self.assertEqual(obj.old["rolling"]["max_public_gets"],obj.new["rolling"]["max_public_gets"])
                h.atomic_file.reset_mock()
                obj.publish();h.atomic_file.assert_not_called()
                h.cmd.assert_not_called()

    def test_marker_fsync_failure_resume_without_rollback(self):
        with TemporaryDirectory() as d,redirect_stdout(io.StringIO()):
            home=Path(d)
            with patch.multiple(m,INTENT=home/"intent",RECEIPT=home/"receipt"):
                h,obj,_=self.fixture(home)
                def fail(path,raw,**kw):
                    path.write_bytes(raw)
                    if path==h.ACTIVATION:
                        raise OSError("simulated marker directory fsync failure")
                h.atomic_file.side_effect=fail
                with self.assertRaises(OSError):
                    obj.publish()
                self.assertEqual(h.ACTIVATION.read_bytes(),obj.new_raw)
                self.assertTrue(m.INTENT.exists());self.assertFalse(m.RECEIPT.exists())
                h.atomic_file.side_effect=lambda path,raw,**kw:path.write_bytes(raw)
                obj.publish()
                self.assertEqual(m.RECEIPT.read_bytes(),m.INTENT.read_bytes())

    def test_changed_progress_stops_before_marker(self):
        with TemporaryDirectory() as d:
            home=Path(d)
            with patch.multiple(m,INTENT=home/"intent",RECEIPT=home/"receipt"):
                h,obj,proof=self.fixture(home)
                obj.owner.side_effect=[{**proof,"new_state_present":False},
                    {**proof,"new_state_present":True,"preserved_gets":13}]
                with self.assertRaises(m.Stop):
                    obj.publish()
                self.assertEqual(h.ACTIVATION.read_bytes(),obj.old_raw)
                h.atomic_file.assert_not_called()

    def test_missing_intent_does_not_reset_selected_marker(self):
        with TemporaryDirectory() as d:
            home=Path(d)
            with patch.multiple(m,INTENT=home/"intent",RECEIPT=home/"receipt"):
                h,obj,_=self.fixture(home)
                h.ACTIVATION.write_bytes(obj.new_raw)
                with self.assertRaises(m.Stop):
                    obj.publish()
                h.atomic_file.assert_not_called()
                obj.owner.assert_not_called()
