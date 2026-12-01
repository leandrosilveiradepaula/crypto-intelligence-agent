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
    def test_shell_syntax(self):
        subprocess.run(["bash","-n"],input=SOURCE,text=True,check=True)
