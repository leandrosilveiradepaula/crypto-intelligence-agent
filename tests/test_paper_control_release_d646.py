"""D646 transaction fixture: no systemd, real files, or network touched."""
from copy import deepcopy
from contextlib import nullcontext,redirect_stdout,redirect_stderr
from hashlib import sha1
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock,patch

from test_incremental_release_d636 import load,old,ROOT

s=load("d646_release","deploy/vps/publish_d646_paper_control_once.py")


def control(*,paused=False,enabled=False):
    return {"schema_version":"d645-paper-entry-control-v1","paused":paused,
            "sequence":int(paused),"changed_at_ms":123 if paused else 0,
            "last_action":"pause" if paused else "unset","mutation_enabled":enabled,
            "paper_only":True,"orders_sent":False,"live_trading_authorized":False}


def finance():
    return {"funding_capacity":{"cohorts_limit":128,"positions_limit":128,"public_gets_limit":500,
                                "cohorts_used":9,"positions_used":17,"public_gets_used":17},
            "funding_rolling_enabled":True,"funding_settlement_verified":False,
            "account_balance_verified":False,"position_inventory_stable_on_readback":True,
            "public_gets":0,"profile_modified":False,"orders_sent":False,
            "funding_resolved_closed_positions":259,
            "closed_conditional_net_after_funding_low_quote":"1",
            "closed_conditional_net_after_funding_high_quote":"1"}


PREFIX={"prefix_cohorts":9,"prefix_positions":17,"prefix_gets":17,
        "authorization_sha256":"a"*64,"prefix_sha256":"b"*64}
PROFILE="c"*64
SHARED="d"*64


def paths(home):
    return patch.multiple(s,INTENT=home/"intent",RECEIPT=home/"receipt")


class Fixture:
    def __init__(self,home):
        h=self.h=Mock()
        d644=Mock()
        import re
        d644.HEX64=re.compile(r"[a-f0-9]{64}\Z")
        d643=Mock();d643.PANEL_DROP=home/"drop"
        d641=Mock();d641.PROFILE_LOCK=home/"lock"
        h.canonical=old.canonical;h.sha=old.sha
        h.root_bytes.side_effect=lambda p,*a:p.read_bytes()
        h.atomic_file.side_effect=lambda p,raw,**kw:p.write_bytes(raw)
        h.CTL="systemctl";h.PANEL="panel"
        h.existing_owner_lock.side_effect=lambda *a:nullcontext()
        q=Mock()
        q.panel_drop.side_effect=lambda p:("[Service]\nWorkingDirectory="+str(p)+"\nExecStart=python\n").encode()
        q.p.NEW_ARGS=("python","panel")
        self.r=s.Release(d644,d643,d641,h,q,Mock())
        r=self.r
        r.drop.write_bytes(r.old_drop())
        r.verify_product=Mock()
        r.shared=Mock(return_value=(PREFIX,PROFILE,SHARED))
        def check(new,**kw):
            s.require(r.drop.read_bytes()==(r.new_drop() if new else r.old_drop()),"drop changed")
        r.config=Mock(side_effect=check)
        r.runtime=Mock(side_effect=check)
        r.wait=Mock(side_effect=check)
        r.reconcile_panel=Mock(side_effect=check)
        self.state=s.control_report(control(),enabled=False)
        r.owner_control=Mock(side_effect=lambda:deepcopy(self.state))
        self.before={"profile":PROFILE,"archive":"e"*64,"annual":"f"*64,
                     "positions":259,"intents":276,"finance":s.finance_counts(finance(),PREFIX),
                     "control":self.state}
        self.after=deepcopy(self.before)
        r.snapshot=Mock(side_effect=lambda prefix,*,new:deepcopy(self.after if new else self.before))


class Contracts(TestCase):
    def test_local_gate_before_any_stage(self):
        with patch.object(s,"local_gate",side_effect=s.Stop("gate")),patch.object(s,"load_previous") as p:
            with self.assertRaises(s.Stop):s.publish()
        p.assert_not_called()

    def test_helper_pin(self):
        raw=(ROOT/"deploy/vps/publish_d644_local_warmup_once.py").read_bytes()
        if os.name=="nt":raw=raw.replace(b"\r\n",b"\n")
        self.assertEqual(sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),s.HELPER_BLOB)

    def test_panel_delta_rejects_any_other_code_or_missing_feature(self):
        base={"shared":("100644","a"*40)}
        after={**base,**{k:("100644","b"*40) for k in s.ALLOWED}}
        self.assertEqual(s.panel_diff(base,after),s.ALLOWED)
        for bad in ({**after,"shared":("100644","c"*40)},
                    {k:v for k,v in after.items() if k!="shared"},
                    {k:v for k,v in after.items() if k!=s.FEATURE},
                    {**after,"scripts/new_worker.py":("100644","a"*40)}):
            with self.assertRaises(s.Stop):s.panel_diff(base,bad)

    def test_control_and_funding_report_fail_closed(self):
        self.assertEqual(s.control_report(control(enabled=True),enabled=True)["sequence"],0)
        for bad in ({**control(),"sequence":True},{**control(),"paused":True},
                    {**control(),"orders_sent":True},{**control(),"changed_at_ms":10}):
            with self.assertRaises(s.Stop):s.control_report(bad,enabled=False)
        f=finance();f["funding_capacity"]["public_gets_used"]=16
        with self.assertRaises(s.Stop):s.finance_counts(f,PREFIX)
        f=finance();f["funding_capacity"]["cohorts_limit"]=129
        with self.assertRaises(s.Stop):s.finance_counts(f,PREFIX)


