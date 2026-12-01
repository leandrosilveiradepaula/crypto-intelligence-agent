"""Offline D567 installer gates: no motor restart and exact process identity."""
import ast
from contextlib import redirect_stdout
import io
import json
import os
import sys
import tempfile
from urllib.error import HTTPError
from unittest.mock import patch
from pathlib import Path
import re
import shutil
import subprocess
import unittest

SOURCE = (Path(__file__).resolve().parents[1] /
          "deploy/vps/paper_research/owner_paper_cutover_d567_once.sh").read_text(encoding="utf-8")


class PaperCodeReleaseD567Tests(unittest.TestCase):
    def test_scope_and_order(self):
        self.assertIn("PRODUCT_SHA=c055105fe841b6dfa820d79f5bfaea6607e8ada3", SOURCE)
        self.assertIn("PRODUCT_TREE=f211839dfffd443cec4ea8fdd28301f2ea16f313", SOURCE)
        for operation in ("stop", "start", "restart", "try-restart", "enable", "disable", "kill"):
            self.assertNotIn('systemctl '+operation+' "$MOTOR"', SOURCE)
        for line in SOURCE.splitlines():
            if re.search(r"systemctl (stop|start|restart|enable|disable|kill) ", line):
                self.assertIn('"$PANEL"', line)
        self.assertIn('s["open_position_count"]==0', SOURCE)
        self.assertIn('s["intents_more_available"] is False', SOURCE)
        self.assertIn('("FILLED","CANCELLED","REJECTED")', SOURCE)
        self.assertIn('j["status"]=="idle"', SOURCE)
        self.assertIn('not p["paper"].get("runner_trailing")', SOURCE)
        self.assertIn("D567_MOTOR=NEXT_NATURAL_LEASE", SOURCE)
        self.assertIn("D567_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED", SOURCE)
        self.assertLess(SOURCE.rindex("BEFORE="), SOURCE.rindex('systemctl stop "$PANEL"'))
        self.assertLess(SOURCE.index("D567_PANEL_READBACK=PASS"), SOURCE.rindex('new_drop "$MDROP"'))
        self.assertIn('test "$(other_config)" = "$OTHER_CONFIG"', SOURCE)

    def test_embedded_python(self):
        blocks = re.findall(r"<<'PY'\n(.*?)\nPY(?:\n|$)", SOURCE, re.S)
        self.assertEqual(len(blocks), 1)
        ast.parse(blocks[0])

    @unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "Bash")
    def test_shell_and_identity(self):
        subprocess.run(["bash", "-n"], input=SOURCE, text=True, check=True)
        function = SOURCE.split("exec_identity() {", 1)[1].split("\n}\n", 1)[0]
        harness = 'set -euo pipefail\nsystemctl() { printf "%s\\n" "$FIXTURE"; }\n'
        harness += "exec_identity() {" + function + "\n}\nexec_identity fixture\n"
        static = "{ path=/venv/python ; argv[]=/venv/python -m module ; ignore_errors=no"
        a = static + " ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }"
        b = static + " ; start_time=[Tue 2026-12-01 14:13:21 UTC] ; stop_time=[n/a] ; pid=42 ; code=(null) ; status=0/0 }"
        def run(value):
            return subprocess.run(["bash", "-s"], input=harness, text=True,
                                  capture_output=True, env={**os.environ, "FIXTURE":value})
        for value in (a, b):
            result = run(value)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), static)
        for value in ("", a+" "+b, a+"\n"+b, a.replace("ignore_errors=no","ignore_errors=yes")):
            self.assertNotEqual(run(value).returncode, 0)

    def test_panel_preserves_old_and_new_contract(self):
        self.assertIn('len(a["paired_exit_comparisons"])==600', SOURCE)
        self.assertIn('for kind in ("5m","comparison")', SOURCE)
        self.assertIn('test "$BEFORE" = "$AFTER"', SOURCE)
        self.assertIn('cohort_join_server_lag_seen', SOURCE)
        self.assertIn('p-trailing-enabled', SOURCE)
        self.assertIn('if [ "$MODE" = --preflight-only ]; then', SOURCE)
        self.assertIn('if (( MOTOR_ARMED==1 )) || [ -e "$MDROP" ] || [ -L "$MDROP" ]; then', SOURCE)
        self.assertNotIn('rm -f -- "$MDROP"', SOURCE)
        self.assertIn('own_drop "$PDROP"', SOURCE)


def snapshot_fixture():
    return {
        "/api/paper-session": {
            "status":"paper_journal_readback","orders_sent":False,"live_trading_authorized":False,
            "open_position_count":0,"position_count":1,"closed_position_count":1,
            "intents_more_available":False,"intent_count":2,
            "intents":[{"status":"FILLED"},{"status":"CANCELLED"}],"paper_scorecard":{"closed":1},
        },
        "/api/profile":{"orders_sent":False,"applies_to":"future_paper_sessions_only",
                        "revision":"a"*64,"paper":{"leverage":50}},
        "/api/paper-history?offset=0&limit=25":{"orders_sent":False,"position_count":1},
        "/api/combination-research":{"orders_sent":False,"profile_modified":False,"status":"idle"},
        "/api/annual-research/1h":{"status":"annual_report_available","resolution":"1h",
            "scenario_count":240,"rows":[{}]*240,"paired_exit_comparisons":[{}]*600,
            "source_report_sha256":"1ccb050707cf76c680cdf94ca747dcef5f61c5c8224990ad3b695e84f8c0942d",
            "orders_sent":False,"profile_modified":False,"out_of_sample_results_validated":False},
        "/api/annual-research/5m":{"status":"annual_report_unavailable","orders_sent":False},
        "/api/annual-research/comparison":{"status":"annual_report_unavailable","orders_sent":False},
        "/api/paper-decision-funnel":{"orders_sent":False,"schema_version":"d509-paper-decision-funnel-v1",
            "paper_event_counts":{"cohort_join_server_lag_seen":None,"cohort_preparation_attempted":None}},
        "/":b"p-trailing-enabled lab-add matrix-resolution exit-allocation-preview annual-pairs",
    }


