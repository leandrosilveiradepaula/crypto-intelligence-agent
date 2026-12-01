"""D583 release gates and immutable product pin, no real services/network."""
import ast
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
