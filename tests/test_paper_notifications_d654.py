"""Functional delivery regression, using the existing synthetic D652 journal."""
from contextlib import contextmanager
from copy import deepcopy
from decimal import Decimal as D
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import stat
from unittest import TestCase, skipUnless
from unittest.mock import patch

from scripts import run_paper_notifications_d654 as n
from scripts import read_paper_operational_alerts_d652 as a
from test_paper_operational_alerts_d652 import T
import test_paper_operational_alerts_d652 as prior

CONFIG={"token":"123456:"+"x"*35,"chat_id":"12345678"}


@contextmanager
def database():
    with TemporaryDirectory() as d:
        old=os.umask(0o077)
        db=None
        try:
            db=n.connect(Path(d)/"queue.sqlite")
            yield db
        finally:
            if db:db.close()
            os.umask(old)


def check(t,s,d,o):
    s.update(position_count=len(t["rows"]),
             closed_position_count=sum(x["status"]=="CLOSED" for x in t["rows"]),
             open_position_count=sum(x["status"]!="CLOSED" for x in t["rows"]))
    t.update(positions=s["position_count"],closed=s["closed_position_count"],
             open=s["open_position_count"],
             funding_resolved_closed=sum(x["funding_status"]=="conditional" for x in t["rows"]))
    return a.build_report(t,s,d,o,since_ms=T,until_ms=T+8000)


def fixture():
    return prior.OperationalAlerts().fixture()


def messages(db):
    return [r["body"] for r in db.execute("SELECT * FROM outbox ORDER BY rowid")]


