"""D587 installer syntax and contract; no real systemd calls."""
from pathlib import Path
import os
import shutil
import subprocess
import unittest


ROOT=Path(__file__).resolve().parents[1]


class D587InstallTests(unittest.TestCase):
    def test_pin_and_state_are_separate(self):
        s=(ROOT/"deploy/vps/research/upgrade_local_supervisor_d587_once.sh").read_text()
        for required in ("8c3048950bbc7ba04a551cf2c73157022a55b049",
                         "7460188be4c694ecba7ef0e41bfb190e196ec46b",
                         "3eec19b12456dbb3ed2a56cdc24259ff99ac7a219d3d19526137942abe496145",
                         "D587_STATE_STILL_HALTED=YES",
                         "D587_STAGED_CODE_PREFLIGHT=PASS",
                         "D587_SERVICES_CHANGED=NO",
                         "GUARDS_BEFORE","safe_window && quiet"):
            self.assertIn(required,s)
        for forbidden in ('systemctl restart','systemctl start "$SERVICE"','reset-failed',
                          'recover_j3_collection_gap_d587_once.py','rm -f -- "$PRIOR"'):
            self.assertNotIn(forbidden,s)

    @unittest.skipUnless(os.name=="posix" and shutil.which("bash"),"POSIX Bash")
    def test_bash_syntax(self):
        subprocess.run([shutil.which("bash"),"-n",str(ROOT/"deploy/vps/research/upgrade_local_supervisor_d587_once.sh")],check=True)
