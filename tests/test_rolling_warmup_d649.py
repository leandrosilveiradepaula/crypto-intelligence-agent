"""D649 owner-local rolling warmup: real durable sources and causal gates."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
import json
import os
from unittest import TestCase, skipUnless
from unittest.mock import patch

from crypto_intelligence_agent import j2_local_warmup_d644 as w
from crypto_intelligence_agent.bybit_closed_stream_cache import SQLiteOfflineClosedStreamJournal
from crypto_intelligence_agent.j2_rest_n50_history_d461 import _canonical
from crypto_intelligence_agent.j2_rest_ws_causal_warmup_d462 import read_causal_rest_warmup_ws_cohort
from crypto_intelligence_agent.j2_observed_bybit_research import evaluate_observed_bybit_research
from crypto_intelligence_agent.j2_bybit_closed_research_bridge import BybitClosedResearchSeries
from crypto_intelligence_agent.market_data import DataGapError,DataValidationError
import test_local_warmup_d644 as fixture
from test_j2_j4_public_paper_cycle_d449 import SETTINGS

H=w.HOUR_MS


@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class RollingWarmupTests(TestCase):
    def setUp(self):
        fixture.CaptureTests.setUp(self)

    def capture(self,**kwargs):
        return fixture.CaptureTests.capture(self,**kwargs)

    def close_prior(self,prior,*,skip=(),late=()):
        scope=self.snapshot.scope
        path=self.home/("n50-d451-"+prior.scope_sha256[:18]+"-"+str(scope.observed_at_ms)+".sqlite")
        if path.exists():
            journal=SQLiteOfflineClosedStreamJournal(path)
        else:
            journal=SQLiteOfflineClosedStreamJournal.create(path)
        for symbol in prior.symbols:
            if symbol not in skip:
                journal.append(fixture.event(scope,symbol,prior.window_end_ms,
                    lag=4_000 if symbol in late else 1_000))
        return path

    def advance(self):
        self.end+=H;self.at+=H
        # A real D451 refresh keeps its pinned journal epoch when the scope
        # is unchanged. The raw warmup snapshot's ticker clock is refreshed.
        self.snapshot=replace(self.snapshot,ticker_received_ms=self.snapshot.ticker_received_ms+H)
        w.time.time_ns.return_value=self.at*1_000_000
        for sym,items in self.local.items():
            e=fixture.event(self.scope,sym,self.end-H)
            items[:]=items[1:]+[[e.payload,e.digest,items[0][2]]]

    def test_roll_reuses_complete_prior_rest_with_original_ws_receipt(self):
        old=self.capture()
        self.assertEqual(len(self.calls),10)
        source=self.close_prior(old)
        raw=source.read_bytes()
        companions=[w._present(p) for p in w._companions(source)]
        self.advance()
        rolled=self.capture(rolling_history=True)
        self.assertEqual(len(self.calls),10)
        self.assertEqual(rolled.rest_gets,0)
        self.assertEqual(set(rolled.rolled_symbols),set(old.symbols)-set(old.ws_symbols))
        self.assertTrue(rolled.snapshot_file.name.startswith("local-history-d649-"))
        self.assertFalse((self.home/w._name(old.scope_sha256,self.end,24)).exists())
        self.assertEqual(w.reopen(private_j2_directory=self.home,filename=rolled.snapshot_file.name),rolled)
        self.assertEqual(self.capture(rolling_history=True),rolled)
        self.assertEqual(source.read_bytes(),raw)
        self.assertEqual([w._present(p) for p in w._companions(source)],companions)
        self.assertFalse(list(self.home.glob("cia-d644-db-*")))
        for sym in rolled.rolled_symbols:
            self.assertEqual(dict(rolled.series)[sym][:-1],dict(old.series)[sym][1:])
            self.assertEqual(dict(rolled.series)[sym][-1].quality,w.WS)
            self.assertEqual(sum(c.quality==w.REST for c in dict(rolled.series)[sym]),23)
        # The final CURRENT close is still independently verified by D462.
        journal=SQLiteOfflineClosedStreamJournal.create(self.home/"next-close.sqlite")
        receipts={}
        for sym in self.snapshot.symbols:
            e=fixture.event(self.snapshot.scope,sym,self.end)
            journal.append(e)
            receipts[sym]=e.received_ms
        joined=read_causal_rest_warmup_ws_cohort(history=rolled,scope=self.snapshot.scope,
            journal_path=self.home/"next-close.sqlite",
            open_ms=self.end,receipts=receipts)
        for sym in rolled.rolled_symbols:
            item=joined[sym]
            self.assertEqual((item.rest_warmup_count,item.historical_ws_count,item.ws_confirmed_close_count),(23,1,1))
            reference=BybitClosedResearchSeries(
                tuple(replace(c,quality=w.REST) for c in item.series.candles[:-1])+
                (item.series.candles[-1],),item.series.journal_digest_sha256,
                item.series.scope_registry_sha256,"research_only_mixed_rest24_ws1_closed_series")
            args=dict(config=SETTINGS.research,decision_at_ms=self.end+H,
                      allow_causal_rest_ws_warmup=True)
            self.assertEqual(evaluate_observed_bybit_research(reference,**args),
                             evaluate_observed_bybit_research(item.series,**args))
            with self.assertRaises(DataValidationError):
                evaluate_observed_bybit_research(item.series,config=SETTINGS.research,decision_at_ms=self.end+H)

    def test_next_hour_roll_chain_is_materialized_not_recursive(self):
        first=self.capture()
        self.close_prior(first);self.advance()
        second=self.capture(rolling_history=True)
        self.close_prior(second);self.advance()
        third=self.capture(rolling_history=True)
        self.assertEqual(len(self.calls),10)
        self.assertEqual(third.rest_gets,0)
        for sym in third.rolled_symbols:
            self.assertEqual(dict(third.series)[sym][:-1],dict(second.series)[sym][1:])
            self.assertEqual(sum(c.quality==w.WS for c in dict(third.series)[sym]),2)
        # The frozen archive is independently materialized, with original
        # REST proof and each WS receipt; no recursive predecessor access.
        first.snapshot_file.unlink();second.snapshot_file.unlink()
        self.assertEqual(w.reopen(private_j2_directory=self.home,filename=third.snapshot_file.name),third)

    def test_missing_or_late_receipt_uses_original_full_rest_fallback(self):
        old=self.capture()
        targets=sorted(set(old.symbols)-set(old.ws_symbols))
        self.close_prior(old,skip=(targets[0],),late=(targets[1],))
        self.advance()
        next_history=self.capture(rolling_history=True)
        self.assertEqual(next_history.rest_gets,2)
        self.assertEqual(set(self.calls[-2:]),set(targets[:2]))
        self.assertEqual(set(next_history.rolled_symbols),set(targets[2:]))
        for sym in targets[:2]:
            self.assertEqual({c.quality for c in dict(next_history.series)[sym]},{w.REST})

    def test_known_j1_conflict_or_partial_disagreement_requires_rest(self):
        old=self.capture()
        targets=sorted(set(old.symbols)-set(old.ws_symbols))
        self.close_prior(old);self.advance()
        existing=w.select_local_windows.return_value
        bar=dict(old.series)[targets[1]][1]
        def observed(**kwargs):
            kwargs["rolling_witness"]["conflicted_symbols"]={targets[0]}
            kwargs["rolling_witness"]["candles"]={
                (targets[1],bar.open_time_ms):replace(bar,quality=w.WS,
                    quote_volume=bar.quote_volume+1)}
            return existing
        with patch.object(w,"select_local_windows",side_effect=observed):
            result=self.capture(rolling_history=True)
        self.assertEqual(result.rest_gets,2)
        self.assertEqual(set(self.calls[-2:]),set(targets[:2]))
        self.assertEqual(set(result.rolled_symbols),set(targets[2:]))

    def test_all_ws_rolling_record_after_rest_expires(self):
        from crypto_intelligence_agent.j2_rolling_warmup_d649 import decode_roll
        symbol=self.snapshot.symbols[-1]
        launch=self.launches[symbol]
        scope=self.scope
        ws=[]
        for op in range(self.end-24*H,self.end,H):
            event=fixture.event(scope,symbol,op)
            ws.append({"payload":event.payload,"digest":event.digest,
                "prior_scope_sha256":scope.registry_sha256,"prior_archive_sha256":"a"*64,
                "prior_capture_ms":op+1000,"epoch_ms":scope.observed_at_ms})
        bars=decode_roll({"base":None,"ws":ws},symbol=symbol,launch=launch,
            start=self.end-24*H,end=self.end,as_of=self.end+10_000)
        self.assertEqual(len(bars),24)
        self.assertEqual({b.quality for b in bars},{w.WS})
        with self.assertRaises(DataGapError):
            decode_roll({"base":None,"ws":ws[1:]},symbol=symbol,launch=launch,
                start=self.end-24*H,end=self.end,as_of=self.end+10_000)

    def test_invalid_proof_rehashed_archive_is_rejected(self):
        first=self.capture()
        self.close_prior(first);self.advance()
        second=self.capture(rolling_history=True)
        original=json.loads(second.snapshot_file.read_bytes())
        sym=second.rolled_symbols[0]
        for field,value in (("prior_capture_ms",self.end),("prior_scope_sha256","a"*64),("epoch_ms",self.end)):
            obj=deepcopy(original)
            obj["payload"]["rows"][sym]["data"]["ws"][0][field]=value
            obj["sha256"]=sha256(_canonical(obj["payload"])).hexdigest()
            with self.assertRaises((DataGapError,DataValidationError)):
                w.decode(obj,second.snapshot_file)
        obj=deepcopy(original)
        obj["payload"]["rows"][sym]["data"]["base"]["launch_ms"]+=1
        obj["sha256"]=sha256(_canonical(obj["payload"])).hexdigest()
        with self.assertRaises((DataGapError,DataValidationError)):
            w.decode(obj,second.snapshot_file)

    def test_legacy_reader_path_is_not_overwritten_and_ambiguous_prior_abstains(self):
        first=self.capture()
        self.close_prior(first);self.advance()
        second=self.capture(rolling_history=True)
        raw=second.snapshot_file.read_bytes()
        legacy=self.capture()
        self.assertEqual(legacy.rolled_symbols,())
        self.assertNotEqual(second.snapshot_file,legacy.snapshot_file)
        self.assertEqual(second.snapshot_file.read_bytes(),raw)
        self.close_prior(legacy);self.advance()
        third=self.capture(rolling_history=True)
        self.assertEqual(third.rolled_symbols,())
        self.assertEqual(third.rest_gets,10)
