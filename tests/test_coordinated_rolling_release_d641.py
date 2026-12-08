"""D641 coordinated release transactions; all service changes are mocked."""
from contextlib import nullcontext, redirect_stderr, redirect_stdout
from hashlib import sha256
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import Mock,patch

from test_incremental_release_d636 import load,old
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from scripts import preflight_coordinated_paper_d627 as preflight
from crypto_intelligence_agent.market_data import DataValidationError

s=load("d641","deploy/vps/publish_d641_rolling_paper_once.py")
p=load("d638_readback","deploy/vps/publish_d638_private_panel_once.py")
COMMIT="e"*40
TREE="f"*40
LIMITS={"max_new_cohorts":8,"max_positions_per_cohort":16,
        "max_new_positions":128,"max_public_gets":500}


class Fixture:
    def __init__(self,home):
        self.home=home
        h=self.h=Mock()
        self.p=Mock()
        self.p.drop_bytes=p.drop_bytes
        self.p.NEW_ARGS=p.NEW_ARGS
        self.p.compatible=p.compatible
        self.p.PanelRelease.return_value.other_config.return_value="unchanged"
        self.p.readonly=p.readonly
        h.CTL="systemctl";h.GIT="git";h.PANEL=old.PANEL
        h.MOTOR=old.MOTOR;h.HOME=old.HOME;h.VENV=old.VENV
        h.GUARD=home/"guard";h.MANIFEST=home/"manifest"
        h.ACTIVATION=home/"activation";h.M_DROP=home/"motor"
        h.canonical=old.canonical;h.sha=old.sha
        h.motor_drop=old.motor_drop;h.expected_argv=old.expected_argv
        h.OLD_ARGS=old.OLD_ARGS;h.FLAGS=old.FLAGS
        h.root_bytes.side_effect=lambda path,*args:path.read_bytes()
        h.atomic_file.side_effect=lambda path,raw,**kw:path.write_bytes(raw)
        h.existing_owner_lock.return_value=nullcontext()
        self.head=s.OLD
        def exchange(a,b):
            self.head=COMMIT if self.head==s.OLD else s.OLD
        h.exchange.side_effect=exchange
        h.cmd.side_effect=lambda *args,**kw:self.head.encode() if args[0]=="git" else b""
        h.motor_identity.return_value=("123","456",s.OLD_MOTOR,old.expected_argv(old.OLD_ARGS+old.FLAGS))
        self.obj=s.Release(h,self.p,COMMIT,TREE,LIMITS)
        self.obj.panel_runtime=Mock();self.obj.panel_config=Mock();self.obj.wait_panel=Mock()
        self.obj.baseline=Mock();self.obj.preserved=Mock();self.obj.motor_unit=Mock()
        self.obj.verify_selector=Mock();self.obj.verify_selected=Mock()
        self.obj.finance_readback=Mock()
        self.report={"authorization_sha256":self.obj.authorization(),"initial_state_present":True,
                     "motor_compatibility":{"profile_sha256":"a"*64}}
        self.obj.readback=Mock(return_value=self.report)
        self.p.snapshot_panel.return_value={"profile":"a"*64,"archive":{},"annual":[1,2,3],
            "positions":246,"held":0,"intents":252,"finance":{}}
        for path,raw,_ in self.obj.files():
            path.write_bytes(raw)
        s.PANEL_DROP.write_bytes(self.obj.panel_drop(s.OLD_PANEL))
    def prepare_panel(self):
        s.PANEL_DROP.write_bytes(self.obj.panel_drop(s.NEW_PANEL))
        s.PANEL_RECEIPT.write_bytes(self.obj.panel_receipt())


def paths(home):
    return patch.multiple(s,PANEL_DROP=home/"panel",PANEL_RECEIPT=home/"panel-receipt",
                          BACKUP=home/"backup",RECEIPT=home/"receipt")


