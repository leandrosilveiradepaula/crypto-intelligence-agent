"""Technical request/dispatch tests; synthetic local plans, no market replay."""
import os,json,shutil
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import CompletedProcess
from unittest import TestCase,skipUnless
from unittest.mock import Mock
from crypto_intelligence_agent.j3_long_history_d528 import HistoryPlan,save_plan,DAY
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue
from crypto_intelligence_agent.j3_cross_followup_requests_d663 import register_source,registered_sources
from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig
from crypto_intelligence_agent.j3_cross_margin_d660 import ORDERS,FIVE_MS
from crypto_intelligence_agent.market_data import DataValidationError
from scripts.run_j3_annual_lifecycle_d658 import publish
from scripts.run_j3_cross_benchmark_d660 import scenario_name,run_scenario
from scripts.run_j3_cross_benchmark_worker_d661 import run_next
from test_cross_followup_d663 import Source
from test_j3_cross_margin_d660 import T,B,bar,signal

ROOT=Path(__file__).resolve().parents[1]

@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"private owner fixture")
class FollowupDispatch(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name);self.base.chmod(0o700)
        old=os.umask(0o077);self.addCleanup(os.umask,old)
        self.profile=self.base/"profile";self.profile.mkdir(mode=0o700)
        self.policy=self.profile/"strategy.json"
        shutil.copyfile(ROOT/"docs/examples/d453_public_paper_policy.example.json",self.policy)
        self.policy.chmod(0o600);self.original=self.policy.read_bytes()
        self.queue=CrossBenchmarkQueue(self.policy,execution_enabled=True)
        cfg=json.loads((ROOT/"docs/examples/d660_cross_benchmark.json").read_bytes())
        cfg["strategies"]=["breakout"];cfg["indicator_matrix"]["profiles"]=[]
        cfg["stops_price_pct"]=["3"]
        research={**json.loads(self.original)["research"],"experimental_paper_relaxation":False}
        draft=self.queue.save({"profile_revision":sha256(self.original).hexdigest(),"config":cfg,"research":research})
        self.id=draft["id"];self.job=self.queue.root/self.id
        self.queue.request_run(self.id,{"config_sha256":draft["config_sha256"],
            "profile_revision":draft["profile_revision"],"confirmed":True})
        self.config=BenchmarkConfig.parse((self.job/"config.json").read_bytes())
        self.end=T//DAY*DAY
        members=tuple(sorted([(s,self.end-2*DAY) for s in ["BTCUSDT",B]+["X%02dUSDT"%i for i in range(48)]]))
        self.plan=HistoryPlan(self.end,self.end+1000,"a"*64,members,"public_rest_observed_unverified")
        self.history=self.base/"d528-history-20261124";self.history.mkdir(mode=0o700)
        save_plan(self.history,self.plan)
        self.successor=HistoryPlan(self.end+DAY,self.end+DAY+1000,"a"*64,members,"public_rest_observed_unverified")
        sources=self.base/"d663-successor-sources";sources.mkdir(mode=0o700)
        self.source=sources/("d528-history-d663-"+self.successor.digest);self.source.mkdir(mode=0o700)
        save_plan(self.source,self.successor)
        contract={"schema":"fixture","config":self.config.document,"labels":draft["labels"],
            "research_profile":draft["research_profile"],"profile_revision":draft["profile_revision"],
            "plan":self.plan.digest,"start_ms":self.end-FIVE_MS,"end_ms":self.end,
            "members":[s for s,_ in members if s!="BTCUSDT"]}
        cid=publish(self.job/"contract.json",contract)
        mid=publish(self.job/"observations.json",{"contract_sha256":cid,"symbols":{s:{} for s in contract["members"]}})
        sr=self.job/"scenarios";sr.mkdir(mode=0o700)
        for order in ORDERS:
            p=sr/scenario_name("breakout",300,order);p.mkdir(mode=0o700)
            at=self.end-FIVE_MS
            src=Source({at:{B:bar(at)}},{at:[signal(B)]})
            run_scenario(p,src,self.config.terms,contract_sha=cid,stage_sha=mid,strategy="breakout",
                         stop=300,order=order,start=at,end=self.end,deadline=10,clock=lambda:0)
        self.row=self.queue.status(self.id)["rows"][0]
        self.scenario=sr/scenario_name("breakout",300,self.row["order"])
        self.data={"strategy":"breakout","stop_bps":300,"order":self.row["order"],
                "original_summary_sha256":self.row["summary_sha256"],
                "parent_summary_sha256":self.row["summary_sha256"],
                "source_plan_sha256":self.successor.digest,"confirmed":True}
    def test_registration_gate_and_immutable_request(self):
        self.assertEqual(registered_sources(self.base),[])
        runner=Mock(return_value=CompletedProcess([],0))
        self.assertEqual(run_next(self.queue,self.history,180,runner=runner)["status"],"no_requested_work")
        runner.assert_not_called()
        with self.assertRaises(DataValidationError):self.queue.request_followup(self.id,self.data)
        r=register_source(self.base,self.successor.digest)
        self.assertFalse(r["coverage_verified"])
        self.assertEqual(len(registered_sources(self.base)),1)
        with self.assertRaises(DataValidationError):
            CrossBenchmarkQueue(self.policy).request_followup(self.id,self.data)
        with self.assertRaises(DataValidationError):self.queue.request_followup(self.id,{**self.data,"confirmed":False})
        with self.assertRaises(DataValidationError):self.queue.request_followup(self.id,{**self.data,"parent_summary_sha256":"0"*64})
        accepted=self.queue.request_followup(self.id,self.data)
        self.assertEqual(self.queue.request_followup(self.id,self.data),accepted)
        self.assertFalse((self.scenario/"followups").exists())
        self.assertEqual(self.policy.read_bytes(),self.original)
        result=run_next(self.queue,self.history,180,runner=runner)
        self.assertEqual(result["status"],"followup_no_progress")
        argv=runner.call_args.args[0]
        self.assertIn("scripts.run_j3_cross_followup_d663",argv)
        self.assertIn("--request-sha256",argv)
        self.assertIn(str(self.source),argv)
        self.assertEqual(run_next(self.queue,self.history,180,runner=runner)["status"],"no_requested_work")
        runner.assert_called_once()
        from scripts.run_j3_cross_followup_worker_d663 import run_followup_next
        h=result["request_sha256"]
        runner.return_value=CompletedProcess([],1)
        with self.assertRaises(DataValidationError):
            run_followup_next(self.queue,self.history,180,runner=runner,retry_sha=h)
        self.assertEqual(run_next(self.queue,self.history,180,runner=runner)["status"],"no_requested_work")
        self.assertEqual(runner.call_count,2)
        self.assertEqual(self.policy.read_bytes(),self.original)
    def test_source_digest_and_cohort_mismatch_refused(self):
        wrong=HistoryPlan(self.end+DAY,self.end+DAY+1000,"b"*64,self.plan.members,"public_rest_observed_unverified")
        path=self.source.parent/("d528-history-d663-"+wrong.digest);path.mkdir(mode=0o700);save_plan(path,wrong)
        with self.assertRaises(DataValidationError):register_source(self.base,wrong.digest)
        self.assertEqual(registered_sources(self.base),[])
