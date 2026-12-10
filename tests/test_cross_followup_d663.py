"""Synthetic followup continuation: no new entry, no invented fill."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from crypto_intelligence_agent.j3_cross_margin_d660 import CrossAccount
from crypto_intelligence_agent.market_data import DataValidationError
from scripts import run_j3_cross_followup_d663 as f
from test_j3_cross_margin_d660 import T,A,B,bar,terms,signal,FIVE_MS

class Source:
    def __init__(self,frames,signals=None):self.frames=frames;self.ss=signals or {}
    def signals(self,strategy):return self.ss
    def bars(self,at,symbols):return {s:self.frames.get(at,{}).get(s) for s in symbols if s in self.frames.get(at,{})}

@skipUnless(os.name=="posix" and os.geteuid()!=0,"owner fixture")
class Followup(TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.root.chmod(0o700)
        old=os.umask(0o077);self.addCleanup(os.umask,old)
        self.terms=terms()
        a=CrossAccount(self.terms,stop_bps=300,order="adverse_first",start=T)
        a.advance(T,{A:bar(T)},[signal(A)])
        self.assertEqual(len(a.positions),1)
        a.finish(T+FIVE_MS)
        self.parent=f.Parent(a.state(),tuple(a.closed),"a"*64,"b"*64,
            {"contract_sha256":"c"*64,"stage_sha256":"d"*64,"strategy":"sample","stop_bps":300,"order":"adverse_first"},T+FIVE_MS)
        self.contract=f.source_identity(self.parent,end=T+4*FIVE_MS,source_plan_sha="e"*64,code_sha="f"*40)
        self.ch=f.digest(self.contract);self.mh="1"*64
    def run_it(self,source,clock=lambda:0):
        return f.run_segment(self.root,source,self.terms,self.parent,self.contract,self.ch,self.mh,deadline=10,clock=clock)
    def test_continuation_ignores_new_signals_and_closes_existing(self):
        at=T+FIVE_MS
        source=Source({at:{A:bar(at,hi="111",cl="110"),B:bar(at)}},{at:[signal(B)]})
        result=self.run_it(source)
        self.assertEqual(result["new_entries"],0)
        self.assertEqual(result["open"],0)
        self.assertEqual(result["processed_until_ms"],T+2*FIVE_MS)
        d,h=f.read(self.root/"summary.json")
        self.assertEqual(d["original_admitted"],1)
        self.assertEqual(d["summary"]["counts"]["admitted"],1)
        self.assertEqual(d["followup_end_reason"],"all_original_cycles_closed")
        self.assertEqual(self.run_it(source),result)
        self.assertEqual(self.parent.state["status"],"data_end")
    def test_checkpoint_resume_and_gap(self):
        at=T+FIVE_MS
        source=Source({at:{A:bar(at)}})
        ticks=iter((0,11))
        first=self.run_it(source,clock=lambda:next(ticks))
        self.assertEqual(first["status"],"checkpoint")
        self.assertEqual(first["processed_until_ms"],T+2*FIVE_MS)
        second=self.run_it(source)
        self.assertEqual(second["status"],"unresolved_data_gap")
        self.assertEqual(second["open"],1)
        d,_=f.read(self.root/"summary.json")
        self.assertEqual(d["summary"]["counts"]["admitted"],1)
        self.assertEqual(d["summary"]["closed"],0)
    def test_wrong_parent_refused(self):
        with self.assertRaises(DataValidationError):
            f.load_segment(self.root,self.terms,self.parent,{**self.contract,"parent_summary_sha256":"0"*64},self.ch,self.mh)

    def test_recovery_can_reinforce_existing_cycle_but_never_new_one(self):
        from test_j3_cross_recovery_d661 import account,tick
        a=account()
        tick(a,side="LONG");tick(a,"80")
        end=a.next_at;a.finish(end)
        parent=f.Parent(a.state(),tuple(a.closed),"a"*64,"b"*64,
            {"contract_sha256":"c"*64,"stage_sha256":"d"*64,"strategy":"sample","stop_bps":None,"order":"adverse_first"},end)
        c=f.source_identity(parent,end=end+3*FIVE_MS,source_plan_sha="e"*64,code_sha="f"*40)
        src=Source({end:{A:bar(end,op="80",hi="80",lo="80",cl="80")},
                    end+FIVE_MS:{A:bar(end+FIVE_MS,op="80",hi="85",lo="80",cl="85")}},
                    {end:[signal(A),signal(B)]})
        result=f.run_segment(self.root,src,a.terms,parent,c,f.digest(c),self.mh,deadline=10,clock=lambda:0)
        self.assertEqual(result["open"],0)
        report,_=f.read(self.root/"summary.json")
        self.assertEqual(report["summary"]["recovery_reinforced"],1)
        self.assertEqual(report["summary"]["recovery_zero"],1)
        self.assertEqual(report["summary"]["counts"]["admitted"],1)
        self.assertEqual(report["new_entries"],0)

    def test_original_report_stays_immutable_and_projection_reads_extension(self):
        from types import SimpleNamespace
        from scripts.run_j3_cross_benchmark_d660 import run_scenario,scenario_name
        from crypto_intelligence_agent.j3_cross_followup_projection_d663 import project_followup
        job=self.root/"job";job.mkdir(mode=0o700)
        sc=job/"scenarios";sc.mkdir(mode=0o700)
        scenario=sc/scenario_name("sample",300,"adverse_first");scenario.mkdir(mode=0o700)
        src=Source({T:{A:bar(T)}},{T:[signal(A)]})
        result=run_scenario(scenario,src,self.terms,contract_sha="c"*64,stage_sha="d"*64,
            strategy="sample",stop=300,order="adverse_first",start=T,end=T+FIVE_MS,deadline=10,clock=lambda:0)
        base,base_sha=f.read(scenario/"summary.json")
        original=(scenario/"summary.json").read_bytes()
        _,parent=f.base_parent(job,SimpleNamespace(terms=self.terms),{"start_ms":T,"end_ms":T+FIVE_MS},
            "c"*64,"d"*64,"sample",300,"adverse_first")
        extensions=scenario/"followups";extensions.mkdir(mode=0o700)
        end=T+4*FIVE_MS
        target=extensions/f"until-{end:013d}";target.mkdir(mode=0o700)
        c=f.source_identity(parent,end=end,source_plan_sha="e"*64,code_sha="f"*40)
        ch=f.publish(target/"contract.json",c)
        mh=f.publish(target/"observations.json",{"schema":f.OBSERVATIONS,"contract_sha256":ch,
                     "source_plan_sha256":"e"*64,"symbols":{}})
        at=T+FIVE_MS
        f.run_segment(target,Source({at:{A:bar(at,hi="111",cl="110")}}),self.terms,parent,c,ch,mh,
                      deadline=10,clock=lambda:0)
        projected=project_followup(scenario,base,base_sha)
        self.assertEqual(projected["status"],"resolved")
        self.assertEqual(projected["latest"]["open"],0)
        self.assertEqual(projected["latest"]["new_entries"],0)
        self.assertEqual((scenario/"summary.json").read_bytes(),original)
