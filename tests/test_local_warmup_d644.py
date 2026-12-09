"""D644 bounded local source selection and immutable mixed-origin warmup."""
from contextlib import closing
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import patch

from crypto_intelligence_agent import j2_local_warmup_d644 as w
from crypto_intelligence_agent.bybit_closed_stream_cache import (
    SQLiteOfflineClosedStreamJournal,parse_offline_confirmed_kline,_validated_payload,
)
from crypto_intelligence_agent.j1_n50_ws_private_cache import cache_n50_ws_dynamic_admission_once
from crypto_intelligence_agent.j2_rest_n50_history_d461 import _canonical
from crypto_intelligence_agent.j2_rest_ws_causal_warmup_d462 import (
    read_causal_rest_warmup_ws_cohort,CausalWarmupRejected,
)
from crypto_intelligence_agent.j2_observed_bybit_research import evaluate_observed_bybit_research
from crypto_intelligence_agent.j2_bybit_closed_research_bridge import BybitClosedResearchSeries
from crypto_intelligence_agent.bybit_public_j1_transport import J1BybitCaptureError
from crypto_intelligence_agent.market_data import DataGapError
from test_j1_n50_managed_cycle import T,SYMS,sealed
from test_j1_n50_ws_dynamic_scope_d314 import page,OBS
from test_j1_n50_ws_hourly_attestation_d313 import candle
from test_j2_rest_n50_history_d461 import historical_payload
from test_j2_dynamic_public_n50_d451 import NOW,selected
from test_j2_j4_public_paper_cycle_d449 import SETTINGS

H=w.HOUR_MS

def event(scope,symbol,op,*,value="100",lag=1000):
    frame=candle(symbol)
    frame["ts"]=op+H+1000
    frame["data"][0].update(start=op,end=op+H-1,timestamp=op+H-500,
                           open=value,close=value,high="101",low="99",volume="10",turnover="1000")
    return parse_offline_confirmed_kline(frame,scope=scope,received_at_ms=op+H+1000+lag)

def envelope(p):
    return {"schema":w.SCHEMA,"payload":p,"sha256":sha256(_canonical(p)).hexdigest()}

@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class LocalEpochTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name);self.root.chmod(0o700)
        self.directory=self.root/("j1-n50-ws-private-"+str(T))
        self.directory.mkdir(mode=0o700)
        cache=cache_n50_ws_dynamic_admission_once(
            directory=self.directory,ranked_scope=sealed(T),
            instrument_pages=(page(tuple(SYMS)),),requested_cursors=(None,),
            page_received_at_ms=(OBS,),captured_at_ms=OBS,allow_private_scope_write=True)
        self.scope=cache.admission.ws_scope
        self.launches=w.identities(self.scope)
        self.end=T+24*H;self.at=self.end+5000
        self.j=SQLiteOfflineClosedStreamJournal.create(self.directory/"ws-confirmed.sqlite")
        for symbol in SYMS[:2]:
            for op in range(T,self.end,H):
                if symbol==SYMS[1] and op==T+H:continue
                self.j.append(event(self.scope,symbol,op),allow_declared_gap=True)

    def read(self,**overrides):
        args=dict(root=self.root,launches=self.launches,end=self.end,hours=24,as_of=self.at)
        args.update(overrides)
        return w.select_local_windows(**args)

    def test_complete_only_original_receipts_identity_and_no_get(self):
        with patch.object(w.BoundedBybitPublicClient,"get",side_effect=AssertionError("network")):
            local,proofs,failed=self.read()
        self.assertEqual(set(local),{SYMS[0]})
        self.assertEqual(len(local[SYMS[0]]),24)
        self.assertEqual(len(proofs),1)
        self.assertEqual(failed,0)
        self.assertEqual(_validated_payload(*local[SYMS[0]][0][:2])["open_ms"],T)
        changed={**self.launches,SYMS[0]:self.launches[SYMS[0]]+1}
        self.assertEqual(self.read(launches=changed)[0],{})
        self.assertEqual(self.read(as_of=self.end+500)[0],{})

    def test_dormant_readonly_database_uses_private_copy_not_source_sidecars(self):
        path=self.directory/"ws-confirmed.sqlite"
        # A fully checkpointed DB can remain in WAL mode without companions.
        with closing(sqlite3.connect(path)) as db:
            db.execute("PRAGMA wal_checkpoint(TRUNCATE)").fetchall()
        self.assertFalse(any(w._present(p) for p in w._companions(path)))
        raw=path.read_bytes();fd=w._owner_file(path.parent,path.name)
        scratch=self.root/"j2";scratch.mkdir(mode=0o700)
        self.directory.chmod(0o500)
        try:
            with w._read_db(path,fd,os.fstat(fd),scratch=scratch) as db:
                self.assertEqual(db.execute("SELECT count(*) FROM confirmed").fetchone()[0],47)
                self.assertEqual(len(list(scratch.glob("cia-d644-db-*"))),1)
            self.assertEqual(list(scratch.iterdir()),[])
            self.assertEqual(path.read_bytes(),raw)
            self.assertFalse(any(w._present(p) for p in w._companions(path)))
        finally:
            os.close(fd);self.directory.chmod(0o700)

    def test_corrupt_epoch_falls_back_and_no_partial_rows_escape(self):
        p=self.directory/w.FILE_NAME
        original=p.read_bytes();p.write_bytes(original[:-1]+b"!")
        self.assertEqual(self.read(),({},{},1))
        self.assertEqual(p.read_bytes(),original[:-1]+b"!")

    def test_conflicting_receipts_require_rest_for_symbol(self):
        from crypto_intelligence_agent.j2_local_warmup_d644 import _epoch
        one=_epoch(self.directory,self.launches,T,self.end,self.at)
        another=self.root/("j1-n50-ws-private-"+str(T+1))
        another.mkdir(mode=0o700)
        key,proof,rows=one
        sym,op,raw,dig,data=rows[0]
        d={**data,"close":"100.1"}
        changed=json.dumps(d,sort_keys=True,separators=(",",":"))
        conflict=("a"*64,proof,((sym,op,changed,sha256(changed.encode()).hexdigest(),d),))
        with patch.object(w,"_epoch",side_effect=[conflict,one]):
            local,_,_=self.read()
        self.assertNotIn(sym,local)

