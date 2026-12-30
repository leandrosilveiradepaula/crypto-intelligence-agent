"""D449: genuine existing 50-contract research journal -> PAPER via callbacks.

Network is patched forbidden; Bybit frames, catalog and quotes are EXPLICIT
fixtures. The pipeline itself invokes real D434/D435, AUTO2, AUTO4, D425,
D391 and J5 code with no fake financial objects in those journals.
"""
from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from crypto_intelligence_agent.bybit_closed_stream_cache import (
    HOUR_MS, OfflineReviewedStreamScope, SQLiteOfflineClosedStreamJournal,
)
from crypto_intelligence_agent.bybit_instrument_volume_contract import BybitLinearInstrumentResearch
from crypto_intelligence_agent.bybit_paginated_universe_research import BybitInstrumentScanResearch
from crypto_intelligence_agent.bybit_public_ticker_state_d385 import BybitTickerQuote, SOURCE
from crypto_intelligence_agent.bybit_ws_offline_pipeline import ingest_offline_ws_batch
from crypto_intelligence_agent.j2_j4_public_paper_cycle_d449 import (
    PaperPublicCycleConfig, PublicPaperCycle,
)
from crypto_intelligence_agent.j2_observed_paper_entry_d447 import ObservedPaperEntryPolicy
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import PaperEntryExitPolicy
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import load_private_paper_routes
from crypto_intelligence_agent.j5_owner_paper_positions_d446 import read_owner_paper_positions
from crypto_intelligence_agent.market_data import DataGapError, DataValidationError
from crypto_intelligence_agent.paper_margin_preflight import PaperLinearContractFixture
from crypto_intelligence_agent.paper_position_reservations import SQLitePaperPositionJournal
from crypto_intelligence_agent.paper_risk_gate import PaperRiskLimits, PaperRiskObservation
from crypto_intelligence_agent.research_registry_catalog import load_reviewed_registry
from crypto_intelligence_agent.synthetic_order_lifecycle import PaperOrderStatus, PaperVenue
from crypto_intelligence_agent.synthetic_partial_exits import ExitBasis, SyntheticExitTranche
from crypto_intelligence_agent.synthetic_position_state import SyntheticLeverageSettings
from scripts.demo_j2_prospective_bybit_research_d436 import CONFIG

FIRST = 1_793_577_600_000  # 2026-11-02 00:00 UTC (expanded-52 PIT available)
LAST = FIRST + 24 * HOUR_MS
DECISION = LAST + HOUR_MS
RECEIPT = DECISION + 2000
SIZE = 50
ENTRY = ObservedPaperEntryPolicy(
    target_distance_bps=Decimal("200"), stop_distance_bps=Decimal("50"),
    first_tranche_fraction=Decimal("0.30"),
    entry_fee_bps=Decimal("6"), exit_fee_bps=Decimal("6"),
    entry_adverse_slippage_bps=Decimal("3"),
    exit_adverse_slippage_bps=Decimal("3"),
)
EXITS = PaperEntryExitPolicy(
    stop_distance_bps=Decimal("50"),
    target_distances_bps=(Decimal("200"), Decimal("300")),
    tranches=(
        SyntheticExitTranche(ExitBasis.INITIAL_POSITION, Decimal("30")),
        SyntheticExitTranche(ExitBasis.INITIAL_POSITION, Decimal("20")),
    ),
    runner_floor_percent=Decimal("50"), synthetic_lot_step_units=Decimal("0.01"),
    entry_fee_bps=Decimal("6"), exit_fee_bps=Decimal("6"),
    entry_adverse_slippage_bps=Decimal("3"),
    exit_adverse_slippage_bps=Decimal("3"),
)
LIMITS = PaperRiskLimits(
    max_order_notional_quote=Decimal("1000"),
    max_symbol_exposure_quote=Decimal("2000"),
    max_portfolio_exposure_quote=Decimal("5000"),
    max_realized_loss_today_quote=Decimal("50"),
    max_pending_open_orders=1, max_market_age_ms=3000,
)
SETTINGS = PaperPublicCycleConfig(
    research=CONFIG, entry=ENTRY, exits=EXITS, limits=LIMITS,
    leverage=SyntheticLeverageSettings(50),
    margin_quote=Decimal("4.20"),
)


