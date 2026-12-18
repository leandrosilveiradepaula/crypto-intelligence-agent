"""D570 local PAPER concurrency gates and fill-time portfolio caps."""
from dataclasses import replace
from decimal import Decimal
import json
import os
from pathlib import Path
import tempfile
import unittest

from crypto_intelligence_agent.j2_observed_paper_entry_d447 import reserve_observed_paper_entry
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import (
    arm_observed_paper_entry,materialize_observed_paper_entry,
)
from crypto_intelligence_agent.j4_durable_paper_risk_d452 import DurablePaperRiskSource
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import load_private_paper_routes
from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal
from crypto_intelligence_agent.paper_position_reservations import SQLitePaperPositionJournal
from crypto_intelligence_agent.synthetic_order_lifecycle import PaperOrderStatus
from test_j2_observed_paper_entry_d447 import inputs
from test_j4_automatic_entry_materializer_d448 import POLICY

@unittest.skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,
                     "owner-only POSIX journals")
class D570AdmissionTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home=Path(tmp.name)
        self.home.chmod(0o700)
        self.orders=SQLitePaperOrderJournal(self.home/"paper-orders.sqlite")
        self.pos=self.home/"paper-positions.sqlite"
        SQLitePaperPositionJournal(self.pos)
        self.orders.path.chmod(0o600)
        self.pos.chmod(0o600)
        self.risk=DurablePaperRiskSource(private_paper_directory=self.home,
                                         allow_conditional_daily_loss=True)

    def args(self,symbol,offset=0):
        a=inputs()
        if symbol!=a["quote"].symbol:
            a["series"]=replace(a["series"],candles=tuple(
                replace(c,symbol=symbol) for c in a["series"].candles))
            a["margin"]=replace(a["margin"],contract=replace(a["margin"].contract,symbol=symbol))
        q=replace(a["quote"],symbol=symbol,received_at_ms=a["now_ms"]+offset,
                  exchange_at_ms=a["quote"].exchange_at_ms+offset,
                  cross_sequence=a["quote"].cross_sequence+offset)
        self.risk.observe_public_quote(q)
        a.update(quote=q,now_ms=q.received_at_ms,observation=self.risk(q))
        return a

    def reserve(self,a,local=True):
        return reserve_observed_paper_entry(
            **a,journal=self.orders,position_journal_path=self.pos,
            allow_routed_paper_positions=local)

    def arm(self,result):
        self.assertEqual(result.status,"paper_open_intent_reserved_only")
        arm_observed_paper_entry(private_paper_directory=self.home,intent_id=result.intent_id,
                                 policy=POLICY,allow_paper_entry_strategy=True)
        return result.intent_id

    def fill(self,intent_id,a,*,limits=None):
        q=replace(a["quote"],received_at_ms=a["now_ms"]+500,
                  exchange_at_ms=a["quote"].exchange_at_ms+500,
                  cross_sequence=a["quote"].cross_sequence+500,
                  bid_size=Decimal(20),ask_size=Decimal(20))
        self.risk.observe_public_quote(q)
        return materialize_observed_paper_entry(
            private_paper_directory=self.home,intent_id=intent_id,quote=q,
            as_of_ms=q.received_at_ms,enable_hypothetical_open_fill=True,
            concurrent_risk_source=self.risk,concurrent_risk_limits=limits or a["limits"])

    def first(self):
        a=self.args("BTCUSDT")
        pid=self.arm(self.reserve(a))
        self.assertEqual(self.fill(pid,a)["status"],"paper_position_routed_for_continuous_held_monitor")

    def test_d603_batch_financial_read_matches_single_with_one_schema_check(self):
        from unittest.mock import patch
        from crypto_intelligence_agent.j4_paper_conditional_pnl_d454 import (
            conditional_paper_pnl_from_existing_fills,
            conditional_paper_pnls_from_existing_fills,
        )
        from crypto_intelligence_agent.paper_open_health import _verify_locked_order_schema
        from crypto_intelligence_agent.paper_position_reservations import _balance
        from crypto_intelligence_agent.market_data import DataValidationError
        from scripts.serve_paper_profile_lab_d487 import _project_positions
        self.first()
        a = self.args("ETHUSDT", 1000)
        pid = self.arm(self.reserve(a))
        self.assertEqual(self.fill(pid, a)["status"],
                         "paper_position_routed_for_continuous_held_monitor")
        ids = tuple(load_private_paper_routes(self.home).monitored_position_ids)
        self.assertEqual(len(ids), 2)
        expected = tuple(conditional_paper_pnl_from_existing_fills(
            private_paper_directory=self.home, position_id=pid,
        ) for pid in ids)
        with patch("crypto_intelligence_agent.paper_open_health._verify_locked_order_schema",
                   wraps=_verify_locked_order_schema) as verify, \
             patch("crypto_intelligence_agent.paper_position_reservations._balance",
                   wraps=_balance) as replay:
            actual = conditional_paper_pnls_from_existing_fills(
                private_paper_directory=self.home, position_ids=ids,
            )
        self.assertEqual(verify.call_count, 1)
        self.assertEqual(replay.call_count, len(ids))
        self.assertEqual(actual, expected)
        from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_traces
        with patch("crypto_intelligence_agent.paper_position_reservations._balance",
                   wraps=_balance) as replay:
            traces, _ = read_traces(self.home)
        self.assertEqual(len(traces), len(ids))
        self.assertEqual(replay.call_count, len(ids))
        projected = _project_positions(directory=self.home, position_ids=ids)
        self.assertEqual([x["cost_breakdown"] for x in projected],
                         [x.sanitized_report()["cost_breakdown"] for x in expected])
        with self.assertRaises(DataValidationError):
            conditional_paper_pnls_from_existing_fills(
                private_paper_directory=self.home, position_ids=(ids[0], ids[0]),
            )
        # A malformed unselected receipt must still prevent a batch result.
        import sqlite3
        with sqlite3.connect(self.orders.path) as conn:
            conn.execute("INSERT INTO paper_order_meta(key,value) VALUES (?,?)",
                         ("unknown_d603_fixture_key", "invalid"))
        with self.assertRaises(DataValidationError):
            conditional_paper_pnls_from_existing_fills(
                private_paper_directory=self.home, position_ids=(ids[0],),
            )

    def test_legacy_still_blocks_and_local_requires_exact_route(self):
        self.first()
        a=self.args("ETHUSDT",1000)
        self.assertEqual(self.reserve(a,local=False).status,
                         "paper_health_denied_paper_open_unverified_protection")
        path=self.home/"paper-routes.json"
        d=json.loads(path.read_text())
        d["positions"][0]["stop_mark_price"]="98.0"
        path.write_text(json.dumps(d))
        self.assertEqual(self.reserve(a).status,"paper_health_denied_paper_local_route_unavailable")
        self.assertEqual(len(load_private_paper_routes(self.home).monitored_symbols),1)

    def test_financial_batch_and_portfolio_refuse_corrupt_position_index(self):
        import sqlite3
        from crypto_intelligence_agent.market_data import DataValidationError
        from crypto_intelligence_agent.j4_paper_conditional_pnl_d454 import (
            conditional_paper_pnls_from_existing_fills,
        )
        from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_traces
        self.first()
        ids=tuple(load_private_paper_routes(self.home).monitored_position_ids)
        self.assertEqual(len(ids),1)
        with sqlite3.connect(self.pos) as conn:
            conn.execute("DELETE FROM paper_position_order_ids WHERE position_id=?",(ids[0],))
        with self.assertRaises(DataValidationError):
            conditional_paper_pnls_from_existing_fills(
                private_paper_directory=self.home,position_ids=ids)
        with self.assertRaises(DataValidationError):
            read_traces(self.home)

    def test_portfolio_recheck_at_fill_blocks_without_new_position(self):
        self.first()
        a=self.args("ETHUSDT",1000)
        pid=self.arm(self.reserve(a))
        small=replace(a["limits"],max_order_notional_quote=Decimal("300"),
                      max_symbol_exposure_quote=Decimal("400"),max_portfolio_exposure_quote=Decimal("400"))
        self.assertEqual(self.fill(pid,a,limits=small)["status"],"paper_entry_fill_risk_denied")
        self.assertEqual(self.orders.load(pid).snapshot.status,PaperOrderStatus.PENDING)
        self.assertEqual(load_private_paper_routes(self.home).monitored_symbols,frozenset({"BTCUSDT"}))

    def test_other_pending_and_fresh_mark_requirements(self):
        self.first()
        a=self.args("ETHUSDT",1000)
        pid=self.arm(self.reserve(a))
        b=self.args("SOLUSDT",1200)
        b["limits"]=replace(b["limits"],max_pending_open_orders=2)
        # D447 runs the normal risk screen before the locked health check.
        # The pending entry must still block any OTHER candidate.
        self.assertEqual(self.reserve(b).status,"paper_margin_denied_paper_risk_gate_blocked")
        from crypto_intelligence_agent.paper_open_health import _audit_paper_open_health_locked
        from crypto_intelligence_agent.market_data import DataValidationError
        intent=self.orders.load(pid).intent
        foreign=replace(intent,intent_id="fixture_observed_open_"+"e"*24)
        with self.orders._transaction() as conn:
            h=_audit_paper_open_health_locked(conn,self.orders.path,self.pos,
                decision_at_ms=b["now_ms"],local_paper_intent=foreign,local_paper_fill=True)
        self.assertEqual(h.reason,"paper_local_open_pending_conflict")
        self.assertTrue(self.risk(a["quote"]).unresolved_open_exists)
        self.assertFalse(self.risk.for_pending_fill(a["quote"],intent).unresolved_open_exists)
        with self.assertRaises(DataValidationError):
            self.risk.for_pending_fill(a["quote"],foreign)
        self.risk.reset_market_session()
        self.assertEqual(self.fill(pid,a)["status"],"paper_entry_fill_risk_unavailable")
        self.assertEqual(self.orders.load(pid).snapshot.status,PaperOrderStatus.PENDING)

    def test_d639_stale_pending_fill_never_writes_and_expiry_stays_terminal(self):
        from unittest.mock import patch
        a=self.args("ETHUSDT")
        pid=self.arm(self.reserve(a))
        q=replace(a["quote"],received_at_ms=a["now_ms"]+500,
                  exchange_at_ms=a["quote"].exchange_at_ms+500,
                  cross_sequence=a["quote"].cross_sequence+500,
                  mark_observed_at_ms=a["now_ms"]-3001,
                  bid_size=Decimal(20),ask_size=Decimal(20))
        self.risk.observe_public_quote(q)
        def materialize(quote):
            return materialize_observed_paper_entry(
                private_paper_directory=self.home,intent_id=pid,quote=quote,
                as_of_ms=quote.received_at_ms,enable_hypothetical_open_fill=True,
                concurrent_risk_source=self.risk,concurrent_risk_limits=a["limits"])
        with patch.object(self.risk,"_read_local",side_effect=AssertionError("unnecessary risk replay")):
            out=materialize(q)
            self.assertEqual(out["status"],"paper_entry_fill_risk_unavailable")
            self.assertEqual(out["d639_risk_diagnostics"],
                ("fill_candidate_mark_missing","fill_full_replay_avoided"))
            self.assertEqual(self.orders.load(pid).events,())
            later=replace(q,received_at_ms=a["now_ms"]+POLICY.max_fill_wait_ms+1,
                          exchange_at_ms=a["now_ms"]+POLICY.max_fill_wait_ms,
                          cross_sequence=q.cross_sequence+100)
            self.risk.observe_public_quote(later)
            self.assertEqual(materialize(later)["status"],"paper_open_expired_cancelled")
        self.assertEqual(self.orders.load(pid).snapshot.status,PaperOrderStatus.CANCELLED)

    def test_local_second_position_and_no_same_symbol_admission(self):
        self.first()
        a=self.args("ETHUSDT",1000)
        pid=self.arm(self.reserve(a))
        self.assertEqual(self.fill(pid,a)["status"],"paper_position_routed_for_continuous_held_monitor")
        self.assertEqual(load_private_paper_routes(self.home).monitored_symbols,
                         frozenset({"BTCUSDT","ETHUSDT"}))
        from crypto_intelligence_agent.paper_open_health import _audit_paper_open_health_locked
        other=replace(self.orders.load(pid).intent,intent_id="fixture_observed_open_"+"f"*24)
        with self.orders._transaction() as conn:
            h=_audit_paper_open_health_locked(conn,self.orders.path,self.pos,
                 decision_at_ms=a["now_ms"]+500,local_paper_intent=other)
        self.assertFalse(h.new_open_allowed)
        self.assertEqual(h.reason,"paper_local_symbol_already_held")
        self.assertTrue(h.unverified_protection)
        self.assertFalse(h.native_stop_verified)

if __name__=="__main__":
    unittest.main()
