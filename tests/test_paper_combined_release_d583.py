"""D583 release gates and immutable product pin, no real services/network."""
import ast
import hashlib
import io
import json
import sys
from contextlib import contextmanager, redirect_stdout
from types import SimpleNamespace
from urllib.error import HTTPError
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest
from unittest.mock import patch

import test_paper_combined_release_d577 as prior
from test_paper_combined_release_d581 import fixture as old_fixture

SOURCE=(Path(__file__).resolve().parents[1] / "deploy/vps/paper_research/owner_paper_combined_cutover_d583_once.sh").read_text(encoding="utf-8")

def fixture():
    f=old_fixture()
    f["/api/paper-decision-funnel"].update(last_lease_at_ms=1796164795000,
                                         kline_receive_buffer_summary=None)
    return f

class D583ReleaseTests(unittest.TestCase):
    def snap(self,f,stage):
        with patch.object(prior,"SOURCE",SOURCE):
            return prior.PaperReleaseD577Tests().snapshot(f,stage)

    def test_requires_actual_d580_receipt_and_preserves_flat_gate(self):
        f=fixture()
        self.assertEqual(self.snap(f,"before"),self.snap(f,"after"))
        funnel=f["/api/paper-decision-funnel"]
        funnel["last_lease_at_ms"]=1796164786687
        self.snap(f,"staging")
        with self.assertRaises(AssertionError):
            self.snap(f,"before")
        funnel["last_lease_at_ms"]=1796164795000
        funnel["paper_event_counts"]["paper_exit_lot_incompatible"]=None
        with self.assertRaises(AssertionError):
            self.snap(f,"before")
        funnel["paper_event_counts"]["paper_exit_lot_incompatible"]=0
        s=f["/api/paper-session"]
        s.update(open_position_count=1,closed_position_count=0)
        self.snap(f,"staging")
        with self.assertRaises(AssertionError):
            self.snap(f,"before")
        s["intents"][0]["status"]="PENDING"
        with self.assertRaises(AssertionError):
            self.snap(f,"staging")

    def test_new_panel_supports_metrics_without_inventing_new_receipt(self):
        f=fixture()
        self.assertEqual(self.snap(f,"before"),self.snap(f,"after"))
        del f["/api/paper-decision-funnel"]["kline_receive_buffer_summary"]
        self.snap(f,"before")
        with self.assertRaises(AssertionError):
            self.snap(f,"after")

    def test_exact_pins_no_motor_restart_and_acquisition_guards(self):
        self.assertIn("93b2eb1e7cff01241d63eadf123e1e1cdb69bde5",SOURCE)
        self.assertIn("PRODUCT_TREE=49f2e1d360d7f2fccae4090527c87a88f9982375",SOURCE)
        self.assertIn("OLD_PANEL_SHA=f61cf8c1025857e983d9421f78700ddbf2039fd7",SOURCE)
        self.assertIn('OLD_PANEL="$ROOT/d580-combined-repo"',SOURCE)
        self.assertIn('NEW="$ROOT/d582-combined-repo"',SOURCE)
        for d in ("MDIR","PDIR"):
            self.assertIn("$"+d+"/98-cia-d581-combined.conf",SOURCE)
            self.assertIn("$"+d+"/99-cia-d583-combined.conf",SOURCE)
        self.assertIn("D583_PREFLIGHT_NOT_RELEASE=YES",SOURCE)
        self.assertIn("D583_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED",SOURCE)
        for op in ("stop","start","restart","try-restart","enable","disable","kill"):
            self.assertNotIn('systemctl '+op+' "$MOTOR"',SOURCE)
        self.assertNotIn('rm -f -- "$MDROP"',SOURCE)
        self.assertLess(SOURCE.index("D583_PANEL_READBACK=PASS"),SOURCE.rindex('new_drop "$MDROP"'))
        self.assertGreaterEqual(SOURCE.count("acquisition_idle || die history_or_annual_active"),4)
        for marker in ("PY","ARCHIVE_PY"):
            blocks=re.findall(r"<<'"+marker+r"'\n(.*?)\n"+marker+r"(?:\n|$)",SOURCE,re.S)
            self.assertEqual(len(blocks),1)
            ast.parse(blocks[0])

    @unittest.skipUnless(os.name=="posix" and shutil.which("bash"),"Bash")
    def test_shell(self):
        subprocess.run(["bash","-n"],input=SOURCE,text=True,check=True)


