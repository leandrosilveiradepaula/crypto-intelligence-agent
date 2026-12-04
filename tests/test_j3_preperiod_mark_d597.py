"""D597: calendar-scoped mark completeness, preserving original pages."""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import unittest

from crypto_intelligence_agent import j3_derivatives_history_d536 as d
from crypto_intelligence_agent import j3_reviewed_development_gaps_d595 as readiness
from scripts.run_j3_post_collection_d560 import acquisition_eligible
from crypto_intelligence_agent.market_data import DataValidationError
from test_j3_reviewed_development_gaps_d595 import inputs,MOD
from test_j3_mark_campaign_d547 import mark

DT=300000
START=1764028800000
PLAN=SimpleNamespace(cutoff_ms=START+365*d.DAY,digest="a"*64,
                     source_mode="public_rest_observed_unverified",
                     members=(("MONUSDT",START-2*DT),),encode=lambda:b"fixture")
BASE=Path("/fixture")
A=START-2*DT
B=START+3*DT
ROWS=[[t,"1","1","1","1"] for t in range(A+DT,B,DT)]
GAP=BASE/("d589-gap-"+d._page_name(PLAN,"mark-5m","MONUSDT",A,B))


class PreperiodTests(unittest.TestCase):
    def setUp(self):
        for target,value in (("decode_plan",PLAN),("jobs",[("MONUSDT",A,B)]),
                             ("_read_owner_bytes",b"observed"),("_read_saved_page",ROWS)):
            p=patch.object(d,target,return_value=value)
            setattr(self,target,p.start());self.addCleanup(p.stop)
        p=patch.object(Path,"exists",lambda p:p==GAP)
        p.start();self.addCleanup(p.stop)
        p=patch.object(Path,"is_symlink",return_value=False)
        p.start();self.addCleanup(p.stop)
        p=patch.object(Path,"glob",return_value=[GAP])
        p.start();self.addCleanup(p.stop)

    def test_annual_read_only_reuses_actual_rows(self):
        proof=d.verified_preperiod_mark_gaps(BASE,PLAN)
        self.assertEqual((proof["deferred_pages"],proof["observed_rows"],proof["missing_rows"]),(1,4,1))
        self.assertEqual(proof["pages"][0]["missing_ranges_ms"],[[A,A+DT]])
        self.assertFalse(proof["canonical_mark_coverage_complete"])
        self.assertFalse(proof["synthetic_candles"])
        old=d.read_derivatives_window(BASE,PLAN,"mark-5m","MONUSDT",START,B)
        self.assertFalse(old["query_coverage_complete"])
        self.assertEqual(old["rows"],())
        new=d.read_derivatives_window(BASE,PLAN,"mark-5m","MONUSDT",START,B,
                                      review_preperiod_mark=True)
        self.assertTrue(new["query_coverage_complete"])
        self.assertEqual(new["rows"],tuple(tuple(x) for x in ROWS[1:]))
        with self.assertRaises(DataValidationError):
            d.read_derivatives_window(BASE,PLAN,"mark-5m","MONUSDT",A,B,
                                      review_preperiod_mark=True)

    def test_missing_annual_mark_stays_blocked(self):
        self._read_saved_page.return_value=ROWS[:-1]
        self.assertIsNone(d.verified_preperiod_mark_gaps(BASE,PLAN))
        new=d.read_derivatives_window(BASE,PLAN,"mark-5m","MONUSDT",START,B,
                                      review_preperiod_mark=True)
        self.assertFalse(new["query_coverage_complete"])
        self.assertEqual(new["rows"],())

    def test_in_year_prefix_requires_review_and_precedes_first_hour(self):
        a=START+DT
        b=START+15*DT
        plan=SimpleNamespace(cutoff_ms=PLAN.cutoff_ms,digest="b"*64,
             source_mode=PLAN.source_mode,members=(("LITUSDT",a-1),),
             encode=lambda:b"fixture")
        gap=BASE/("d589-gap-"+d._page_name(plan,"mark-5m","LITUSDT",a,b))
        rows=[[i,"1","1","1","1"] for i in range(a+3*DT,b,DT)]
        self.decode_plan.return_value=plan
        self.jobs.return_value=[("LITUSDT",a,b)]
        self._read_saved_page.return_value=rows
        with patch.object(Path,"exists",lambda path:path==gap), \
             patch.object(Path,"glob",return_value=[gap]), \
             patch(MOD+".evidence_applies",return_value=True) as applies, \
             patch(MOD+".verified_development_gaps",return_value={"evidence_sha256":"c"*64}), \
             patch(MOD+".read_evidence",return_value=({"ranges":[
                {"symbol":"LITUSDT","start_ms":a,"end_ms":a+3*DT}]},"c"*64)) as evidence:
            proof=d.verified_preperiod_mark_gaps(BASE,plan)
            self.assertEqual(proof["missing_inside_annual_rows"],3)
            self.assertFalse(proof["all_missing_outside_annual"])
            self.assertTrue(proof["all_missing_before_required_replay_start"])
            start=START+12*DT
            self.assertEqual(proof["pages"][0]["required_replay_start_ms"],start)
            read=d.read_derivatives_window(BASE,plan,"mark-5m","LITUSDT",start,b,
                                           review_preperiod_mark=True)
            self.assertTrue(read["query_coverage_complete"])
            self.assertEqual(tuple(x[0] for x in read["rows"]),tuple(range(start,b,DT)))
            with self.assertRaises(DataValidationError):
                d.read_derivatives_window(BASE,plan,"mark-5m","LITUSDT",a,b,
                                           review_preperiod_mark=True)
            applies.return_value=False
            self.assertIsNone(d.verified_preperiod_mark_gaps(BASE,plan))
            applies.return_value=True
            evidence.return_value=({"ranges":[{"symbol":"MONUSDT","start_ms":a,
                                                  "end_ms":b}]},"c"*64)
            self.assertIsNone(d.verified_preperiod_mark_gaps(BASE,plan))
            evidence.return_value=({"ranges":[{"symbol":"LITUSDT","start_ms":a,
                                                  "end_ms":b}]},"c"*64)
            self._read_saved_page.return_value=[row for row in rows if row[0]!=start]
            self.assertIsNone(d.verified_preperiod_mark_gaps(BASE,plan))

    def test_preflight_requires_all_other_pages_and_funding(self):
        e,plan,ledger=inputs()
        trade=dict(dataset="trade-5m",requested_days=365,public_gets=0,
                   saved_candles=e["trade_saved"],expected_candles=e["trade_expected"],
                   missing_candles=92)
        m={**mark(2,1,0,200),"plan_sha256":plan.digest,
           "deferred_mark_windows":1,"deferred_mark_observed_rows":99,
           "deferred_mark_missing_rows":1}
        f=dict(schema_version="d536-derivatives-coverage-v1",dataset="funding",
               requested_days=365,plan_sha256=plan.digest,public_gets=0,
               funding_calendar_verified=False,planned_windows=2,
               query_complete_windows=2,status="query_coverage_complete")
        proof={"deferred_pages":1,"observed_rows":99,"missing_rows":1}
        with patch(MOD+".verified_development_gaps",return_value={"trade_saved":e["trade_saved"],
                "trade_expected":e["trade_expected"],"reviewed_development_missing_rows":92}), \
             patch.object(d,"verified_preperiod_mark_gaps",return_value=proof) as check:
            result=readiness.reviewed_readiness(home=BASE,plan=plan,trade=trade,mark=m,funding=f)
            self.assertEqual(result["status"],readiness.READY)
            self.assertEqual(result["mark_saved"],200)
            self.assertEqual(result["reviewed_preperiod_mark_evidence"],proof)
            result=readiness.reviewed_readiness(home=BASE,plan=plan,trade=trade,mark=m,
                       funding={**f,"query_complete_windows":1,"status":"query_coverage_partial"})
            self.assertEqual(result["status"],"incomplete")
            check.return_value=None
            self.assertEqual(readiness.reviewed_readiness(home=BASE,plan=plan,trade=trade,
                             mark=m,funding=f)["status"],"incomplete")
            check.return_value={**proof,"missing_rows":2}
            with self.assertRaises(DataValidationError):
                readiness.reviewed_readiness(home=BASE,plan=plan,trade=trade,mark=m,funding=f)

    def test_only_specific_no_progress_terminal_can_be_reviewed(self):
        state=SimpleNamespace(mode="halted",reason="no_progress",dataset="trade-5m",
            block_rest=False,coverage=SimpleNamespace(mark_gaps=0,mark_saved=100,mark_expected=200))
        io=SimpleNamespace(reviewed_history_ready=lambda s,*,allow_preperiod:allow_preperiod)
        self.assertTrue(acquisition_eligible(io,state))
        for reason in ("rate_limit_no_progress","unclassified_failure","coverage_changed"):
            state.reason=reason
            self.assertFalse(acquisition_eligible(io,state))
        state.reason="no_progress";state.block_rest=True
        self.assertFalse(acquisition_eligible(io,state))


if __name__=="__main__":
    unittest.main()
