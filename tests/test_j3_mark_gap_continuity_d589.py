"""D589: incomplete MARK observations are durable but never replay coverage."""
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from crypto_intelligence_agent.bybit_public_j1_transport import J1BybitCaptureError
from crypto_intelligence_agent.j3_derivatives_history_d536 import (
    collect_derivatives,read_derivatives_window,
)
from crypto_intelligence_agent.j3_local_supervisor_d558 import (
    Coverage,claim,initial_state,settle,decode_state,
)
from crypto_intelligence_agent.j3_mark_campaign_d547 import mark_counts,replay_readiness
from crypto_intelligence_agent.market_data import DataValidationError
from scripts import run_j3_local_supervisor_d558 as runner
from test_j3_acquisition_permit_d551 import (
    PLAN,PERMIT,LATE,END,DAY,HOUR_MS,client,mark_response,
)


@unittest.skipUnless(os.name=="posix","POSIX private mark archive")
class MarkGapContinuityTests(unittest.TestCase):
    def setUp(self):
        self.directory=TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.home=Path(self.directory.name)
        p=patch("crypto_intelligence_agent.j3_derivatives_history_d536.MIN_FREE_BYTES",0)
        p.start()
        self.addCleanup(p.stop)
        self.calls=[]
        self.first_raw=None
        self.args=dict(home=self.home,plan=PLAN,kind="mark-5m",days=365)

    def partial_first(self,url,limit):
        self.calls.append(url)
        raw=mark_response(url,limit)
        if len(self.calls)==1:
            obj=json.loads(raw)
            obj["result"]["list"].pop(500)
            raw=json.dumps(obj).encode()
            self.first_raw=raw
        return raw

    def collect(self,fetch=None,budget=2,**overrides):
        args=dict(**self.args,client=client(fetch or self.partial_first,True),
                  wall_ms=lambda:LATE,budget=budget,acquisition_permit=PERMIT,
                  stop_on_gap=True,quarantine_mark_gap=True)
        args.update(overrides)
        return collect_derivatives(**args)

    def offline(self):
        return collect_derivatives(**self.args,wall_ms=lambda:LATE)

    def test_partial_preserved_and_independent_pages_continue_without_retry(self):
        first=self.collect()
        self.assertEqual(first["public_gets"],2)
        self.assertEqual(first["saved_rows"],1000)
        self.assertEqual(first["expected_mark_rows"],8*288)
        self.assertEqual(first["missing_windows"],2)
        self.assertEqual(first["mark_gap_windows"],0)
        self.assertEqual(first["deferred_mark_windows"],1)
        self.assertEqual(first["deferred_mark_observed_rows"],999)
        self.assertEqual(first["deferred_mark_missing_rows"],1)
        path=next(self.home.glob("d589-gap-d536-*.json"))
        original=path.read_bytes()
        body=json.loads(original)["payload"]
        self.assertEqual(body["raw_sha256"],sha256(self.first_raw).hexdigest())
        self.assertEqual(len(body["rows"]),999)
        self.assertEqual(body["acquisition_permit"],PERMIT.envelope())
        second=self.collect()
        self.assertEqual(second["public_gets"],1)
        self.assertEqual(second["saved_rows"],1304)
        self.assertEqual(second["missing_windows"],1)
        self.assertEqual(len(set(self.calls)),3)
        self.assertEqual(path.read_bytes(),original)
        self.assertEqual(self.collect()["public_gets"],0)
        m=self.offline()
        self.assertEqual(mark_counts(m,PLAN.digest),(3,2,1,0,1304,2304,0))
        got=read_derivatives_window(self.home,PLAN,"mark-5m","BTCUSDT",END-8*DAY,END)
        self.assertFalse(got["query_coverage_complete"])
        self.assertEqual(len(got["rows"]),1304)
        trade=dict(dataset="trade-5m",requested_days=365,public_gets=0,
                   saved_candles=1,missing_candles=0,expected_candles=1)
        funding=dict(schema_version="d536-derivatives-coverage-v1",dataset="funding",
                     requested_days=365,plan_sha256=PLAN.digest,public_gets=0,
                     funding_calendar_verified=False,planned_windows=1,
                     query_complete_windows=1,status="query_coverage_complete")
        ready=replay_readiness(digest=PLAN.digest,trade=trade,mark=m,funding=funding)
        self.assertEqual(ready["status"],"incomplete")
        self.assertEqual(ready["deferred_mark_missing_rows"],1)
        with self.assertRaises(DataValidationError):
            mark_counts({**m,"deferred_mark_windows":2},PLAN.digest)

    def test_real_supervisor_collection_path_retains_progress_and_latches_at_end(self):
        slot=LATE//HOUR_MS*HOUR_MS+18*60000
        baseline=Coverage(1,1,0,2304)
        state=initial_state(PLAN.digest,PERMIT.digest,baseline,slot-1,0)
        pending=claim(state,slot)
        with patch.object(runner,"BoundedBybitPublicClient",
                          return_value=client(self.partial_first,True)), \
             patch.object(runner,"now_ms",return_value=slot), \
             patch.object(runner,"emit") as emit:
            after,outcome,gets,_=runner.collect_one(self.home,PLAN,PERMIT,pending,slot+600000)
        self.assertEqual((outcome,gets,after.mark_saved,after.mark_gaps),("ok",3,1304,0))
        self.assertTrue(any(c.kwargs.get("status")=="mark_gap_evidence_preserved"
                            for c in emit.call_args_list))
        result=settle(pending,after,slot+1000,outcome=outcome,gets=gets)
        self.assertEqual((result.mode,result.reason,result.dataset),("ready","batch_progress","mark-5m"))
        self.assertEqual(decode_state(result.encode()),result)
        second_slot=slot+HOUR_MS
        pending2=claim(result,second_slot)
        with patch.object(runner,"BoundedBybitPublicClient",
                          return_value=client(self.partial_first,True)), \
             patch.object(runner,"now_ms",return_value=second_slot), \
             patch.object(runner,"emit"):
            final,outcome,gets,_=runner.collect_one(self.home,PLAN,PERMIT,pending2,second_slot+600000)
        self.assertEqual(gets,0)
        stopped=settle(pending2,final,second_slot+1000,outcome=outcome,gets=gets)
        self.assertEqual((stopped.mode,stopped.reason),("halted","no_progress"))
        self.assertEqual(len(self.calls),3)

    def test_empty_page_is_deferred_and_rate_limit_stops_batch(self):
        def fetch(url,limit):
            self.calls.append(url)
            if len(self.calls)==1:
                obj=json.loads(mark_response(url,limit))
                obj["result"]["list"]=[]
                return json.dumps(obj).encode()
            if len(self.calls)==3:
                return b'{"retCode":10006,"retMsg":"Too many visits!"}'
            return mark_response(url,limit)
        with self.assertRaises(J1BybitCaptureError):
            self.collect(fetch,budget=5)
        self.assertEqual(len(self.calls),3)
        m=self.offline()
        self.assertEqual((m["saved_rows"],m["deferred_mark_windows"],
                          m["deferred_mark_observed_rows"],m["deferred_mark_missing_rows"]),
                         (1000,1,0,1000))
        self.assertEqual(m["public_gets"],0)

    def test_invalid_scope_malformed_and_corrupt_archive_remain_fail_closed(self):
        bad=client(self.partial_first,True)
        with self.assertRaises(DataValidationError):
            self.collect(client=bad,acquisition_permit=None)
        self.assertEqual(bad.requests_attempted,0)
        def duplicate(url,limit):
            obj=json.loads(mark_response(url,limit))
            obj["result"]["list"][1]=obj["result"]["list"][0]
            return json.dumps(obj).encode()
        with self.assertRaises(DataValidationError):
            self.collect(duplicate)
        self.assertEqual(list(self.home.glob("*.json")),[])
        self.collect()
        path=next(self.home.glob("d589-gap-d536-*.json"))
        original=path.read_bytes()
        path.write_bytes(original.replace(b'"raw_sha256":',b'"wrong_sha256":'))
        with self.assertRaises(DataValidationError):
            self.offline()
        path.write_bytes(original)
        canonical=self.home/path.name.removeprefix("d589-gap-")
        canonical.write_bytes(original)
        canonical.chmod(0o600)
        with self.assertRaises(DataValidationError):
            self.offline()


if __name__=="__main__":
    unittest.main()