class ContractTests(TestCase):
    def test_gate_before_loading_helpers_or_writing(self):
        with patch.object(s,"local_gate",side_effect=s.ReleaseStop("gate")), \
             patch.object(s,"load_helpers") as helper,patch.object(s.os,"mkdir") as mkdir:
            with self.assertRaises(s.ReleaseStop):
                s.publish(COMMIT,TREE,LIMITS)
        helper.assert_not_called();mkdir.assert_not_called()

    def test_exact_marker_and_no_implicit_limits(self):
        obj=s.Release(old,p,COMMIT,TREE,LIMITS)
        marker=obj.marker()
        from crypto_intelligence_agent.j4_rolling_funding_d640 import authorization_digest
        self.assertEqual(sup.decode_activation(old.canonical(marker)),marker)
        self.assertEqual(obj.authorization(),authorization_digest(marker))
        self.assertEqual(marker["rolling"]["base_supplemental_batch_sha256s"],[s.SUPPLEMENT_BATCH])
        for bad in ({}, {**LIMITS,"max_public_gets":True},
                    {**LIMITS,"max_new_cohorts":31},{**LIMITS,"max_new_positions":1}):
            with self.assertRaises(s.ReleaseStop):
                s.Release(old,p,COMMIT,TREE,bad)
        with self.assertRaises(s.ReleaseStop):
            s.Release(old,p,s.OLD,s.OLD_TREE,LIMITS)
        self.assertEqual(obj.panel_drop(s.NEW_PANEL).replace(str(s.NEW_PANEL).encode(),
            str(s.OLD_PANEL).encode()),obj.panel_drop(s.OLD_PANEL))
        self.assertEqual(obj.motor_drop(s.NEW_MOTOR).replace(str(s.NEW_MOTOR).encode(),
            str(s.OLD_MOTOR).encode()),obj.motor_drop(s.OLD_MOTOR))

    @skipUnless(os.name=="posix","actual predecessor POSIX path template")
    def test_templates_match_observed_installed_bytes(self):
        obj=s.Release(old,p,COMMIT,TREE,LIMITS)
        self.assertEqual(sha256(old.canonical(obj.old_marker())).hexdigest(),
                         "0d8864e874e6a5a7fafcb7aae044f09dc97b7b8a1aa5546c19e52c732c225a53")
        self.assertEqual(sha256(obj.motor_drop(s.OLD_MOTOR)).hexdigest(),
                         "b14bfbf41124452c29da9f4b9f8984b77c7f68b5f1ba248f873037ab28106631")
        self.assertEqual(sha256(obj.panel_drop(s.OLD_PANEL)).hexdigest(),
                         "6295392a3b4513dbb03fd3a5e7d91c35b12906b2cbea76ccd21f6a333631ed7f")
        self.assertEqual(sha256(obj.manifest(s.OLD_SUP,s.OLD,s.OLD_TREE)).hexdigest(),
                         "6045bc2f8071e15d42c445ad2c1b867429dd5c12fe819552f5efc9a42cbe39fc")

    @skipUnless(os.name=="posix","Linux release requires the exact checkout blob bytes")
    def test_exact_reused_panel_helper_blob(self):
        h=Mock()
        root=Path(__file__).resolve().parents[1]
        h.root_bytes.side_effect=lambda path,*args:path.read_bytes()
        result=s.panel_helpers(h,root)
        self.assertEqual(result.NEW_ARGS,p.NEW_ARGS)
        h.root_bytes.side_effect=None;h.root_bytes.return_value=b"changed"
        with self.assertRaisesRegex(s.ReleaseStop,"panel_helper_blob_changed"):
            s.panel_helpers(h,root)

    def test_d636_compatibility_requires_complete_pinned_primary(self):
        from dataclasses import replace
        from test_funding_cohorts_d635 import PRIMARY
        batch=replace(PRIMARY,plan_sha256=s.PLAN)
        marker={**s.Release(old,p,COMMIT,TREE,LIMITS).old_marker(),
                "primary_batch_sha256":sha256(batch.encode()).hexdigest()}
        snap=preflight.successor_funding_snapshot(batch,marker,s.OLD)
        self.assertEqual(snap["predecessor_activation_sha256"],
                         sha256(old.canonical(marker)).hexdigest())
        for bad in ({**marker,"primary_batch_sha256":"0"*64},
                    {**marker,"motor_commit":"0"*40},
                    {**marker,"supplemental_plan_sha256s":[]}):
            with self.assertRaises(DataValidationError):
                preflight.successor_funding_snapshot(batch,bad,s.OLD)


