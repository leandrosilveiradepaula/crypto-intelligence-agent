"""Offline D567 installer gates: no motor restart and exact process identity."""
import ast
import os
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
        self.assertIn('if (( MOTOR_ARMED==1 )) && ! motor_same; then', SOURCE)
        self.assertIn('own_drop "$MDROP"', SOURCE)
        self.assertIn('own_drop "$PDROP"', SOURCE)