class Transactions(TestCase):
    def test_select_only_panel_and_idempotent_with_later_operator_changes(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.r;r.publish()
            self.assertEqual(r.drop.read_bytes(),r.new_drop())
            self.assertTrue(s.INTENT.exists() and s.RECEIPT.exists())
            self.assertEqual([x.args for x in f.h.cmd.call_args_list],
                [("systemctl","stop","panel"),("systemctl","daemon-reload"),("systemctl","start","panel")])
            self.assertEqual(r.new_drop().count(s.FLAG.encode()),1)
            saved=s.RECEIPT.read_bytes()
            f.h.cmd.reset_mock();f.h.atomic_file.reset_mock()
            f.after["control"]=s.control_report(control(paused=True),enabled=False)
            r.publish()
            f.h.cmd.assert_not_called();f.h.atomic_file.assert_not_called()
            self.assertEqual(s.RECEIPT.read_bytes(),saved)

    def test_post_selection_readback_failure_restores_only_panel(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            f.after["finance"]["positions"]=16
            with self.assertRaisesRegex(s.Stop,"preservation"):r.select()
            self.assertTrue(s.INTENT.exists());self.assertFalse(s.RECEIPT.exists())
            self.assertEqual(r.drop.read_bytes(),r.old_drop())
            self.assertTrue(all(c.args[1]=="daemon-reload" or c.args[2]=="panel"
                                for c in f.h.cmd.call_args_list))
            f.after=deepcopy(f.before)
            r.select()
            self.assertTrue(s.RECEIPT.exists())

    def test_exact_interrupted_new_drop_can_finish_without_restarting_motor(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.r
            record=r.intent(PREFIX,SHARED,f.before)
            s.INTENT.write_bytes(f.h.canonical(record));r.drop.write_bytes(r.new_drop())
            r.select()
            self.assertEqual(s.RECEIPT.read_bytes(),r.receipt(record))
            r.reconcile_panel.assert_called_once_with(True)
            f.h.cmd.assert_not_called()

    def test_unknown_override_or_intent_conflict_never_writes(self):
        with TemporaryDirectory() as d,paths(Path(d)):
            f=Fixture(Path(d));r=f.r
            r.drop.write_bytes(b"unknown")
            with self.assertRaises(s.Stop):r.select()
            f.h.cmd.assert_not_called();f.h.atomic_file.assert_not_called()
            r.drop.write_bytes(r.new_drop())
            with self.assertRaisesRegex(s.Stop,"without_intent"):r.select()
            f.h.cmd.assert_not_called();f.h.atomic_file.assert_not_called()

    def test_control_changed_after_selection_never_reverts_operator(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            f.after["control"]=s.control_report(control(paused=True),enabled=False)
            f.state=f.after["control"]
            with self.assertRaisesRegex(s.Stop,"operator_state_changed_review"):r.select()
            self.assertEqual(r.drop.read_bytes(),r.new_drop())
            self.assertFalse(s.RECEIPT.exists())
            self.assertEqual([c.args for c in f.h.cmd.call_args_list],
                [("systemctl","stop","panel"),("systemctl","daemon-reload"),("systemctl","start","panel")])

    def test_operator_commit_between_rollback_read_and_stop_retains_new_panel(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            f.after["finance"]["positions"]=16
            def command(*args,**kw):
                if args==("systemctl","stop","panel") and r.drop.read_bytes()==r.new_drop():
                    f.state=s.control_report(control(paused=True),enabled=False)
            f.h.cmd.side_effect=command
            with self.assertRaisesRegex(s.Stop,"operator_state_changed_during_stop_review"):
                r.select()
            self.assertEqual(r.drop.read_bytes(),r.new_drop())
            self.assertFalse(s.RECEIPT.exists())
            r.reconcile_panel.assert_called_once_with(True)

    def test_regressed_shared_state_refuses_and_never_touches_funding(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            r.shared.side_effect=[(PREFIX,PROFILE,SHARED),(PREFIX,PROFILE,"0"*64)]
            with self.assertRaisesRegex(s.Stop,"nonpanel_state_changed"):r.select()
            self.assertEqual(r.drop.read_bytes(),r.old_drop())
            self.assertFalse(s.RECEIPT.exists())

    def test_receipt_fsync_uncertain_retains_new_panel(self):
        with TemporaryDirectory() as d,paths(Path(d)),redirect_stderr(io.StringIO()),redirect_stdout(io.StringIO()):
            f=Fixture(Path(d));r=f.r
            def write(path,data,**kw):
                path.write_bytes(data)
                if path==s.RECEIPT:raise OSError("fixture fsync")
            f.h.atomic_file.side_effect=write
            with self.assertRaises(OSError):r.select()
            self.assertTrue(s.RECEIPT.exists())
            self.assertEqual(r.drop.read_bytes(),r.new_drop())
            f.h.atomic_file.reset_mock()
            r.select()
            f.h.atomic_file.assert_not_called()
