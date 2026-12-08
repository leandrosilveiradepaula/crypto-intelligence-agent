"""D626: held-only observation during PAPER REST preparation and explicit handoff.

A single bounded helper thread owns the existing held-only observer during
REST preparation. It is stopped and joined BEFORE the primary cycle loads
its routes or starts its writer. No new orders/ledger/native protection.
Gap evidence is based only on accepted fresh mark witnesses, never inferred.
"""
from __future__ import annotations

from pathlib import Path
from threading import Event,Thread
import time
import json

from .bybit_public_ticker_state_d385 import BybitTickerQuote,SOURCE
from .j4_private_paper_ws_operator_d425 import _private_directory,load_private_paper_routes,_MANIFEST
from .j4_automatic_entry_materializer_d448 import _atomic_private_write
from .market_data import DataValidationError

MAX_LEASES=3
MAX_AGE_MS=3000
_STATUS=frozenset(("no_held_paper_positions","held_paper_lease_completed",
                  "held_paper_lease_stopped","held_paper_lease_degraded"))


class HeldWarmupHandoff:
    def __init__(self,*,initial_symbols,operation,wall_ms,parent_stop=None):
        if (type(initial_symbols) is not frozenset or len(initial_symbols)>50
                or not all(type(s) is str for s in initial_symbols)
                or not callable(operation) or not callable(wall_ms)
                or (parent_stop is not None and not callable(parent_stop))):
            raise DataValidationError("D626 invalid bounded warmup observer")
        self.initial=initial_symbols
        self.operation=operation
        self.wall_ms=wall_ms
        self.parent_stop=parent_stop
        self.stop=Event()
        self.worker=None
        self.started_ms=wall_ms()
        self.joined_ms=None
        self.last={}
        self.first_main={}
        self.main_expected=None
        self.leases=0
        self.callbacks=0
        self.acks=0
        self.last_status="no_held_paper_positions" if not initial_symbols else "not_started"
        self.failed=False

    def _stopping(self):
        return self.stop.is_set() or (self.parent_stop is not None and self.parent_stop())

    @staticmethod
    def _mark_clock(q):
        if (type(q) is not BybitTickerQuote or q.source!=SOURCE
                or type(q.mark_observed_at_ms) is not int
                or not 0<q.mark_observed_at_ms<=q.exchange_at_ms<=q.received_at_ms
                or q.received_at_ms-q.mark_observed_at_ms>MAX_AGE_MS):
            return None
        return q.mark_observed_at_ms

    def witness_warmup(self,q):
        if type(q) is not BybitTickerQuote or q.symbol not in self.initial:
            return
        at=self._mark_clock(q)
        if at is not None:
            self.last[q.symbol]=max(at,self.last.get(q.symbol,at))

    def _run(self):
        try:
            for _ in range(MAX_LEASES):
                if self._stopping():
                    break
                self.leases+=1
                result=self.operation(self._stopping,self.witness_warmup)
                if (type(result) is not dict or result.get("orders_sent") is not False
                        or result.get("status") not in _STATUS
                        or result.get("session_continues_after_return",False) is not False):
                    raise DataValidationError("D626 invalid held observer receipt")
                self.last_status=result["status"]
                for key,attr,cap in (("held_financial_quote_callbacks","callbacks",5_000_000),
                                     ("ticker_acks","acks",1)):
                    value=result.get(key,0)
                    if type(value) is not int or not 0<=value<=cap:
                        raise DataValidationError("D626 invalid held callback counters")
                    setattr(self,attr,getattr(self,attr)+value)
                if self.last_status!="held_paper_lease_completed":
                    break
        except Exception:
            self.failed=True
            self.last_status="held_observer_failed"

    def start(self):
        if self.worker is not None or self.joined_ms is not None:
            raise DataValidationError("D626 single-use warmup observer")
        if self.initial:
            self.worker=Thread(target=self._run,name="cia-paper-held-warmup",daemon=False)
            self.worker.start()
        return self

    def stop_and_join(self):
        if self.joined_ms is None:
            self.stop.set()
            if self.worker is not None:
                # The existing held transport has a finite connect/receive
                # budget. Never allow primary or fallback writer to start
                # merely because a join timed out.
                self.worker.join()
            self.joined_ms=self.wall_ms()
        return self.report()

    def begin_main(self,symbols):
        if self.joined_ms is None or (self.worker is not None and self.worker.is_alive()):
            raise DataValidationError("D626 held writer must stop before primary")
        if type(symbols) is not frozenset or self.main_expected is not None:
            raise DataValidationError("D626 exact main held scope required once")
        # D449 may recover a previously filled-but-unrouted opening after
        # the old writer has joined. Record it as missing warmup evidence,
        # never suppress the recovered position or pretend it was covered.
        self.main_expected=symbols

    def witness_primary(self,q):
        if self.main_expected is None:
            raise DataValidationError("D626 missing main handoff scope")
        if type(q) is not BybitTickerQuote or q.symbol not in self.main_expected or q.symbol in self.first_main:
            return False
        at=self._mark_clock(q)
        if at is None or (q.symbol in self.last and at<self.last[q.symbol]):
            return False
        self.first_main[q.symbol]=at
        # A bounded live checkpoint at first and full primary coverage.
        # The final lease report still preserves incomplete coverage.
        return len(self.first_main) in (1,len(self.main_expected))

    def report(self):
        expected=self.main_expected
        pairs=[] if expected is None else [self.first_main[s]-self.last[s]
                 for s in expected if s in self.first_main and s in self.last]
        return {"schema_version":"d626-held-warmup-handoff-v1",
                "warmup_started_ms":self.started_ms,"warmup_joined_ms":self.joined_ms,
                "initial_held_symbols":len(self.initial),"warmup_symbols_with_fresh_mark":len(self.last),
                "warmup_held_leases":self.leases,"warmup_financial_callbacks":self.callbacks,
                "warmup_subscription_acks":self.acks,"warmup_last_status":self.last_status,
                "warmup_failure":self.failed,
                "held_writer_joined":self.joined_ms is not None and not (self.worker and self.worker.is_alive()),
                "primary_handoff_started":expected is not None,
                "held_symbols_remaining_at_handoff":None if expected is None else len(expected),
                "held_closed_during_warmup":None if expected is None else len(self.initial-expected),
                "recovered_held_without_warmup_scope":None if expected is None else len(expected-self.initial),
                "primary_held_symbols_with_fresh_mark":len(self.first_main),
                "handoff_pairs_with_both_marks":len(pairs),
                "handoff_pairs_missing_witness":None if expected is None else len(expected)-len(pairs),
                "handoff_gaps_over_3s":sum(x>MAX_AGE_MS for x in pairs),
                "max_observed_handoff_gap_ms":max(pairs) if pairs else None,
                "uninterrupted_coverage_verified":False,"native_stop_verified":False,
                "orders_sent":False}


