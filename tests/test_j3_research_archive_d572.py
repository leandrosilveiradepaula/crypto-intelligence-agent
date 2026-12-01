"""D572 local archive durability and isolation tests; no market access."""
import base64
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from crypto_intelligence_agent.j3_combination_research_d520 import parse_matrix
from crypto_intelligence_agent.j3_local_research_job_d522 import ResearchJob, ResearchBusy, JOB_SCHEMA, DEFAULT_MATRIX
from crypto_intelligence_agent.j3_research_archive_d572 import (
    ResearchArchive, LEGACY_SCHEMA, MAX_FILES, _canonical,
)
from crypto_intelligence_agent.market_data import DataValidationError
from scripts.serve_paper_profile_lab_d487 import OwnerPaperProfileHandler, PORT
from test_j3_local_research_job_d522 import report, REVISION, CUTOFF

IDENT="a"*32

def fixture(raw=None, ident=IDENT):
    raw=raw or DEFAULT_MATRIX.read_bytes()
    _,profiles,labels=parse_matrix(raw)
    data=report(raw)
    data["rows"]=[{"name":k,"label":v,"candidates":0,"complete":0} for k,v in labels.items()]
    state={"schema_version":JOB_SCHEMA,"status":"completed","orders_sent":False,
           "profile_modified":False,"job_id":ident,"horizon_hours":4,"requested_as_of_ms":CUTOFF,
           "requested_resolution":"5m","profile_revision":REVISION,"matrix_sha256":sha256(raw).hexdigest(),
           "strategy_count":len(profiles)+2,"requested_stop_bps":None,
           "requested_stop_grid_bps":[],"scenario_count":len(profiles)+2,"report":data}
    return raw,state

@unittest.skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,
                     "nonroot POSIX owner directory")
