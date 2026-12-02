"""D587 partial response and durable gap policy regressions."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json, os, unittest
from urllib.parse import parse_qs,urlsplit

from crypto_intelligence_agent.bybit_linear_candle_research import stage_bybit_linear_kline
from crypto_intelligence_agent.bybit_public_j1_transport import BoundedBybitPublicClient
from crypto_intelligence_agent.j3_exact_history_d543 import collect_exact_batch
from crypto_intelligence_agent.j3_gap_quarantine_d587 import TradeGapLedger, partial_page
from crypto_intelligence_agent.j3_local_supervisor_d558 import Coverage, claim, halt, initial_state, HOUR_MS
from crypto_intelligence_agent.market_data import DataGapError, DataValidationError
from scripts.recover_j3_collection_gap_d587_once import reviewed_ready
from test_j3_long_history_d528 import END,NOW,PLAN,fake

DT=300000
A=END-4*DT


def bar(t):
    return [str(t),"100","102","98","101","1","100"]


def kwargs():
    return dict(symbol="BTCUSDT",quote_currency="USDT",contract_type="LinearPerpetual",
        contract_status="Trading",contract_observed_at_ms=NOW,observed_at_ms=NOW+1000,
        max_contract_age_ms=10000,interval="5m",start_open_ms=A,end_open_ms=END)


def body(rows):
    return {"retCode":0,"result":{"category":"linear","symbol":"BTCUSDT","list":rows}}


class PartialPageTests(unittest.TestCase):
    def test_interior_and_prefix_missing_preserve_runs(self):
        p=body([bar(A+3*DT),bar(A+DT)])
        with self.assertRaises(DataGapError):
            stage_bybit_linear_kline(p,**kwargs())
        runs,holes,digest=partial_page(p,**kwargs())
        self.assertEqual([[c.open_time_ms for c in x] for x in runs],[[A+DT],[A+3*DT]])
        self.assertEqual(holes,((A,A+DT),(A+2*DT,A+3*DT)))
        self.assertEqual(len(digest),64)

    def test_empty_response_is_a_hole_not_a_candle(self):
        runs,holes,_=partial_page(body([]),**kwargs())
        self.assertEqual(runs,())
        self.assertEqual(holes,((A,END),))

    def test_malformed_extra_duplicate_or_outside_do_not_salvage(self):
        bad=bar(A);bad[2]="1"
        cases=[[bar(A),bar(A+DT)],[bar(A),bar(A)],[bar(END)],[bar(A+1)],[bad],
               [bar(A)]*5]
        for rows in cases:
            with self.subTest(rows=rows),self.assertRaises(DataValidationError):
                partial_page(body(rows),**kwargs())

    def test_recovery_requires_exact_review_and_progress(self):
        slot=NOW//HOUR_MS*HOUR_MS+18*60000
        base=initial_state("a"*64,"b"*64,Coverage(1000,100000,0,100000),slot-1,0)
        state=halt(claim(base,slot),slot+1000,"unclassified_failure")
        actual=replace(state.coverage,trade_saved=18000)
        args=dict(now=slot+1000+HOUR_MS,expected_state_sha256=sha256(state.encode()).hexdigest(),
                  expected_trade_rows=18000)
        ready=reviewed_ready(state,actual,**args)
        self.assertEqual(ready.coverage,actual)
        self.assertEqual(ready.last_slot_ms,state.last_slot_ms)
        self.assertEqual(ready.mode,"ready")
        self.assertFalse(ready.block_rest)
        for override in ({"now":slot+1000},{"expected_trade_rows":1000},
                         {"expected_state_sha256":"c"*64}):
            with self.subTest(override=override),self.assertRaises(DataValidationError):
                reviewed_ready(state,actual,**{**args,**override})


@unittest.skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class GapLedgerTests(unittest.TestCase):
    @patch("crypto_intelligence_agent.j3_long_history_d528.MIN_FREE_BYTES",0)
    @patch("crypto_intelligence_agent.j3_exact_history_d543.MIN_FREE_BYTES",0)
    def test_exact_collector_keeps_partial_rows_and_never_requeries_hole(self):
        # Narrow admitted launch within the original annual scope for fast fixture.
        p=replace(PLAN,members=(("BTCUSDT",END-4*DT),))
        with TemporaryDirectory() as tmp:
            home=Path(tmp)
            home.chmod(0o700)
            ledger=TradeGapLedger(home,p)
            calls=[]
            def transport(url,limit):
                q=parse_qs(urlsplit(url).query)
                start,end=int(q["start"][0]),int(q["end"][0])+1
                calls.append((start,end))
                raw=json.loads(fake(url,limit))
                raw["result"]["list"]=[row for row in raw["result"]["list"] if int(row[0])!=A+DT]
                return json.dumps(raw).encode()
            def run(ledger):
                return collect_exact_batch(home=home,plan=p,days=365,interval="5m",
                    client=BoundedBybitPublicClient(transport=transport,allow_long_history_research=True),
                    wall_ms=lambda:NOW,max_gets=10,gap_ledger=ledger)
            first=run(ledger)
            self.assertEqual(first["saved_candles"],3)
            self.assertEqual(first["expected_candles_after_launch"],4)
            self.assertEqual(first["status"],"coverage_partial")
            self.assertEqual(first["observed_deferred_rows_at_capture"],1)
            self.assertEqual(len(calls),1)
            second=run(TradeGapLedger(home,p))
            self.assertEqual(second["public_gets"],0)
            self.assertEqual(second["saved_candles"],3)
            self.assertEqual(len(calls),1)
