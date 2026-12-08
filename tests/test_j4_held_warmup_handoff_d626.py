"""D626 deterministic thread handoff and fresh mark coverage accounting."""
from dataclasses import replace
from threading import Event
from unittest import TestCase
from crypto_intelligence_agent.j4_held_warmup_handoff_d626 import HeldWarmupHandoff
from crypto_intelligence_agent.market_data import DataValidationError
from test_j2_observed_paper_entry_d447 import inputs

class HeldWarmupTests(TestCase):
    def test_join_before_primary_and_gap_is_not_continuity(self):
        q=inputs("LONG")["quote"]
        start=q.exchange_at_ms
        q=replace(q,mark_observed_at_ms=start)
        entered=Event();ended=Event()
        def observe(stop,witness):
            witness(q)
            entered.set()
            import time
            while not stop():
                time.sleep(.001)
            ended.set()
            return {"status":"held_paper_lease_stopped","orders_sent":False,
                    "held_financial_quote_callbacks":1,"ticker_acks":1,
                    "session_continues_after_return":False}
        h=HeldWarmupHandoff(initial_symbols=frozenset({q.symbol,"ETHUSDT"}),
                 operation=observe,wall_ms=lambda:start).start()
        self.assertTrue(entered.wait(2))
        with self.assertRaises(DataValidationError):
            h.begin_main(frozenset({q.symbol}))
        h.stop_and_join()
        self.assertTrue(ended.is_set())
        h.begin_main(frozenset({q.symbol,"ETHUSDT"}))
        h.witness_primary(replace(q,exchange_at_ms=start+5000,received_at_ms=start+5100,
                                 mark_observed_at_ms=start))
        self.assertEqual(h.report()["primary_held_symbols_with_fresh_mark"],0)
        h.witness_primary(replace(q,exchange_at_ms=start+5000,received_at_ms=start+5100,
                                 mark_observed_at_ms=start+5000))
        report=h.report()
        self.assertEqual(report["max_observed_handoff_gap_ms"],5000)
        self.assertEqual(report["handoff_pairs_missing_witness"],1)
        self.assertEqual(report["handoff_gaps_over_3s"],1)
        self.assertFalse(report["uninterrupted_coverage_verified"])
        self.assertTrue(report["held_writer_joined"])

    def test_empty_and_failure_do_not_create_open_positions(self):
        h=HeldWarmupHandoff(initial_symbols=frozenset(),operation=lambda s,w:self.fail("unexpected"),
                           wall_ms=lambda:100).start()
        h.stop_and_join()
        h.begin_main(frozenset())
        self.assertEqual(h.report()["warmup_held_leases"],0)
        self.assertFalse(h.report()["orders_sent"])
        def bad(s,w):
            raise OSError("fixture")
        h=HeldWarmupHandoff(initial_symbols=frozenset({"BTCUSDT"}),operation=bad,
                           wall_ms=lambda:100).start()
        h.worker.join()
        h.stop_and_join()
        self.assertTrue(h.report()["warmup_failure"])
        h.begin_main(frozenset({"ETHUSDT"}))
        self.assertEqual(h.report()["held_closed_during_warmup"],1)
        self.assertEqual(h.report()["recovered_held_without_warmup_scope"],1)
        self.assertEqual(h.report()["handoff_pairs_missing_witness"],1)
        with self.assertRaises(DataValidationError):
            h.begin_main(frozenset())

    def test_live_checkpoint_only_first_and_complete_held_scope(self):
        q=inputs("LONG")["quote"]
        q=replace(q,mark_observed_at_ms=q.exchange_at_ms)
        h=HeldWarmupHandoff(initial_symbols=frozenset(),operation=lambda s,w:None,
                            wall_ms=lambda:q.received_at_ms).start()
        h.stop_and_join()
        symbols=frozenset({q.symbol,'ETHUSDT','SOLUSDT'})
        h.begin_main(symbols)
        self.assertFalse(h.witness_primary(replace(q,symbol='XRPUSDT')))
        self.assertTrue(h.witness_primary(q))
        self.assertFalse(h.witness_primary(q))
        self.assertFalse(h.witness_primary(replace(q,symbol='ETHUSDT')))
        self.assertTrue(h.witness_primary(replace(q,symbol='SOLUSDT')))
        self.assertEqual(h.report()['primary_held_symbols_with_fresh_mark'],3)
        self.assertFalse(h.report()['uninterrupted_coverage_verified'])