@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class CaptureTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.home=Path(tmp.name);self.home.chmod(0o700)
        self.snapshot=replace(selected(),source_mode=w.SOURCE)
        self.launches=w.identities(self.snapshot.scope)
        self.end=NOW//H*H;self.at=NOW+1500
        self.scope=replace(self.snapshot.scope,observed_at_ms=self.end-25*H,
            contracts=tuple(replace(m,observed_at_ms=self.end-25*H) for m in self.snapshot.scope.contracts))
        key="a"*64
        self.proofs={key:{"captured_at_ms":self.scope.observed_at_ms,
            "registry_sha256":self.scope.registry_sha256,"scope_observed_ms":self.scope.observed_at_ms}}
        self.local={}
        for symbol in self.snapshot.symbols[:40]:
            self.local[symbol]=[]
            for op in range(self.end-24*H,self.end,H):
                e=event(self.scope,symbol,op)
                self.local[symbol].append([e.payload,e.digest,key])
        self.flags=dict(allow_public_network=True,confirm_personal_readonly_research=True,
                        confirm_region_eligible=True,confirm_public_data_rights=True,
                        serialize_rest_with_history=True)
        self.calls=[]
        def fetch(**kwargs):
            self.calls.append(kwargs["symbol"])
            return historical_payload(kwargs["symbol"],kwargs["start_ms"],kwargs["end_ms"])["result"]["list"]
        for p in (patch.object(w,"select_local_windows",return_value=(self.local,self.proofs,0)),
                  patch.object(w.time,"time_ns",return_value=self.at*1_000_000),
                  patch.object(w,"fetch_closed_rest_rows",side_effect=fetch),
                  patch.object(w.BoundedBybitPublicClient,"get",side_effect=AssertionError("no network"))):
            p.start();self.addCleanup(p.stop)

    def capture(self,**kwargs):
        return w.capture_local_n50(snapshot=self.snapshot,private_j2_directory=self.home,
                                     history_hours=24,**{**self.flags,**kwargs})

    def test_ten_rest_gets_frozen_quality_and_same_hour_replay(self):
        result=self.capture()
        self.assertEqual(len(self.calls),10)
        self.assertEqual(result.rest_gets,10)
        self.assertEqual(result.historical_ws_count,960)
        self.assertEqual(len(result.series),50)
        self.assertEqual(result.snapshot_file.stat().st_mode&0o777,0o600)
        self.assertEqual(w.reopen(private_j2_directory=self.home,filename=result.snapshot_file.name),result)
        self.assertEqual(self.capture(),result)
        self.assertEqual(len(self.calls),10)
        self.assertFalse(list(self.home.glob("rest-history-d461-*")))
        for sym,bars in result.series:
            self.assertEqual({b.quality for b in bars},{w.WS if sym in self.local else w.REST})
        raw=result.snapshot_file.read_bytes()
        result.snapshot_file.write_bytes(raw[:-1]+b"!")
        with self.assertRaises(DataGapError):self.capture()
        self.assertEqual(len(self.calls),10)

    def test_causal_final_close_join_both_sources_and_no_signal_change(self):
        result=self.capture()
        jpath=self.home/"j2.sqlite"
        journal=SQLiteOfflineClosedStreamJournal.create(jpath)
        rec={}
        for symbol in self.snapshot.symbols:
            e=event(self.snapshot.scope,symbol,self.end)
            journal.append(e)
            rec[symbol]=e.received_ms
        joined=read_causal_rest_warmup_ws_cohort(history=result,scope=self.snapshot.scope,
                journal_path=jpath,open_ms=self.end,receipts=rec)
        for sym,item in joined.items():
            self.assertEqual(item.ws_confirmed_close_count,1)
            self.assertEqual(item.historical_ws_count,24 if sym in self.local else 0)
            self.assertEqual(item.rest_warmup_count,0 if sym in self.local else 24)
            self.assertIsNone(item.historical_rest_snapshot_sha256)
            old=BybitClosedResearchSeries(
                tuple(replace(c,quality=w.REST) for c in item.series.candles[:-1])+
                (item.series.candles[-1],),item.series.journal_digest_sha256,
                item.series.scope_registry_sha256,"research_only_mixed_rest24_ws1_closed_series")
            args=dict(config=SETTINGS.research,decision_at_ms=self.end+H,
                      allow_causal_rest_ws_warmup=True)
            self.assertEqual(evaluate_observed_bybit_research(old,**args),
                             evaluate_observed_bybit_research(item.series,**args))
        invalid={**rec,self.snapshot.symbols[0]:rec[self.snapshot.symbols[0]]+1}
        with self.assertRaises(CausalWarmupRejected):
            read_causal_rest_warmup_ws_cohort(history=result,scope=self.snapshot.scope,
                journal_path=jpath,open_ms=self.end,receipts=invalid)

    def test_rate_limit_never_retries_and_resumes_rest_only(self):
        real=w.fetch_closed_rest_rows.side_effect
        attempts=[]
        def limited(**kwargs):
            attempts.append(kwargs["symbol"])
            if len(attempts)==3:raise J1BybitCaptureError("provider_rate_limit_no_retry")
            return real(**kwargs)
        with patch.object(w,"fetch_closed_rest_rows",side_effect=limited):
            with self.assertRaises(J1BybitCaptureError):self.capture()
        self.assertEqual(len(attempts),3)
        self.assertFalse(list(self.home.glob("local-history-d644-*")))
        result=self.capture()
        self.assertEqual(result.rest_resumed,2)
        self.assertEqual(result.rest_gets,8)
        self.assertEqual(len(result.ws_symbols),40)

    def test_archive_digest_does_not_excuse_future_or_wrong_launch(self):
        result=self.capture()
        original=json.loads(result.snapshot_file.read_bytes())["payload"]
        from copy import deepcopy
        for field in ("launch_ms","received_ms"):
            p=deepcopy(original);symbol=next(iter(self.local))
            record=p["rows"][symbol]["data"][0]
            d=json.loads(record[0]);d[field]+=1 if field=="launch_ms" else 24*H
            record[0]=json.dumps(d,sort_keys=True,separators=(",",":"))
            record[1]=sha256(record[0].encode()).hexdigest()
            with self.assertRaises(DataGapError):w.decode(envelope(p),result.snapshot_file)

    def test_optin_requires_coordinated_public_transport(self):
        with self.assertRaises(DataGapError):self.capture(serialize_rest_with_history=False)
        self.assertEqual(self.calls,[])