class Notifications(TestCase):
    @skipUnless(os.name == "posix", "private Linux outbox permissions")
    def test_baseline_late_entry_partial_and_close_and_funding(self):
        t,s,d,o=fixture()
        full=deepcopy(t["rows"])
        t["rows"]=[]
        with database() as db:
            self.assertTrue(n.observe(db,t,check(t,s,d,o),n.channel(CONFIG)))
            self.assertEqual(len(messages(db)),1)
            # A late-persisted entry and partial; its clock predates the last
            # observation. A time-only watermark would miss these records.
            row=next(x for x in full if x["side"]=="LONG")
            part=deepcopy(row)
            part.update(exit_fills=part["exit_fills"][:1],status="PARTIAL",
                        closed_at_ms=None,remaining_units="0.5",funding_status="open_not_finalized")
            t["rows"]=[part]
            n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            self.assertEqual(len(messages(db)),3)
            self.assertIn("Nova posição",messages(db)[1])
            self.assertIn("Saída parcial",messages(db)[2])
            n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            self.assertEqual(len(messages(db)),3)
            t["rows"]=[row]
            n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            self.assertEqual(len(messages(db)),4)
            self.assertIn("Encerrada",messages(db)[3])
            self.assertIn("Funding pendente",messages(db)[3])
            row.update(funding_status="conditional",net_after_funding_low_quote="1",
                       net_after_funding_high_quote="2")
            n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            self.assertEqual(len(messages(db)),5)
            self.assertIn("Funding reconciliado",messages(db)[4])
            n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            self.assertEqual(len(messages(db)),5)
            self.assertNotIn("private-a",str(messages(db)))

    @skipUnless(os.name == "posix", "private Linux outbox permissions")
    def test_history_rewrite_or_channel_change_rolls_back(self):
        t,s,d,o=fixture()
        with database() as db:
            n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            with self.assertRaises(a.Unavailable):
                n.observe(db,t,check(t,s,d,o),"another-channel")
            t["rows"][0]["exit_fills"][0]["price"]="999"
            with self.assertRaises(a.Unavailable):
                n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            self.assertEqual(len(messages(db)),1)
            t["rows"].pop()
            with self.assertRaises(a.Unavailable):
                n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            self.assertEqual(len(messages(db)),1)

    @skipUnless(os.name == "posix", "private Linux outbox permissions")
    def test_retry_and_ack_and_no_repeat_after_restart(self):
        t,s,d,o=fixture()
        with database() as db:
            n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            def fail(*args):raise n.DeliveryError("delivery_unconfirmed",120)
            self.assertEqual(n.deliver(db,CONFIG,1000,sender=fail),0)
            self.assertEqual(db.execute("SELECT ack FROM outbox").fetchone()[0],None)
            self.assertEqual(n.deliver(db,CONFIG,120999,sender=lambda *a:1),0)
            self.assertEqual(n.deliver(db,CONFIG,121000,sender=lambda *a:3),1)
            self.assertEqual(n.deliver(db,CONFIG,999999,sender=lambda *a:4),0)
            self.assertEqual(db.execute("SELECT ack FROM outbox").fetchone()[0],3)

    def test_private_destination_and_no_paid_delivery(self):
        with patch.object(n,"request_bot",return_value={"message_id":5,
            "chat":{"id":12345678,"type":"private"}}) as call:
            self.assertEqual(n.send(CONFIG,"TESTE"),5)
            p=call.call_args.args[2]
            self.assertIs(p["allow_paid_broadcast"],False)
            self.assertIs(p["protect_content"],True)
        with patch.object(n,"request_bot",return_value={"message_id":5,
            "chat":{"id":1,"type":"private"}}):
            with self.assertRaises(n.DeliveryError):n.send(CONFIG,"TESTE")
        with patch.object(n,"request_bot",return_value={"id":12345678,"type":"group"}):
            with self.assertRaises(a.Unavailable):n.verify_private_chat(CONFIG)

    def test_pairing_rejects_group_ambiguous_or_missing_nonce(self):
        nonce="CIA-"+"a"*24
        def update(cid,kind="private"):
            return {"message":{"text":nonce,"chat":{"id":cid,"type":kind},
                               "from":{"id":cid,"is_bot":False}}}
        self.assertEqual(n.paired_chat(CONFIG["token"],nonce,[update(12345678)]),CONFIG)
        for batch in ([],[update(1,"group")],[update(1),update(2)]):
            with self.assertRaises(a.Unavailable):
                n.paired_chat(CONFIG["token"],nonce,batch)

    @skipUnless(os.name == "posix", "private Linux outbox permissions")
    def test_initialization_does_not_flood_prior_operations(self):
        t,s,d,o=fixture()
        with database() as db:
            n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            self.assertEqual(len(messages(db)),1)
            self.assertEqual(db.execute("SELECT count(*) FROM positions").fetchone()[0],2)
            self.assertIn("Canal de alertas ativado",messages(db)[0])
            n.observe(db,t,check(t,s,d,o),n.channel(CONFIG))
            self.assertEqual(len(messages(db)),1)

    @skipUnless(os.name=="posix","Linux managed credentials")
    def test_systemd_acl_only_in_managed_readonly_directory(self):
        from io import BytesIO
        path=Path("/run/credentials/cia-paper-alerts-d654.service/telegram.json")
        def info(mode,uid):
            return SimpleNamespace(st_mode=mode,st_uid=uid,st_nlink=1,st_size=1)
        file=info(stat.S_IFREG|0o440,0)
        parent=info(stat.S_IFDIR|0o550,0)
        with patch.dict(os.environ,{"CREDENTIALS_DIRECTORY":str(path.parent)}),patch.object(n.os,"geteuid",return_value=999),patch.object(n.os,"open",return_value=8),patch.object(n.os,"fstat",return_value=file),patch.object(n.os,"dup",return_value=9),patch.object(n.os,"fdopen",side_effect=lambda *a:BytesIO(b"x")),patch.object(n.os,"close"),patch.object(Path,"lstat",return_value=parent):
            self.assertEqual(n.private_file(path,10),b"x")
            with self.assertRaises(a.Unavailable):
                n.private_file(Path("/tmp/telegram.json"),10)
            file.st_mode=stat.S_IFREG|0o660
            with self.assertRaises(a.Unavailable):
                n.private_file(path,10)
