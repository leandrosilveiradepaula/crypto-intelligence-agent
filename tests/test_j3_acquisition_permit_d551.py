"""D551 regressions: annual continuation, immutable history, fail-closed scope."""
from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from crypto_intelligence_agent.bybit_public_j1_transport import (
    BoundedBybitPublicClient,J1BybitCaptureError,
)
from crypto_intelligence_agent.j3_long_history_d528 import (
    HistoryPlan,DAY,HOUR_MS,PLAN_FILE,canonical,collect_batch,read_window,
)
from crypto_intelligence_agent.j3_exact_history_d543 import collect_exact_batch
from crypto_intelligence_agent.j3_derivatives_history_d536 import (
    SCHEMA,collect_derivatives,read_derivatives_window,trade_coverage,
)
from crypto_intelligence_agent.j3_acquisition_permit_d551 import (
    AcquisitionPermit,PERMIT_FILE,ORIGINAL_AGE_MS,MAX_ACQUISITION_AGE_MS,
    acquisition_deadline,decode_permit,load_optional_permit,publish_permit_once,
    permit_for_campaign,
)
from crypto_intelligence_agent.market_data import DataValidationError
from test_j3_long_history_d528 import fake as trade_response
from test_j3_derivatives_history_d536 import fake as mark_response

END=20700*DAY
PLAN=HistoryPlan(END,END+HOUR_MS,"a"*64,(("BTCUSDT",END-8*DAY),),
                 "injected_offline_protocol_replay")
FRESH=PLAN.observed_at_ms+1000
LATE=PLAN.observed_at_ms+31*DAY
PERMIT=AcquisitionPermit(PLAN.digest,FRESH,PLAN.observed_at_ms+MAX_ACQUISITION_AGE_MS)


def client(transport,mark=False,spacing=10):
    return BoundedBybitPublicClient(transport=transport,min_interval_seconds=spacing,
        allow_long_history_research=not mark,allow_derivatives_history_research=mark)


class PermitScopeTests(unittest.TestCase):
    def test_canonical_and_unchanged_plan(self):
        self.assertEqual(decode_permit(PERMIT.encode(),PLAN),PERMIT)
        self.assertEqual(PLAN.digest,PERMIT.plan_sha256)
        self.assertEqual(acquisition_deadline(PLAN,None,dataset="trade-5m",days=365,
            now_ms=LATE,max_gets=50,min_interval_seconds=10),PLAN.observed_at_ms+ORIGINAL_AGE_MS)
        for p in (replace(PERMIT,plan_sha256="b"*64),
                  replace(PERMIT,deadline_ms=PLAN.observed_at_ms+366*DAY),
                  replace(PERMIT,deadline_ms=PLAN.observed_at_ms+30*DAY),
                  replace(PERMIT,created_ms=PERMIT.deadline_ms)):
            with self.assertRaises(DataValidationError):
                decode_permit(p.encode(),PLAN)
        with self.assertRaises(DataValidationError):
            decode_permit(PERMIT.encode()+b"\n",PLAN)

    def test_expiry_scope_and_pacing(self):
        valid=dict(dataset="trade-5m",days=365,now_ms=LATE,max_gets=50,
                   min_interval_seconds=10)
        self.assertEqual(acquisition_deadline(PLAN,PERMIT,**valid),PERMIT.deadline_ms)
        for change in ({"dataset":"trade-1h"},{"dataset":"funding"},{"days":730},
                       {"max_gets":51},{"min_interval_seconds":9},
                       {"now_ms":PERMIT.deadline_ms},{"now_ms":PERMIT.created_ms-1}):
            with self.assertRaises(DataValidationError):
                acquisition_deadline(PLAN,PERMIT,**{**valid,**change})

    @unittest.skipUnless(os.name=="posix","POSIX private permit")
    def test_permit_once_and_expired_read(self):
        with TemporaryDirectory() as tmp:
            home=Path(tmp)
            self.assertIsNone(load_optional_permit(home,PLAN))
            publish_permit_once(home,PLAN,PERMIT)
            raw=(home/PERMIT_FILE).read_bytes()
            self.assertEqual(load_optional_permit(home,PLAN),PERMIT)
            self.assertEqual(permit_for_campaign(home,PLAN,dataset="mark-5m",days=365,now_ms=LATE),PERMIT)
            self.assertIsNone(permit_for_campaign(home,PLAN,dataset="trade-5m",days=730,now_ms=LATE))
            with self.assertRaises(FileExistsError):
                publish_permit_once(home,PLAN,replace(PERMIT,deadline_ms=PERMIT.deadline_ms-1))
            self.assertEqual((home/PERMIT_FILE).read_bytes(),raw)
            with self.assertRaises(DataValidationError):
                permit_for_campaign(home,PLAN,dataset="trade-5m",days=365,now_ms=PERMIT.deadline_ms)
            self.assertEqual(load_optional_permit(home,PLAN),PERMIT)