class ArchiveTests(unittest.TestCase):
    def setUp(self):
        t=TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        self.home=self.root/"profile"
        self.home.mkdir(mode=0o700)
        self.policy=self.home/"strategy.json"
        self.policy.write_bytes(b"unchanged")
        self.policy.chmod(0o600)
        self.archive=ResearchArchive(policy_file=self.policy)
        self.raw,self.state=fixture()

    def test_restart_exclusive_publish_and_immutable_read(self):
        self.archive.ensure_capacity()
        self.archive.save(self.state,self.raw)
        path=self.home/"research-results-d572"/("lab-"+IDENT+".json")
        before=path.read_bytes()
        self.assertEqual(path.stat().st_mode & 0o777,0o600)
        self.assertEqual(path.stat().st_nlink,1)
        self.archive.save(self.state,self.raw)
        changed=deepcopy(self.state)
        changed["report"]["rows"][0]["candidates"]=10
        with self.assertRaises(DataValidationError):
            self.archive.save(changed,self.raw)
        self.assertEqual(path.read_bytes(),before)
        restarted=ResearchArchive(policy_file=self.policy)
        self.assertEqual(restarted.history()["stored_count"],1)
        item=restarted.get(IDENT)
        self.assertEqual(item["job"],self.state)
        self.assertEqual(item["matrix"],json.loads(self.raw))
        self.assertEqual(self.policy.read_bytes(),b"unchanged")
        self.assertFalse(item["orders_sent"])
        self.assertFalse(item["profile_modified"])

    def test_legacy_archive_is_read_only_and_corruption_is_reported(self):
        legacy=self.root/"paper-lab-archives"
        legacy.mkdir(mode=0o700)
        state_raw=_canonical(self.state)
        obj={"schema":LEGACY_SCHEMA,"report_sha256":sha256(state_raw).hexdigest(),
             "matrix_sha256":sha256(self.raw).hexdigest(),
             "report_base64":base64.b64encode(state_raw).decode("ascii"),
             "matrix_base64":base64.b64encode(self.raw).decode("ascii")}
        path=legacy/("lab-"+IDENT+".json")
        original=_canonical(obj)
        path.write_bytes(original);path.chmod(0o600)
        self.assertEqual(self.archive.get(IDENT)["archive_origin"],"legacy_d569")
        self.assertEqual(path.read_bytes(),original)
        with self.assertRaises(DataValidationError):
            self.archive.save(self.state,self.raw)
        obj["matrix_sha256"]="0"*64
        path.write_bytes(_canonical(obj))
        self.assertEqual(self.archive.history()["unavailable_on_page"],1)
        self.assertEqual(self.archive.history()["jobs"],[])
        with self.assertRaises(DataValidationError):
            self.archive.get(IDENT)

    def test_symlink_permissions_bounds_and_duplicate_job_names(self):
        self.archive.save(self.state,self.raw)
        d=self.home/"research-results-d572"
        path=d/("lab-"+IDENT+".json")
        path.chmod(0o644)
        with self.assertRaises(DataValidationError): self.archive.get(IDENT)
        path.chmod(0o600)
        duplicate=self.root/"paper-lab-archives"
        duplicate.mkdir(mode=0o700)
        link=duplicate/path.name
        link.symlink_to(path)
        with self.assertRaises(DataValidationError): self.archive.history()
        link.unlink()
        alias=d/("lab-"+"b"*32+".json")
        alias.symlink_to(path)
        with self.assertRaises((OSError,DataValidationError)): self.archive.get("b"*32)
        with self.assertRaises(DataValidationError): self.archive.get("../strategy")
        with self.assertRaises(DataValidationError): self.archive.history(offset=MAX_FILES+1)
        with patch("crypto_intelligence_agent.j3_research_archive_d572.MAX_FILES",1):
            alias.unlink()
            with self.assertRaises(DataValidationError): self.archive.ensure_capacity()
        self.assertTrue(path.exists())

    def test_matrix_identity_and_financial_flags_fail_closed(self):
        for bad in ("matrix","row","authority"):
            state=deepcopy(self.state)
            if bad=="matrix": state["matrix_sha256"]="b"*64
            if bad=="row": state["report"]["rows"][0]["label"]="changed"
            if bad=="authority": state["report"]["approved_for_live_use"]=True
            with self.assertRaises(DataValidationError): self.archive.save(state,self.raw)
        self.assertEqual(self.archive.history()["stored_count"],0)

    def test_failed_save_retains_report_and_retries_before_new_run(self):
        job=ResearchJob(policy_file=self.policy,history_directory=self.root,archive=self.archive)
        fields={k:v for k,v in self.state.items() if k not in ("schema_version","status","orders_sent","profile_modified","report")}
        child=SimpleNamespace(returncode=0,stdout=json.dumps(self.state["report"]).encode())
        with patch("crypto_intelligence_agent.j3_local_research_job_d522.subprocess.run",return_value=child),patch.object(self.archive,"save",side_effect=OSError("fixture")):
            job._run(["fixture"],self.raw,fields)
            self.assertEqual(job.status()["archive_status"],"not_saved")
            self.assertEqual(job.status()["report"],self.state["report"])
            with self.assertRaises(ResearchBusy): job.start({"horizon_hours":4})
        with patch("crypto_intelligence_agent.j3_local_research_job_d522.snapshot",return_value={"revision":REVISION}),patch("crypto_intelligence_agent.j3_local_research_job_d522.threading.Thread"):
            job.start({"horizon_hours":4})
        self.assertEqual(self.archive.get(IDENT)["job"],self.state)
        self.assertEqual(job.status()["status"],"running")

class ArchiveEndpointTests(unittest.TestCase):
    def test_loopback_get_only_strict_identity(self):
        h=object.__new__(OwnerPaperProfileHandler)
        h.client_address=("127.0.0.1",4321)
        h.headers={"Host":f"127.0.0.1:{PORT}"}
        h._respond=Mock()
        archive=Mock()
        with patch.object(OwnerPaperProfileHandler,"research_archive",archive):
            h.path="/api/combination-research/history?offset=12"
            h.do_GET()
            archive.history.assert_called_once_with(offset=12)
            self.assertEqual(h._respond.call_args.args[0],200)
            h.path="/api/combination-research/history/"+IDENT
            h.do_GET()
            archive.get.assert_called_once_with(IDENT)
            h.path="/api/combination-research/history/../strategy.json"
            h.do_GET()
            self.assertEqual(h._respond.call_args.args[0],404)
            h.path="/api/combination-research/history"
            h.do_POST()
            self.assertEqual(h._respond.call_args.args[0],405)
            h.headers={"Host":"example.com"}
            h.do_GET()
            self.assertEqual(h._respond.call_args.args[0],403)
