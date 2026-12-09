"""D648 fixture-only panel selection and recovery; never touch a real unit."""
from contextlib import nullcontext,redirect_stdout,redirect_stderr
from copy import deepcopy
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock,patch
from test_incremental_release_d636 import load,ROOT
from test_paper_control_release_d646 import Fixture as D646Fixture, PREFIX, PROFILE, SHARED, control, s as d646

s=load("d648_release","deploy/vps/publish_d648_clinia_panel_once.py")


def paths(home):
    return patch.multiple(s,INTENT=home/"intent-d648",RECEIPT=home/"receipt-d648")


class Fixture:
    def __init__(self,home):
        f=D646Fixture(home)
        self.h=f.h
        self.prior=f.r
        self.prior.d644.HEX64=f.r.d644.HEX64
        self.prior.compatible=d646.Release.compatible.__get__(self.prior)
        self.r=s.Release(d646,self.prior)
        r=self.r;h=self.h
        # Real two known WD overrides; both keep the entry-control flag.
        self.old=("[Service]\nWorkingDirectory="+str(s.OLD_PANEL)+"\nExecStart=python "
                  +d646.FLAG+"\n").encode()
        self.prior.new_drop=Mock(return_value=self.old)
        r.drop.write_bytes(self.old)
        r.shared=Mock(return_value=(PREFIX,PROFILE,SHARED))
        r.verify_product=Mock()
        def check(new,**kw):
            s.require(r.drop.read_bytes()==(r.new_drop() if new else r.old_drop()),"drop mismatch")
        r.config=Mock(side_effect=check);r.runtime=Mock(side_effect=check)
        r.wait=Mock(side_effect=check);r.reconcile=Mock(side_effect=check)
        self.before=deepcopy(f.before);self.after=deepcopy(self.before)
        r.snapshot=Mock(side_effect=lambda p,*,new:deepcopy(self.after if new else self.before))


class Contracts(TestCase):
    def test_gate_precedes_helper_fetch(self):
        with patch.object(s,"local_gate",side_effect=s.Stop("gate")),patch.object(s,"load_previous") as f:
            with self.assertRaises(s.Stop):s.publish()
        f.assert_not_called()

    def test_verified_predecessor(self):
        raw=(ROOT/"deploy/vps/publish_d646_paper_control_once.py").read_bytes()
        if os.name=="nt":raw=raw.replace(b"\r\n",b"\n")
        d=s.verified_helper(raw)
        self.assertEqual(d.PRODUCT_COMMIT,s.PREVIOUS_COMMIT)
        with self.assertRaises(s.Stop):s.verified_helper(raw+b"\n")

    def test_allow_only_reviewed_asset_delta(self):
        before={k:("100644","a"*40) for k in s.ASSETS}
        before["engine.py"]=("100644","c"*40)
        after={**before,**{k:("100644","b"*40) for k in s.ASSETS}}
        self.assertEqual(s.panel_delta(before,after),s.ASSETS)
        for bad in ({**after,"engine.py":("100644","d"*40)},
                    {**after,"scripts/serve_paper_profile_lab_d487.py":("100644","d"*40)},
                    {**after,next(iter(s.ASSETS)):("100755","b"*40)},
                    {k:v for k,v in after.items() if k!="engine.py"},
                    before):
            with self.assertRaises(s.Stop):s.panel_delta(before,bad)

    def test_drop_only_changes_checkout_and_never_control_flag(self):
        with TemporaryDirectory() as d:
            f=Fixture(Path(d));r=f.r
            self.assertEqual(r.new_drop(),r.old_drop().replace(str(s.OLD_PANEL).encode(),str(s.NEW_PANEL).encode()))
            self.assertEqual(r.new_drop().count(d646.FLAG.encode()),1)


class Transactions(TestCase):
    def test_success_and_idempotence_with_later_operator_action(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.r;r.publish()
            self.assertEqual(r.drop.read_bytes(),r.new_drop())
            self.assertTrue(s.RECEIPT.exists())
            self.assertEqual([c.args for c in f.h.cmd.call_args_list],
                [("systemctl","stop","panel"),("systemctl","daemon-reload"),("systemctl","start","panel")])
            receipt=s.RECEIPT.read_bytes()
            f.after["control"]=d646.control_report(control(paused=True),enabled=False)
            f.h.cmd.reset_mock();f.h.atomic_file.reset_mock()
            r.publish()
            self.assertEqual(s.RECEIPT.read_bytes(),receipt)
            f.h.cmd.assert_not_called();f.h.atomic_file.assert_not_called()

    def test_operator_pause_during_cutover_is_preserved(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            f.after["control"]=d646.control_report(control(paused=True),enabled=False)
            r.select()
            self.assertTrue(s.RECEIPT.exists())
            self.assertTrue(f.after["control"]["paused"])

    def test_failed_readback_rolls_back_panel_not_journal_even_after_operator_action(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            f.after["finance"]["positions"]=16
            f.after["control"]=d646.control_report(control(paused=True),enabled=False)
            with self.assertRaisesRegex(RuntimeError,"preservation"):r.select()
            self.assertEqual(r.drop.read_bytes(),r.old_drop())
            self.assertFalse(s.RECEIPT.exists());self.assertTrue(s.INTENT.exists())
            self.assertTrue(f.after["control"]["paused"])
            self.assertTrue(all(c.args[1]=="daemon-reload" or c.args[2]=="panel"
                                for c in f.h.cmd.call_args_list))
            f.after["finance"]=deepcopy(f.before["finance"])
            r.select()
            self.assertTrue(s.RECEIPT.exists())

    def test_interrupted_cutover_resumes_exact_known_override(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            record=r.intent(PREFIX,SHARED,f.before)
            s.INTENT.write_bytes(f.h.canonical(record))
            r.drop.write_bytes(r.new_drop())
            r.select()
            self.assertEqual(s.RECEIPT.read_bytes(),r.receipt(record))
            r.reconcile.assert_called_once_with(True)
            f.h.cmd.assert_not_called()

    def test_unexpected_override_never_writes(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.r
            r.drop.write_bytes(b"unknown")
            with self.assertRaises(s.Stop):r.select()
            f.h.atomic_file.assert_not_called();f.h.cmd.assert_not_called()
            r.drop.write_bytes(r.new_drop())
            with self.assertRaisesRegex(s.Stop,"without_intent"):r.select()
            f.h.atomic_file.assert_not_called();f.h.cmd.assert_not_called()

    def test_regressed_switch_fails_closed(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            f.before["control"]=d646.control_report(control(paused=True),enabled=False)
            with self.assertRaisesRegex(s.Stop,"entry_control_regression"):r.select()
            self.assertEqual(r.drop.read_bytes(),r.old_drop())
            self.assertFalse(s.RECEIPT.exists())

    def test_shared_configuration_must_not_change(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            r.shared.side_effect=[(PREFIX,PROFILE,SHARED),(PREFIX,PROFILE,"0"*64)]
            with self.assertRaisesRegex(s.Stop,"nonpanel_state_changed"):r.select()
            self.assertEqual(r.drop.read_bytes(),r.old_drop())
            self.assertFalse(s.RECEIPT.exists())

    def test_uncertain_receipt_does_not_roll_back(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            def write(path,data,**kw):
                path.write_bytes(data)
                if path==s.RECEIPT:raise OSError("fsync")
            f.h.atomic_file.side_effect=write
            with self.assertRaises(OSError):r.select()
            self.assertTrue(s.RECEIPT.exists())
            self.assertEqual(r.drop.read_bytes(),r.new_drop())
            f.h.atomic_file.reset_mock();r.select()
            f.h.atomic_file.assert_not_called()