def scope_and_symbols():
    snapshot = load_reviewed_registry("expanded-52", as_of_ms=FIRST)
    bases = ["BTC", "ETH"] + [
        b for b in sorted(snapshot.verified_crypto_bases)
        if b not in ("BTC", "ETH")
    ][:SIZE - 2]
    assert len(bases) == SIZE
    members = tuple(BybitLinearInstrumentResearch(
        base + "USDT", base, "USDT", "USDT",
        FIRST, FIRST - 35 * 86_400_000, Decimal("50"),
        Decimal("0.01"), Decimal("0.01"), snapshot.sha256_digest,
    ) for base in bases)
    scan = BybitInstrumentScanResearch(
        FIRST, snapshot.sha256_digest, 1, SIZE, FIRST, members,
    )
    return OfflineReviewedStreamScope.from_scan(
        scan, registry_variant="expanded-52",
    ), tuple(base + "USDT" for base in bases)


def frame(symbol: str, hour: int, *, breakout_symbols=("ETHUSDT",)):
    opened = FIRST + hour * HOUR_MS
    breakout = symbol in breakout_symbols and hour == 24
    return (json.dumps({
        "topic": "kline.60." + symbol, "type": "snapshot",
        "ts": opened + HOUR_MS + 1000,
        "data": [{
            "start": opened, "end": opened + HOUR_MS - 1, "interval": "60",
            "open": "100", "high": "106" if breakout else "101",
            "low": "99", "close": "105" if breakout else "100",
            "volume": "10", "turnover": "40" if breakout else "20",
            "confirm": True, "timestamp": opened + HOUR_MS - 1,
        }],
    }), opened + HOUR_MS + 2000)


def ticker(symbol="ETHUSDT", *, at=RECEIPT, mark="105", seq=10):
    p = Decimal(mark)
    return BybitTickerQuote(
        symbol=symbol, exchange_at_ms=at - 100, received_at_ms=at,
        cross_sequence=seq, last_price=p, mark_price=p, index_price=p,
        bid_price=p - Decimal("0.1"), ask_price=p + Decimal("0.1"),
        bid_size=Decimal("20"), ask_size=Decimal("20"),
        turnover_24h=Decimal("1000000"), volume_24h=Decimal("10000"),
        funding_rate=Decimal("0"), source=SOURCE,
    )


def contract(q):
    return PaperLinearContractFixture(
        venue=PaperVenue.BYBIT_V5, symbol=q.symbol,
        quote_currency="USDT", observed_at_ms=q.received_at_ms - 500,
        fixture_version="fixture_d449_unverified_public_terms",
        max_leverage_assumed=50, price_tick_quote=Decimal("0.01"),
        quantity_step_base=Decimal("0.01"),
        min_quantity_base=Decimal("0.01"),
        min_notional_quote=Decimal("5"), max_notional_quote=None,
    )


def paper_risk(q):
    return PaperRiskObservation(
        venue=PaperVenue.BYBIT_V5, symbol=q.symbol,
        quote_currency="USDT", observed_at_ms=q.received_at_ms,
        mark_price_quote=q.mark_price,
        symbol_exposure_quote=Decimal("0"),
        portfolio_exposure_quote=Decimal("0"),
        realized_loss_today_quote=Decimal("0"),
        pending_open_orders=0, unresolved_open_exists=False,
        kill_switch_active=False,
    )


