"""D660 draft API storage: no profile write or market work."""
import json,os,shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from hashlib import sha256
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue
from crypto_intelligence_agent.market_data import DataValidationError

ROOT=Path(__file__).resolve().parents[1]

@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner-only storage")
class DraftTests(TestCase):
    def test_explicit_config_frozen_idempotent_no_active_write(self):
        with TemporaryDirectory() as tmp:
            home=Path(tmp);home.chmod(0o700)
            p=home/"strategy.json";shutil.copyfile(ROOT/"docs/examples/d453_public_paper_policy.example.json",p);p.chmod(0o600)
            original=p.read_bytes()
            config=json.loads((ROOT/"docs/examples/d660_cross_benchmark.json").read_bytes())
            config["strategies"]=["breakout"];config["indicator_matrix"]["profiles"]=[]
            research={**json.loads(original)["research"],"experimental_paper_relaxation":False}
            request={"profile_revision":sha256(original).hexdigest(),"config":config,"research":research}
            q=CrossBenchmarkQueue(p)
            self.assertEqual(q.list()["drafts"],[])
            first=q.save(request);self.assertEqual(first["status"],"saved_not_executed")
            self.assertEqual(first["config"]["bankroll_quote"],"200")
            self.assertEqual(q.save(request),first)
            self.assertEqual(q.status(first["id"]),first)
            self.assertEqual(len(q.list()["drafts"]),1)
            self.assertEqual(p.read_bytes(),original)
            self.assertFalse((q.root/first["id"]/"contract.json").exists())
            with self.assertRaises(DataValidationError):q.status("../strategy.json")
            with self.assertRaises(DataValidationError):q.save({**request,"profile_revision":"f"*64})

    def test_run_request_is_opt_in_frozen_and_worker_is_bounded(self):
        from unittest.mock import Mock
        from subprocess import CompletedProcess
        from scripts.run_j3_cross_benchmark_worker_d661 import run_slice
        with TemporaryDirectory() as tmp:
            home=Path(tmp);home.chmod(0o700)
            p=home/"strategy.json";shutil.copyfile(ROOT/"docs/examples/d453_public_paper_policy.example.json",p);p.chmod(0o600)
            original=p.read_bytes()
            config=json.loads((ROOT/"docs/examples/d660_cross_benchmark.json").read_bytes())
            config["strategies"]=["breakout"];config["indicator_matrix"]["profiles"]=[]
            config["stops_price_pct"]=[None]
            config["recovery"]={"multiplier":"3","post_stop_price_pct":"5"}
            research={**json.loads(original)["research"],"experimental_paper_relaxation":False}
            q=CrossBenchmarkQueue(p)
            draft=q.save({"profile_revision":sha256(original).hexdigest(),"config":config,"research":research})
            job=draft["id"]
            request={"config_sha256":draft["config_sha256"],"profile_revision":draft["profile_revision"],"confirmed":True}
            runner=Mock(return_value=CompletedProcess([],0))
            with self.assertRaises(DataValidationError):q.request_run(job,request)
            with self.assertRaises(DataValidationError):run_slice(q,job,home/"unused",180,runner=runner)
            runner.assert_not_called()
            enabled=CrossBenchmarkQueue(p,execution_enabled=True)
            with self.assertRaises(DataValidationError):enabled.request_run(job,{**request,"confirmed":False})
            with self.assertRaises(DataValidationError):enabled.request_run(job,{**request,"config_sha256":"f"*64})
            accepted=enabled.request_run(job,request)
            self.assertEqual(accepted["status"],"execution_requested")
            self.assertEqual(enabled.request_run(job,request),accepted)
            self.assertTrue(accepted["run_request_sha256"])
            self.assertFalse((q.root/job/"contract.json").exists())
            result=run_slice(q,job,home/"unused",180,runner=runner)
            self.assertEqual(result["status"],"execution_requested")
            argv=runner.call_args.args[0]
            self.assertIn("prepare",argv)
            self.assertIn("--confirm-market-benchmark",argv)
            self.assertIn(str(q.root/job/"policy.json"),argv)
            self.assertEqual(runner.call_args.kwargs["timeout"],195)
            self.assertEqual(p.read_bytes(),original)

    def test_dispatch_only_confirmed_and_latches_no_progress_failure(self):
        from unittest.mock import Mock
        from subprocess import CompletedProcess
        from scripts.run_j3_cross_benchmark_worker_d661 import run_next,run_slice
        with TemporaryDirectory() as tmp:
            home=Path(tmp);home.chmod(0o700)
            p=home/"strategy.json";shutil.copyfile(ROOT/"docs/examples/d453_public_paper_policy.example.json",p);p.chmod(0o600)
            original=p.read_bytes()
            config=json.loads((ROOT/"docs/examples/d660_cross_benchmark.json").read_bytes())
            config["strategies"]=["breakout"];config["indicator_matrix"]["profiles"]=[]
            research={**json.loads(original)["research"],"experimental_paper_relaxation":False}
            q=CrossBenchmarkQueue(p,execution_enabled=True)
            draft=q.save({"profile_revision":sha256(original).hexdigest(),"config":config,"research":research})
            job=draft["id"]
            request={"config_sha256":draft["config_sha256"],"profile_revision":draft["profile_revision"],"confirmed":True}
            runner=Mock(return_value=CompletedProcess([],0))
            self.assertEqual(run_next(q,home/"unused",180,runner=runner)["status"],"no_requested_work")
            runner.assert_not_called()
            q.request_run(job,request)
            run_next(q,home/"unused",180,runner=runner)
            runner.assert_called_once()
            self.assertEqual(q.status(job)["dispatch"],{"state":"no_progress","sequence":1})
            self.assertEqual(run_next(q,home/"unused",180,runner=runner)["status"],"no_requested_work")
            runner.assert_called_once()
            # A deliberate, separately inspected retry preserves the prior receipt.
            runner.return_value=CompletedProcess([],1)
            with self.assertRaises(DataValidationError):run_slice(q,job,home/"unused",180,runner=runner,journal=True)
            self.assertEqual(q.status(job)["dispatch"],{"state":"failed","sequence":2})
            self.assertEqual(len(list((q.root/job/"dispatch").glob("*.json"))),4)
            self.assertEqual(run_next(q,home/"unused",180,runner=runner)["status"],"no_requested_work")
            self.assertEqual(runner.call_count,2)
            self.assertEqual(p.read_bytes(),original)


