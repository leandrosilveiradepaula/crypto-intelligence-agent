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
