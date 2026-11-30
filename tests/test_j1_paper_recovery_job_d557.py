"""D557: offline dispatcher tests. Never execute root/systemd/network here."""
from pathlib import Path
import ast
import os
import re
import shutil
import subprocess
import unittest

ROOT=Path(__file__).resolve().parents[1]
PATH=ROOT/"deploy/vps/research/recover_j1_paper_history_d557_once.sh"
SOURCE=PATH.read_text(encoding="utf-8")
BASH=shutil.which("bash") if os.name=="posix" else None


class RecoveryJobTests(unittest.TestCase):
    def test_reviewed_pins_and_scope(self):
        self.assertIn("PRODUCT_SHA=6c1b0b23cc5bfdd9874b9a13d8fa35a937407eec",SOURCE)
        self.assertIn("RECOVERY_SHA=c21a5d2c1b79c6ca93bd0f82553a5ae924174ad2",SOURCE)
        self.assertEqual(SOURCE.count(" -m scripts.rotate_j1_n50_ws_epoch_once "),1)
        self.assertIn("--confirm-owner-reviewed-recovery",SOURCE)
        self.assertIn("--reviewed-recovery-claim-sha256",SOURCE)
        self.assertIn("recover_j1_n50_ws_d384_failed_state_once.sh",SOURCE)
        self.assertIn("paper --confirm-approved-paper-only",SOURCE)
        self.assertNotIn("systemctl disable",SOURCE)
        self.assertNotIn("systemctl enable",SOURCE)
        self.assertNotIn("systemctl reset-failed",SOURCE)
        self.assertNotIn("rm -f",SOURCE)
        self.assertNotIn("testnet",SOURCE)
        self.assertEqual(SOURCE.count('systemctl start --no-block "$TRADE"'),1)
        self.assertIn('flock -u 9',SOURCE)
        self.assertIn('flock -n -x 9',SOURCE)

    @unittest.skipUnless(BASH,"POSIX bash required")
    def test_shell_syntax(self):
        subprocess.run([BASH,"-n",str(PATH)],check=True)

    @unittest.skipUnless(BASH,"POSIX bash required")
    def test_causal_window_and_cooldown(self):
        t=1796036475
        harness=r'''
source "$1"
timing_ok "$2" "$3" "$4"
'''
        def valid(now,target,stop):
            return subprocess.run([BASH,"-c",harness,"fixture",str(PATH),
                                   str(now),str(target),str(stop)],
                                  capture_output=True).returncode==0
        self.assertTrue(valid(t-1800,t,t-100000))
        for now,target,stop in ((t-10,t,t-100000),(t-1800,t+60,t-100000),
                                 (t-1800,t,t-2000),(t-3700,t,t-100000)):
            self.assertFalse(valid(now,target,stop))

    @unittest.skipUnless(BASH,"POSIX bash required")
    def test_no_start_when_close_or_history_invalid(self):
        harness=r'''
set -Eeuo pipefail
source "$1"
GOOD_CLOSE="$2"; GOOD_HISTORY="$3"; PAPER_RESULT="$4"
PAPER_PREFLIGHT=1
STAGE=/fixture
clock() { echo 1796040211; }
wait_until() { :; }
close_ok() { test "$GOOD_CLOSE" = yes; }
history_gate() { test "$GOOD_HISTORY" = yes; }
research_idle() { :; }
flock() { :; }
bash() { echo PAPER_ATTEMPT; return "$PAPER_RESULT"; }
systemctl() { echo "SYSTEMCTL $*"; }
exec 9</dev/null
finish_work 1796040000
'''
        def run(close,history,paper):
            return subprocess.run([BASH,"-c",harness,"fixture",str(PATH),close,
                                   history,str(paper)],capture_output=True,text=True)
        a=run("no","yes",0)
        self.assertNotEqual(a.returncode,0)
        self.assertNotIn("PAPER_ATTEMPT",a.stdout)
        self.assertNotIn("start --no-block",a.stdout)
        b=run("yes","no",0)
        self.assertNotEqual(b.returncode,0)
        self.assertIn("PAPER_ATTEMPT",b.stdout)
        self.assertNotIn("start --no-block",b.stdout)
        for code in (0,65):
            c=run("yes","yes",code)
            self.assertEqual(c.returncode,0 if code==0 else 75,c.stderr)
            self.assertIn("D557_J1_REAL_CLOSE=PASS_50_OF_50",c.stdout)
            self.assertIn("start --no-block cia-j3-research@campaign-trade-5m-365.service",c.stdout)
            self.assertLess(c.stdout.index("PAPER_ATTEMPT"),c.stdout.index("start --no-block"))

    @unittest.skipUnless(BASH,"POSIX bash required")
    def test_failed_state_listing_is_not_idle(self):
        harness=r'''
source "$1"
systemctl() { return 1; }
research_idle
'''
        self.assertNotEqual(subprocess.run([BASH,"-c",harness,"fixture",str(PATH)],
                                          capture_output=True).returncode,0)

    @unittest.skipUnless(BASH,"POSIX bash required")
    def test_failed_rotation_restores_fallback_and_does_not_cutover(self):
        harness=r'''
set -Eeuo pipefail
source "$1"
STATE=/fixture; EPOCHS=/fixture; CLAIM_SHA=fixture; LAST_STOP=1795914008
TARGET=1796036475
clock() { echo "$TARGET"; }
wait_until() { :; }
history_gate() { :; }
j1_before() { :; }
read_prior_claim() { :; }
quiescent() { :; }
research_idle() { :; }
state() {
    case "$2" in
        ActiveState) if (( REST_PAUSED == 1 )); then echo inactive; else echo active; fi;;
        UnitFileState) echo enabled;;
    esac
}
systemctl() {
    echo "SYSTEMCTL $*"
    if [ "$1" = start ]; then REST_PAUSED=0; fi
}
owner_cmd() { echo '{"status":"n50_ws_rotation_rank_abstain_no_retry"}'; return 65; }
bash() { echo UNEXPECTED_CUTOVER; }
trap cleanup EXIT
recover_once
'''
        p=subprocess.run([BASH,"-c",harness,"fixture",str(PATH)],capture_output=True,text=True)
        self.assertNotEqual(p.returncode,0)
        self.assertIn("stop cia-j1-rest-hourly.timer",p.stdout)
        self.assertIn("start cia-j1-rest-hourly.timer",p.stdout)
        self.assertNotIn("UNEXPECTED_CUTOVER",p.stdout)
        self.assertNotIn("start --no-block",p.stdout)


if __name__=="__main__":
    unittest.main()
