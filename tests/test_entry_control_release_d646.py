"""D646 transaction tests: no service, network or live PAPER writes."""
from contextlib import nullcontext,redirect_stdout,redirect_stderr
from hashlib import sha1,sha256
import io
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock,patch

from test_incremental_release_d636 import load,old,ROOT

s=load("d646_release","deploy/vps/publish_d646_entry_control_panel_once.py")


def control(enabled=False,paused=False,sequence=0):
    return {"schema_version":"d645-paper-entry-control-v1","paused":paused,
            "sequence":sequence,"changed_at_ms":1 if sequence else 0,
            "last_action":("pause" if paused else "resume") if sequence else "unset",
            "mutation_enabled":enabled,"paper_only":True,"orders_sent":False,
            "live_trading_authorized":False}


def paths(home):
    return patch.multiple(s,DROP=home/"drop",INTENT=home/"intent",RECEIPT=home/"receipt")


class Fixture:
    def __init__(self,home,enabled=True):
        h=self.h=Mock();q=self.q=Mock();p=q.p
        h.canonical=old.canonical;h.sha=old.sha;h.PANEL="panel";h.CTL="ctl"
        h.root_bytes.side_effect=lambda path,*a:path.read_bytes()
        h.atomic_file.side_effect=lambda path,raw,**kw:path.write_bytes(raw)
        h.existing_owner_lock.side_effect=lambda *a:nullcontext()
        h.show.return_value="yes"
        p.NEW_ARGS=("python","-m","server")
        q.panel_drop.side_effect=lambda repo:("[Service]\nWorkingDirectory="+str(repo)+"\nExecStart=python -m server\n").encode()
        self.r=s.Release(Mock(),h,q,Mock(),enabled)
        self.r.static=Mock(return_value="a"*64)
        self.r.config=Mock();self.r.runtime=Mock();self.r.wait=Mock()
        self.r.owner_control=Mock(return_value=s.checked_control(control(),enabled=False))
        self.r.http_control=Mock(return_value=s.checked_control(control(enabled),enabled=enabled))
        self.r.baseline=Mock(return_value={"schema":"d646-panel-intent-v1",
            "product":s.PRODUCT_SHA,"tree":s.PRODUCT_TREE,"enabled":enabled,
            "static":"a"*64,"profile":"b"*64,"positions":259,"intents":276,
            "archive":"c"*64,"annual":"d"*64,"funding":[9,17,17,259],
            "switch":self.r.owner_control()})
        self.r.check_baseline=Mock()
        p.readonly.side_effect=lambda x:x
        p.data.return_value={"revision":"b"*64}
        s.DROP.write_bytes(self.r.drop(False))

    def commands(self):
        return [c.args for c in self.h.cmd.call_args_list]


