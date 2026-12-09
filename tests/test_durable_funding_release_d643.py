"""D643 coordinated release: no real service, network or marker mutations."""
from contextlib import redirect_stdout,redirect_stderr
from hashlib import sha256
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import Mock,patch

from test_incremental_release_d636 import load,old
from test_coordinated_rolling_release_d641 import s as d641,p,Fixture as PreviousFixture
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup

s=load("d643_release","deploy/vps/publish_d643_durable_funding_once.py")
COMMIT="e"*40
TREE="f"*40

def previous_marker():
    first=d641.Release(old,p,s.OLD,s.OLD_TREE,{"max_new_cohorts":8,
        "max_positions_per_cohort":16,"max_new_positions":128,"max_public_gets":500}).marker()
    return {**first,"rolling":{**first["rolling"],"max_new_cohorts":30}}

def instance(h,panel):
    with patch.object(s,"predecessor",return_value=previous_marker()):
        return s.release_class(d641)(h,panel,COMMIT,TREE)

def paths(home):
    return patch.multiple(s,PANEL_DROP=home/"panel",PANEL_RECEIPT=home/"panel-receipt",
                          BACKUP=home/"backup",RECEIPT=home/"receipt")

class Fixture:
    def __init__(self,home):
        self.home=home
        # Reuse only the established mock interfaces, not its transaction.
        with patch.multiple(d641,PANEL_DROP=home/"old-fixture-panel"):
            f=PreviousFixture(home)
        self.h=f.h;self.p=f.p
        h=self.h
        self.head=s.OLD
        def exchange(a,b):
            self.head=COMMIT if self.head==s.OLD else s.OLD
        h.exchange.side_effect=exchange
        h.cmd.side_effect=lambda *a,**kw:self.head.encode() if a[0]=="git" else b""
        h.motor_identity.return_value=("123","456",s.OLD_MOTOR,old.expected_argv(old.OLD_ARGS+old.FLAGS))
        self.obj=instance(h,self.p)
        for name in ("panel_runtime","panel_config","wait_panel","baseline","preserved","motor_unit",
                     "verify_selector","finance_readback"):
            setattr(self.obj,name,Mock())
        self.obj.finance_readback.return_value={"funding_capacity":{"cohorts_used":9,
            "positions_used":17,"public_gets_used":17}}
        self.report={"status":"d643_owner_capacity_preflight","old_marker":self.obj.previous,
             "marker":self.obj.marker(),"old_state_sha256":"1"*64,"prepared_state_sha256":"2"*64,
             "preserved_cohorts":8,"preserved_positions":13,"preserved_gets":13,
             "legacy_positions":242,"legacy_gets":95,"prefix_preserved":True,
             "initial_state_present":True,"public_gets":0,"orders_sent":False,"read_only":True,
             "motor_compatibility":{"profile_sha256":"a"*64,"read_only":True,
                                     "public_gets":0,"orders_sent":False}}
        self.obj.readback=Mock(return_value=self.report)
        for path,raw,_ in self.obj.files():
            path.write_bytes(raw)
        s.PANEL_DROP.write_bytes(self.obj.panel_drop(s.OLD_PANEL))
    def prepare_panel(self):
        s.PANEL_DROP.write_bytes(self.obj.panel_drop(s.NEW_PANEL))
        s.PANEL_RECEIPT.write_bytes(self.obj.panel_receipt())

