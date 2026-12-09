"""D651 fixture-only panel selection and recovery; never touch a real unit."""
from contextlib import nullcontext,redirect_stdout,redirect_stderr
from copy import deepcopy
import io
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock,patch
from test_incremental_release_d636 import load,ROOT
from test_paper_control_release_d646 import PREFIX, PROFILE, SHARED, control, s as d646
from test_clinia_panel_release_d648 import Fixture as D648Fixture, s as d648

s=load("d651_release","deploy/vps/publish_d651_trade_results_once.py")


def paths(home):
    return patch.multiple(s,INTENT=home/"intent-d651",RECEIPT=home/"receipt-d651")


class Fixture:
    def __init__(self,home):
        f=D648Fixture(home)
        self.h=f.h
        self.prior=f.r
        self.r=s.Release(d648,self.prior)
        r=self.r;h=self.h
        self.old=f.r.new_drop()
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
        raw=(ROOT/"deploy/vps/publish_d648_clinia_panel_once.py").read_bytes()
        if os.name=="nt":raw=raw.replace(b"\r\n",b"\n")
        d=s.verified_helper(raw)
        self.assertEqual(d.PRODUCT_COMMIT,s.PREVIOUS_COMMIT)
        with self.assertRaises(s.Stop):s.verified_helper(raw+b"\n")

    def test_allow_only_reviewed_runtime_delta(self):
        before={k:("100644","a"*40) for k in s.RUNTIME if "paper_trade_dashboard" not in k}
        before["engine.py"]=("100644","c"*40)
        after={**before,**{k:("100644","b"*40) for k in s.RUNTIME}}
        self.assertEqual(s.panel_delta(before,after),s.RUNTIME)
        for bad in ({**after,"engine.py":("100644","d"*40)},
                    {**after,"crypto_intelligence_agent/j4_rolling_funding_d640.py":("100644","d"*40)},
                    {**after,next(iter(s.RUNTIME)):("100755","b"*40)},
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


class TradeReadback(TestCase):
    def report(self):
        trade={"schema_version":"d649-owner-paper-trade-dashboard-v1",
            "position_inventory_stable_on_readback":True,"orders_sent":False,
            "account_balance_verified":False,"funding_settlement_verified":False,
            "mark_to_market_available":False,"profile_modified":False,"public_gets":0,
            "positions":2,"closed":1,"open":1,"winner":1,"loser":0,"flat":0,
            "funding_resolved_closed":1,
            "gross_realized_quote":"1.2","modeled_fees_quote":"0.1",
            "modeled_slippage_quote":"0.05","cashflow_before_funding_quote":"1.05",
            "closed_net_after_funding_low_quote":"1.05",
            "closed_net_after_funding_high_quote":"1.06",
            "rows":[{"status":"CLOSED","key":"a","gross_quote":"1.2","fees_quote":"0.05",
                     "slippage_quote":"0.025","net_before_funding_quote":"1.125"},
                    {"status":"PARTIAL","key":"b","gross_quote":"0","fees_quote":"0.05",
                     "slippage_quote":"0.025","net_before_funding_quote":"-0.075"}]}
        finance={"positions":2,"position_results":{"closed":1},
            "funding_resolved_closed_positions":1,"gross_realized_quote":"1.20",
            "modeled_fees_quote":"0.10","modeled_slippage_quote":"0.050",
            "cashflow_before_funding_quote":"1.050",
            "closed_conditional_net_after_funding_low_quote":"1.050",
            "closed_conditional_net_after_funding_high_quote":"1.060"}
        return trade,finance

    def test_full_trade_report_reconciles(self):
        a,b=self.report()
        s.check_trades(a,b,2)
        for key,value in (("public_gets",1),("orders_sent",True),("positions",3),
                          ("funding_resolved_closed",0),("cashflow_before_funding_quote","NaN"),
                          ("closed_net_after_funding_low_quote",None)):
            with self.subTest(key=key),self.assertRaises(s.Stop):
                s.check_trades({**a,key:value},b,2)
        for field,value in (("key","a"),("gross_quote","99"),("net_before_funding_quote","0")):
            bad=deepcopy(a);bad["rows"][1][field]=value
            with self.subTest(field=field),self.assertRaises(s.Stop):
                s.check_trades(bad,b,2)

    def test_unavailable_funding_is_not_zero(self):
        a,b=self.report()
        a["funding_resolved_closed"]=b["funding_resolved_closed_positions"]=0
        for side in ("low","high"):
            a["closed_net_after_funding_"+side+"_quote"]=None
            b["closed_conditional_net_after_funding_"+side+"_quote"]=None
        s.check_trades(a,b,2)
        a["closed_net_after_funding_low_quote"]="0"
        with self.assertRaises(s.Stop):s.check_trades(a,b,2)
