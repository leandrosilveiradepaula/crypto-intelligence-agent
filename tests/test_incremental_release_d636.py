"""D636 transaction and supplemental authorization fixtures; no live host actions."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT=Path(__file__).resolve().parents[1]
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

s=load("d636","deploy/vps/publish_d636_incremental_funding_once.py")
old=load("d627","deploy/vps/publish_d627_financial_once.py")
COMMIT="b"*40
TREE="c"*40

class Fixture:
    def __init__(self,tmp):
        self.root=Path(tmp)
        self.h=Mock()
        self.h.canonical=old.canonical
        self.h.MANIFEST=self.root/"manifest"
        self.h.ACTIVATION=self.root/"activation"
        self.h.M_DROP=self.root/"motor"
        self.h.GUARD=self.root/"guard"
        self.h.GIT="git";self.h.CTL="systemctl"
        self.h.OLD_ARGS=old.OLD_ARGS;self.h.FLAGS=old.FLAGS
        self.h.manifest=old.manifest
        self.h.activation=old.activation
        self.h.motor_drop=old.motor_drop
        self.h.expected_argv=old.expected_argv
        self.h.root_bytes.side_effect=lambda p,*a:p.read_bytes()
        self.h.atomic_file.side_effect=lambda p,raw,**kw:p.write_bytes(raw)
        self.head=s.OLD
        def exchange(a,b):
            self.head=COMMIT if self.head==s.OLD else s.OLD
        self.h.exchange.side_effect=exchange
        def cmd(*args,**kw):
            return self.head.encode() if args[0]=="git" else b""
        self.h.cmd.side_effect=cmd
        self.h.motor_identity.return_value=("123","456",s.OLD_MOTOR,old.expected_argv(old.OLD_ARGS+old.FLAGS))
        self.obj=s.Successor(self.h,COMMIT,TREE)
        self.obj.preserved=Mock()
        self.obj.motor_unit=Mock()
        self.obj.baseline=Mock()
        self.obj.verify_selected=Mock()
        self.obj.verify_selector=Mock()
        self.report={"profile_sha256":s.PROFILE,"primary_batch_sha256":s.PRIMARY_BATCH,
                     "supplement_state_initialized":True,"supplement_state_sha256":"a"*64}
        self.obj.readback=Mock(return_value=self.report)
        for p,raw,_ in self.obj.old_files():p.write_bytes(raw)
        self.backup=self.root/"backup"
        self.receipt=self.root/"receipt"

class SuccessorTests(unittest.TestCase):
    def test_gate_before_loading_helpers(self):
        with patch.object(s,"local_gate",side_effect=s.SuccessorStop("gate")), \
             patch.object(s,"load_helpers") as helper,patch.object(s.os,"mkdir") as mkdir:
            with self.assertRaises(s.SuccessorStop):s.publish(COMMIT,TREE)
        helper.assert_not_called();mkdir.assert_not_called()

    def test_pin_and_exact_argv_preserved(self):
        obj=s.Successor(old,COMMIT,TREE)
        with self.assertRaises(s.SuccessorStop):s.Successor(old,s.OLD,s.OLD_TREE)
        self.assertEqual(obj.new_drop().replace(str(s.NEW_MOTOR).encode(),str(s.OLD_MOTOR).encode()),obj.old_drop())
        self.assertEqual(json.loads(obj.manifest(s.NEW_SUP,COMMIT,TREE))["checkout"],"d636-repo")
        marker=json.loads(obj.new_activation())
        self.assertEqual(marker["plan_sha256"],s.PLAN)
        self.assertEqual(marker["primary_batch_sha256"],s.PRIMARY_BATCH)
        self.assertEqual(marker["supplemental_plan_sha256s"],[s.SUPPLEMENT])
        self.assertEqual(json.loads(old.activation(s.OLD))["schema"],"d624-reviewed-recent-funding-v1")

    def test_successful_selection_only_changes_code_references(self):
        with TemporaryDirectory() as tmp:
            f=Fixture(tmp)
            with patch.multiple(s,BACKUP=f.backup,RECEIPT=f.receipt):
                f.obj.select_under_locks(f.report)
                self.assertEqual(f.head,COMMIT)
                for p,_,new in f.obj.old_files():self.assertEqual(p.read_bytes(),new)
                self.assertEqual(f.backup.read_bytes(),f.obj.backup_bytes())
                receipt=json.loads(f.receipt.read_bytes())
                self.assertFalse(receipt["funding_reset"])
                self.assertFalse(receipt["motor_restarted"])
                self.assertFalse(receipt["orders_sent"])
                self.assertEqual(receipt["primary_batch_sha256"],s.PRIMARY_BATCH)
                self.assertEqual(receipt["supplemental_plan_sha256s"],[s.SUPPLEMENT])
                self.assertTrue(receipt["supplement_initialization_explicitly_approved"])
                self.assertEqual(f.obj.readback.call_args_list[0].kwargs,{"initialize":True})
                self.assertEqual(f.h.cmd.call_args_list[0].args,("systemctl","daemon-reload"))
                self.assertEqual(f.h.cmd.call_count,1)

    def test_funding_changed_before_boundary_restores_predecessor(self):
        with TemporaryDirectory() as tmp:
            f=Fixture(tmp)
            changed={**f.report,"supplement_state_sha256":"0"*64}
            f.obj.readback.side_effect=[f.report,changed]
            with patch.multiple(s,BACKUP=f.backup,RECEIPT=f.receipt),redirect_stderr(io.StringIO()) as log:
                with self.assertRaisesRegex(s.SuccessorStop,"funding_or_runtime_changed"):
                    f.obj.select_under_locks(f.report)
                self.assertIn("PRESELECTION_RESTORED",log.getvalue())
                self.assertEqual(f.head,s.OLD)
                for p,raw,_ in f.obj.old_files():self.assertEqual(p.read_bytes(),raw)
                self.assertFalse(f.backup.exists());self.assertFalse(f.receipt.exists())
                self.assertFalse(any("daemon-reload" in c.args for c in f.h.cmd.call_args_list))

    def test_activation_replace_then_fsync_failure_rolls_back_before_boundary(self):
        with TemporaryDirectory() as tmp:
            f=Fixture(tmp)
            def write(p,raw,**kw):
                p.write_bytes(raw)
                if p==f.h.ACTIVATION and raw==f.obj.new_activation():
                    raise OSError("fixture fsync")
            f.h.atomic_file.side_effect=write
            with patch.multiple(s,BACKUP=f.backup,RECEIPT=f.receipt),redirect_stderr(io.StringIO()):
                with self.assertRaises(OSError):f.obj.select_under_locks(f.report)
                self.assertEqual(f.head,s.OLD)
                for p,raw,_ in f.obj.old_files():self.assertEqual(p.read_bytes(),raw)

    def test_motor_replace_then_fsync_failure_never_rolls_back(self):
        with TemporaryDirectory() as tmp:
            f=Fixture(tmp)
            def write(p,raw,**kw):
                p.write_bytes(raw)
                if p==f.h.M_DROP:raise OSError("fixture fsync")
            f.h.atomic_file.side_effect=write
            with patch.multiple(s,BACKUP=f.backup,RECEIPT=f.receipt),redirect_stderr(io.StringIO()) as log:
                with self.assertRaises(OSError):f.obj.select_under_locks(f.report)
                self.assertIn("REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED",log.getvalue())
                self.assertEqual(f.head,COMMIT)
                for p,_,new in f.obj.old_files():self.assertEqual(p.read_bytes(),new)
                self.assertTrue(f.backup.exists());self.assertFalse(f.receipt.exists())
                self.assertEqual(f.h.exchange.call_count,1)

    def test_post_boundary_reload_failure_keeps_both_versions(self):
        with TemporaryDirectory() as tmp:
            f=Fixture(tmp)
            f.h.cmd.side_effect=OSError("fixture daemon reload")
            with patch.multiple(s,BACKUP=f.backup,RECEIPT=f.receipt),redirect_stderr(io.StringIO()) as log:
                with self.assertRaises(OSError):f.obj.select_under_locks(f.report)
                self.assertIn("REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED",log.getvalue())
                self.assertEqual(f.head,COMMIT)
                self.assertTrue(f.backup.exists());self.assertFalse(f.receipt.exists())

    def test_idempotent_receipt_not_conditioned_on_funding_remaining_unchanged(self):
        with TemporaryDirectory() as tmp:
            f=Fixture(tmp)
            with patch.multiple(s,BACKUP=f.backup,RECEIPT=f.receipt):
                f.obj.select_under_locks(f.report)
                f.obj.readback.reset_mock()
                self.assertTrue(f.obj.selected())
                f.obj.readback.assert_not_called()
                data=json.loads(f.receipt.read_bytes())
                data["plan_sha256"]="0"*64
                f.receipt.write_bytes(old.canonical(data))
                with self.assertRaisesRegex(s.SuccessorStop,"receipt_conflict"):f.obj.selected()

    def test_readback_requires_exact_primary_and_supplement(self):
        with TemporaryDirectory() as tmp:
            f=Fixture(tmp);obj=s.Successor(f.h,COMMIT,TREE)
            good={"status":"d636_owner_cohort_checked","orders_sent":False,"public_gets":0,
                  "profile_sha256":s.PROFILE,"primary_plan":s.PLAN,
                  "primary_batch_sha256":s.PRIMARY_BATCH,"primary_positions":219,
                  "primary_resolved":219,"supplement_plan":s.SUPPLEMENT,"supplement_positions":23,
                  "supplement_pending":17,"supplement_initial_or_absent":True,
                  "activation_unchanged":True,"funding_reset":False,
                  "ready_for_compatible_held_selection":True,
                  "supplement_state_initialized":False}
            f.h.selection_eligible.return_value=True
            f.h.owner.return_value=json.dumps(good).encode()
            self.assertEqual(obj.readback(),good)
            with self.assertRaises(s.SuccessorStop):obj.readback(initialize=True)
            good["supplement_state_initialized"]=True
            f.h.owner.return_value=json.dumps(good).encode()
            self.assertEqual(obj.readback(initialize=True),good)
            for key,value in (("profile_sha256","0"*64),("primary_batch_sha256","0"*64),
                 ("supplement_plan","0"*64),("primary_resolved",218),("funding_reset",True),
                 ("supplement_initial_or_absent",False),("activation_unchanged",False)):
                f.h.owner.return_value=json.dumps({**good,key:value}).encode()
                with self.assertRaises(s.SuccessorStop):obj.readback()
            import subprocess
            f.h.owner.side_effect=subprocess.CalledProcessError(1,["fixture"])
            with self.assertRaisesRegex(s.SuccessorStop,"owner_cohort_preflight_failed"):
                obj.readback()

    def test_initialization_failure_does_not_select(self):
        with TemporaryDirectory() as tmp:
            f=Fixture(tmp);f.obj.readback.side_effect=s.SuccessorStop("init")
            with patch.multiple(s,BACKUP=f.backup,RECEIPT=f.receipt):
                with self.assertRaises(s.SuccessorStop):f.obj.select_under_locks(f.report)
                self.assertFalse(f.backup.exists())
                self.assertFalse(f.receipt.exists())
                f.h.exchange.assert_not_called()
                f.h.atomic_file.assert_not_called()
                for p,raw,_ in f.obj.old_files():self.assertEqual(p.read_bytes(),raw)