class WorkerWindowTests(TestCase):
    def test_budget_uses_real_idle_timers_and_defers_on_ambiguity(self):
        from datetime import datetime,timezone
        from scripts.run_j3_cross_benchmark_worker_d661 import collection_budget
        now=datetime(2026,12,10,19,20,tzinfo=timezone.utc).timestamp()
        def read(*args):
            if args[0]=="list-units":return ""
            if args[1]=="--property=ActiveState":return "active" if args[-1].endswith(".timer") else "inactive"
            if args[-1]=="cia-collection-supervisor.timer":return "Thu 2026-12-10 19:27:00 UTC"
            return "Thu 2026-12-10 20:00:00 UTC"
        self.assertEqual(collection_budget(900,read=read,clock=lambda:now),360)
        self.assertEqual(collection_budget(900,read=read,clock=lambda:now+200),0)
        self.assertEqual(collection_budget(900,read=lambda *a:"running" if a[0]=="list-units" else read(*a),clock=lambda:now),0)
        self.assertEqual(collection_budget(900,read=lambda *a:"n/a" if a[1]=="--property=NextElapseUSecRealtime" else read(*a),clock=lambda:now),0)
        self.assertEqual(collection_budget(900,read=lambda *a:"active" if a[-1]=="cia-post-collection.service" else read(*a),clock=lambda:now),0)

    def test_known_stale_canary_does_not_block_offline_worker(self):
        from datetime import datetime,timezone
        from scripts.run_j3_cross_benchmark_worker_d661 import collection_budget
        now=datetime(2026,12,10,19,42,tzinfo=timezone.utc).timestamp()
        seen=[]
        def read(*a):
            if a[0]=="list-units":return ""
            if a[1]=="--property=ActiveState":
                return "active" if a[-1].endswith(".timer") else "failed" if a[-1]=="cia-j1-rest-hourly.service" else "inactive"
            if a[1]=="--property=Result":return "exit-code"
            if a[1]=="--property=ExecMainStatus":return "65"
            if a[1]=="--property=MainPID":return "0"
            return "Thu 2026-12-10 20:02:00 UTC"
        def proven(hour):
            seen.append(hour);return True
        self.assertEqual(collection_budget(900,read=read,clock=lambda:now,stale_proof=proven),900)
        self.assertEqual(seen,[int(now)//3600*3600000])
        self.assertEqual(collection_budget(900,read=read,clock=lambda:now,stale_proof=lambda _:False),0)
        self.assertEqual(collection_budget(900,read=lambda *a:"42" if a[1]=="--property=MainPID" else read(*a),clock=lambda:now,stale_proof=proven),0)
