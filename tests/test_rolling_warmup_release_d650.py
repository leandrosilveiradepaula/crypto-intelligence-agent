"""D650 motor-only selection/recovery, with the D651 panel anchor frozen."""
from contextlib import redirect_stdout,redirect_stderr
from hashlib import sha1
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock,patch

from test_local_warmup_release_d644 import Fixture as D644Fixture, s as d644, d643,d641,old
from test_incremental_release_d636 import load
from crypto_intelligence_agent import j4_rolling_funding_d640 as roll

s=load("d650_release","deploy/vps/publish_d650_rolling_warmup_once.py")
COMMIT=s.PRODUCT_COMMIT
TREE=s.PRODUCT_TREE


def paths(home):
    return patch.multiple(s,BACKUP=home/"backup-d650",RECEIPT=home/"receipt-d650")


class Fixture:
    def __init__(self,home):
        f=D644Fixture(home)
        self.h=h=f.h
        self.previous=d644.Release(d643,d641,h,f.q,s.OLD,s.OLD_TREE)
        self.panel=Mock()
        self.panel.h=h
        self.panel.base=SimpleNamespace(d644=d644,d643=d643,d641=d641,q=f.q,motor=self.previous)
        self.d651=Mock()
        self.release=r=s.Release(self.d651,self.panel,COMMIT,TREE)
        h.motor_identity.return_value=("123","456",s.OLD_MOTOR,
            old.expected_argv(old.OLD_ARGS+old.FLAGS+(s.FLAG,)))
        for path,raw,_ in r.files():path.write_bytes(raw)
        def verify_files(*,selected):
            for path,a,b in r.files():
                s.require(path.read_bytes()==(b if selected else a),"selection_file_changed")
        r.verify_files=Mock(side_effect=verify_files)
        r.unit=Mock()
        r.verify_panel_preselection=Mock()
        r.panel_anchor=Mock(return_value="4"*64)
        self.proof={"status":"d650_motor_repin_preflight","old_marker":r.previous,
            "marker":r.marker(),"authorization_sha256":roll.authorization_digest(r.previous),
            "prefix_sha256":"2"*64,"prefix_cohorts":11,"prefix_positions":19,"prefix_gets":19,
            "profile_sha256":"3"*64,"runtime_verified":True,"state_file_unchanged":True,
            "read_only":True,"public_gets":0,"orders_sent":False,
            "motor_compatibility":{"profile_sha256":"3"*64,"read_only":True,"orders_sent":False}}
        r.readback=Mock(return_value=self.proof)
        self.panel.snapshot.return_value={"profile":"3"*64,
            "finance":{"resolved":261,"cohorts":11,"positions":19,"public_gets":19}}

    def unchanged(self):
        for path,raw,_ in self.release.files():assert path.read_bytes()==raw


