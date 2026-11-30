"""D554 local cutover contracts, mocked gate/dispatch, no root or systemd execution."""
from pathlib import Path
import ast
import json
import os
import re
import shutil
import subprocess
import unittest

ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/"deploy/vps/research/owner_grouped_research_ui_d554_once.sh"
SOURCE=PATH.read_text(encoding="utf-8")
BASH=shutil.which("bash") if os.name=="posix" else None


class GroupedReleaseTests(unittest.TestCase):
    def test_exact_product_and_legacy_installation_pins(self):
        self.assertEqual(re.findall(r'^PRODUCT_SHA="([0-9a-f]{40})"$',SOURCE,re.M),
                         ["6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec"]*2)
        self.assertEqual(re.findall(r'^PRODUCT_TREE="([0-9a-f]{40})"$',SOURCE,re.M),
                         ["9616cc2ca12deeeb0e43df5741b87ac5fdedba81"]*2)
        self.assertIn('RESEARCH_OLD_SHA="c227a797fa3a44e3762b84c996229fe8a8bcb3ab"',SOURCE)
        self.assertIn('OLD_SHA="4c3b123785318249c20b343ceb721dbf1a431f73"',SOURCE)
        self.assertIn('upgrade_j3_executor_d551_once.sh',SOURCE)
        self.assertIn('PANEL_MEMORY_MAX=201326592',SOURCE)
        self.assertIn('--annual-report-directory %s',SOURCE)
        self.assertIn('AUTORIZO CONTINUIDADE HISTORICA',SOURCE)
        self.assertIn('AUTORIZO CUTOVER PAPER',SOURCE)
        self.assertIn('--confirm-approved-paper-only',SOURCE)
        self.assertIn('test "$MODE" = paper && test "$3" = --confirm-approved-paper-only',SOURCE)
        self.assertIn('D554_PAPER_APPROVAL_SOURCE=EXPLICIT_ADMIN_JOB',SOURCE)
        self.assertIn('D554_ANNUAL_REPORT_ENDPOINT=PASS_240_SCENARIOS',SOURCE)
        self.assertIn('D554_CAMPAIGN_STARTED=NO',SOURCE)
        self.assertNotIn('--allow-public-network',SOURCE)
        self.assertNotIn('systemctl enable',SOURCE)
        self.assertNotIn('systemctl start "$J1"',SOURCE)
        self.assertNotIn('systemctl stop "$J1"',SOURCE)

    def test_cutover_requires_real_readback_before_motor(self):
        part=SOURCE.split("paper_cutover() (",1)[1]
        check=part.index('load("/api/annual-research/1h", (200,))')
        start=part.rindex('systemctl start "$MOTOR"')
        self.assertLess(check,start)
        self.assertIn('annual.get("source_report_sha256") == os.environ["D554_HOURLY_SHA"]',part)
        self.assertIn('for path in ("/api/annual-research/5m", "/api/annual-research/comparison"):',part)
        self.assertIn('check_zero_open\nsystemctl stop "$PANEL"',part)
        self.assertIn('paper_gate || die "J1_gate_not_ready_at_cutover"',part)
        # Both embedded HTTP smoke Python programs must parse; never run them.
        blocks=re.findall(r"<<'PY'\n(.*?)\nPY(?:\n|$)",SOURCE,re.S)
        self.assertEqual(len(blocks),2)
        for block in blocks:
            ast.parse(block)

    @unittest.skipUnless(BASH,"POSIX Bash required")
    def test_shell_syntax(self):
        subprocess.run([BASH,"-n"],input=SOURCE,text=True,check=True)

    @unittest.skipUnless(BASH,"POSIX Bash required")
    def test_dispatch_independent_research_when_paper_gate_fails(self):
        dispatch='case "$MODE" in\n'+SOURCE.rsplit('case "$MODE" in\n',1)[1]
        harness=r'''
set -Eeuo pipefail
MODE="$1"
GATE="$2"
PRODUCT_SHA=fixture
research_preflight() { echo research_preflight; }
research_apply() { echo research_apply; }
paper_preflight() { echo paper_preflight; }
paper_gate() { test "$GATE" = healthy; }
paper_cutover() { echo paper_cutover; }
'''+dispatch
        def run(mode,gate):
            return subprocess.run([BASH,"-s","--",mode,gate],input=harness,
                                  text=True,capture_output=True,check=False)
        a=run("all","failed")
        self.assertEqual(a.returncode,75)
        self.assertEqual(a.stdout.splitlines(),["research_apply","paper_preflight",
                         "D554_PAPER_DEFERRED_J1_NOT_READY"])
        self.assertEqual(run("research","failed").stdout.splitlines(),["research_apply"])
        a=run("paper","failed")
        self.assertEqual(a.returncode,75)
        self.assertNotIn("paper_cutover",a.stdout)
        a=run("preflight","failed")
        self.assertEqual(a.returncode,0)
        self.assertEqual(a.stdout.splitlines(),["research_preflight","paper_preflight",
                         "D554_PAPER_GATE=DEFERRED_J1_NOT_READY","D554_PREFLIGHT_ONLY=YES"])
        self.assertEqual(run("all","healthy").stdout.splitlines(),
                         ["research_apply","paper_preflight","paper_cutover"])

    @unittest.skipUnless(BASH,"POSIX Bash required")
    def test_paper_gate_refuses_inactive_ws_failed_ws_and_rest_fallback(self):
        gate=SOURCE.split("paper_gate() {",1)[1].split("\n}\n",1)[0]
        harness=r'''
set -euo pipefail
WS="$1"; ROT="$2"; RESULT="$3"; EXEC="$4"; REST="$5"
EVIDENCE="$6"
ROOT_PY="$(command -v python3)"
date() { echo 1795957300; }
journalctl() { printf '%s\n' "$EVIDENCE"; }
systemctl() {
  case "$*" in
    "is-active cia-j1-n50-ws.timer") echo "$WS";;
    "is-active cia-j1-n50-ws-rotate.timer") echo "$ROT";;
    "show -P Result cia-j1-n50-ws.service") echo "$RESULT";;
    "show -P ExecMainStatus cia-j1-n50-ws.service") echo "$EXEC";;
    "is-active cia-j1-rest-hourly.timer") echo "$REST";;
    *) exit 99;;
  esac
}
paper_gate() {'''+gate+"\n}\npaper_gate\n"
        proof={"status":"ws_owner_hour_50_observed_local_only",
               "utc_closed_hour_end_ms":1795957200000,"confirmed_contracts":50,
               "expected_contracts":50,"missing_contracts":0,"orders_sent":False,
               "hour_evidence_sha256":"a"*64}
        def run(*args, evidence=None):
            payload=json.dumps(proof if evidence is None else evidence)
            return subprocess.run([BASH,"-s","--",*args,payload],input=harness,
                                  text=True,capture_output=True).returncode
        self.assertEqual(run("active","active","success","0","inactive"),0)
        for bad in ({},dict(proof,confirmed_contracts=49),
                    dict(proof,utc_closed_hour_end_ms=1795953600000),
                    dict(proof,orders_sent=True)):
            self.assertNotEqual(run("active","active","success","0","inactive",
                                    evidence=bad),0)
        for args in (("inactive","inactive","exit-code","65","active"),
                     ("active","active","exit-code","65","inactive"),
                     ("active","inactive","success","0","inactive"),
                     ("active","active","success","0","active")):
            with self.subTest(args=args):
                self.assertNotEqual(run(*args),0)


if __name__=="__main__":
    unittest.main()
