"""D655 one bounded transport repair without new market data assumptions."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from threading import RLock
from unittest import TestCase
import json

from crypto_intelligence_agent.bybit_closed_stream_cache import SQLiteOfflineClosedStreamJournal,HOUR_MS
from crypto_intelligence_agent.bybit_ws_supervisor import supervise_ws_research,WSRunBudget
from crypto_intelligence_agent.j2_j4_public_paper_cycle_d449 import PublicPaperCycle
from crypto_intelligence_agent.market_data import DataValidationError
from test_j2_j4_public_paper_cycle_d449 import scope_and_symbols,frame,LAST,DECISION,RECEIPT,SETTINGS
from test_j2_j4_dual_public_supervisor_d450 import Clock,Session,ack


class MissingCloseRepairTests(TestCase):
    def test_claim_requires_partial_exact_frozen_hour_and_is_once_only(self):
        scope,symbols=scope_and_symbols()
        c=object.__new__(PublicPaperCycle)
        c._rest_warmup=SimpleNamespace(window_end_ms=LAST)
        c._symbols=frozenset(symbols)
        c._config=SETTINGS
        c._lock=RLock()
        c._close_repair_requested=False
        c._prepared_close_ms=None
        c._closes={}
        self.assertFalse(c.claim_missing_close_repair(DECISION+9000))
        c._closes={s:(LAST,RECEIPT) for s in symbols[:-1]}
        self.assertFalse(c.claim_missing_close_repair(DECISION+7999))
        self.assertFalse(c.claim_missing_close_repair(DECISION+113000))
        c._closes[symbols[0]]=(LAST-HOUR_MS,RECEIPT)
        self.assertFalse(c.claim_missing_close_repair(DECISION+9000))
        c._closes[symbols[0]]=(LAST,DECISION+8000)
        self.assertFalse(c.claim_missing_close_repair(DECISION+9000))
        c._closes[symbols[0]]=(LAST,RECEIPT)
        self.assertTrue(c.claim_missing_close_repair(DECISION+9000))
        self.assertFalse(c.claim_missing_close_repair(DECISION+10000))
        c._close_repair_requested=False
        c._closes[symbols[-1]]=(LAST,RECEIPT)
        self.assertFalse(c.claim_missing_close_repair(DECISION+9000))

    def run_case(self,*,repair=True,postack=True,max_sessions=2):
        scope,symbols=scope_and_symbols()
        with TemporaryDirectory() as d:
            journal=SQLiteOfflineClosedStreamJournal.create(Path(d)/"closed.sqlite")
            clock=Clock()
            c=object.__new__(PublicPaperCycle)
            c._rest_warmup=SimpleNamespace(window_end_ms=LAST)
            c._symbols=frozenset(symbols);c._config=SETTINGS;c._lock=RLock()
            c._close_repair_requested=False;c._prepared_close_ms=None;c._closes={}
            callbacks=[]
            def received(raw,at):
                symbol=json.loads(raw)["topic"].split(".")[-1]
                callbacks.append((symbol,at))
                c._closes[symbol]=(LAST,at)
            first=Session(clock,[(ack(),RECEIPT)]+[frame(s,24) for s in symbols[:-1]])
            # The missing frame before the ACK remains untrusted. Only the
            # independently fresh, post-ACK copy can be appended/callbacked.
            raw=json.loads(frame(symbols[-1],24)[0])
            raw["ts"]=DECISION+17900
            later=(json.dumps(raw),DECISION+18000)
            second=Session(clock,[later,(ack(),DECISION+18000)]+([later] if postack else []))
            sessions=iter((first,second))
            result=supervise_ws_research(session_factory=lambda:next(sessions),
                scope=scope,journal=journal,
                budget=WSRunBudget(max_sessions=max_sessions,max_frames=200,max_seconds=30),
                clock=clock.monotonic,wall_ms=clock.wall,sleeper=clock.sleeper,
                on_confirmed_frame=received,allow_declared_gaps=True,
                allow_temporal_discard=True,allow_server_bounded_trade_clock=True,
                **({"request_close_repair":c.claim_missing_close_repair} if repair else {}))
            self.assertTrue(first.closed)
            self.assertEqual(result.close_repair_attempts,int(repair and max_sessions>1))
            self.assertEqual(result.closed_events_appended,len(callbacks))
            self.assertEqual(len(set(s for s,_ in callbacks)),len(callbacks))
            if repair and max_sessions>1:
                self.assertTrue(second.closed)
                self.assertEqual(result.preack_frames_discarded,1)
                self.assertEqual(result.sessions_attempted,2)
                self.assertEqual(len(callbacks),50 if postack else 49)
                if postack:self.assertEqual(callbacks[-1],(symbols[-1],DECISION+18000))
            else:
                self.assertEqual(len(callbacks),49)
                self.assertFalse(second.closed)
            return result

    def test_reconnect_recovers_only_a_real_post_ack_close(self):
        self.run_case()
        self.run_case(postack=False)

    def test_default_and_session_cap_do_not_repair(self):
        self.run_case(repair=False)
        self.run_case(max_sessions=1)
