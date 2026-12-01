"""D561 offline release safety: validate embedded Python and shell boundaries."""
import ast
from pathlib import Path
import os
import re
import shutil
import subprocess
import unittest

ROOT=Path(__file__).resolve().parents[1]
SOURCE=(ROOT/"deploy/vps/research/install_paper_panel_d561_once.sh").read_text(encoding="utf-8")


class PanelOnlyReleaseTests(unittest.TestCase):
    def test_narrow_scope(self):
        self.assertIn("--confirm-approved-panel-only",SOURCE)
        self.assertIn("PRODUCT_SHA=b3878dc93a75949d9565f7f392c700fdcaaacfc3",SOURCE)
        self.assertIn("PRODUCT_TREE=4640691eae959079d03c5d2cc7155005b85aac68",SOURCE)
        self.assertIn('systemctl stop "$PANEL"',SOURCE)
        self.assertIn('systemctl start "$PANEL"',SOURCE)
        for bad in ('systemctl stop "$MOTOR"', 'systemctl start "$MOTOR"',
                    "systemctl restart", "systemctl enable", "--allow-public-network"):
            self.assertNotIn(bad,SOURCE)
        self.assertIn('test "$BEFORE" = "$AFTER"',SOURCE)
        self.assertIn('len(annual["paired_exit_comparisons"])==600',SOURCE)
        self.assertIn('and job["status"]=="idle"',SOURCE.replace('    and job["status"]=="idle"','and job["status"]=="idle"'))
        self.assertIn('session["open_position_count"]==0',SOURCE)
        self.assertLess(SOURCE.index('BEFORE="$(panel_snapshot before)"'),
                        SOURCE.rindex('systemctl stop "$PANEL"'))
        self.assertIn("93-cia-d561-panel-only.conf",SOURCE)
        self.assertIn('rm -f -- "$DROP"',SOURCE)

    def test_embedded_python(self):
        blocks=re.findall(r"<<'PY'\n(.*?)\nPY(?:\n|$)",SOURCE,re.S)
        self.assertEqual(len(blocks),1)
        ast.parse(blocks[0])

    @unittest.skipUnless(os.name=="posix" and shutil.which("bash"),"Bash")
    def test_exec_identity_ignores_volatile_systemd_metadata(self):
        function=SOURCE.split("exec_identity() {",1)[1].split("\n}\n",1)[0]
        harness='set -euo pipefail\nsystemctl() { printf "%s\\n" "$FIXTURE"; }\n'
        harness += "exec_identity() {"+function+"\n}\nexec_identity fixture\n"
        static="{ path=/venv/python ; argv[]=/venv/python -m module ; ignore_errors=no"
        a=static+" ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }"
        b=static+" ; start_time=[Tue 2026-12-01 00:43:17 UTC] ; stop_time=[n/a] ; pid=59512 ; code=(null) ; status=0/0 }"
        def run(value):
            return subprocess.run(["bash","-s"],input=harness,text=True,capture_output=True,
                                  env={**os.environ,"FIXTURE":value},check=False)
        for value in (a,b):
            result=run(value)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(result.stdout.strip(),static)
        self.assertNotEqual(run(b.replace("-m module","-m other")).stdout.strip(),static)
        self.assertNotEqual(run(b.replace("ignore_errors=no","ignore_errors=yes")).stdout.strip(),static)
        for malformed in ("",a+" "+b,a+"\n"+b,a.replace(" ; start_time="," ; unknown=")):
            self.assertNotEqual(run(malformed).returncode,0)

    def test_motor_checks_static_configuration_and_process(self):
        self.assertIn('test "$(exec_identity "$MOTOR")" = "$MOTOR_EXEC"',SOURCE)
        self.assertIn('test "$(motor_config_digest)" = "$MOTOR_CONFIG"',SOURCE)
        self.assertIn('test "$(systemctl show -P MainPID "$MOTOR")" = "$MOTOR_PID"',SOURCE)
        self.assertIn('test "$(systemctl show -P ExecMainStartTimestampMonotonic "$MOTOR")" = "$MOTOR_START"',SOURCE)
        self.assertNotIn('test "$(systemctl show -P ExecStart "$MOTOR")" = "$MOTOR_EXEC"',SOURCE)
        self.assertIn("D562_PANEL_READBACK=PASS",SOURCE)
        self.assertIn("D562_MOTOR_COMMAND_CONFIG_PROCESS=UNCHANGED",SOURCE)

    @unittest.skipUnless(os.name=="posix" and shutil.which("bash"),"Bash")
    def test_shell_syntax(self):
        subprocess.run(["bash","-n"],input=SOURCE,text=True,check=True)