class AnnualContinuationTests(unittest.TestCase):
    @patch("crypto_intelligence_agent.j3_long_history_d528.MIN_FREE_BYTES",0)
    @patch("crypto_intelligence_agent.j3_exact_history_d543.MIN_FREE_BYTES",0)
    def test_resume_trade_without_refetching_or_new_plan(self):
        with TemporaryDirectory() as tmp:
            home=Path(tmp)
            (home/PLAN_FILE).write_bytes(PLAN.encode())
            seen=[]
            def fetch(url,limit):
                seen.append(url)
                return trade_response(url,limit)
            args=dict(home=home,plan=PLAN,days=365,interval="5m")
            first=collect_exact_batch(**args,client=client(fetch),wall_ms=lambda:FRESH,max_gets=1)
            self.assertEqual(first["saved_candles"],1000)
            previous=tuple(seen)
            expired=client(fetch)
            with self.assertRaises(DataValidationError):
                collect_exact_batch(**args,client=expired,wall_ms=lambda:LATE,max_gets=5)
            self.assertEqual(expired.requests_attempted,0)
            resumed=collect_exact_batch(**args,client=client(fetch),wall_ms=lambda:LATE,
                                         max_gets=5,acquisition_permit=PERMIT)
            self.assertEqual(resumed["saved_candles"],8*288)
            self.assertEqual(resumed["new_candles_committed"],8*288-1000)
            self.assertEqual(resumed["acquisition_permit_sha256"],PERMIT.digest)
            self.assertEqual(resumed["plan_sha256"],PLAN.digest)
            self.assertFalse(resumed["metadata_current_verified"])
            self.assertEqual(seen.count(previous[0]),1)
            self.assertEqual((home/PLAN_FILE).read_bytes(),PLAN.encode())
            self.assertEqual(trade_coverage(home,PLAN,365,"5m")["missing_candles"],0)
            self.assertEqual(len(read_window(home,PLAN,"BTCUSDT","5m",END-8*DAY,END)),8*288)
            c=client(fetch)
            with self.assertRaises(DataValidationError):
                collect_batch(**args,client=c,wall_ms=lambda:LATE,max_gets=1)
            self.assertEqual(c.requests_attempted,0)

    @patch("crypto_intelligence_agent.j3_long_history_d528.MIN_FREE_BYTES",0)
    @patch("crypto_intelligence_agent.j3_exact_history_d543.MIN_FREE_BYTES",0)
    def test_expired_or_rate_limited_trade_does_not_retry(self):
        with TemporaryDirectory() as tmp:
            home=Path(tmp)
            c=client(trade_response)
            with self.assertRaises(DataValidationError):
                collect_exact_batch(home=home,plan=PLAN,days=365,interval="5m",
                    client=c,wall_ms=lambda:PERMIT.deadline_ms,max_gets=2,acquisition_permit=PERMIT)
            self.assertEqual(c.requests_attempted,0)
            calls=[]
            def limited(url,limit):
                calls.append(url)
                if len(calls)>1:
                    return json.dumps({"retCode":10006,"retMsg":"Too many visits!"}).encode()
                return trade_response(url,limit)
            with self.assertRaises(J1BybitCaptureError):
                collect_exact_batch(home=home,plan=PLAN,days=365,interval="5m",
                    client=client(limited),wall_ms=lambda:LATE,max_gets=5,acquisition_permit=PERMIT)
            self.assertEqual(len(calls),2)
            self.assertEqual(trade_coverage(home,PLAN,365,"5m")["saved_candles"],1000)

    @unittest.skipUnless(os.name=="posix","POSIX private mark pages")
    @patch("crypto_intelligence_agent.j3_derivatives_history_d536.MIN_FREE_BYTES",0)
    def test_legacy_mark_and_late_page_readable_after_expiry(self):
        with TemporaryDirectory() as tmp:
            home=Path(tmp)
            calls=[]
            def fetch(url,limit):
                calls.append(url)
                return mark_response(url,limit)
            args=dict(home=home,plan=PLAN,days=365,kind="mark-5m")
            first=collect_derivatives(**args,client=client(fetch,True),wall_ms=lambda:FRESH,budget=1)
            self.assertEqual(first["saved_rows"],1000)
            old=next(home.glob("d536-*.json"))
            original=old.read_bytes()
            self.assertEqual(json.loads(original)["schema"],SCHEMA)
            bad=client(fetch,True)
            with self.assertRaises(DataValidationError):
                collect_derivatives(**args,client=bad,wall_ms=lambda:LATE,budget=5)
            self.assertEqual(bad.requests_attempted,0)
            resumed=collect_derivatives(**args,client=client(fetch,True),wall_ms=lambda:LATE,
                                        budget=5,acquisition_permit=PERMIT)
            self.assertEqual(resumed["saved_rows"],8*288)
            self.assertEqual(resumed["public_gets"],2)
            self.assertEqual(old.read_bytes(),original)
            self.assertEqual(len(set(calls)),3)
            late=next(p for p in home.glob("d536-*.json") if p!=old)
            env=json.loads(late.read_bytes())
            self.assertEqual(env["schema"],"d551-derivatives-history-page-v2")
            self.assertEqual(env["payload"]["acquisition_permit"],PERMIT.envelope())
            coverage=collect_derivatives(**args,wall_ms=lambda:PERMIT.deadline_ms+DAY)
            self.assertEqual(coverage["saved_rows"],8*288)
            self.assertEqual(coverage["public_gets"],0)
            got=read_derivatives_window(home,PLAN,"mark-5m","BTCUSDT",END-8*DAY,END)
            self.assertTrue(got["query_coverage_complete"])
            self.assertEqual(len(got["rows"]),8*288)
            env["payload"]["received_ms"]=PERMIT.deadline_ms
            env["sha256"]=sha256(canonical(env["payload"])).hexdigest()
            late.write_bytes(canonical(env))
            with self.assertRaises(DataValidationError):
                collect_derivatives(**args,wall_ms=lambda:PERMIT.deadline_ms+DAY)

    def test_permit_does_not_open_other_collection(self):
        with TemporaryDirectory() as tmp:
            home=Path(tmp)
            for kind,days in (("funding",365),("mark-1h",365),("mark-5m",730)):
                c=client(mark_response,True)
                with self.assertRaises(DataValidationError):
                    collect_derivatives(home=home,plan=PLAN,days=days,kind=kind,
                        client=c,wall_ms=lambda:LATE,budget=1,acquisition_permit=PERMIT)
                self.assertEqual(c.requests_attempted,0)


if __name__=="__main__":
    unittest.main()
