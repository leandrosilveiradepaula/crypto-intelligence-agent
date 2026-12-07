"""D623 optional policy and real PAPER stop-first path on isolated owner journals."""
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
import os
import tempfile
import unittest

from test_j2_observed_paper_entry_d447 import inputs
from test_j4_automatic_entry_materializer_d448 import POLICY
from crypto_intelligence_agent.j2_observed_paper_entry_d447 import reserve_observed_paper_entry
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import (
    _policy_payload, _read_policy, arm_observed_paper_entry, materialize_observed_paper_entry,
)
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import load_private_paper_routes
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_protected_trace
from crypto_intelligence_agent.j4_paper_protection_finance_d622 import protective_ratchet
from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal
from crypto_intelligence_agent.paper_position_reservations import SQLitePaperPositionJournal
from crypto_intelligence_agent.paper_intrahour_coordinator_d389 import PaperIntrahourDecision
from crypto_intelligence_agent.market_data import DataValidationError


class ProtectionPolicyTests(unittest.TestCase):
    def test_default_bytes_unchanged_and_explicit_boolean(self):
        original=_policy_payload(POLICY)
        self.assertNotIn("protect_partial_profit",original)
        self.assertFalse(_read_policy(original).protect_partial_profit)
        policy=replace(POLICY,protect_partial_profit=True)
        self.assertEqual(_read_policy(_policy_payload(policy)),policy)
        for invalid in (False,1,"true",None):
            with self.assertRaises(DataValidationError):
                _read_policy({**original,"protect_partial_profit":invalid})


@unittest.skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,
                     "isolated owner-only journals")
class PartialProtectionLifecycleTests(unittest.TestCase):
    def test_restart_and_confirmed_partial_stop_first_long_short(self):
        for side in ("LONG","SHORT"):
            with self.subTest(side=side),tempfile.TemporaryDirectory(prefix="cia-d623-") as tmp:
                home=Path(tmp)
                home.chmod(0o700)
                op=home/"paper-orders.sqlite"
                pp=home/"paper-positions.sqlite"
                orders=SQLitePaperOrderJournal(op)
                positions=SQLitePaperPositionJournal(pp)
                op.chmod(0o600);pp.chmod(0o600)
                args=inputs(side)
                entry=reserve_observed_paper_entry(**args,journal=orders,position_journal_path=pp)
                arm_observed_paper_entry(private_paper_directory=home,intent_id=entry.intent_id,
                      policy=replace(POLICY,protect_partial_profit=True,stop_distance_bps=D(150)),allow_paper_entry_strategy=True)
                first=args["quote"]
                fill=replace(first,exchange_at_ms=args["now_ms"]+400,
                    received_at_ms=args["now_ms"]+500,cross_sequence=first.cross_sequence+1,
                    bid_size=D(20),ask_size=D(20))
                done=materialize_observed_paper_entry(private_paper_directory=home,intent_id=entry.intent_id,
                    quote=fill,as_of_ms=fill.received_at_ms,enable_hypothetical_open_fill=True)
                self.assertTrue(done["hypothetical_open_fill_written"])
                router=load_private_paper_routes(home,enable_hypothetical_exit_fills=True)
                pid=router.monitored_position_ids[0]
                route=router.route_for_position(pid)
                self.assertTrue(route.protect_partial_profit)
                self.assertEqual(router.sanitized_report()["partial_profit_protection_routes"],1)
                self.assertEqual(router._effective_stop(route),route.stop_rule)
                target=D("102.4" if side=="LONG" else "97.6")
                q=replace(fill,exchange_at_ms=fill.exchange_at_ms+1200,
                    received_at_ms=fill.received_at_ms+1200,cross_sequence=fill.cross_sequence+1,
                    mark_price=target,last_price=target,bid_price=target-D(".1"),ask_price=target+D(".1"))
                res=router.process(q)
                self.assertEqual(res.decision,PaperIntrahourDecision.TARGET_RESERVED)
                self.assertEqual(positions.load(pid).filled_exit_units,0)
                self.assertEqual(router._effective_stop(route),route.stop_rule)
                q=replace(q,exchange_at_ms=q.exchange_at_ms+500,
                    received_at_ms=q.received_at_ms+500,cross_sequence=q.cross_sequence+1)
                router.process(q)
                self.assertGreater(positions.load(pid).filled_exit_units,0)
                trace=read_protected_trace(home,pid)
                report=protective_ratchet(trace)
                candidate=D(report["tightened_reference_stop_price_quote"])
                original=route.stop_rule.stop_mark_price
                self.assertTrue(candidate>original if side=="LONG" else candidate<original)
                restarted=load_private_paper_routes(home,enable_hypothetical_exit_fills=True)
                rr=restarted.route_for_position(pid)
                self.assertEqual(restarted._effective_stop(rr).stop_mark_price,candidate)
                # Cross only the tightened stop, not the original.
                mark=(candidate+original)/2
                # Bounded decimal market fixture, not a venue tick assumption.
                mark=mark.quantize(D(".000001"))
                q=replace(q,exchange_at_ms=q.exchange_at_ms+500,
                    received_at_ms=q.received_at_ms+500,cross_sequence=q.cross_sequence+1,
                    mark_price=mark,last_price=mark,bid_price=mark-D(".1"),ask_price=mark+D(".1"))
                out=restarted.process(q)
                self.assertEqual(out.decision,PaperIntrahourDecision.STOP_RESERVED)
                self.assertIsNone(out.target)
                q=replace(q,exchange_at_ms=q.exchange_at_ms+500,
                    received_at_ms=q.received_at_ms+500,cross_sequence=q.cross_sequence+1)
                restarted.process(q)
                balance=positions.load(pid)
                self.assertEqual(balance.confirmed_remaining_units,0)
                self.assertEqual(balance.filled_exit_units,balance.initial_confirmed_units)
                self.assertEqual(sum(o.tranche_step==-1 for o in balance.exit_orders),1)
                self.assertFalse(restarted.sanitized_report()["orders_sent"])
