"""Synthetic fixture only: global replay, durable time checkpoints and config."""
from decimal import Decimal as D
import json,os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import patch
from scripts import run_j3_cross_benchmark_d660 as job
from crypto_intelligence_agent.j3_cross_margin_d660 import CrossAccount
from test_j3_cross_margin_d660 import T,A,B,bar,terms,signal,FIVE_MS

class FakeSource:
    def __init__(self):
        self.frames={
            T:{A:bar(T),B:bar(T)},
            T+FIVE_MS:{A:bar(T+FIVE_MS,lo="96",cl="97"),B:bar(T+FIVE_MS,hi="111",cl="110")},
            T+2*FIVE_MS:{B:bar(T+2*FIVE_MS,op="110",hi="110.1",lo="109",cl="110")}}
        self.ss={T:[signal(A),signal(B)],T+2*FIVE_MS:[signal(B)]}
    def signals(self,strategy):return self.ss
    def bars(self,at,symbols):return {s:self.frames[at][s] for s in symbols if s in self.frames[at]}

@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"private nonroot fixture")
class Pipeline(TestCase):
    def test_sqlite_and_resume_no_duplicate_trades(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp);root.chmod(0o700)
            stage=root/"BTCUSDT.sqlite"
            old=os.umask(0o077)
            try:
                m=job.write_observations(stage,{"symbol":A,"contract_sha256":"c"*64},[bar(T),bar(T+FIVE_MS)],
                    [("sample",T,"LONG","lateral")])
                self.assertEqual(m["bars"],2)
                self.assertEqual(m["signals"],1)
                self.assertEqual(job.validate_stage(stage,"c"*64,A),m)
                from contextlib import ExitStack
                with ExitStack() as stack:
                    src=job.Source(root,{"symbols":{A:m}},stack)
                    self.assertEqual(src.signals("sample")[T],[signal(A)])
                    self.assertEqual(src.bars(T,{A})[A],bar(T))
                path=root/"scenario";path.mkdir(mode=0o700)
                kwargs={"contract_sha":"c"*64,"stage_sha":"d"*64,"strategy":"sample","stop":300,
                        "order":"adverse_first","start":T,"end":T+3*FIVE_MS,"deadline":10}
                source=FakeSource()
                ticks=iter((0,11))
                first=job.run_scenario(path,source,terms(),clock=lambda:next(ticks),**kwargs)
                self.assertEqual(first["status"],"checkpoint")
                self.assertEqual(first["processed_until_ms"],T+FIVE_MS)
                second=job.run_scenario(path,source,terms(),clock=lambda:0,**kwargs)
                self.assertEqual(second["status"],"data_end")
                a,seq,sha,ident=job.load_checkpoint(path,terms(),**{k:v for k,v in kwargs.items() if k!="deadline"})
                r=a.report();self.assertEqual(r["closed"],2);self.assertEqual(r["open"],1)
                self.assertEqual(r["closed_net_quote"],D(".9375"))
                self.assertEqual(r["counts"]["admitted"],3)
                again=job.run_scenario(path,source,terms(),clock=lambda:0,**kwargs)
                self.assertEqual(again,second)
                self.assertEqual(len(list(path.glob("checkpoint-*.json"))),seq)
            finally:os.umask(old)

class Guard(TestCase):
    def test_no_market_work_without_explicit_flag(self):
        p=Path(__file__).resolve().parents[1]/"docs/examples/d660_cross_benchmark.json"
        from crypto_intelligence_agent.market_data import DataValidationError
        with patch.object(job,"load_plan") as load,patch.object(job,"prepare_symbol") as prepare:
            with self.assertRaises(DataValidationError):job.main(["prepare","--config",str(p)])
            load.assert_not_called();prepare.assert_not_called()
