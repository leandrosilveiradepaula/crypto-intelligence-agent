"""D452: risk measured from replayed AUTO2/AUTO4, no invented PnL or market."""
from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
import os
from pathlib import Path
import tempfile
import unittest

from crypto_intelligence_agent.j2_observed_paper_entry_d447 import reserve_observed_paper_entry
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import (
    arm_observed_paper_entry, materialize_observed_paper_entry,
)
from crypto_intelligence_agent.j4_durable_paper_risk_d452 import (
    DurablePaperRiskSource, PaperRiskUnavailable,
)
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import load_private_paper_routes
from crypto_intelligence_agent.j4_paper_conditional_pnl_d454 import conditional_paper_pnl_from_existing_fills
from crypto_intelligence_agent.paper_risk_gate import evaluate_paper_risk, PaperRiskReason
from crypto_intelligence_agent.market_data import DataGapError, DataValidationError
from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal
from crypto_intelligence_agent.paper_position_reservations import SQLitePaperPositionJournal
from test_j2_observed_paper_entry_d447 import inputs
from test_j4_automatic_entry_materializer_d448 import POLICY


@unittest.skipUnless(os.name == "posix" and hasattr(os, "geteuid")
                     and os.geteuid() != 0, "D452 owner-only POSIX PAPER store")
class DurablePaperRiskTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="cia-d452-")
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.home.chmod(0o700)
        self.order_file = self.home / "paper-orders.sqlite"
        self.position_file = self.home / "paper-positions.sqlite"
        self.orders = SQLitePaperOrderJournal(self.order_file)
        self.positions = SQLitePaperPositionJournal(self.position_file)
        self.order_file.chmod(0o600)
        self.position_file.chmod(0o600)
        self.source = DurablePaperRiskSource(
            private_paper_directory=self.home,
        )
        self.args = inputs()
        self.q = self.args["quote"]

    def open_pending(self):
        report = reserve_observed_paper_entry(
            **self.args, journal=self.orders,
            position_journal_path=self.position_file,
        )
        self.assertEqual(report.status, "paper_open_intent_reserved_only")
        return report.intent_id

    def simulate_fill(self, intent_id):
        arm_observed_paper_entry(
            private_paper_directory=self.home,
            intent_id=intent_id, policy=POLICY,
            allow_paper_entry_strategy=True,
        )
        q = replace(self.q,
                    exchange_at_ms=self.q.exchange_at_ms + 500,
                    received_at_ms=self.q.received_at_ms + 500,
                    cross_sequence=self.q.cross_sequence + 1,
                    bid_size=Decimal(20), ask_size=Decimal(20))
        r = materialize_observed_paper_entry(
            private_paper_directory=self.home, intent_id=intent_id,
            quote=q, as_of_ms=q.received_at_ms,
            enable_hypothetical_open_fill=True,
        )
        self.assertEqual(r["status"],
                         "paper_position_routed_for_continuous_held_monitor")
        return q

    def test_virgin_durable_ledger_is_only_provable_zero_pnl_case(self):
        self.source.observe_public_quote(self.q)
        state = self.source.inspect(self.q)
        self.assertEqual(state.symbol_exposure_quote, 0)
        self.assertEqual(state.portfolio_exposure_quote, 0)
        self.assertEqual(state.pending_open_orders, 0)
        self.assertTrue(state.realized_loss_known_zero)
        self.assertTrue(state.mark_coverage_complete)
        risk = self.source(self.q)
        self.assertEqual(risk.realized_loss_today_quote, Decimal(0))
        self.assertEqual(risk.mark_price_quote, self.q.mark_price)
        self.assertFalse(risk.kill_switch_active)
        self.assertFalse(state.sanitized_report()["venue_account_authenticated"])
        self.assertFalse(state.sanitized_report()["orders_sent"])

    def test_one_open_pending_is_read_from_auto2_not_fake_default(self):
        self.open_pending()
        self.source.observe_public_quote(self.q)
        state = self.source.inspect(self.q)
        self.assertEqual(state.pending_open_orders, 1)
        self.assertTrue(state.realized_loss_known_zero)
        self.assertEqual(self.source(self.q).pending_open_orders, 1)

    def test_filled_open_replays_actual_exposure_and_blocks_unavailable_loss(self):
        intent_id = self.open_pending()
        q = self.simulate_fill(intent_id)
        self.source.observe_public_quote(q)
        state = self.source.inspect(q)
        self.assertEqual(state.symbol_exposure_quote, Decimal("250.0"))
        self.assertEqual(state.portfolio_exposure_quote, Decimal("250.0"))
        self.assertEqual(state.filled_open_count, 1)
        self.assertEqual(state.filled_exit_count, 0)
        self.assertFalse(state.realized_loss_known_zero)
        with self.assertRaises(DataGapError):
            self.source(q)
        # No prices are restored magically from SQLite after restart.
        restarted = DurablePaperRiskSource(
            private_paper_directory=self.home,
        )
        with self.assertRaises(DataGapError):
            restarted.inspect(q)
        restarted.observe_public_quote(q)
        self.assertEqual(
            restarted.inspect(q).portfolio_exposure_quote, Decimal("250.0"),
        )

    def conditional_source(self):
        return DurablePaperRiskSource(
            private_paper_directory=self.home, allow_conditional_daily_loss=True,
        )

    def test_d568_priced_open_debits_cost_and_respects_daily_loss_cap(self):
        intent_id = self.open_pending()
        q = self.simulate_fill(intent_id)
        source = self.conditional_source()
        source.observe_public_quote(q)
        fill = self.orders.load(intent_id).events[0]
        expected = (fill.filled_units * fill.hypothetical_reference_price_quote *
                    (POLICY.entry_fee_bps + POLICY.entry_adverse_slippage_bps) / Decimal(10000))
        state = source.inspect(q)
        self.assertFalse(state.realized_loss_known_zero)
        self.assertEqual(state.conditional_daily_loss_quote, expected)
        self.assertFalse(state.sanitized_report()["funding_settlement_verified"])
        risk = source(q)
        self.assertEqual(risk.realized_loss_today_quote, expected)
        limits = replace(self.args["limits"], max_realized_loss_today_quote=expected)
        decision = evaluate_paper_risk(
            self.orders.load(intent_id).intent, limits, risk, decision_at_ms=q.received_at_ms,
        )
        self.assertEqual(decision.reason, PaperRiskReason.LOSS_LIMIT)
        self.assertFalse(decision.allowed_for_paper_only)
        restarted = self.conditional_source()
        restarted.observe_public_quote(q)
        self.assertEqual(restarted(q), risk)

    def test_d568_closed_loss_matches_priced_fills_then_rolls_utc_day(self):
        intent_id = self.open_pending()
        q = self.simulate_fill(intent_id)
        router = load_private_paper_routes(self.home, enable_hypothetical_exit_fills=True)
        pid = router.monitored_position_ids[0]
        hit = replace(q, exchange_at_ms=q.exchange_at_ms+1200,
                      received_at_ms=q.received_at_ms+1200,
                      cross_sequence=q.cross_sequence+1,
                      mark_price=Decimal("99.3"), last_price=Decimal("99.3"),
                      bid_price=Decimal("99.2"), ask_price=Decimal("99.4"))
        router.process(hit)
        later = replace(hit, exchange_at_ms=hit.exchange_at_ms+500,
                        received_at_ms=hit.received_at_ms+500,
                        cross_sequence=hit.cross_sequence+1)
        router.process(later)
        self.assertEqual(self.positions.load(pid).confirmed_remaining_units, 0)
        priced = conditional_paper_pnl_from_existing_fills(
            private_paper_directory=self.home, position_id=pid,
        )
        self.assertLess(priced.conditional_realized_before_funding_quote, 0)
        source = self.conditional_source()
        source.observe_public_quote(later)
        self.assertEqual(source(later).realized_loss_today_quote,
                         -priced.conditional_realized_before_funding_quote)
        midnight = (later.received_at_ms // 86_400_000 + 1) * 86_400_000
        next_day = replace(later, received_at_ms=midnight+200,
                           exchange_at_ms=midnight+100, cross_sequence=later.cross_sequence+1)
        source.observe_public_quote(next_day)
        self.assertFalse(source.inspect(next_day).realized_loss_known_zero)
        self.assertEqual(source(next_day).realized_loss_today_quote, 0)

    def test_d568_missing_original_plan_does_not_invent_zero(self):
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import _plan_filename
        intent_id = self.open_pending()
        q = self.simulate_fill(intent_id)
        (self.home / _plan_filename(intent_id)).unlink()
        source = self.conditional_source()
        source.observe_public_quote(q)
        self.assertIsNone(source.inspect(q).conditional_daily_loss_quote)
        with self.assertRaises(PaperRiskUnavailable) as exc:
            source(q)
        self.assertEqual(exc.exception.reason, "paper_risk_conditional_loss_unavailable")

    def test_kill_switch_is_existing_journal_state_not_input_zero(self):
        self.source.observe_public_quote(self.q)
        self.orders.set_local_kill_switch(
            pause=True, expected_sequence=0,
            changed_at_ms=self.q.received_at_ms - 10,
        )
        actual = self.source(self.q)
        self.assertTrue(actual.kill_switch_active)
        self.assertTrue(self.source.inspect(self.q).kill_switch_active)

    def test_d639_stale_candidate_denied_without_replay_but_inspection_still_full(self):
        from unittest.mock import patch
        q=replace(self.q,mark_observed_at_ms=self.q.received_at_ms-3001)
        self.source.observe_public_quote(q)
        original=self.source._read_local
        with patch.object(self.source,"_read_local",wraps=original) as read:
            with self.assertRaises(PaperRiskUnavailable) as exc:
                self.source(q)
            self.assertEqual(exc.exception.reason,"paper_risk_mark_coverage_missing")
            self.assertEqual(exc.exception.diagnostic_counters("admission"),
                ("admission_candidate_mark_missing","admission_full_replay_avoided"))
            read.assert_not_called()
            checked=self.source.inspect(q)
            self.assertFalse(checked.mark_coverage_complete)
            self.assertEqual(checked.mark_coverage_detail,"candidate_mark_missing")
            read.assert_called_once_with(q)
            fresh=replace(q,exchange_at_ms=q.exchange_at_ms+1,
                received_at_ms=q.received_at_ms+1,cross_sequence=q.cross_sequence+1,
                mark_observed_at_ms=q.exchange_at_ms+1)
            self.source.observe_public_quote(fresh)
            self.assertEqual(self.source(fresh),self.source._observation(fresh,self.source.inspect(fresh)))
            self.assertEqual(read.call_count,3)
            with self.assertRaises(DataGapError):
                self.source(q) # stale object is no longer the accepted quote
            self.assertEqual(read.call_count,3)
        self.source.reset_market_session()
        with self.assertRaises(DataGapError):
            self.source(fresh)

    def test_known_missing_held_mark_skips_replay_but_never_authorizes(self):
        from unittest.mock import patch
        intent_id = self.open_pending()
        held = self.simulate_fill(intent_id)
        self.source.observe_public_quote(held)
        self.source.inspect(held)  # validated inventory seeds a negative-only hint
        self.source.reset_market_session()
        candidate = replace(held, symbol='ETHUSDT',
                            exchange_at_ms=held.exchange_at_ms+1000,
                            received_at_ms=held.received_at_ms+1000,
                            cross_sequence=held.cross_sequence+1)
        self.source.observe_public_quote(candidate)
        original = self.source._read_local
        with patch.object(self.source, '_read_local', wraps=original) as read:
            with self.assertRaises(PaperRiskUnavailable) as exc:
                self.source(candidate)
            self.assertEqual(exc.exception.mark_detail, 'held_mark_missing')
            read.assert_not_called()
            # A changed journal invalidates the hint: the full replay is
            # mandatory, even when the earlier negative looked conclusive.
            before = self.position_file.stat().st_mtime_ns
            os.utime(self.position_file, ns=(before+1_000_000, before+1_000_000))
            with self.assertRaises(PaperRiskUnavailable):
                self.source(candidate)
            read.assert_called_once_with(candidate)

    def test_fresh_held_mark_still_requires_complete_risk_replay(self):
        from unittest.mock import patch
        intent_id = self.open_pending()
        held = self.simulate_fill(intent_id)
        self.source.observe_public_quote(held)
        self.source.inspect(held)
        with patch.object(self.source, '_read_local', wraps=self.source._read_local) as read:
            with self.assertRaises(DataGapError):
                self.source(held)  # local PnL remains unavailable; no shortcut
            read.assert_called_once_with(held)

    def test_d639_diagnostic_schema_never_includes_provider_text(self):
        from crypto_intelligence_agent.j4_durable_paper_risk_d452 import (
            D639_RISK_COUNTERS,bounded_risk_diagnostics,
        )
        value=dict.fromkeys(D639_RISK_COUNTERS,0)
        self.assertEqual(bounded_risk_diagnostics(value),value)
        self.assertIsNone(bounded_risk_diagnostics({**value,"private":"bad"}))
        self.assertIsNone(bounded_risk_diagnostics({**value,"fill_candidate_mark_missing":True}))
        self.assertIsNone(bounded_risk_diagnostics({**value,"fill_full_replay_avoided":1}))
        with self.assertRaises(DataValidationError):
            PaperRiskUnavailable("paper_risk_mark_coverage_missing",mark_detail="private")
        with self.assertRaises(DataValidationError):
            PaperRiskUnavailable("paper_risk_mark_coverage_missing",mark_detail="held_mark_missing",replay_skipped=True)

    def test_paper_admission_accepts_only_bound_continuous_delta_state(self):
        from crypto_intelligence_agent.bybit_public_ticker_state_d385 import (
            BybitPublicTickerBook, causal_mark_clock,
        )
        from test_bybit_public_ticker_state_d385 import NOW, ticker
        b = BybitPublicTickerBook(ranked_symbols=("BTCUSDT",), universe_at_ms=NOW-1000)
        b.begin_acknowledged_session()
        b.ingest(ticker(ts=NOW-100), received_at_ms=NOW)
        for i in range(1,6):
            quote=b.ingest(ticker(kind="delta",cs=10+i,ts=NOW+i*1000,
                                  bid1Price="99.9"),received_at_ms=NOW+i*1000+10)
        self.assertIsNone(causal_mark_clock(quote,as_of_ms=quote.received_at_ms,
                                            max_age_ms=3000))
        self.source.observe_public_quote(quote)
        with self.assertRaises(PaperRiskUnavailable):
            self.source(quote)  # No bound book remains fail-closed.
        self.source.bind_ticker_book(b)
        result=self.source(quote)
        self.assertEqual(result.mark_price_quote,quote.mark_price)
        # Cloned/forged quote cannot replace exact object in the bound book.
        forged=replace(quote)
        self.source.observe_public_quote(forged)
        with self.assertRaises(PaperRiskUnavailable):
            self.source(forged)
        self.source.reset_market_session()
        b.mark_disconnected()
        with self.assertRaises(DataGapError):
            self.source(quote)

    def test_rebinding_requires_disconnected_book_and_discards_old_quotes(self):
        from crypto_intelligence_agent.bybit_public_ticker_state_d385 import BybitPublicTickerBook
        from test_bybit_public_ticker_state_d385 import NOW, ticker
        first = BybitPublicTickerBook(ranked_symbols=("BTCUSDT",), universe_at_ms=NOW-1000)
        second = BybitPublicTickerBook(ranked_symbols=("BTCUSDT",), universe_at_ms=NOW-1000)
        first.begin_acknowledged_session()
        quote = first.ingest(ticker(), received_at_ms=NOW)
        self.source.bind_ticker_book(first)
        self.source.observe_public_quote(quote)
        with self.assertRaises(DataValidationError):
            self.source.bind_ticker_book(second)
        first.mark_disconnected()
        self.source.bind_ticker_book(second)
        with self.assertRaises(DataGapError):
            self.source(quote)

    def test_continuous_delta_covers_existing_paper_position_for_admission(self):
        from crypto_intelligence_agent.bybit_public_ticker_state_d385 import BybitPublicTickerBook
        from test_bybit_public_ticker_state_d385 import NOW, ticker
        intent = self.open_pending()
        self.simulate_fill(intent)
        source = self.conditional_source()
        b = BybitPublicTickerBook(ranked_symbols=("BTCUSDT",), universe_at_ms=NOW-1000)
        b.begin_acknowledged_session()
        b.ingest(ticker(), received_at_ms=NOW)
        for i in range(1, 6):
            quote = b.ingest(ticker(kind="delta", cs=10+i, ts=NOW+i*1000,
                                    bid1Price="99.9"), received_at_ms=NOW+i*1000+10)
        source.observe_public_quote(quote)
        self.assertFalse(source.inspect(quote).mark_coverage_complete)
        source.bind_ticker_book(b)
        state = source.inspect(quote)
        self.assertTrue(state.mark_coverage_complete)
        self.assertGreater(state.portfolio_exposure_quote, 0)
        self.assertGreater(source(quote).portfolio_exposure_quote, 0)

    def test_continuous_delta_is_accepted_for_exact_pending_paper_fill(self):
        from crypto_intelligence_agent.bybit_public_ticker_state_d385 import BybitPublicTickerBook
        from test_bybit_public_ticker_state_d385 import NOW, ticker
        intent_id = self.open_pending()
        intent = self.orders.load(intent_id).intent
        source = self.conditional_source()
        b = BybitPublicTickerBook(ranked_symbols=("BTCUSDT",), universe_at_ms=NOW-1000)
        b.begin_acknowledged_session()
        b.ingest(ticker(), received_at_ms=NOW)
        for i in range(1, 6):
            quote = b.ingest(ticker(kind="delta", cs=10+i, ts=NOW+i*1000,
                                    bid1Price="99.9"), received_at_ms=NOW+i*1000+10)
        source.observe_public_quote(quote)
        with self.assertRaises(PaperRiskUnavailable):
            source.for_pending_fill(quote, intent)
        source.bind_ticker_book(b)
        observation = source.for_pending_fill(quote, intent)
        self.assertEqual(observation.mark_price_quote, quote.mark_price)
        self.assertEqual(observation.pending_open_orders, 0)
        self.assertEqual(self.orders.load(intent_id).intent, intent)

    def test_without_ticker_or_after_session_reset_risk_fails_closed(self):
        with self.assertRaises(DataGapError):
            self.source(self.q)
        self.source.observe_public_quote(self.q)
        self.source.reset_market_session()
        with self.assertRaises(DataGapError):
            self.source(self.q)


if __name__ == "__main__":
    unittest.main()