@unittest.skipUnless(
    os.name == "posix" and hasattr(os, "geteuid") and os.geteuid() != 0,
    "POSIX nonroot owner for private 0700/0600 journals",
)
class Provisional50PaperCycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory(prefix="cia-d449-test-")
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.private = root / "paper"
        self.private.mkdir(mode=0o700)
        self.j2 = root / "j2"
        self.j2.mkdir(mode=0o700)
        self.closed = self.j2 / "closed.sqlite"
        self.scope, self.symbols = scope_and_symbols()
        journal = SQLiteOfflineClosedStreamJournal.create(self.closed)
        ack = (json.dumps({
            "success": True, "ret_msg": "", "conn_id": "fixture", "op": "subscribe",
        }), FIRST + 1)
        source = [ack]
        for hour in range(25):
            for symbol in self.symbols:
                source.append(frame(symbol, hour))
        with patch(
            "socket.create_connection",
            side_effect=AssertionError("network forbidden in test"),
        ):
            result = ingest_offline_ws_batch(
                frames=tuple(source), scope=self.scope, journal=journal,
            )
        self.assertEqual(result.appended, SIZE * 25)
        self.cycle = PublicPaperCycle(
            scope=self.scope, closed_journal_path=self.closed,
            private_paper_directory=self.private, config=SETTINGS,
            contract_for_quote=contract, risk_for_quote=paper_risk,
        )

    def all_closes(self, *, omit: str | None = None):
        for sym in self.symbols:
            if sym != omit:
                self.assertEqual(self.cycle.on_confirmed_close(
                    symbol=sym, open_ms=LAST, received_ms=RECEIPT,
                ), "confirmed_close_buffered")

    def test_d632_all_closes_advance_under_concurrent_ticker(self):
        from threading import Thread, Event
        import time
        started=Event()
        stop=Event()
        failures=[]
        def hot_ticker():
            started.set()
            try:
                while not stop.is_set():
                    self.cycle.on_public_quote(ticker("BTCUSDT"))
            except BaseException as exc:
                failures.append(exc)
                stop.set()
        worker=Thread(target=hot_ticker)
        worker.start()
        try:
            self.assertTrue(started.wait(2))
            before=time.monotonic()
            self.all_closes()
            self.assertLess(time.monotonic()-before,8)
        finally:
            stop.set()
            worker.join(10)
        self.assertFalse(worker.is_alive())
        self.assertFalse(failures)
        report=self.cycle.sanitized_report()
        self.assertTrue(report["research_cohort_complete"])
        self.assertEqual(report["event_counts"]["confirmed_close_observed"],50)
        self.assertEqual(self.cycle.held_symbols,frozenset())
        self.assertEqual(len(self.cycle.monitored_symbols),50)

    def test_d580_incompatible_partial_lots_never_reserve_or_tear_down_cycle(self):
        self.all_closes()
        prefix = "crypto_intelligence_agent.j2_j4_public_paper_cycle_d449."
        with patch(prefix+"_effective_size", return_value=(Decimal("0.05"), Decimal("1"))), \
             patch(prefix+"reserve_observed_paper_entry") as reserve:
            self.assertEqual(self.cycle.on_public_quote(ticker()), "paper_exit_lot_incompatible")
            reserve.assert_not_called()
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"], 0)
        self.assertEqual(self.cycle.sanitized_report()["event_counts"]["paper_exit_lot_incompatible"], 1)
        self.assertFalse((self.private/"paper-routes.json").exists())

    def test_d580_restart_recovers_expired_unarmed_open_after_actual_reservation(self):
        from crypto_intelligence_agent.j2_j4_public_paper_cycle_d449 import _read_observed_opens
        self.all_closes()
        prefix = "crypto_intelligence_agent.j2_j4_public_paper_cycle_d449."
        with patch(prefix+"arm_observed_paper_entry", side_effect=OSError("fixture crash")):
            with self.assertRaises(OSError):
                self.cycle.on_public_quote(ticker())
        entries = _read_observed_opens(self.private/"paper-orders.sqlite")
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].snapshot.status, PaperOrderStatus.PENDING)
        at = entries[0].intent.created_at_ms + 3_600_001
        with patch(prefix+"time.time_ns", return_value=at*1_000_000):
            recovered = PublicPaperCycle(scope=self.scope, closed_journal_path=self.closed,
                private_paper_directory=self.private, config=SETTINGS,
                contract_for_quote=contract, risk_for_quote=paper_risk)
        saved = _read_observed_opens(self.private/"paper-orders.sqlite")[0]
        self.assertEqual(saved.snapshot.status, PaperOrderStatus.CANCELLED)
        self.assertEqual(saved.snapshot.filled_total_units, Decimal(0))
        self.assertEqual(recovered.sanitized_report()["event_counts"]["paper_expired_unarmed_open_cancelled"], 1)
        self.assertEqual(recovered.sanitized_report()["pending_paper_open_count"], 0)

    def test_50_causal_closes_to_one_selected_paper_held_position_and_partial(self):
        self.all_closes(omit="BTCUSDT")
        self.assertEqual(
            self.cycle.on_public_quote(ticker()), "closed_cohort_incomplete",
        )
        self.assertFalse((self.private / "paper-routes.json").exists())
        self.assertEqual(
            self.cycle.on_confirmed_close(
                symbol="BTCUSDT", open_ms=LAST, received_ms=RECEIPT,
            ), "confirmed_close_buffered",
        )
        self.assertEqual(self.cycle.on_public_quote(ticker()),
                         "paper_open_pending_armed")
        self.assertEqual(self.cycle.sanitized_report()["eligible_relative_btc_hypotheses"], 1)
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"], 1)
        self.assertFalse((self.private / "paper-routes.json").exists())
        later = ticker(at=RECEIPT + 500, seq=11)
        self.assertEqual(
            self.cycle.on_public_quote(later),
            "paper_position_routed_for_continuous_held_monitor",
        )
        router = load_private_paper_routes(self.private)
        self.assertEqual(router.monitored_symbols, frozenset({"ETHUSDT"}))
        position_id = router.monitored_position_ids[0]
        ledger = SQLitePaperPositionJournal(self.private / "paper-positions.sqlite")
        position = ledger.load(position_id)
        self.assertEqual(position.leverage_at_intent, 50)
        self.assertEqual(position.confirmed_remaining_units, Decimal("2"))
        self.assertEqual(position.runner_floor_units, Decimal("1"))
        self.assertEqual(len(position.exit_orders), 0)
        at_target = ticker(at=RECEIPT + 1200, mark="107.3", seq=12)
        self.assertEqual(self.cycle.on_public_quote(at_target),
                         "no_new_paper_candidate")
        current = ledger.load(position_id)
        self.assertEqual(len(current.exit_orders), 1)
        self.assertEqual(current.exit_orders[0].tranche_step, 1)
        self.assertEqual(current.reserved_unfilled_units, Decimal("0.6"))
        self.assertEqual(current.filled_exit_units, 0)
        mobile = read_owner_paper_positions(directory=self.private)
        self.assertEqual(len(mobile["positions"]), 1)
        self.assertEqual(self.cycle.sanitized_report()["held_paper_contract_count"], 1)
        self.assertFalse(self.cycle.sanitized_report()["orders_sent"])
        self.assertFalse(self.cycle.sanitized_report()["marketwide_n50_independently_verified"])

        # Reopen all owner journals in a new process object. No duplicate
        # opening, fill or existing PAPER partial may be materialized.
        fresh = PublicPaperCycle(
            scope=self.scope, closed_journal_path=self.closed,
            private_paper_directory=self.private, config=SETTINGS,
            contract_for_quote=contract, risk_for_quote=paper_risk,
        )
        self.assertEqual(fresh.sanitized_report()["held_paper_contract_count"], 1)
        self.assertEqual(len(ledger.load(position_id).exit_orders), 1)

    def test_d570_two_real_local_positions_serial_admission_and_retained_quote_clock(self):
        from crypto_intelligence_agent.j4_durable_paper_risk_d452 import DurablePaperRiskSource
        second = next(s for s in self.symbols if s not in ("BTCUSDT","ETHUSDT"))
        second_history = self.j2 / "two-candidates.sqlite"
        j = SQLiteOfflineClosedStreamJournal.create(second_history)
        ack = (json.dumps({"success":True,"ret_msg":"","conn_id":"fixture","op":"subscribe"}), FIRST+1)
        result = ingest_offline_ws_batch(frames=(ack,)+tuple(
            frame(s,h,breakout_symbols=("ETHUSDT",second))
            for h in range(25) for s in self.symbols),scope=self.scope,journal=j)
        self.assertEqual(result.appended, SIZE*25)
        self.cycle = PublicPaperCycle(
            scope=self.scope,closed_journal_path=second_history,
            private_paper_directory=self.private,config=SETTINGS,
            contract_for_quote=contract,risk_for_quote=paper_risk,
        )
        risk = DurablePaperRiskSource(private_paper_directory=self.private,
                                      allow_conditional_daily_loss=True)
        self.cycle._risk = risk
        self.cycle._local_paper_positions = True
        self.cycle.configure_held_lease_budget(500000)
        self.all_closes()
        def send(q):
            risk.observe_public_quote(q)
            return self.cycle.on_public_quote(q)
        self.assertEqual(send(ticker()),"paper_open_pending_armed")
        self.assertEqual(send(ticker(second,at=RECEIPT+50,seq=11)),"paper_other_open_pending")
        self.assertEqual(send(ticker(at=RECEIPT+500,seq=12)),
                         "paper_position_routed_for_continuous_held_monitor")
        # A reconnect clears real ephemeral marks. The second candidate
        # must remain eligible when the first held contract has no mark.
        risk.reset_market_session()
        self.cycle.on_ticker_session_reset()
        old=self.cycle._router
        self.assertEqual(send(ticker(second,at=RECEIPT+700,seq=14)),
                         "public_contract_or_paper_risk_unavailable")
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"],0)
        retained=ticker(at=RECEIPT+800,seq=15)
        send(retained)
        self.assertEqual(send(ticker(second,at=RECEIPT+900,seq=16)),
                         "paper_candidate_mark_retry_deferred")
        self.assertEqual(send(ticker(second,at=RECEIPT+1700,seq=17)),
                         "paper_open_pending_armed")
        self.assertEqual(send(ticker(second,at=RECEIPT+2200,seq=18)),
                         "paper_position_routed_for_continuous_held_monitor")
        counts=self.cycle.sanitized_report()["event_counts"]
        self.assertEqual(counts["paper_candidate_mark_retry_scheduled"],1)
        self.assertEqual(counts["paper_risk_mark_coverage_missing"],1)
        detail=self.cycle.sanitized_report()["risk_diagnostics_d639"]
        self.assertEqual(detail["admission_held_mark_missing"],1)
        self.assertFalse(self.cycle.consume_held_mark_snapshot_request())
        self.assertEqual(detail["admission_full_replay_avoided"],0)
        self.assertEqual(self.cycle._router.monitored_symbols,frozenset({"ETHUSDT",second}))
        self.assertEqual(self.cycle._router._last["ETHUSDT"],retained)
        self.assertEqual(self.cycle._router._seen,old._seen)
        self.assertEqual(self.cycle._router._max_events,500000)
        self.assertEqual(risk.inspect(ticker(second,at=RECEIPT+2200,seq=18)).portfolio_exposure_quote,
                         Decimal("420"))
        ledger=SQLitePaperPositionJournal(self.private/"paper-positions.sqlite")
        first_id=next(pid for pid in self.cycle._router.monitored_position_ids
                      if ledger.load(pid).symbol=="ETHUSDT")
        send(ticker(at=RECEIPT+2600,mark="107.3",seq=19))
        self.assertEqual(ledger.load(first_id).reserved_unfilled_units,Decimal("0.6"))
        self.assertFalse(self.cycle.sanitized_report()["orders_sent"])

    def test_d639_candidate_and_pending_mark_retry_preserves_entry_and_expiry(self):
        from crypto_intelligence_agent.j4_durable_paper_risk_d452 import DurablePaperRiskSource
        risk=DurablePaperRiskSource(private_paper_directory=self.private,
                                   allow_conditional_daily_loss=True)
        self.cycle._risk=risk
        self.cycle._local_paper_positions=True
        self.cycle.configure_held_lease_budget(500000)
        self.all_closes()
        def send(q):
            risk.observe_public_quote(q)
            return self.cycle.on_public_quote(q)
        def stale(at,seq):
            q=ticker(at=at,seq=seq)
            return replace(q,mark_observed_at_ms=q.received_at_ms-3001)
        with patch.object(risk,"_read_local",wraps=risk._read_local) as read:
            self.assertEqual(send(stale(RECEIPT,10)),"public_contract_or_paper_risk_unavailable")
            read.assert_not_called()
            self.assertEqual(send(stale(RECEIPT+500,11)),"paper_candidate_mark_retry_deferred")
            self.assertEqual(send(ticker(at=RECEIPT+1000,seq=12)),"paper_open_pending_armed")
            self.assertEqual(read.call_count,1)
            self.assertEqual(send(stale(RECEIPT+1500,13)),"paper_entry_fill_risk_unavailable")
            self.assertEqual(read.call_count,1)
            self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"],1)
            self.assertEqual(send(stale(RECEIPT+1600,14)),"paper_pending_mark_retry_deferred")
            self.assertEqual(read.call_count,1)
            self.assertEqual(send(ticker(at=RECEIPT+2000,seq=15)),
                             "paper_position_routed_for_continuous_held_monitor")
            self.assertEqual(read.call_count,2)
        report=self.cycle.sanitized_report()
        self.assertEqual(report["event_counts"]["paper_position_created"],1)
        self.assertEqual(report["event_counts"]["paper_entry_fill_risk_unavailable"],1)
        for stage in ("admission","fill"):
            self.assertEqual(report["risk_diagnostics_d639"][stage+"_candidate_mark_missing"],1)
            self.assertEqual(report["risk_diagnostics_d639"][stage+"_full_replay_avoided"],1)
        self.assertNotIn("admission_candidate_mark_missing",report["event_counts"])
        self.assertFalse(report["orders_sent"])
        self.assertFalse(self.cycle.consume_held_mark_snapshot_request())

    def test_persistent_missing_marks_resnapshot_only_after_pending_open_finishes(self):
        missing=("fill_held_mark_missing",)
        self.cycle._pending["ETHUSDT"]="pending-id"
        for _ in range(3):
            self.cycle._count_risk_diagnostics(missing)
            self.assertFalse(self.cycle.consume_held_mark_snapshot_request())
        del self.cycle._pending["ETHUSDT"]
        self.assertTrue(self.cycle.consume_held_mark_snapshot_request())
        self.assertFalse(self.cycle.consume_held_mark_snapshot_request())
        self.cycle._clear_mark_snapshot_request()
        self.cycle._count_risk_diagnostics(missing)
        self.assertFalse(self.cycle.consume_held_mark_snapshot_request())

    def test_d499_held_noncausal_quote_abstains_without_stopping_50_symbol_research(self):
        self.all_closes()
        self.assertEqual(self.cycle.on_public_quote(ticker()),
                         "paper_open_pending_armed")
        self.assertEqual(
            self.cycle.on_public_quote(ticker(at=RECEIPT + 500, seq=11)),
            "paper_position_routed_for_continuous_held_monitor")
        with patch(
            "crypto_intelligence_agent.j2_j4_public_paper_cycle_d449."
            "PaperIntrahourQuoteRouter.process",
            side_effect=DataGapError("private stale public quote"),
        ):
            self.assertEqual(
                self.cycle.on_public_quote(
                    ticker(at=RECEIPT + 700, seq=12)),
                "held_quote_noncausal_abstained",
            )
        self.assertEqual(
            self.cycle.sanitized_report()["event_counts"][
                "held_quote_noncausal_abstained"], 1,
        )
        router = load_private_paper_routes(self.private)
        position = SQLitePaperPositionJournal(
            self.private / "paper-positions.sqlite"
        ).load(router.monitored_position_ids[0])
        self.assertEqual(position.filled_exit_units, 0)
        self.assertEqual(len(position.exit_orders), 0)
        # A later valid market observation resumes the same journal/position.
        self.assertEqual(
            self.cycle.on_public_quote(
                ticker(at=RECEIPT + 1200, mark="107.3", seq=13)),
            "no_new_paper_candidate",
        )
        self.assertEqual(
            len(SQLitePaperPositionJournal(
                self.private / "paper-positions.sqlite"
            ).load(router.monitored_position_ids[0]).exit_orders), 1,
        )

    def test_paper_candidate_waits_for_refreshed_contract_and_new_quote(self):
        self.all_closes()
        seen = []
        def initially_stale(quote):
            seen.append(quote.received_at_ms)
            if len(seen) == 1:
                raise DataGapError("D463 refresh not yet completed")
            return contract(quote)
        self.cycle._contract = initially_stale
        self.assertEqual(
            self.cycle.on_public_quote(ticker()),
            "public_contract_refresh_pending",
        )
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"],0)
        self.assertEqual(
            self.cycle.sanitized_report()["event_counts"].get(
                "public_contract_refresh_pending",
            ),1,
        )
        # Only the NEXT, newer quote can reserve AUTO2. No invented
        # new signal is injected and the original 50/50 WS cohort remains.
        self.assertEqual(
            self.cycle.on_public_quote(ticker(at=RECEIPT+200,seq=11)),
            "paper_open_pending_armed",
        )
        self.assertEqual(len(seen),2)
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"],1)
        self.assertFalse(self.cycle.sanitized_report()["orders_sent"])

    def test_d576_expired_candidate_stops_refresh_and_does_not_touch_ledger(self):
        self.all_closes()
        self.cycle._local_paper_positions=True
        calls=[]
        def pending(q):
            calls.append(q.received_at_ms)
            raise DataGapError("fixture pending contract")
        self.cycle._contract=pending
        self.assertEqual(self.cycle.on_public_quote(ticker()),"public_contract_refresh_pending")
        expiry=DECISION+ENTRY.max_signal_age_ms+1
        self.assertEqual(self.cycle.on_public_quote(ticker(at=expiry,seq=11)),
                         "observed_ticker_or_signal_stale")
        self.assertEqual(self.cycle.on_public_quote(ticker(at=expiry+1000,seq=12)),
                         "no_new_paper_candidate")
        self.assertEqual(calls,[RECEIPT])
        self.assertEqual(self.cycle.sanitized_report()["event_counts"]["paper_candidate_window_expired"],1)
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"],0)
        self.assertFalse((self.private/"paper-routes.json").exists())

    def test_d576_preclose_exchange_clock_does_not_consume_candidate(self):
        self.all_closes()
        q=replace(ticker(),exchange_at_ms=DECISION-1)
        self.assertEqual(self.cycle.on_public_quote(q),"paper_candidate_quote_clock_wait")
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"],0)
        self.assertEqual(self.cycle.on_public_quote(ticker(at=RECEIPT+200,seq=11)),
                         "paper_open_pending_armed")
        self.assertEqual(self.cycle.sanitized_report()["event_counts"]["paper_candidate_quote_clock_wait_seen"],1)

    def test_d568_risk_abstention_is_counted_after_contract_ready(self):
        from crypto_intelligence_agent.j4_durable_paper_risk_d452 import PaperRiskUnavailable
        self.all_closes()
        def unavailable(_):
            raise PaperRiskUnavailable("paper_risk_conditional_loss_unavailable")
        self.cycle._risk = unavailable
        self.cycle._local_paper_positions=True
        self.assertEqual(self.cycle.on_public_quote(ticker()),
                         "public_contract_or_paper_risk_unavailable")
        counts = self.cycle.sanitized_report()["event_counts"]
        self.assertEqual(counts["paper_contract_ready"], 1)
        self.assertEqual(counts["paper_risk_unavailable"], 1)
        self.assertEqual(counts["paper_risk_conditional_loss_unavailable"], 1)
        self.assertEqual(counts.get("paper_candidate_mark_retry_scheduled",0),0)
        self.assertEqual(self.cycle.on_public_quote(ticker(at=RECEIPT+2000,seq=11)),
                         "no_new_paper_candidate")
        self.assertEqual(counts.get("paper_entry_screen_attempted", 0), 0)
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"], 0)

    def test_silence_in_other_contract_prevents_entries_not_held_exits(self):
        self.all_closes(omit="BTCUSDT")
        self.assertEqual(
            self.cycle.on_public_quote(ticker()),
            "closed_cohort_incomplete",
        )
        self.assertEqual(self.cycle.sanitized_report()["held_paper_contract_count"], 0)
        # No fabricated zero-risk snapshot or PAPER OPEN when one of the 50
        # has not delivered the current confirmed candle.
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"], 0)

    def test_d565_complete_cohort_reports_stage_not_zero_signals(self):
        self.all_closes()
        prefix = "crypto_intelligence_agent.j2_j4_public_paper_cycle_d449."
        with patch(prefix + "read_bybit_closed_research_series",
                   side_effect=DataGapError("fixture history")):
            for _ in range(3):
                self.assertEqual(self.cycle._prepare(now_ms=RECEIPT), "closed_history_incomplete")
        with patch(prefix + "evaluate_observed_bybit_research",
                   side_effect=DataValidationError("fixture invalid input")):
            self.assertEqual(self.cycle._prepare(now_ms=RECEIPT), "closed_history_incomplete")
        counts = self.cycle.sanitized_report()["event_counts"]
        self.assertEqual(counts["cohort_preparation_attempted"], 1)
        self.assertEqual(counts["cohort_ws_history_rejected_seen"], 1)
        self.assertEqual(counts["cohort_indicator_evaluation_rejected_seen"], 1)
        self.assertNotIn("cohort_researched", counts)
        self.assertNotIn("cohort_technical_hypotheses", counts)
        self.assertFalse((self.private / "paper-routes.json").exists())

    def test_d566_failed_join_is_throttled_without_relaxing_gate(self):
        from crypto_intelligence_agent.j2_rest_ws_causal_warmup_d462 import CausalWarmupRejected
        self.all_closes()
        # This is a deliberately injected join failure, not a market result.
        self.cycle._rest_warmup = object()
        prefix = "crypto_intelligence_agent.j2_j4_public_paper_cycle_d449."
        with patch(prefix + "read_causal_rest_warmup_ws_cohort",
                   side_effect=CausalWarmupRejected("server_lag")) as read:
            self.assertEqual(self.cycle._prepare(now_ms=RECEIPT),"closed_history_incomplete")
            for n in range(1,100):
                self.assertEqual(self.cycle._prepare(now_ms=RECEIPT+n),"closed_history_incomplete")
            self.assertEqual(read.call_count,1)
            self.assertEqual(self.cycle._prepare(now_ms=RECEIPT+1000),"closed_history_incomplete")
            self.assertEqual(read.call_count,2)
            self.assertEqual(self.cycle._prepare(now_ms=RECEIPT+120001),"closed_cohort_stale")
            self.assertEqual(read.call_count,2)
        events=self.cycle.sanitized_report()["event_counts"]
        self.assertEqual(events["cohort_join_server_lag_seen"],1)
        self.assertNotIn("cohort_researched",events)
        self.assertFalse((self.private/"paper-routes.json").exists())

    def test_stale_cohort_abstains_and_does_not_guess_margin(self):
        self.all_closes()
        self.assertEqual(
            self.cycle.on_public_quote(ticker(at=RECEIPT + 125000)),
            "closed_cohort_stale",
        )
        self.assertEqual(self.cycle.sanitized_report()["pending_paper_open_count"], 0)

    def test_mismatched_economic_policy_rejected_before_any_io(self):
        with self.assertRaises(DataValidationError):
            PaperPublicCycleConfig(
                research=CONFIG, entry=ENTRY,
                exits=replace(EXITS, stop_distance_bps=Decimal("80")),
                limits=LIMITS, leverage=SyntheticLeverageSettings(50),
                margin_quote=Decimal("4.20"),
            )


if __name__ == "__main__":
    unittest.main()
