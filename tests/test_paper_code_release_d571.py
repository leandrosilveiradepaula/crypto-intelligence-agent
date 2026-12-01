"""D571 installer contracts; no network or real systemd."""
import ast
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch
from urllib.error import HTTPError
from test_paper_code_release_d567 import snapshot_fixture

SOURCE = (Path(__file__).resolve().parents[1] /
          "deploy/vps/paper_research/owner_paper_cutover_d571_once.sh").read_text(encoding="utf-8")

class PaperReleaseD571Tests(unittest.TestCase):
    def test_pins_and_noninterruption(self):
        self.assertIn("PRODUCT_TREE=fd1f46451b3dca4006ebeec6a071ac35b6113b9c", SOURCE)
        self.assertIn('OLD_PANEL="$ROOT/d568-repo"', SOURCE)
        self.assertIn('NEW="$ROOT/d570-repo"', SOURCE)
        for op in ("stop","start","restart","try-restart","enable","disable","kill"):
            self.assertNotIn('systemctl '+op+' "$MOTOR"', SOURCE)
        self.assertIn("D571_LAB_ARCHIVE=PASS", SOURCE)
        self.assertIn("D571_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED", SOURCE)
        self.assertLess(SOURCE.index("archive_lab || die final_lab_archive"),SOURCE.rindex('systemctl stop "$PANEL"'))
        self.assertLess(SOURCE.index("D571_PANEL_READBACK=PASS"),SOURCE.rindex('new_drop "$MDROP"'))
        self.assertIn("assert digest_of(matrix)==obj[\"matrix_sha256\"]", SOURCE)
        self.assertIn("888ad4a5ef0e1e4e0dade0a2b7a654be39ba0fe362de09371ed02479f1097b09", SOURCE)
        self.assertNotIn("os.link(tmp,name", SOURCE)
        self.assertIn('test "$(other_config)" = "$OTHER_CONFIG"', SOURCE)
        self.assertNotIn('rm -f -- "$MDROP"', SOURCE)

    def test_embedded_code(self):
        for marker in ("PY","ARCHIVE_PY"):
            blocks=re.findall(r"<<'"+marker+r"'\n(.*?)\n"+marker+r"(?:\n|$)",SOURCE,re.S)
            self.assertEqual(len(blocks),1)
            ast.parse(blocks[0])

    @unittest.skipUnless(os.name=="posix" and shutil.which("bash"),"Bash")
    def test_shell_syntax(self):
        subprocess.run(["bash","-n"],input=SOURCE,text=True,check=True)

    def snapshot(self, fixture, stage):
        block=re.findall(r"<<'PY'\n(.*?)\nPY(?:\n|$)",SOURCE,re.S)[0]
        class Response(io.BytesIO):
            status=200
        class Opener:
            def open(self,url,timeout):
                path=url.removeprefix("http://127.0.0.1:8766")
                value=fixture[path]
                raw=value if isinstance(value,bytes) else json.dumps(value).encode()
                if isinstance(value,dict) and value.get("status")=="annual_report_unavailable":
                    raise HTTPError(url,503,"unavailable",{},io.BytesIO(raw))
                return Response(raw)
        out=io.StringIO()
        with patch("urllib.request.build_opener",return_value=Opener()), \
             patch.object(sys,"argv",["snapshot",stage]),redirect_stdout(out):
            exec(compile(block,"d571_snapshot","exec"),{})
        return out.getvalue().strip()

    def test_readback_requires_new_diagnostics_and_no_unarchived_job(self):
        f=snapshot_fixture()
        f["/api/paper-decision-funnel"]["paper_event_counts"].update({
            "paper_risk_conditional_loss_unavailable":None,"paper_risk_observation_ready":None,
            "paper_other_open_pending_seen":None,
            "paper_health_denied_paper_local_route_unavailable":None,
            "paper_entry_fill_risk_denied":None,"paper_entry_fill_health_denied":None})
        self.assertEqual(self.snapshot(f,"before"),self.snapshot(f,"after"))
        f["/api/combination-research"].update({"status":"completed","job_id":"wrong"})
        with self.assertRaises(AssertionError):
            self.snapshot(f,"before")
        f["/api/combination-research"]["status"]="running"
        with self.assertRaises(AssertionError):
            self.snapshot(f,"before")
        f["/api/combination-research"]["status"]="idle"
        del f["/api/paper-decision-funnel"]["paper_event_counts"]["paper_entry_fill_health_denied"]
        with self.assertRaises(AssertionError):
            self.snapshot(f,"after")

if __name__=="__main__":
    unittest.main()
