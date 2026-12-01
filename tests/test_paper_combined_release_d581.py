"""D581 release gates, without real network or services."""
import ast
import os
from pathlib import Path
import re
import shutil
import subprocess
import unittest
from unittest.mock import patch
import test_paper_combined_release_d577 as prior
from test_paper_code_release_d567 import snapshot_fixture

SOURCE=(Path(__file__).resolve().parents[1] / "deploy/vps/paper_research/owner_paper_combined_cutover_d581_once.sh").read_text(encoding="utf-8")

def fixture():
    f=snapshot_fixture()
    key="5227b48f94c54b47be2616e880e2b257"
    matrix="6161e2f9357724b2b8b0422f4154cb73ffba0b70755722fd7affbfa553fe4afd"
    f["/api/combination-research/history?offset=0"]={
        "schema_version":"d572-lab-history-v1","status":"available","orders_sent":False,
        "profile_modified":False,"unavailable_on_page":0,"offset":0,"next_offset":None,"capacity":128,
        "stored_count":1,"jobs":[{"job_id":key,"matrix_sha256":matrix}]}
    f["/api/combination-research/history/"+key]={
        "schema_version":"d572-lab-result-v1","status":"available","orders_sent":False,
        "profile_modified":False,"archive_origin":"legacy_d569",
        "report_sha256":"065edce67b6890b7cab2e9874c9a697f7c33fe838a312951444bee82ac912f06",
        "matrix_sha256":matrix,"job":{"scenario_count":24,"report":{"common_covered_symbol_hours":536}}}
    funnel=f["/api/paper-decision-funnel"]
    funnel.update({"last_lease_at_ms":1796157486000,"primary_result":"returned",
        "primary_failure_stage":"not_reported","primary_failure_category":"not_reported",
        "counters":{"paper_quote_clock_abstentions":0}})
    funnel["paper_event_counts"].update({k:0 for k in (
        "paper_risk_conditional_loss_unavailable","paper_risk_observation_ready",
        "paper_other_open_pending_seen","paper_health_denied_paper_local_route_unavailable",
        "paper_entry_fill_risk_denied","paper_entry_fill_health_denied",
        "paper_candidate_mark_retry_scheduled","paper_candidate_window_expired",
        "paper_candidate_quote_clock_wait_seen","paper_exit_lot_incompatible",
        "paper_expired_unarmed_open_cancelled")})
    f["/"]+=b" lab-history-refresh lab-archive-matrix"
    return f

class D581ReleaseTests(unittest.TestCase):
    def snap(self,f,stage):
        with patch.object(prior,"SOURCE",SOURCE):
            return prior.PaperReleaseD577Tests().snapshot(f,stage)

    def test_stage_does_not_relax_flat_release_gate(self):
        f=fixture()
        s=f["/api/paper-session"]
        s.update(open_position_count=1,closed_position_count=0)
        self.snap(f,"staging")
        for stage in ("before","after"):
            with self.assertRaises(AssertionError):
                self.snap(f,stage)
        s["intents"][0]["status"]="PENDING"
        with self.assertRaises(AssertionError):
            self.snap(f,"staging")

    def test_new_completed_receipt_required_but_not_for_staging(self):
        f=fixture()
        self.assertEqual(self.snap(f,"before"),self.snap(f,"after"))
        funnel=f["/api/paper-decision-funnel"]
        funnel["last_lease_at_ms"]=1796157416113
        self.snap(f,"staging")
        with self.assertRaises(AssertionError):
            self.snap(f,"before")
        funnel["last_lease_at_ms"]=1796157486000
        funnel["primary_result"]="raised_exception"
        with self.assertRaises(AssertionError):
            self.snap(f,"before")
        funnel["primary_result"]="returned"
        del funnel["paper_event_counts"]["paper_exit_lot_incompatible"]
        with self.assertRaises(AssertionError):
            self.snap(f,"after")

    def test_pins_gates_rollback_and_source(self):
        self.assertIn("f61cf8c1025857e983d9421f78700ddbf2039fd7",SOURCE)
        self.assertIn("PRODUCT_TREE=dfbb34a070fcf6ad15429eaf0d389eef5faa8e86",SOURCE)
        self.assertIn('if sys.argv[1]!="--preflight-only": assert s["current_session_open_positions"]==0',SOURCE)
        self.assertIn('if sys.argv[1]!="staging": assert s["open_position_count"]==0',SOURCE)
        self.assertIn("D581_PREFLIGHT_NOT_RELEASE=YES",SOURCE)
        self.assertIn("D581_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED",SOURCE)
        for op in ("stop","start","restart","try-restart","enable","disable","kill"):
            self.assertNotIn('systemctl '+op+' "$MOTOR"',SOURCE)
        self.assertNotIn('rm -f -- "$MDROP"',SOURCE)
        self.assertLess(SOURCE.index("D581_PANEL_READBACK=PASS"),SOURCE.rindex('new_drop "$MDROP"'))
        self.assertGreaterEqual(SOURCE.count("acquisition_idle || die history_or_annual_active"),4)
        for marker in ("PY","ARCHIVE_PY"):
            blocks=re.findall(r"<<'"+marker+r"'\n(.*?)\n"+marker+r"(?:\n|$)",SOURCE,re.S)
            self.assertEqual(len(blocks),1)
            ast.parse(blocks[0])

    @unittest.skipUnless(os.name=="posix" and shutil.which("bash"),"Bash")
    def test_shell(self):
        subprocess.run(["bash","-n"],input=SOURCE,text=True,check=True)