class Contracts(TestCase):
    def test_local_gate_before_fetch_or_stage(self):
        with patch.object(s,"local_gate",side_effect=s.Stop("gate")), \
             patch.object(s,"load_previous") as helper,patch.object(s.os,"mkdir") as mkdir:
            with self.assertRaises(s.Stop):s.publish(COMMIT,TREE)
        helper.assert_not_called();mkdir.assert_not_called()

    def test_exact_pin_and_exhaustive_tree(self):
        s.target_valid(COMMIT,TREE)
        for a,b in ((s.OLD,TREE),(COMMIT,s.OLD_TREE),("a"*40,TREE)):
            with self.assertRaises(s.Stop):s.target_valid(a,b)
        base={k:("100644","1"*40) for k in s.ALLOWED}
        base["funding.py"]=("100644","2"*40)
        new={**base,**{k:("100644","3"*40) for k in s.ALLOWED}}
        self.assertEqual(s.compatible_diff(base,new),s.ALLOWED)
        for bad in ({**new,"funding.py":("100644","4"*40)},
                    {**new,"web/app/profile-lab.js":("100644","4"*40)},
                    {**new,next(iter(s.ALLOWED)):("100755","4"*40)},
                    {k:v for k,v in new.items() if k!="funding.py"},base):
            with self.assertRaises(s.Stop):s.compatible_diff(base,bad)

    def test_pinned_helper_bytes(self):
        raw=b"VALUE=1\n";pin=sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
        with patch.object(s,"HELPER_BLOB",pin):
            self.assertEqual(s.verified_helper(raw).VALUE,1)
            with self.assertRaises(s.Stop):s.verified_helper(raw+b"\n")

    def test_motor_drop_keeps_flags_and_funding_state(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.release
            self.assertEqual(r.new_drop(),r.old_drop().replace(str(s.OLD_MOTOR).encode(),
                                                               str(s.NEW_MOTOR).encode()))
            self.assertEqual(r.new_drop().count(s.FLAG.encode()),1)
            self.assertEqual(r.marker(),{**r.previous,"motor_commit":COMMIT})
            self.assertEqual(roll.authorization_digest(r.previous),roll.authorization_digest(r.marker()))
            self.assertEqual(roll.state_name(r.previous),roll.state_name(r.marker()))


class Transactions(TestCase):
    def test_select_then_idempotent_recovery(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.release;r.select()
            prefix=r.prefix(f.proof)
            for path,_,new in r.files():self.assertEqual(path.read_bytes(),new)
            self.assertEqual(s.RECEIPT.read_bytes(),r.receipt(prefix))
            self.assertEqual([x.args for x in f.h.cmd.call_args_list],[("systemctl","daemon-reload")])
            r.verify_panel_preselection.assert_called_once()
            f.panel.snapshot.assert_called_with(prefix,new=True)
            f.h.exchange.assert_not_called()
            f.h.cmd.reset_mock();f.h.atomic_file.reset_mock()
            r.recover()
            f.h.cmd.assert_not_called();f.h.atomic_file.assert_not_called()

    def test_unpublished_panel_refuses_before_any_change(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.release
            r.verify_panel_preselection.side_effect=s.Stop("panel_not_selected")
            with self.assertRaisesRegex(s.Stop,"panel_not_selected"):r.select()
            f.unchanged();f.h.atomic_file.assert_not_called();f.h.cmd.assert_not_called()

    def test_old_runtime_refuses_before_mutation(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.release
            f.h.motor_identity.return_value=("123","456",d644.OLD_MOTOR,b"old")
            with self.assertRaisesRegex(s.Stop,"natural_rollover"):r.select()
            f.unchanged();f.h.atomic_file.assert_not_called()

    def test_before_drop_failure_restores_marker(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.release
            def fail(path,raw,**kw):
                path.write_bytes(raw)
                if path==f.h.ACTIVATION and raw==old.canonical(r.marker()):raise OSError("fixture")
            f.h.atomic_file.side_effect=fail
            with self.assertRaises(OSError):r.select()
            f.unchanged();self.assertFalse(s.BACKUP.exists());self.assertFalse(s.RECEIPT.exists())

    def test_after_drop_failure_recovers_without_restart(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.release
            def fail(path,raw,**kw):
                path.write_bytes(raw)
                if path==f.h.M_DROP:raise OSError("fixture")
            f.h.atomic_file.side_effect=fail
            with self.assertRaises(OSError):r.select()
            for path,_,new in r.files():self.assertEqual(path.read_bytes(),new)
            self.assertTrue(s.BACKUP.exists());self.assertFalse(s.RECEIPT.exists())
            f.h.atomic_file.side_effect=lambda path,raw,**kw:path.write_bytes(raw)
            f.h.show.return_value="yes";r.recover()
            self.assertEqual(s.RECEIPT.read_bytes(),r.receipt(r.prefix(f.proof)))
            self.assertTrue(all(x.args==("systemctl","daemon-reload") for x in f.h.cmd.call_args_list))

    def test_changed_panel_anchor_never_recovers_over_mutated_state(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.release
            prefix=r.prefix(f.proof)
            s.BACKUP.write_bytes(r.backup(prefix,f.proof["profile_sha256"]))
            r.panel_anchor.return_value="5"*64
            with self.assertRaisesRegex(s.Stop,"backup_conflict"):r.recover()
            f.unchanged();f.h.atomic_file.assert_not_called();f.h.cmd.assert_not_called()

    def test_prefix_or_profile_regression_blocks_receipt(self):
        for change in ("profile","finance"):
            with self.subTest(change=change),TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
                f=Fixture(Path(d));r=f.release
                if change=="profile":f.panel.snapshot.return_value["profile"]="6"*64
                else:f.panel.snapshot.return_value["finance"]["positions"]=18
                with self.assertRaisesRegex(s.Stop,"panel_profile_changed|panel_prefix_regressed"):r.select()
                self.assertFalse(s.RECEIPT.exists())
                self.assertTrue(s.BACKUP.exists())
                self.assertEqual(f.h.M_DROP.read_bytes(),r.new_drop())