class E04ConsolidatedReleaseTests(unittest.TestCase):
    def digest(self,value):
        return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()

    def e04_fixture(self):
        f=fixture()
        s=f["/api/paper-session"]
        s["intents"]=[{"status":"FILLED","created_at_ms":i} for i in range(50)]
        s.update(intent_count=56,intents_more_available=True)
        s["positions"]=[{
            "status":"CLOSED","as_of_ms":1796165000000,"leverage_at_intent":50,
            "requested_margin_quote":"1","conditional_result_before_funding_quote":"0.35",
            "cost_breakdown":{
                "schema_version":"d584-frozen-paper-cost-breakdown-v1","orders_sent":False,
                "funding_settlement_verified":False,"venue_fee_schedule_verified":False,
                "unrealized_mark_pnl_available":False,"as_of_ms":1796165000000,
                "leverage_at_intent":50,"requested_margin_quote":"1",
                "gross_realized_quote":"0.45","total_fee_quote":"0.06","total_slippage_quote":"0.04",
                "total_cost_quote":"0.10","net_before_funding_quote":"0.35",
                "remaining_entry_cost_quote":"0","accumulated_before_funding_quote":"0.35",
            }}]
        f["/"]+=b" cost-scenario cost-maker cost-taker cost-maintenance cost-risk-result"
        inventory={"count":56,"digest":"c"*64,"visible_digest":self.digest(s["intents"])}
        return f,inventory

    def snapshot(self,f,inventory,stage,scope="combined"):
        block=re.findall(r"<<'PY'\n(.*?)\nPY(?:\n|$)",SOURCE,re.S)[0]
        class Response(io.BytesIO):
            status=200
        class Opener:
            def open(self,url,timeout):
                # All valid readbacks receive a longer per-request allowance,
                # while the full snapshot still has its own hard deadline.
                if not 8 < timeout <= 35:
                    raise AssertionError("D598 local readback timeout")
                path=url.removeprefix("http://127.0.0.1:8766")
                if scope=="panel" and path.startswith(("/api/annual-research/","/api/paper-decision-funnel")):
                    raise AssertionError("isolated panel must not depend on other fronts")
                value=f[path]
                raw=value if isinstance(value,bytes) else json.dumps(value).encode()
                if isinstance(value,dict) and value.get("status")=="annual_report_unavailable":
                    raise HTTPError(url,503,"unavailable",{},io.BytesIO(raw))
                return Response(raw)
        out=io.StringIO()
        with patch("urllib.request.build_opener",return_value=Opener()), \
             patch.object(sys,"argv",["snapshot",stage,json.dumps(inventory) if inventory is not None else "",scope]), \
             redirect_stdout(out):
            exec(compile(block,"e04_snapshot","exec"),{})
        return out.getvalue().strip()

    def test_cumulative_release_proof_and_new_financial_projection(self):
        f,p=self.e04_fixture()
        self.assertEqual(self.snapshot(f,p,"before"),self.snapshot(f,p,"after"))
        before=self.snapshot(f,p,"before")
        p["digest"]="d"*64
        self.assertNotEqual(before,self.snapshot(f,p,"after"))
        row=f["/api/paper-session"]["positions"][0]
        for key,bad in (("total_fee_quote","0.07"),("total_cost_quote","0.2"),
                        ("accumulated_before_funding_quote","0.25"),
                        ("funding_settlement_verified",True)):
            old=row["cost_breakdown"][key]
            row["cost_breakdown"][key]=bad
            with self.subTest(key=key),self.assertRaises(AssertionError):
                self.snapshot(f,p,"after")
            row["cost_breakdown"][key]=old
        f["/"]=f["/"].replace(b"cost-maintenance",b"old")
        with self.assertRaises(AssertionError):
            self.snapshot(f,p,"after")

    def test_truncated_panel_requires_full_matching_owner_proof(self):
        f,p=self.e04_fixture()
        for key,bad in (("count",57),("visible_digest","f"*64),("digest","unknown")):
            old=p[key]
            p[key]=bad
            with self.subTest(key=key),self.assertRaises(AssertionError):
                self.snapshot(f,p,"before")
            p[key]=old
        f["/api/paper-session"]["intents_more_available"]=False
        with self.assertRaises(AssertionError):
            self.snapshot(f,p,"before")
        f["/api/paper-session"]["intents_more_available"]=True
        f["/api/paper-session"].update(open_position_count=1,closed_position_count=0)
        with self.assertRaises(AssertionError):
            self.snapshot(f,p,"before")

    def inventory(self,n=56,hidden_pending=False):
        from crypto_intelligence_agent import paper_order_store as store
        from crypto_intelligence_agent import paper_position_inspection as inspection
        from crypto_intelligence_agent import j4_private_paper_ws_operator_d425 as owner
        block=re.findall(r"<<'INVENTORY_PY'\n(.*?)\nINVENTORY_PY(?:\n|$)",SOURCE,re.S)[0]
        rows=[{"intent_id":str(i),"payload_sha256":"a"*64,"snapshot_sha256":"b"*64}
              for i in range(n)]
        class Rows:
            def fetchall(self): return rows
        class DB:
            def execute(self,query,args=()):
                if "FROM paper_order_intents" in query: return Rows()
                return [(1,"d"*64)]
        @contextmanager
        def read(*args,**kwargs):
            yield DB()
        def entry(db,ident):
            value="PENDING" if hidden_pending and ident=="55" else "FILLED"
            return SimpleNamespace(
                intent=SimpleNamespace(symbol="BTCUSDT",position_side=SimpleNamespace(value="LONG"),
                    requested_units=1,created_at_ms=int(ident)),
                snapshot=SimpleNamespace(status=SimpleNamespace(value=value),filled_total_units=1))
        out=io.StringIO()
        with patch.object(owner,"_private_directory",side_effect=lambda path:path), \
             patch.object(inspection,"_read_database",side_effect=read), \
             patch.object(store.SQLitePaperOrderJournal,"_checked_entry",side_effect=entry), \
             patch.object(sys,"argv",["inventory","/fixture"]),redirect_stdout(out):
            exec(compile(block,"e04_inventory","exec"),{})
        return json.loads(out.getvalue())

    def test_hidden_unfinished_intent_is_denied_not_assumed_terminal(self):
        p=self.inventory()
        self.assertEqual(p["count"],56)
        self.assertRegex(p["digest"],r"^[0-9a-f]{64}$")
        self.assertEqual(p,self.inventory())
        with self.assertRaises(ValueError):
            self.inventory(hidden_pending=True)
        with self.assertRaises(ValueError):
            self.inventory(n=4097)

    def test_isolated_panel_without_annual_or_motor_receipt_or_flat_requirement(self):
        f,p=self.e04_fixture()
        before=self.snapshot(f,None,"before","panel")
        s=f["/api/paper-session"]
        s.update(open_position_count=1,closed_position_count=0)
        s["intents"][0]["status"]="PENDING"
        self.assertEqual(before,self.snapshot(f,None,"after","panel"))
        s["positions"][0]["cost_breakdown"]["total_cost_quote"]="9"
        with self.assertRaises(AssertionError):
            self.snapshot(f,None,"after","panel")

    def test_isolated_panel_rejects_unarchived_job_and_changed_profile(self):
        f,p=self.e04_fixture()
        before=self.snapshot(f,None,"before","panel")
        f["/api/profile"]["revision"]="d"*64
        self.assertNotEqual(before,self.snapshot(f,None,"before","panel"))
        f["/api/combination-research"]["status"]="running"
        with self.assertRaises(AssertionError):
            self.snapshot(f,None,"before","panel")

    def test_independent_release_paths(self):
        wrapper=SOURCE.split('if [ "$MODE" = --confirm-isolated-paper-code-only ]; then',1)[1].split("ISOLATED_PANEL=0",1)[0]
        self.assertIn('|| panel_rc=$?',wrapper)
        self.assertIn('|| motor_rc=$?',wrapper)
        panel=SOURCE.split('if (( ISOLATED_PANEL==1 )); then\n  owner_preflight',1)[1].split('if (( ISOLATED_MOTOR==1 )); then',1)[0]
        motor=SOURCE.split('if (( ISOLATED_MOTOR==1 )); then\n  # No HTTP calls',1)[1].split('owner_preflight || die owner_readback',1)[0]
        self.assertNotIn("paper_gate",panel)
        self.assertNotIn("acquisition_idle",panel)
        self.assertNotIn("motor_same",panel)
        self.assertNotIn("panel_snapshot",motor)
        self.assertNotIn("acquisition_idle",motor)
        self.assertIn("owner_intent_inventory",motor)
        self.assertIn("paper_gate",motor)
        self.assertIn('owner_preflight --confirm-paper-code-only',motor)
        self.assertIn('echo D599_PANEL_RELEASE=PASS',panel)
        self.assertIn('echo D599_MOTOR_SELECTION=PASS',motor)

    def test_bounded_snapshot_and_actionable_endpoint_diagnostic(self):
        self.assertIn('/usr/bin/timeout --signal=TERM --kill-after=5s 90s',SOURCE)
        self.assertIn('deadline=time.monotonic()+85',SOURCE)
        self.assertIn('D598_PANEL_READBACK_FAILED stage=',SOURCE)
        self.assertIn('/usr/bin/timeout --signal=TERM --kill-after=5s 65s',SOURCE)
        self.assertIn('wait_panel_listener || die isolated_panel_listener',SOURCE)
        self.assertIn('wait_panel_listener || die new_panel_listener',SOURCE)
        self.assertNotIn('for attempt in $(seq 1 3)',SOURCE)

    def test_listener_waits_through_delayed_start_and_has_bounded_failure(self):
        import errno
        block=re.findall(r"<<'PANEL_READY_PY'[^\n]*\n(.*?)\nPANEL_READY_PY(?:\n|$)",SOURCE,re.S)[0]
        class Clock:
            now=0.0
            def monotonic(self):
                return self.now
            def sleep(self,seconds):
                self.now+=seconds
        class Connected:
            def __enter__(self):
                return self
            def __exit__(self,*args):
                pass
        for ready_at in (0,4.6,11,59,None):
            clock=Clock()
            attempts=[]
            def connect(address,timeout):
                self.assertEqual(address,("127.0.0.1",8766))
                self.assertGreater(timeout,0)
                self.assertLessEqual(timeout,1)
                attempts.append(clock.now)
                if ready_at is not None and clock.now>=ready_at:
                    return Connected()
                raise ConnectionRefusedError(errno.ECONNREFUSED,"not listening")
            with self.subTest(ready_at=ready_at), \
                 patch("time.monotonic",clock.monotonic), \
                 patch("time.sleep",clock.sleep), \
                 patch("socket.create_connection",side_effect=connect),redirect_stdout(io.StringIO()):
                if ready_at is None:
                    with self.assertRaisesRegex(SystemExit,"D600_PANEL_LISTENER_TIMEOUT"):
                        exec(compile(block,"panel_readiness","exec"),{})
                    self.assertEqual(clock.now,60)
                else:
                    exec(compile(block,"panel_readiness","exec"),{})
                    self.assertGreaterEqual(clock.now,ready_at)
                    self.assertLess(clock.now,60)
                self.assertLessEqual(len(attempts),120)
        with patch("socket.create_connection",side_effect=PermissionError(errno.EACCES,"denied")):
            with self.assertRaises(PermissionError):
                exec(compile(block,"panel_readiness","exec"),{})

    def test_d615_motor_only_pin_preserves_d604_panel_and_natural_rollover(self):
        pin = SOURCE.split("  c5b71d61f327fdb9cc1ff9740988055263f364e0)",1)[1].split("  *) die unreviewed_product_sha",1)[0]
        self.assertIn("PRODUCT_TREE=094830723684ed7d4c8177383b692808fa4655ae",pin)
        self.assertIn('test "$MODE" = --confirm-motor-code-only || die d615_motor_only',pin)
        self.assertIn('test "$2" = srv1319424 || die host',pin)
        self.assertIn("test -t 0 || die local_admin_terminal_required",pin)
        selection=SOURCE.split("if (( D615==1 )); then",1)[1].split("LOCK=/run/",1)[0]
        self.assertIn("OLD_MOTOR_SHA=1b2fce0cbd5c564081fa38a9f8349f2cd4603bb5",selection)
        self.assertIn('NEW="$ROOT/d614-motor-repo"',selection)
        self.assertIn('MDROP="$MDIR/99-cia-z-d615-motor.conf"',selection)
        self.assertNotIn('PDROP=',selection)
        self.assertIn('old_drops="$old_drops $MDIR/99-cia-e04-combined.conf"',SOURCE)
        motor=SOURCE.split('if (( ISOLATED_MOTOR==1 )); then\n  # No HTTP calls',1)[1].split('owner_preflight || die owner_readback',1)[0]
        self.assertIn('echo D615_MOTOR_CODE_ONLY_SELECTION=PASS',motor)
        self.assertIn('D583_MOTOR=NEXT_NATURAL_LEASE',motor)
        self.assertNotIn('panel_snapshot',motor)
        self.assertNotIn('systemctl restart',motor)

    def test_consolidated_pin_and_legacy_guards_retained(self):
        self.assertIn("1b2fce0cbd5c564081fa38a9f8349f2cd4603bb5",SOURCE)
        self.assertIn("PRODUCT_TREE=e39f4688730f945f74cc86c469158bdf946d94d8",SOURCE)
        self.assertIn('NEW="$ROOT/d591-combined-repo"',SOURCE)
        self.assertIn("local_admin_terminal_required",SOURCE)
        self.assertIn('paper_gate || die J1_gate',SOURCE)
        self.assertIn('E04_FUNDING_CAPTURE_RUNTIME_NOT_YET_VERIFIED=YES',SOURCE)
        self.assertNotIn('systemctl restart "$MOTOR"',SOURCE)
        ast.parse(re.findall(r"<<'INVENTORY_PY'\n(.*?)\nINVENTORY_PY(?:\n|$)",SOURCE,re.S)[0])