class ReadbackFixtureTests(unittest.TestCase):
    def run_snapshot(self, model, stage="after"):
        block = re.findall(r"<<'PY'\n(.*?)\nPY(?:\n|$)", SOURCE, re.S)[0]
        class Response(io.BytesIO):
            status=200
        class Opener:
            def open(self, url, timeout):
                self_url="http://127.0.0.1:8766"
                assert url.startswith(self_url)
                path=url[len(self_url):]
                value=model[path]
                raw=value if isinstance(value,bytes) else json.dumps(value).encode()
                if isinstance(value,dict) and value.get("status")=="annual_report_unavailable":
                    raise HTTPError(url,503,"unavailable",{},io.BytesIO(raw))
                return Response(raw)
        out=io.StringIO()
        with patch("urllib.request.build_opener",return_value=Opener()), \
             patch.object(sys,"argv",["snapshot",stage]),redirect_stdout(out):
            exec(compile(block,"d567_snapshot","exec"),{})
        return out.getvalue().strip()

    def test_same_data_before_after_and_optional_fine_result(self):
        f=snapshot_fixture()
        self.assertEqual(self.run_snapshot(f,"before"),self.run_snapshot(f))
        f["/api/annual-research/5m"]={
            "orders_sent":False,"profile_modified":False,"out_of_sample_results_validated":False,
            "scenario_count":240,"rows":[{}]*240,"source_report_sha256":"b"*64}
        f["/api/annual-research/comparison"]={
            "orders_sent":False,"profile_modified":False,"out_of_sample_results_validated":False,
            "scenario_count":240,"rows":[{}]*240,"hourly_report_sha256":"a"*64,
            "five_minute_report_sha256":"b"*64}
        self.assertEqual(self.run_snapshot(f,"before"),self.run_snapshot(f))

    def test_release_rejects_unsafe_session_and_lost_ui(self):
        for path,key,value in (
            ("/api/paper-session","open_position_count",1),
            ("/api/paper-session","intents_more_available",True),
            ("/api/paper-session","intents",[{"status":"PENDING"},{"status":"FILLED"}]),
            ("/api/combination-research","status","running"),
            ("/api/profile","paper",{"runner_trailing":{"enabled":True}}),
            ("/api/annual-research/1h","paired_exit_comparisons",[]),
            ("/api/paper-decision-funnel","paper_event_counts",{}),
        ):
            f=snapshot_fixture()
            f[path][key]=value
            with self.subTest(path=path,key=key), self.assertRaises(AssertionError):
                self.run_snapshot(f)
        f=snapshot_fixture()
        f["/"]=b"old HTML"
        with self.assertRaises(AssertionError):
            self.run_snapshot(f)

    def test_revision_or_annual_availability_change_changes_digest(self):
        f=snapshot_fixture()
        before=self.run_snapshot(f)
        f["/api/profile"]["revision"]="c"*64
        self.assertNotEqual(before,self.run_snapshot(f))


@unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "Bash")
class RollbackFixtureTests(unittest.TestCase):
    def test_rollback_never_restarts_motor_or_downgrades_uncertain_rollover(self):
        body=SOURCE.split("finish() {",1)[1].split("\n}\n",1)[0]
        for armed,stable in ((0,1),(1,1),(1,0)):
            with self.subTest(armed=armed,stable=stable), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                lock=root/"lock"; lock.mkdir()
                panel=root/"panel.conf"; panel.write_text("owned")
                motor=root/"motor.conf"
                if armed: motor.write_text("owned")
                env={**os.environ,"LOCK":str(lock),"PDROP":str(panel),"MDROP":str(motor),
                     "PANEL_STOPPED":"1","PANEL_ARMED":"1","MOTOR_ARMED":str(armed),
                     "STABLE":str(stable),"RELEASED":"0","LOCK_IN":"",
                     "PANEL":"panel","MOTOR":"motor","OLD_PANEL":"/old/panel","OLD_MOTOR":"/old/motor"}
                harness=(
                    'set -Eeuo pipefail\n'
                    'motor_same() { test "$STABLE" = 1; }\n'
                    'own_drop() { test -f "$1"; }\n'
                    'systemctl() {\n'
                    ' case "$1" in\n'
                    '  stop|start) test "$2" = panel; echo "$1 $2";;\n'
                    '  daemon-reload) echo reload;;\n'
                    '  show) if [ "$4" = panel ]; then echo /old/panel; else echo /old/motor; fi;;\n'
                    '  is-active) echo active;;\n'
                    '  *) return 1;;\n'
                    ' esac\n}\n'
                    'finish() {'+body+'\n}\ntrap finish EXIT\nexit 65\n'
                )
                result=subprocess.run(["bash","-s"],input=harness,text=True,capture_output=True,env=env)
                self.assertEqual(result.returncode,65,result.stderr)
                self.assertFalse(lock.exists())
                if armed:
                    self.assertTrue(panel.exists())
                    self.assertTrue(motor.exists())
                    self.assertIn("REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED",result.stderr)
                    self.assertEqual(result.stdout,"")
                else:
                    self.assertFalse(panel.exists())
                    self.assertFalse(motor.exists())
                    self.assertIn("PANEL_RESTORED_MOTOR_NOT_RESTARTED",result.stderr)
                    self.assertIn("start panel",result.stdout)
                    self.assertNotIn("start motor",result.stdout)
