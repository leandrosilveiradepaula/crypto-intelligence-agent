"""D577 installer contracts; no network or real systemd."""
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
          "deploy/vps/paper_research/owner_paper_combined_cutover_d577_once.sh").read_text(encoding="utf-8")

class PaperReleaseD577Tests(unittest.TestCase):
    def test_pins_and_noninterruption(self):
        self.assertIn("PRODUCT_TREE=e976e1c2f7d3d76f69f71bec86947bb3cce0b775", SOURCE)
        self.assertIn('OLD_PANEL="$ROOT/d572-combined-repo"', SOURCE)
        self.assertIn('NEW="$ROOT/d576-combined-repo"', SOURCE)
        for op in ("stop","start","restart","try-restart","enable","disable","kill"):
            self.assertNotIn('systemctl '+op+' "$MOTOR"', SOURCE)
        self.assertIn("D577_LAB_ARCHIVE=PASS", SOURCE)
        self.assertIn("D577_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED", SOURCE)
        self.assertLess(SOURCE.index("archive_lab || die final_lab_archive"),SOURCE.rindex('systemctl stop "$PANEL"'))
        self.assertLess(SOURCE.index("D577_PANEL_READBACK=PASS"),SOURCE.rindex('new_drop "$MDROP"'))
        self.assertNotIn("PREVIOUS_MOTOR=", SOURCE)
        self.assertIn('root_pin "$MOTOR_CWD" "$OLD_MOTOR_SHA" "$OLD_PANEL_TREE"', SOURCE)
        self.assertIn("1796145511000",SOURCE)
        self.assertIn('test "$(readlink -f "/proc/$MOTOR_PID/cwd")" = "$MOTOR_CWD"', SOURCE)
        self.assertIn("D577_MOTOR=NEXT_NATURAL_LEASE", SOURCE)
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
            exec(compile(block,"d577_snapshot","exec"),{})
        return out.getvalue().strip()

    def test_readback_requires_new_diagnostics_and_no_unarchived_job(self):
        f=snapshot_fixture()
        f["/api/paper-decision-funnel"]["paper_event_counts"].update({
            "paper_risk_conditional_loss_unavailable":None,"paper_risk_observation_ready":None,
            "paper_other_open_pending_seen":None,
            "paper_health_denied_paper_local_route_unavailable":None,
            "paper_entry_fill_risk_denied":None,"paper_entry_fill_health_denied":None,
            "paper_candidate_mark_retry_scheduled":None,"paper_candidate_window_expired":None,
            "paper_candidate_quote_clock_wait_seen":None})
        f["/api/paper-decision-funnel"].update({"counters":{"paper_quote_clock_abstentions":None},
            "last_lease_at_ms":1796145512000,"primary_result":"returned"})
        f["/api/paper-decision-funnel"]["paper_event_counts"]["paper_risk_observation_ready"]=0
        key="5227b48f94c54b47be2616e880e2b257"
        f["/api/combination-research/history?offset=0"]={
            "schema_version":"d572-lab-history-v1","status":"available","orders_sent":False,
            "profile_modified":False,"unavailable_on_page":0,"offset":0,"next_offset":None,"capacity":128,
            "stored_count":1,"jobs":[{"job_id":key,"matrix_sha256":"6161e2f9357724b2b8b0422f4154cb73ffba0b70755722fd7affbfa553fe4afd"}]}
        f["/api/combination-research/history/"+key]={
            "schema_version":"d572-lab-result-v1","status":"available","orders_sent":False,
            "profile_modified":False,"archive_origin":"legacy_d569",
            "report_sha256":"065edce67b6890b7cab2e9874c9a697f7c33fe838a312951444bee82ac912f06",
            "matrix_sha256":"6161e2f9357724b2b8b0422f4154cb73ffba0b70755722fd7affbfa553fe4afd",
            "job":{"scenario_count":24,"report":{"common_covered_symbol_hours":536}}}
        f["/"]+=b" lab-history-refresh lab-archive-matrix"
        self.assertEqual(self.snapshot(f,"before"),self.snapshot(f,"after"))
        f["/api/combination-research/history/"+key]["matrix_sha256"]="0"*64
        with self.assertRaises(AssertionError):
            self.snapshot(f,"after")
        f["/api/combination-research/history/"+key]["matrix_sha256"]="6161e2f9357724b2b8b0422f4154cb73ffba0b70755722fd7affbfa553fe4afd"
        f["/api/combination-research"].update({"status":"completed","job_id":"wrong"})
        with self.assertRaises(AssertionError):
            self.snapshot(f,"before")
        f["/api/combination-research"]["archive_status"]="saved"
        with self.assertRaises(AssertionError):
            self.snapshot(f,"before")  # malformed job ID, even if marked saved
        del f["/api/combination-research"]["archive_status"]
        f["/api/combination-research"]["status"]="running"
        with self.assertRaises(AssertionError):
            self.snapshot(f,"before")
        f["/api/combination-research"]["status"]="idle"
        f["/api/paper-decision-funnel"]["last_lease_at_ms"]=1796145503039
        self.snapshot(f,"staging")
        with self.assertRaises(AssertionError):
            self.snapshot(f,"before")
        f["/api/paper-decision-funnel"]["last_lease_at_ms"]=1796145512000
        # A completed result can be discarded from memory only if the
        # exact persisted copy is accessible and included in the catalogue.
        job_id="a"*32
        job={"status":"completed","orders_sent":False,"profile_modified":False,
             "job_id":job_id,"matrix_sha256":"d"*64}
        history=f["/api/combination-research/history?offset=0"]
        history["jobs"].append({"job_id":job_id,"matrix_sha256":"d"*64})
        history["stored_count"]=2
        f["/api/combination-research/history/"+job_id]={
            "status":"available","schema_version":"d572-lab-result-v1","orders_sent":False,
            "profile_modified":False,"archive_origin":"persistent","report_sha256":"e"*64,
            "matrix_sha256":"d"*64,"job":job.copy()}
        f["/api/combination-research"]={**job,"archive_status":"saved"}
        before=self.snapshot(f,"before")
        f["/api/combination-research"]["archive_status"]="not_saved"
        with self.assertRaises(AssertionError):
            self.snapshot(f,"before")
        f["/api/combination-research"]={"status":"idle","orders_sent":False,"profile_modified":False}
        self.assertEqual(before,self.snapshot(f,"after"))
        history["jobs"].pop()
        history["stored_count"]=1
        self.assertNotEqual(before,self.snapshot(f,"after"))
        del f["/api/paper-decision-funnel"]["paper_event_counts"]["paper_entry_fill_health_denied"]
        with self.assertRaises(AssertionError):
            self.snapshot(f,"after")

if __name__=="__main__":
    unittest.main()
