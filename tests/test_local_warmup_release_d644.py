"""D644 transaction and authorization regressions; no live host operations."""
from contextlib import redirect_stdout,redirect_stderr
from hashlib import sha1
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock,patch

from test_incremental_release_d636 import load,old,ROOT
from test_coordinated_rolling_release_d641 import s as d641,p
from test_durable_funding_release_d643 import s as d643,previous_marker
from crypto_intelligence_agent import j4_rolling_funding_d640 as roll

s=load("d644_release","deploy/vps/publish_d644_local_warmup_once.py")
COMMIT="e"*40;TREE="f"*40


def prior():
    with patch.object(d643,"predecessor",return_value=previous_marker()):
        return d643.release_class(d641)(old,p,s.OLD,s.OLD_TREE)


def paths(home):
    return patch.multiple(s,BACKUP=home/"backup",RECEIPT=home/"receipt")


class Fixture:
    def __init__(self,home):
        h=self.h=Mock()
        q=self.q=Mock()
        q.marker.return_value=prior().marker()
        q.motor_drop.side_effect=prior().motor_drop
        h.canonical=old.canonical;h.sha=old.sha
        h.ACTIVATION=home/"marker";h.M_DROP=home/"drop"
        h.CTL="systemctl";h.MOTOR=old.MOTOR
        h.OLD_ARGS=old.OLD_ARGS;h.FLAGS=old.FLAGS
        h.expected_argv=old.expected_argv
        h.root_bytes.side_effect=lambda path,*a:path.read_bytes()
        h.atomic_file.side_effect=lambda path,raw,**kw:path.write_bytes(raw)
        h.motor_identity.return_value=("123","456",s.OLD_MOTOR,old.expected_argv(old.OLD_ARGS+old.FLAGS))
        self.release=s.Release(d643,d641,h,q,COMMIT,TREE)
        r=self.release
        for path,raw,_ in r.files():path.write_bytes(raw)
        def verify_files(*,selected):
            for path,a,b in r.files():
                s.require(path.read_bytes()==(b if selected else a),"selection_file_changed")
        r.verify_files=Mock(side_effect=verify_files)
        r.unit=Mock()
        self.proof={"status":"d644_motor_repin_preflight","old_marker":r.previous,
            "marker":r.marker(),"authorization_sha256":roll.authorization_digest(r.previous),
            "prefix_sha256":"2"*64,"prefix_cohorts":9,"prefix_positions":17,"prefix_gets":17,
            "profile_sha256":"3"*64,"runtime_verified":True,"state_file_unchanged":True,
            "read_only":True,"public_gets":0,"orders_sent":False,
            "motor_compatibility":{"profile_sha256":"3"*64,"read_only":True,"orders_sent":False}}
        r.readback=Mock(return_value=self.proof)
        q.finance_readback.return_value={"funding_capacity":{"cohorts_used":9,
            "positions_used":17,"public_gets_used":17}}

    def unchanged(self):
        for path,raw,_ in self.release.files():assert path.read_bytes()==raw


