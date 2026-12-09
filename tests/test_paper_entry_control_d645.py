"""D645 actual local HTTP and existing journal; no exchange or live state."""
from __future__ import annotations

from contextlib import closing
from http.client import HTTPConnection
from http.server import HTTPServer
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase, skipUnless
from unittest.mock import patch

from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.paper_entry_control_d645 import (
    JOURNAL, change_entry_control, read_entry_control,
)
from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal
from scripts import serve_paper_profile_lab_d487 as server
from test_paper_risk_gate import T, intent, limits, obs


@skipUnless(os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() != 0,
            "private nonroot POSIX owner")
class EntryControlTests(TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name).resolve()
        self.home.chmod(0o700)
        self.db = self.home / JOURNAL
        self.journal = SQLitePaperOrderJournal(self.db)
        self.db.chmod(0o600)
        self.policy = self.home / "strategy.json"
        self.policy.write_bytes(b"unchanged fixture")
        self.policy.chmod(0o600)
        self.Handler = type("FixtureHandler", (server.OwnerPaperProfileHandler,), {
            "paper_session_directory": self.home,
            "paper_entry_control_enabled": False,
            "paper_file": self.policy,
        })
        self.http = HTTPServer(("127.0.0.1", 0), self.Handler)
        self.port = self.http.server_address[1]
        self.host = "127.0.0.1:" + str(self.port)
        self.patcher = patch.object(server, "PORT", self.port)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)
        self.thread = Thread(target=self.http.serve_forever, kwargs={"poll_interval":.01}, daemon=True)
        self.thread.start()
        self.addCleanup(self.close_server)

    def close_server(self):
        self.http.shutdown()
        self.http.server_close()
        self.thread.join(timeout=3)

    def request(self, method, body=None, **headers):
        h={"Host":self.host,"Origin":"http://"+self.host,
           "Content-Type":"application/json","X-CIA-Paper-Entry-Control":"1",**headers}
        with closing(HTTPConnection("127.0.0.1", self.port, timeout=10)) as con:
            con.request(method, "/api/paper-entry-control", body=body, headers=h)
            response=con.getresponse()
            self.assertEqual(response.getheader("Cache-Control"),"no-store")
            return response.status,json.loads(response.read())

    def post(self, action="pause", expected=0, confirm=True, **headers):
        return self.request("POST",json.dumps(
            {"action":action,"expected_sequence":expected,"confirm":confirm}),**headers)

    def rows(self):
        with closing(sqlite3.connect(str(self.db))) as db:
            return tuple(db.execute("SELECT * FROM paper_order_intents")), tuple(db.execute("SELECT * FROM paper_order_events"))

    def test_readonly_default_and_http_pause_resume_preserve_order_rows(self):
        self.journal.reserve(intent())
        original=self.rows()
        initial=self.request("GET")
        self.assertEqual(initial[0],200)
        self.assertFalse(initial[1]["paused"])
        self.assertFalse(initial[1]["mutation_enabled"])
        self.assertEqual(self.post()[0],403)
        self.assertEqual(self.journal.read_local_kill_switch().sequence,0)
        self.Handler.paper_entry_control_enabled=True
        status,paused=self.post()
        self.assertEqual(status,200)
        self.assertTrue(paused["paused"])
        self.assertEqual(paused["sequence"],1)
        self.assertFalse(paused["orders_sent"])
        self.assertEqual(self.request("GET")[1],paused)
        self.assertEqual(self.post("resume",0)[0],409)
        self.assertEqual(self.post("resume",1,False)[0],409)
        self.assertTrue(self.journal.read_local_kill_switch().active)
        status,resumed=self.post("resume",1)
        self.assertEqual(status,200)
        self.assertFalse(resumed["paused"])
        self.assertEqual(resumed["sequence"],2)
        self.assertEqual(self.rows(),original)
        self.assertEqual(self.policy.read_bytes(),b"unchanged fixture")

    def test_real_motor_guard_observes_http_pause_and_rechecks_risk_on_resume(self):
        self.Handler.paper_entry_control_enabled=True
        self.assertEqual(self.post()[0],200)
        fresh=SQLitePaperOrderJournal(self.db)
        from crypto_intelligence_agent.paper_risk_gate import PaperRiskReason
        denied=fresh.reserve_open_if_paper_risk(intent(),limits(),obs(),decision_at_ms=T+2)
        self.assertEqual(denied.decision.reason,PaperRiskReason.KILL_SWITCH)
        self.assertIsNone(denied.entry)
        self.assertEqual(self.post("resume",1)[0],200)
        still_denied=fresh.reserve_open_if_paper_risk(
            intent(),limits(),obs(kill_switch_active=True),decision_at_ms=T+2)
        self.assertEqual(still_denied.decision.reason,PaperRiskReason.KILL_SWITCH)

    def test_foreign_origin_host_wrong_header_and_invalid_json(self):
        self.Handler.paper_entry_control_enabled=True
        for headers in ({"Origin":"http://evil.example"},{"Host":"evil.example"},
                        {"X-CIA-Paper-Entry-Control":"0"},{"Content-Type":"text/plain"}):
            self.assertEqual(self.post(**headers)[0],403)
        for body in ('{"action":"pause","action":"resume","expected_sequence":0,"confirm":true}',
                     '{"action":"pause","expected_sequence":false,"confirm":true}',
                     '{"action":"pause","expected_sequence":0.0,"confirm":true}',
                     '{"action":"pause","expected_sequence":0,"confirm":true,"path":"other"}',
                     '{"action":"pause","expected_sequence":0,"confirm":1}',"x"*513):
            self.assertIn(self.request("POST",body)[0],(400,409))
        self.assertEqual(self.journal.read_local_kill_switch().sequence,0)

    def test_missing_unsafe_and_corrupt_journal_never_initialized(self):
        self.Handler.paper_entry_control_enabled=True
        self.db.rename(self.home/"backup.sqlite")
        self.assertEqual(self.request("GET")[0],503)
        self.assertEqual(self.post()[0],409)
        self.assertFalse(self.db.exists())
        self.db.symlink_to(self.home/"backup.sqlite")
        self.assertEqual(self.post()[0],409)
        self.db.unlink()
        (self.home/"backup.sqlite").rename(self.db)
        self.db.chmod(0o644)
        self.assertEqual(self.request("GET")[0],503)
        self.assertEqual(self.post()[0],409)
        self.db.chmod(0o600)
        with sqlite3.connect(str(self.db)) as db:
            db.execute("INSERT INTO paper_order_meta VALUES(?,?)",
                       ("paper_operator_kill_switch_v1","invalid"))
        before=self.db.read_bytes()
        self.assertEqual(self.request("GET")[0],503)
        self.assertEqual(self.post()[0],409)
        self.assertEqual(self.db.read_bytes(),before)

    def test_two_simultaneous_adapter_mutations_share_single_cas(self):
        from concurrent.futures import ThreadPoolExecutor
        def attempt(_):
            try:
                return change_entry_control(self.home,
                    request={"action":"pause","expected_sequence":0,"confirm":True},
                    enabled=True,now_ms=T+1)["sequence"]
            except DataValidationError:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            results=list(pool.map(attempt,range(2)))
        self.assertEqual(results.count(1),1)
        self.assertEqual(results.count(None),1)
        self.assertTrue(read_entry_control(self.home)["paused"])

    def test_disabled_adapter_cannot_write_even_with_valid_request(self):
        with self.assertRaises(DataValidationError):
            change_entry_control(self.home, request={"action":"pause","expected_sequence":0,"confirm":True},
                                 enabled=False, now_ms=T+1)
        self.assertEqual(read_entry_control(self.home)["sequence"],0)