class Contracts(TestCase):
    def test_local_gate_precedes_helper_and_stage(self):
        with patch.object(s,"local_gate",side_effect=s.Stop("gate")), \
             patch.object(s,"load_previous") as load_helper,patch.object(s.os,"mkdir") as mkdir:
            with self.assertRaises(s.Stop):s.publish(True)
        load_helper.assert_not_called();mkdir.assert_not_called()

    def test_pinned_helper_canonical_blob(self):
        raw=(ROOT/"deploy/vps/publish_d644_local_warmup_once.py").read_bytes()
        if os.name=="nt":raw=raw.replace(b"\r\n",b"\n")
        self.assertEqual(sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),s.HELPER_BLOB)

    def test_control_contract_rejects_inconsistent_state(self):
        self.assertEqual(s.checked_control(control(),enabled=False)["sequence"],0)
        self.assertTrue(s.checked_control(control(True,True,1),enabled=True)["paused"])
        for bad in ({**control(),"paused":True},{**control(),"sequence":True},
                    {**control(),"orders_sent":True},{**control(),"last_action":"resume"},
                    {**control(),"mutation_enabled":True},{**control(),"changed_at_ms":1}):
            with self.assertRaises(s.Stop):s.checked_control(bad,enabled=False)

    def test_readonly_and_enabled_drop_differ_only_explicit_flag(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.r
            enabled=r.drop(True);self.assertTrue(enabled.endswith(b" "+s.FLAG.encode()+b"\n"))
            self.assertEqual(r.args(True),r.args(False)+(s.FLAG,))
            r.enabled=False
            self.assertEqual(enabled,r.drop(True)[:-1]+b" "+s.FLAG.encode()+b"\n")
            self.assertEqual(r.args(True),r.args(False))


class Transaction(TestCase):
    def test_publish_only_panel_and_idempotent(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.r;r.select()
            self.assertEqual(s.RECEIPT.read_bytes(),r.receipt())
            self.assertEqual(s.DROP.read_bytes(),r.drop(True))
            self.assertEqual(f.commands(),[("ctl","stop","panel"),("ctl","daemon-reload"),("ctl","start","panel")])
            self.assertEqual([x.args[1] for x in r.check_baseline.call_args_list],[True])
            f.h.cmd.reset_mock()
            with patch.object(s,"capacity",return_value=(9,17,17,259)):
                r.select()
            f.h.cmd.assert_not_called()
            f.h.exchange.assert_not_called()

    def test_rollback_on_failed_projection(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            r.check_baseline.side_effect=s.Stop("projection")
            with self.assertRaisesRegex(s.Stop,"projection"):r.select()
            self.assertEqual(s.DROP.read_bytes(),r.drop(False))
            self.assertFalse(s.RECEIPT.exists());self.assertFalse(s.INTENT.exists())
            self.assertEqual(f.commands(),[("ctl","stop","panel"),("ctl","daemon-reload"),("ctl","start","panel"),
                                           ("ctl","stop","panel"),("ctl","daemon-reload"),("ctl","start","panel")])

    def test_recover_exact_intent_and_drop_without_second_stop(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            s.INTENT.write_bytes(f.h.canonical(r.baseline()))
            s.DROP.write_bytes(r.drop(True))
            r.select()
            self.assertEqual(s.RECEIPT.read_bytes(),r.receipt())
            self.assertEqual(f.commands(),[("ctl","daemon-reload"),("ctl","start","panel")])

    def test_conflicting_intent_or_drop_does_not_touch_unit(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.r
            s.INTENT.write_bytes(f.h.canonical({**r.baseline(),"enabled":False}))
            with self.assertRaises(s.Stop):r.select()
            f.h.cmd.assert_not_called()
            s.INTENT.write_bytes(f.h.canonical(r.baseline()))
            s.DROP.write_bytes(b"foreign")
            with self.assertRaises(s.Stop):r.select()
            f.h.cmd.assert_not_called()

    def test_fresh_preselection_conflict_never_restarts_panel(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.r
            r.owner_control.return_value=s.checked_control(control(False,True,1),enabled=False)
            # The fixture's baseline was captured before the other control.
            with self.assertRaisesRegex(s.Stop,"preselection_changed"):r.select()
            f.h.cmd.assert_not_called()
            self.assertEqual(s.DROP.read_bytes(),r.drop(False))
            self.assertFalse(s.RECEIPT.exists())

    def test_recover_after_old_panel_stop_before_drop(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            s.INTENT.write_bytes(f.h.canonical(r.baseline()))
            f.h.show.side_effect=lambda unit,key:"inactive" if key=="ActiveState" else "yes"
            r.select()
            self.assertEqual(s.RECEIPT.read_bytes(),r.receipt())
            self.assertEqual(f.commands(),[("ctl","start","panel"),("ctl","stop","panel"),
                                           ("ctl","daemon-reload"),("ctl","start","panel")])

    def test_durable_receipt_after_fsync_error_never_rolls_back(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            def write(path,raw,**kw):
                path.write_bytes(raw)
                if path==s.RECEIPT:raise OSError("fixture fsync")
            f.h.atomic_file.side_effect=write
            with self.assertRaises(OSError):r.select()
            self.assertEqual(s.RECEIPT.read_bytes(),r.receipt())
            self.assertEqual(s.DROP.read_bytes(),r.drop(True))
            self.assertEqual(f.commands(),[("ctl","stop","panel"),("ctl","daemon-reload"),("ctl","start","panel")])