def start_held_warmup(*,paper_directory:Path,ticker_budget,parent_stop=None):
    home=_private_directory(paper_directory)
    if (home/_MANIFEST).is_symlink():
        raise DataValidationError("D626 unsafe held manifest")
    initial=(load_private_paper_routes(home).monitored_symbols if (home/_MANIFEST).exists()
             else frozenset())
    from .bybit_public_ticker_supervisor_d386 import TickerLeaseBudget
    from .j2_j4_resident_paper_operator_d453 import run_held_paper_without_n50
    budget=TickerLeaseBudget(max_sessions=1,max_frames=ticker_budget.max_frames,
                             max_seconds=min(180,ticker_budget.max_seconds))
    def observe(stop,witness):
        return run_held_paper_without_n50(private_paper_directory=home,budget=budget,
            allow_public_network=True,allow_public_websocket=True,
            confirm_personal_readonly_research=True,confirm_region_eligible=True,
            confirm_public_data_rights=True,enable_hypothetical_paper_cycle=True,
            stop_requested=stop,on_accepted_held_quote=witness)
    return HeldWarmupHandoff(initial_symbols=initial,operation=observe,
                wall_ms=lambda:time.time_ns()//1_000_000,parent_stop=parent_stop).start()


def persist_handoff(home:Path,handoff:HeldWarmupHandoff):
    """Separate auxiliary evidence, never mutate D459's legacy schema."""
    try:
        _atomic_private_write(_private_directory(home),"paper-last-warmup-handoff-d626.json",
            json.dumps(handoff.report(),sort_keys=True,separators=(",",":")).encode("ascii"))
    except (OSError,DataValidationError):
        print(json.dumps({"status":"d626_auxiliary_evidence_write_failed","orders_sent":False}),flush=True)