class Contracts(TestCase):
    def test_gate_before_helper_and_staging(self):
        with patch.object(s,"local_gate",side_effect=s.Stop("gate")), \
             patch.object(s,"verified_d641") as load_helper,patch.object(s.os,"mkdir") as mkdir:
            with self.assertRaises(s.Stop):
                s.publish(COMMIT,TREE)
        load_helper.assert_not_called();mkdir.assert_not_called()

    def test_marker_changes_only_pin_and_capacity(self):
        q=instance(old,p)
        current=q.previous;new=q.marker()
        self.assertEqual(sup.decode_activation(old.canonical(new)),new)
        self.assertEqual(new,{**current,"motor_commit":COMMIT,
                              "rolling":{**current["rolling"],"max_new_cohorts":128}})
        self.assertEqual(current["rolling"]["max_new_cohorts"],30)
        for commit,tree in ((s.OLD,TREE),(COMMIT,s.OLD_TREE),("invalid",TREE)):
            with self.assertRaises(s.Stop):
                s.target_valid(commit,tree)

    @skipUnless(os.name=="posix","exact installed Linux byte templates")
    def test_installed_d641_templates_and_helper_blob(self):
        q=instance(old,p)
        self.assertEqual(sha256(old.canonical(q.previous)).hexdigest(),
                         "204ca01effe15f07875370d98fae0bda3d3fecb4dd2ca98096a7752629fc76bf")
        self.assertEqual(sha256(q.motor_drop(s.OLD_MOTOR)).hexdigest(),
                         "ee3ca5b1b3e3d157586d5067cdaa66a17761f0e69e4ceb59460514038805ed0a")
        self.assertEqual(sha256(q.panel_drop(s.OLD_PANEL)).hexdigest(),
                         "4183767a6405aae2fcc83dac5d7111e1bb83b26a359fb3825346370c7faa5902")
        self.assertEqual(sha256(q.manifest(s.OLD_SUP,s.OLD,s.OLD_TREE)).hexdigest(),
                         "e47666100f86c0bb917f7c51f2511d62347495e4a6cf5ae20cb8b2863c066fef")
        from hashlib import sha1
        raw=(Path(__file__).resolve().parents[1]/"deploy/vps/publish_d641_rolling_paper_once.py").read_bytes()
        self.assertEqual(sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),s.D641_BLOB)

    def test_pinned_receipt_is_required_and_only_exact_extension(self):
        current=previous_marker()
        prior={**current,"rolling":{**current["rolling"],"max_new_cohorts":8}}
        first=old.canonical({"marker":prior})
        rec={"schema":"d642-cohort-capacity-v1","commit":s.OLD,"tree":s.OLD_TREE,
             "orders_sent":False,"profile_modified":False,"old_marker":prior,"new_marker":current}
        h=Mock();h.sha=old.sha;h.canonical=old.canonical
        for item,valid in ((rec,True),({**rec,"new_marker":{**current,"rolling":{
                **current["rolling"],"max_public_gets":501}}},False),({**rec,"orders_sent":True},False)):
            raw=old.canonical(item)
            h.root_bytes.side_effect=lambda path:raw if path==s.D642_RECEIPT else first
            with patch.dict(s.PRESERVED,{s.D642_RECEIPT:old.sha(raw),s.D641_RECEIPT:old.sha(first)}):
                if valid:
                    self.assertEqual(s.predecessor(h),current)
                else:
                    with self.assertRaises(s.Stop):s.predecessor(h)
        with self.assertRaises(s.Stop):s.predecessor(h)