class Contracts(TestCase):
    def test_local_gate_before_staging(self):
        with patch.object(s,"local_gate",side_effect=s.Stop("gate")), \
             patch.object(s,"load_previous") as load_helper,patch.object(s.os,"mkdir") as mkdir:
            with self.assertRaises(s.Stop):s.publish(COMMIT,TREE)
        load_helper.assert_not_called();mkdir.assert_not_called()

    def test_same_funding_authorization_no_migration(self):
        q=prior()
        r=s.Release(d643,d641,old,q,COMMIT,TREE)
        self.assertEqual(r.marker(),{**r.previous,"motor_commit":COMMIT})
        self.assertEqual(roll.authorization_digest(r.previous),roll.authorization_digest(r.marker()))
        self.assertEqual(roll.state_name(r.previous),roll.state_name(r.marker()))
        self.assertEqual(old.sha(old.canonical(r.previous)),
                         "bc08b77ec1d69a39c2ab463b6eccb8ea87d7d532cf2f99585eaece12453a7d46")
        # The pinned unit bytes come from Linux; normalize only separators
        # for this fixture. Keep the transaction assertions on every OS.
        self.assertEqual(old.sha(r.old_drop().replace(b"\\",b"/")),
                         "d581983baa2e8e5bb926c08975343a9682cccb386b9094b8bf229d52ab22a6da")
        self.assertEqual(r.new_drop().replace(str(s.NEW_MOTOR).encode(),str(s.OLD_MOTOR).encode())
                         .replace(b" --reuse-local-history\n",b"\n"),r.old_drop())
        raw=(ROOT/"deploy/vps/publish_d643_durable_funding_once.py").read_bytes()
        # Git's Windows checkout may expand LF to CRLF. This test compares
        # the canonical Git blob, not a Windows working-tree byte pin.
        # The Linux test and the actual root installer still check raw bytes.
        if os.name=="nt":
            raw=raw.replace(b"\r\n",b"\n")
        self.assertEqual(sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),s.HELPER_BLOB)

    def test_tree_diff_keeps_shared_code_exact(self):
        shared="crypto_intelligence_agent/j4_rolling_funding_d640.py"
        motor="scripts/run_j2_j4_public_paper_resident_d453.py"
        base={shared:("100644","1"*40),motor:("100644","1"*40)}
        new={**base,motor:("100644","2"*40),s.REL:("100644","3"*40),
             "crypto_intelligence_agent/j2_local_warmup_d644.py":("100644","4"*40)}
        self.assertEqual(len(s.compatible_diff(base,new)),3)
        for bad in ({**new,shared:("100644","5"*40)},
                    {**new,"web/app/profile-lab.js":("100644","5"*40)},
                    {k:v for k,v in new.items() if k!=shared}):
            with self.assertRaises(s.Stop):s.compatible_diff(base,bad)
        self.assertEqual(s.tree_map(b"100644 blob "+b"1"*40+b"\tfile\0"),{"file":("100644","1"*40)})
        with self.assertRaises(s.Stop):s.tree_map(b"120000 blob "+b"1"*40+b"\tfile\0")


class Transactions(TestCase):
    def test_select_only_marker_and_motor_drop_no_restart(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.release;r.select()
            prefix=r.prefix(f.proof)
            for path,_,new in r.files():self.assertEqual(path.read_bytes(),new)
            self.assertEqual(s.RECEIPT.read_bytes(),r.receipt(prefix))
            self.assertEqual([x.args for x in f.h.cmd.call_args_list],[("systemctl","daemon-reload")])
            f.h.exchange.assert_not_called()
            self.assertEqual([x.kwargs for x in r.readback.call_args_list],[{},{"prefix":prefix}])

    def test_old_runtime_refuses_before_mutation(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));f.h.motor_identity.return_value=("123","456",d643.OLD_MOTOR,b"old")
            with self.assertRaisesRegex(s.Stop,"natural_rollover"):
                f.release.select()
            f.unchanged();self.assertFalse(s.BACKUP.exists());f.h.atomic_file.assert_not_called()

    def test_before_drop_failure_restores_marker(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.release
            def fail(path,raw,**kw):
                path.write_bytes(raw)
                if path==f.h.ACTIVATION and raw==old.canonical(r.marker()):raise OSError("fixture")
            f.h.atomic_file.side_effect=fail
            with self.assertRaises(OSError):r.select()
            f.unchanged();self.assertFalse(s.BACKUP.exists());self.assertFalse(s.RECEIPT.exists())

    def test_after_drop_failure_preserves_selection_and_recovers_receipt(self):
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
            r.recover()

    def test_readback_requires_live_predecessor_and_exact_prefix(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=s.Release(d643,d641,f.h,f.q,COMMIT,TREE)
            f.h.owner.return_value=old.canonical(f.proof);f.h.selection_eligible.return_value=True
            self.assertEqual(r.readback(),f.proof)
            f.h.owner.return_value=old.canonical({**f.proof,"runtime_verified":False})
            with self.assertRaisesRegex(s.Stop,"runtime_or_motor"):r.readback()
            prefix=r.prefix(f.proof)
            self.assertEqual(r.prefix(r.readback(prefix=prefix)),prefix)
            f.h.owner.return_value=old.canonical({**f.proof,"prefix_sha256":"9"*64})
            with self.assertRaisesRegex(s.Stop,"prefix_changed"):r.readback(prefix=prefix)

    def test_partial_selection_cannot_be_guessed(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.release
            s.BACKUP.write_bytes(r.backup(r.prefix(f.proof),f.proof["profile_sha256"]))
            f.h.M_DROP.write_bytes(r.new_drop())
            with self.assertRaisesRegex(s.Stop,"selection_file_changed"):r.recover()
            self.assertFalse(s.RECEIPT.exists());f.h.cmd.assert_not_called()