class TransactionTests(TestCase):
    def test_panel_before_marker_and_idempotent_panel_resume(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));f.obj.install_panel()
            self.assertEqual(s.PANEL_DROP.read_bytes(),f.obj.panel_drop(s.NEW_PANEL))
            self.assertEqual(s.PANEL_RECEIPT.read_bytes(),f.obj.panel_receipt())
            for path,raw,_ in f.obj.files():
                self.assertEqual(path.read_bytes(),raw)
            self.assertEqual([c.args[:3] for c in f.h.cmd.call_args_list],[
                ("systemctl","stop",old.PANEL),("systemctl","daemon-reload"),
                ("systemctl","start",old.PANEL)])
            f.h.cmd.reset_mock();f.obj.install_panel();f.h.cmd.assert_not_called()

    def test_panel_failure_restores_old_drop_and_no_motor_changes(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));f.obj.finance_readback.side_effect=s.ReleaseStop("fixture")
            with self.assertRaises(s.ReleaseStop):
                f.obj.install_panel()
            self.assertEqual(s.PANEL_DROP.read_bytes(),f.obj.panel_drop(s.OLD_PANEL))
            self.assertFalse(s.PANEL_RECEIPT.exists())
            for path,raw,_ in f.obj.files():
                self.assertEqual(path.read_bytes(),raw)
            self.assertEqual([c.args[2] for c in f.h.cmd.call_args_list
                              if len(c.args)>=3 and c.args[1] in ("stop","start")],
                             [old.PANEL]*4)

    def test_panel_research_idle_gate_no_change(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));f.p.idle_research.side_effect=s.ReleaseStop("busy")
            with self.assertRaises(s.ReleaseStop):
                f.obj.install_panel()
            f.h.cmd.assert_not_called()
            self.assertFalse(s.PANEL_RECEIPT.exists())

    def test_motor_requires_compatible_panel_first(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d))
            with self.assertRaisesRegex(s.ReleaseStop,"dual_panel_required_first"):
                f.obj.select_motor(f.report)
            f.obj.readback.assert_not_called();f.h.exchange.assert_not_called()

    def test_successful_motor_selection_no_motor_restart(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));f.prepare_panel();f.obj.select_motor(f.report)
            for path,_,new in f.obj.files():
                self.assertEqual(path.read_bytes(),new)
            self.assertEqual(f.head,COMMIT)
            self.assertEqual(s.BACKUP.read_bytes(),f.obj.backup_bytes())
            self.assertEqual(s.RECEIPT.read_bytes(),f.obj.receipt())
            self.assertEqual(f.h.cmd.call_args_list[0].args,("systemctl","daemon-reload"))
            self.assertEqual(f.h.cmd.call_count,1)
            self.assertEqual(f.obj.readback.call_args_list[0].kwargs,{"initialize":True})
            self.assertTrue(f.obj.selected())

    def test_pre_boundary_rollback_preserves_new_panel(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));f.prepare_panel()
            f.obj.readback.side_effect=[f.report,{**f.report,"initial_state_present":False}]
            with self.assertRaisesRegex(s.ReleaseStop,"state_profile_or_runtime_changed"):
                f.obj.select_motor(f.report)
            self.assertEqual(f.head,s.OLD)
            for path,raw,_ in f.obj.files():
                self.assertEqual(path.read_bytes(),raw)
            self.assertEqual(s.PANEL_DROP.read_bytes(),f.obj.panel_drop(s.NEW_PANEL))
            self.assertTrue(s.PANEL_RECEIPT.exists())
            self.assertFalse(s.BACKUP.exists());self.assertFalse(s.RECEIPT.exists())

    def test_marker_replace_fsync_failure_rolls_back_before_motor_boundary(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));f.prepare_panel()
            def write(path,raw,**kw):
                path.write_bytes(raw)
                if path==f.h.ACTIVATION and raw==old.canonical(f.obj.marker()):
                    raise OSError("fixture fsync")
            f.h.atomic_file.side_effect=write
            with self.assertRaises(OSError):
                f.obj.select_motor(f.report)
            for path,raw,_ in f.obj.files():
                self.assertEqual(path.read_bytes(),raw)
            self.assertEqual(f.head,s.OLD)
            self.assertFalse(s.BACKUP.exists())

    def test_motor_replace_fsync_failure_never_reverts_selected_marker(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()) as log:
            f=Fixture(Path(d));f.prepare_panel()
            def write(path,raw,**kw):
                path.write_bytes(raw)
                if path==f.h.M_DROP:
                    raise OSError("fixture fsync")
            f.h.atomic_file.side_effect=write
            with self.assertRaises(OSError):
                f.obj.select_motor(f.report)
            self.assertIn("REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED",log.getvalue())
            for path,_,new in f.obj.files():
                self.assertEqual(path.read_bytes(),new)
            self.assertEqual(f.head,COMMIT)
            self.assertTrue(s.BACKUP.exists());self.assertFalse(s.RECEIPT.exists())

    def test_readback_requires_exact_anchors_and_compatible_motor(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));obj=s.Release(f.h,f.p,COMMIT,TREE,LIMITS)
            report={"status":"d640_owner_rolling_preflight","marker":obj.marker(),
                "authorization_sha256":obj.authorization(),"legacy_positions":242,
                "legacy_gets":95,"legacy_batches_unchanged":True,"activation_unchanged":True,
                "read_only":True,"orders_sent":False,"public_gets":0,"initial_state_present":False,
                "motor_compatibility":{"profile_sha256":"a"*64,"read_only":True,
                                       "orders_sent":False,"public_gets":0}}
            f.h.selection_eligible.return_value=True
            f.h.owner.return_value=old.canonical(report)
            self.assertEqual(obj.readback(),report)
            for key,val in (("legacy_positions",241),("marker",{}),
                            ("authorization_sha256","0"*64),("legacy_batches_unchanged",False)):
                f.h.owner.return_value=old.canonical({**report,key:val})
                with self.assertRaises(s.ReleaseStop):
                    obj.readback()
            f.h.owner.return_value=old.canonical(report)
            f.h.selection_eligible.return_value=False
            with self.assertRaises(s.ReleaseStop):
                obj.readback()