class Transactions(TestCase):
    def test_panel_selected_first_and_only_panel_restarted(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));f.obj.install_panel()
            self.assertEqual(s.PANEL_DROP.read_bytes(),f.obj.panel_drop(s.NEW_PANEL))
            self.assertEqual(s.PANEL_RECEIPT.read_bytes(),f.obj.panel_receipt())
            for path,raw,_ in f.obj.files():self.assertEqual(path.read_bytes(),raw)
            self.assertEqual([c.args[:3] for c in f.h.cmd.call_args_list],[
                ("systemctl","stop",old.PANEL),("systemctl","daemon-reload"),
                ("systemctl","start",old.PANEL)])
            f.obj.finance_readback.assert_called_with(cohorts_limit=30)
            f.h.cmd.reset_mock();f.obj.install_panel();f.h.cmd.assert_not_called()

    def test_panel_failure_restores_previous_d641(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));f.obj.finance_readback.side_effect=s.Stop("fixture")
            with self.assertRaises(s.Stop):f.obj.install_panel()
            self.assertEqual(s.PANEL_DROP.read_bytes(),f.obj.panel_drop(s.OLD_PANEL))
            self.assertFalse(s.PANEL_RECEIPT.exists())
            for path,raw,_ in f.obj.files():self.assertEqual(path.read_bytes(),raw)

    def test_requires_panel_before_migrating(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d))
            with self.assertRaisesRegex(s.Stop,"capacity_panel_required_first"):f.obj.select_motor(f.report)
            f.obj.readback.assert_not_called();f.h.exchange.assert_not_called()

    def test_complete_transaction_retains_prefix_and_no_restart(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));f.prepare_panel();f.obj.select_motor(f.report)
            prefix=f.obj.prefix(f.report)
            for path,_,new in f.obj.files():self.assertEqual(path.read_bytes(),new)
            self.assertEqual(f.head,COMMIT)
            self.assertEqual(s.BACKUP.read_bytes(),f.obj.backup_bytes(prefix))
            self.assertEqual(s.RECEIPT.read_bytes(),f.obj.receipt(prefix))
            self.assertEqual([c.args for c in f.h.cmd.call_args_list],[("systemctl","daemon-reload")])
            self.assertEqual([c.args for c in f.obj.readback.call_args_list],[("prepare",),(),("verify",)])
            f.obj.finance_readback.assert_called_with(cohorts_limit=128)
            self.assertTrue(f.obj.selected())

    def test_changed_prefix_rolls_back_before_marker(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));f.prepare_panel()
            f.obj.readback.side_effect=[f.report,{**f.report,"preserved_gets":14}]
            with self.assertRaisesRegex(s.Stop,"state_profile_or_runtime_changed"):
                f.obj.select_motor(f.report)
            self.assertEqual(f.head,s.OLD)
            for path,raw,_ in f.obj.files():self.assertEqual(path.read_bytes(),raw)
            self.assertTrue(s.PANEL_RECEIPT.exists())
            self.assertFalse(s.BACKUP.exists());self.assertFalse(s.RECEIPT.exists())

    def test_post_boundary_fsync_failure_resume_only_selected_bytes(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));f.prepare_panel()
            def write(path,raw,**kw):
                path.write_bytes(raw)
                if path==f.h.M_DROP:raise OSError("fsync fixture")
            f.h.atomic_file.side_effect=write
            with self.assertRaises(OSError):f.obj.select_motor(f.report)
            self.assertEqual(f.head,COMMIT)
            for path,_,new in f.obj.files():self.assertEqual(path.read_bytes(),new)
            self.assertTrue(s.BACKUP.exists());self.assertFalse(s.RECEIPT.exists())
            f.h.atomic_file.side_effect=lambda path,raw,**kw:path.write_bytes(raw)
            f.h.show.return_value="yes"
            f.obj.finish_selected()
            self.assertEqual(s.RECEIPT.read_bytes(),f.obj.receipt(f.obj.prefix(f.report)))
            self.assertTrue(f.obj.selected())

    def test_partial_marker_cannot_be_guessed_or_resumed(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));f.prepare_panel()
            s.BACKUP.write_bytes(f.obj.backup_bytes(f.obj.prefix(f.report)))
            f.h.ACTIVATION.write_bytes(old.canonical(f.obj.marker()))
            with self.assertRaisesRegex(s.Stop,"selected_file_changed"):f.obj.finish_selected()
            self.assertFalse(s.RECEIPT.exists());f.h.cmd.assert_not_called()

    def test_verify_refuses_regressed_migration_prefix_or_panel_counter(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));f.prepare_panel()
            for path,_,raw in f.obj.files():path.write_bytes(raw)
            prefix=f.obj.prefix(f.report)
            f.obj.readback.return_value={**f.report,"preserved_gets":12}
            with self.assertRaisesRegex(s.Stop,"migration_prefix_changed"):f.obj.verify_selected(prefix)
            f.obj.readback.return_value=f.report
            f.obj.finance_readback.return_value={"funding_capacity":{"cohorts_used":7,
                "positions_used":13,"public_gets_used":13}}
            with self.assertRaisesRegex(s.Stop,"panel_prefix_regressed"):f.obj.verify_selected(prefix)

    def test_worker_report_rejects_wrong_marker_or_profile_gate(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));q=instance(f.h,f.p)
            f.h.selection_eligible.return_value=True
            f.h.owner.return_value=old.canonical(f.report)
            self.assertEqual(q.readback(),f.report)
            for field,val in (("marker",{}),("preserved_gets",12),
                              ("prefix_preserved",False),("legacy_positions",241)):
                f.h.owner.return_value=old.canonical({**f.report,field:val})
                with self.assertRaises(s.Stop):q.readback()
            f.h.owner.return_value=old.canonical(f.report)
            f.h.selection_eligible.return_value=False
            with self.assertRaises(s.Stop):q.readback()
