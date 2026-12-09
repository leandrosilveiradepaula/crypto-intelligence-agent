"""D448: D447 observed hypothesis -> AUTO2 fill -> AUTO4 -> D425/D444/J5.

No network, exchange fills, account data, J1 mutations, or real orders.
"""
from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from crypto_intelligence_agent.j2_observed_paper_entry_d447 import reserve_observed_paper_entry
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import (
    PaperEntryExitPolicy, arm_observed_paper_entry, materialize_observed_paper_entry,
)
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import (
    load_private_paper_routes,
)
from crypto_intelligence_agent.j5_owner_paper_positions_d446 import read_owner_paper_positions
from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal
from crypto_intelligence_agent.paper_position_reservations import SQLitePaperPositionJournal
from crypto_intelligence_agent.synthetic_order_lifecycle import PaperOrderStatus
from crypto_intelligence_agent.synthetic_partial_exits import (
    ExitBasis, SyntheticExitTranche,
)
from test_j2_observed_paper_entry_d447 import inputs


POLICY = PaperEntryExitPolicy(
    stop_distance_bps=Decimal("50"),
    target_distances_bps=(Decimal("200"), Decimal("300")),
    tranches=(
        SyntheticExitTranche(ExitBasis.INITIAL_POSITION, Decimal("30")),
        SyntheticExitTranche(ExitBasis.INITIAL_POSITION, Decimal("20")),
    ),
    runner_floor_percent=Decimal("50"),
    synthetic_lot_step_units=Decimal("0.01"),
    entry_fee_bps=Decimal("6"), exit_fee_bps=Decimal("6"),
    entry_adverse_slippage_bps=Decimal("3"),
    exit_adverse_slippage_bps=Decimal("3"),
    max_spread_bps=Decimal("30"),
    max_book_participation_bps=Decimal("2500"),
    min_fill_latency_ms=150,
    max_fill_wait_ms=60_000,
)


@unittest.skipUnless(os.name == "posix" and hasattr(os, "geteuid")
                     and os.geteuid() != 0, "POSIX non-root owner required")
class D448PaperLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.home.chmod(0o700)
        self.order_path = self.home / "paper-orders.sqlite"
        self.position_path = self.home / "paper-positions.sqlite"
        self.orders = SQLitePaperOrderJournal(self.order_path)
        self.positions = SQLitePaperPositionJournal(self.position_path)
        self.order_path.chmod(0o600)
        self.position_path.chmod(0o600)

    def pending(self, side="LONG"):
        args = inputs(side)
        result = reserve_observed_paper_entry(
            **args, journal=self.orders, position_journal_path=self.position_path,
        )
        self.assertEqual(result.status, "paper_open_intent_reserved_only")
        self.assertIsNotNone(result.intent_id)
        return result.intent_id, args

    def arm(self, intent_id, policy=POLICY):
        return arm_observed_paper_entry(
            private_paper_directory=self.home, intent_id=intent_id,
            policy=policy, allow_paper_entry_strategy=True,
        )

    def fill_quote(self, args):
        quote = args["quote"]
        return replace(
            quote, exchange_at_ms=args["now_ms"] + 400,
            received_at_ms=args["now_ms"] + 500,
            cross_sequence=quote.cross_sequence + 1,
            bid_size=Decimal("20"), ask_size=Decimal("20"),
        )

    def complete(self, intent_id, quote, at_ms):
        return materialize_observed_paper_entry(
            private_paper_directory=self.home, intent_id=intent_id,
            quote=quote, as_of_ms=at_ms,
            enable_hypothetical_open_fill=True,
        )

    def test_long_short_durable_position_is_visible_to_held_worker_and_j5(self):
        for side in ("LONG", "SHORT"):
            with self.subTest(side=side):
                # Every test case uses an independently isolated journal.
                # Repeat with a clean owner directory after the first case.
                if side == "SHORT":
                    self.tearDownNothing()
                intent, args = self.pending(side)
                self.assertEqual(self.arm(intent)["status"], "paper_entry_plan_armed")
                fill = self.fill_quote(args)
                done = self.complete(intent, fill, fill.received_at_ms)
                self.assertEqual(done["status"], "paper_position_routed_for_continuous_held_monitor")
                self.assertTrue(done["hypothetical_open_fill_written"])
                self.assertFalse(done["orders_sent"])
                entry = self.orders.load(intent)
                self.assertEqual(entry.snapshot.status, PaperOrderStatus.FILLED)
                self.assertEqual(len(entry.events), 1)
                self.assertEqual(entry.snapshot.filled_total_units, Decimal("2.50"))
                router = load_private_paper_routes(self.home)
                self.assertEqual(router.monitored_symbols, frozenset({"BTCUSDT"}))
                pos_id = router.monitored_position_ids[0]
                balance = self.positions.load(pos_id)
                self.assertEqual(balance.initial_confirmed_units, Decimal("2.50"))
                self.assertEqual(balance.leverage_at_intent, 50)
                self.assertEqual(balance.requested_margin_quote, Decimal("5"))
                self.assertEqual(balance.confirmed_remaining_units, Decimal("2.50"))
                self.assertEqual(balance.runner_floor_units, Decimal("1.25"))
                self.assertEqual(len(balance.exit_orders), 0)
                j5 = read_owner_paper_positions(directory=self.home)
                self.assertEqual(len(j5["positions"]), 1)
                # A later quote creates only a REDUCE_ONLY target or stop reservation.
                if side == "LONG":
                    mark, bid, ask = "102.2", "102.1", "102.3"
                else:
                    mark, bid, ask = "97.8", "97.7", "97.9"
                later = replace(
                    fill,
                    exchange_at_ms=fill.exchange_at_ms + 800,
                    received_at_ms=fill.received_at_ms + 800,
                    cross_sequence=fill.cross_sequence + 1,
                    mark_price=Decimal(mark), last_price=Decimal(mark),
                    bid_price=Decimal(bid), ask_price=Decimal(ask),
                )
                router.process(later)
                updated = self.positions.load(pos_id)
                self.assertEqual(len(updated.exit_orders), 1)
                self.assertEqual(updated.exit_orders[0].snapshot.filled_total_units, 0)
                self.assertEqual(updated.reserved_unfilled_units, Decimal("0.7500"))
                self.assertEqual(updated.filled_exit_units, Decimal(0))
                self.assertFalse(router.sanitized_report()["orders_sent"])
                # Replay post-target must not revoke or duplicate this partial exit.
                second = self.complete(intent, None, later.received_at_ms + 20)
                self.assertFalse(second["hypothetical_open_fill_written"])
                self.assertEqual(len(self.positions.load(pos_id).exit_orders), 1)

    def test_d566_new_entry_freezes_runner_policy_and_legacy_stays_unchanged(self):
        from crypto_intelligence_agent.paper_runner_trailing import (
            CONTINUOUS_CHECKPOINT, PaperRunnerTrailPolicy)
        intent,args=self.pending()
        trail=PaperRunnerTrailPolicy(Decimal("0"),Decimal("75"),5000,5000,
                                     CONTINUOUS_CHECKPOINT)
        with self.assertRaises(DataValidationError):
            arm_observed_paper_entry(private_paper_directory=self.home,intent_id=intent,
                policy=replace(POLICY,runner_floor_percent=Decimal("40")),
                runner_trailing=trail,allow_paper_entry_strategy=True)
        self.assertEqual(arm_observed_paper_entry(
            private_paper_directory=self.home,intent_id=intent,policy=POLICY,
            runner_trailing=trail,allow_paper_entry_strategy=True)["status"],
            "paper_entry_plan_armed")
        with self.assertRaises(DataValidationError):
            self.arm(intent)
        quote=self.fill_quote(args)
        result=self.complete(intent,quote,quote.received_at_ms)
        self.assertEqual(result["status"],"paper_position_routed_for_continuous_held_monitor")
        router=load_private_paper_routes(self.home)
        route=router.route_for_position(router.monitored_position_ids[0])
        self.assertEqual(route.runner_policy,trail)
        self.assertFalse(Path(route.runner_path).exists()) # not yet fully confirmed runner
        manifest=json.loads((self.home/"paper-routes.json").read_text())
        before=manifest["positions"][0]["runner"]
        self.assertEqual(before["journal_mode"],CONTINUOUS_CHECKPOINT)
        self.assertEqual(before["trail_distance_bps"],"75")
        self.complete(intent,None,quote.received_at_ms+20)
        self.assertEqual(json.loads((self.home/"paper-routes.json").read_text())["positions"][0]["runner"],before)
        self.assertFalse(result["orders_sent"])

    def tearDownNothing(self):
        # Disjoint owner state for the second side of the parametrized case.
        self.tmp.cleanup()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name)
        self.home.chmod(0o700)
        self.order_path = self.home / "paper-orders.sqlite"
        self.position_path = self.home / "paper-positions.sqlite"
        self.orders = SQLitePaperOrderJournal(self.order_path)
        self.positions = SQLitePaperPositionJournal(self.position_path)
        self.order_path.chmod(0o600)
        self.position_path.chmod(0o600)

    def test_crash_between_fill_and_position_repaired_without_new_quote(self):
        intent, args = self.pending()
        self.arm(intent)
        quote = self.fill_quote(args)
        with patch(
            "crypto_intelligence_agent.j4_automatic_entry_materializer_d448."
            "SQLitePaperPositionJournal.create_position",
            side_effect=OSError("injected crash after AUTO2 commit"),
        ):
            with self.assertRaises(OSError):
                self.complete(intent, quote, quote.received_at_ms)
        self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.FILLED)
        self.assertFalse((self.home / "paper-routes.json").exists())
        recovered = self.complete(intent, None, quote.received_at_ms + 1000)
        self.assertEqual(recovered["status"], "paper_position_routed_for_continuous_held_monitor")
        self.assertFalse(recovered["hypothetical_open_fill_written"])
        self.assertEqual(len(load_private_paper_routes(self.home).monitored_position_ids), 1)
        self.assertEqual(len(self.orders.load(intent).events), 1)

    def test_crash_after_position_before_route_repaired_without_duplicate(self):
        intent, args = self.pending()
        self.arm(intent)
        quote = self.fill_quote(args)
        with patch(
            "crypto_intelligence_agent.j4_automatic_entry_materializer_d448._route_position",
            side_effect=OSError("injected crash after AUTO4 commit"),
        ):
            with self.assertRaises(OSError):
                self.complete(intent, quote, quote.received_at_ms)
        self.assertFalse((self.home / "paper-routes.json").exists())
        recovered = self.complete(intent, None, quote.received_at_ms + 1000)
        self.assertEqual(recovered["positions_ready_for_held_worker"], 1)
        position_id = load_private_paper_routes(self.home).monitored_position_ids[0]
        self.assertEqual(self.positions.load(position_id).initial_confirmed_units,
                         Decimal("2.50"))
        self.assertEqual(len(self.orders.load(intent).events), 1)

    def test_no_optin_and_causal_market_guard_do_not_fill(self):
        intent, args = self.pending()
        self.assertEqual(arm_observed_paper_entry(
            private_paper_directory=self.home, intent_id=intent,
            policy=POLICY)["status"], "paper_strategy_optin_required")
        self.assertFalse(list(self.home.glob("paper-entry-plan-*")))
        self.arm(intent)
        def await_quote(quote, at):
            report = self.complete(intent, quote, at)
            self.assertFalse(report["hypothetical_open_fill_written"])
            self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.PENDING)
            self.assertFalse((self.home / "paper-routes.json").exists())
            return report["status"]
        self.assertEqual(await_quote(None, args["now_ms"]), "await_post_latency_bbo")
        early = replace(args["quote"], ask_size=Decimal(20), bid_size=Decimal(20))
        self.assertEqual(await_quote(early, early.received_at_ms), "await_post_latency_bbo")
        fresh = self.fill_quote(args)
        too_wide = replace(fresh, ask_price=Decimal("101"), bid_price=Decimal("99"))
        self.assertEqual(await_quote(too_wide, too_wide.received_at_ms),
                         "paper_entry_spread_veto")
        no_depth = replace(fresh, ask_size=Decimal("2"), bid_size=Decimal("2"))
        self.assertEqual(await_quote(no_depth, no_depth.received_at_ms),
                         "paper_entry_top_book_liquidity_veto")
        stale = self.complete(intent, fresh, fresh.received_at_ms + 5000)
        self.assertEqual(stale["status"], "open_fill_window_or_quote_stale")
        self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.PENDING)
        self.assertEqual(materialize_observed_paper_entry(
            private_paper_directory=self.home, intent_id=intent,
            quote=fresh, as_of_ms=fresh.received_at_ms)["status"],
            "hypothetical_open_fill_optin_required")

    def test_d491_explicit_paper_demo_ignores_only_book_depth_not_other_gates(self):
        intent, args = self.pending()
        self.arm(intent)
        low_depth = replace(self.fill_quote(args),
            ask_size=Decimal("0.01"), bid_size=Decimal("0.01"))
        self.assertEqual(
            self.complete(intent, low_depth, low_depth.received_at_ms)["status"],
            "paper_entry_top_book_liquidity_veto",
        )
        done = materialize_observed_paper_entry(
            private_paper_directory=self.home, intent_id=intent,
            quote=low_depth, as_of_ms=low_depth.received_at_ms,
            enable_hypothetical_open_fill=True,
            paper_demo_ignore_book_depth=True,
        )
        self.assertEqual(
            done["status"], "paper_position_routed_for_continuous_held_monitor")
        self.assertTrue(done["hypothetical_open_fill_written"])
        self.assertFalse(done["fills_at_exchange_verified"])
        self.assertFalse(done["orders_sent"])
        pos_id=load_private_paper_routes(self.home).monitored_position_ids[0]
        self.assertEqual(self.positions.load(pos_id).leverage_at_intent, 50)
        self.assertEqual(self.positions.load(pos_id).requested_margin_quote, Decimal("5"))

    def test_d491_paper_depth_override_does_not_override_spread_or_cost(self):
        intent, args = self.pending()
        self.arm(intent)
        quote = replace(self.fill_quote(args),
            bid_size=Decimal("0.01"), ask_size=Decimal("0.01"),
            ask_price=Decimal("109"), bid_price=Decimal("100"))
        result = materialize_observed_paper_entry(
            private_paper_directory=self.home, intent_id=intent,
            quote=quote, as_of_ms=quote.received_at_ms,
            enable_hypothetical_open_fill=True,
            paper_demo_ignore_book_depth=True,
        )
        self.assertEqual(result["status"], "paper_entry_spread_veto")
        self.assertEqual(self.orders.load(intent).snapshot.status,
                         PaperOrderStatus.PENDING)
        self.assertFalse((self.home / "paper-routes.json").exists())

    def test_d580_unarmed_expiry_uses_maximum_policy_wait_and_zero_fills(self):
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import recover_expired_paper_open
        intent, args = self.pending()
        entry = self.orders.load(intent)
        at = entry.intent.created_at_ms
        units = entry.intent.requested_units
        before = self.position_path.read_bytes()
        for when in (at+60_500, at+3_600_000):
            with self.assertRaises(DataValidationError):
                recover_expired_paper_open(private_paper_directory=self.home,
                    expected_created_at_ms=at, expected_units=units, as_of_ms=when, apply=True)
        now = at+3_600_001
        with self.assertRaises(DataValidationError):
            recover_expired_paper_open(private_paper_directory=self.home,
                expected_created_at_ms=at+1, expected_units=units, as_of_ms=now, apply=True)
        eligible = recover_expired_paper_open(private_paper_directory=self.home,
            expected_created_at_ms=at, expected_units=units, as_of_ms=now)
        self.assertEqual(eligible["status"], "paper_open_expiry_eligible")
        self.assertTrue(eligible["plan_absent"])
        self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.PENDING)
        out = materialize_observed_paper_entry(private_paper_directory=self.home,
            intent_id=intent, quote=None, as_of_ms=now,
            enable_hypothetical_open_fill=True, allow_expired_unarmed_recovery=True)
        self.assertTrue(out["pending_cancelled"])
        self.assertTrue(out["plan_absent"])
        saved = self.orders.load(intent)
        self.assertEqual(saved.snapshot.status, PaperOrderStatus.CANCELLED)
        self.assertEqual(saved.snapshot.filled_total_units, Decimal(0))
        self.assertEqual(len(saved.events), 1)
        self.assertEqual(self.position_path.read_bytes(), before)
        self.assertFalse((self.home/"paper-routes.json").exists())

    def test_d580_corrupt_plan_is_not_missing_and_armed_expiry_is_safe(self):
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import recover_expired_paper_open
        intent, args = self.pending()
        self.arm(intent)
        e = self.orders.load(intent)
        path = next(self.home.glob("paper-entry-plan-*"))
        original = path.read_bytes()
        path.write_bytes(b"{}")
        options = dict(private_paper_directory=self.home, expected_created_at_ms=e.intent.created_at_ms,
                       expected_units=e.intent.requested_units, as_of_ms=e.intent.created_at_ms+3_600_001,
                       apply=True)
        with self.assertRaises(DataValidationError):
            recover_expired_paper_open(**options)
        self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.PENDING)
        path.write_bytes(original)
        result = recover_expired_paper_open(**options)
        self.assertFalse(result["plan_absent"])
        self.assertTrue(result["pending_cancelled"])
        self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.CANCELLED)
        self.assertEqual(self.orders.load(intent).snapshot.filled_total_units, Decimal(0))

    def test_d489_expired_pending_open_is_cancelled_without_fictitious_fill(self):
        intent, args = self.pending()
        self.arm(intent)
        clock = args["now_ms"] + 60_500
        expired = self.complete(intent, None, clock)
        self.assertEqual(expired["status"], "paper_open_expired_cancelled")
        entry = self.orders.load(intent)
        self.assertEqual(entry.snapshot.status, PaperOrderStatus.CANCELLED)
        self.assertEqual(len(entry.events), 1)
        self.assertEqual(entry.events[0].kind.value, "CANCELLED")
        self.assertEqual(entry.snapshot.filled_total_units, Decimal("0"))
        self.assertFalse((self.home / "paper-routes.json").exists())

    def test_d489_quote_after_fill_window_cannot_create_order_or_position(self):
        intent, args = self.pending()
        self.arm(intent)
        delayed = replace(self.fill_quote(args),
                          exchange_at_ms=args["now_ms"] + 61_000,
                          received_at_ms=args["now_ms"] + 61_050)
        expired = self.complete(intent, delayed, delayed.received_at_ms)
        self.assertEqual(expired["status"], "paper_open_expired_cancelled")
        self.assertEqual(self.orders.load(intent).snapshot.status,
                         PaperOrderStatus.CANCELLED)
        self.assertFalse((self.home / "paper-routes.json").exists())

    def test_immutable_plan_replay_tamper_and_permission_rejections(self):
        intent, args = self.pending()
        self.arm(intent)
        self.assertEqual(self.arm(intent)["status"], "paper_entry_plan_armed")
        with self.assertRaises(DataValidationError):
            self.arm(intent, replace(POLICY, stop_distance_bps=Decimal("80")))
        path = next(self.home.glob("paper-entry-plan-*"))
        obj = json.loads(path.read_text(encoding="ascii"))
        obj["payload"]["stop_mark_price"] = "1"
        path.write_text(json.dumps(obj), encoding="ascii")
        path.chmod(0o600)
        with self.assertRaises(DataValidationError):
            self.complete(intent, self.fill_quote(args), self.fill_quote(args).received_at_ms)
        self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.PENDING)
        path.chmod(0o644)
        with self.assertRaises(DataValidationError):
            self.complete(intent, self.fill_quote(args), self.fill_quote(args).received_at_ms)


    def test_fill_time_j3_cost_and_stop_margin_veto_do_not_create_position(self):
        for variant, expected in (
            (replace(POLICY, entry_fee_bps=Decimal("100"),
                     exit_fee_bps=Decimal("100")),
             "paper_entry_target_after_costs_veto"),
            (replace(POLICY, stop_distance_bps=Decimal("900")),
             "paper_entry_stop_margin_veto"),
        ):
            with self.subTest(expected=expected):
                if next(self.home.glob("paper-entry-plan-*"), None) is not None:
                    self.tearDownNothing()
                intent, args = self.pending()
                self.arm(intent, variant)
                fresh = self.fill_quote(args)
                result = self.complete(intent, fresh, fresh.received_at_ms)
                self.assertEqual(result["status"], expected)
                self.assertEqual(self.orders.load(intent).snapshot.status,
                                 PaperOrderStatus.PENDING)
                self.assertFalse((self.home / "paper-routes.json").exists())


    def test_persisted_kill_switch_blocks_new_paper_fill_under_auto2_lock(self):
        intent, args = self.pending()
        self.arm(intent)
        quote = self.fill_quote(args)
        self.orders.set_local_kill_switch(
            pause=True, expected_sequence=0,
            changed_at_ms=quote.received_at_ms - 1,
        )
        with self.assertRaises(DataValidationError):
            self.complete(intent, quote, quote.received_at_ms)
        self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.PENDING)
        self.assertFalse((self.home / "paper-routes.json").exists())
        self.orders.set_local_kill_switch(
            pause=False, expected_sequence=1,
            changed_at_ms=quote.received_at_ms - 1,
            acknowledge_resume=True,
        )
        result = self.complete(intent, quote, quote.received_at_ms)
        self.assertTrue(result["hypothetical_open_fill_written"])
        self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.FILLED)

    def test_d645_control_blocks_pending_fill_and_preserves_held_stop(self):
        from crypto_intelligence_agent.paper_entry_control_d645 import change_entry_control
        intent, args = self.pending()
        self.arm(intent)
        quote = self.fill_quote(args)
        change_entry_control(self.home, request={"action":"pause","expected_sequence":0,"confirm":True},
                             enabled=True, now_ms=quote.received_at_ms-2)
        with self.assertRaises(DataValidationError):
            self.complete(intent, quote, quote.received_at_ms)
        self.assertEqual(self.orders.load(intent).snapshot.status, PaperOrderStatus.PENDING)
        self.assertFalse((self.home/"paper-routes.json").exists())
        change_entry_control(self.home, request={"action":"resume","expected_sequence":1,"confirm":True},
                             enabled=True, now_ms=quote.received_at_ms-1)
        result=self.complete(intent,quote,quote.received_at_ms)
        self.assertTrue(result["hypothetical_open_fill_written"])
        self.assertEqual(self.orders.load(intent).snapshot.status,PaperOrderStatus.FILLED)
        before=(self.home/"paper-routes.json").read_bytes()
        change_entry_control(self.home, request={"action":"pause","expected_sequence":2,"confirm":True},
                             enabled=True, now_ms=quote.received_at_ms+1)
        self.assertEqual((self.home/"paper-routes.json").read_bytes(),before)
        self.assertEqual(len(load_private_paper_routes(self.home).monitored_position_ids),1)

    def test_d613_reopen_same_symbol_after_archive_and_restart(self):
        from crypto_intelligence_agent.synthetic_order_lifecycle import PaperOrderEvent, PaperOrderEventKind
        from crypto_intelligence_agent.paper_closed_route_archive_d502 import read_closed_route_archive
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import _read_plan, _route_position
        from crypto_intelligence_agent.bybit_closed_stream_cache import SQLiteOfflineClosedStreamJournal
        from crypto_intelligence_agent.j2_j4_public_paper_cycle_d449 import PublicPaperCycle
        from test_j2_j4_public_paper_cycle_d449 import scope_and_symbols, SETTINGS, contract, paper_risk

        # Use the active product's zero-residual configuration. AUTO2/AUTO4
        # health separately requires reconciliation of runner accounting;
        # the regression concerns historical re-routing, not runner policy.
        policy=replace(POLICY,tranches=(
            SyntheticExitTranche(ExitBasis.INITIAL_POSITION,Decimal("30")),
            SyntheticExitTranche(ExitBasis.INITIAL_POSITION,Decimal("70")),
        ),runner_floor_percent=Decimal(0))
        old,args=self.pending()
        self.arm(old,policy)
        q=self.fill_quote(args)
        self.complete(old,q,q.received_at_ms)
        router=load_private_paper_routes(self.home)
        pid=router.monitored_position_ids[0]
        hit=replace(q,exchange_at_ms=q.exchange_at_ms+800,
                    received_at_ms=q.received_at_ms+800,cross_sequence=q.cross_sequence+1,
                    mark_price=Decimal("99.3"),last_price=Decimal("99.3"),
                    bid_price=Decimal("99.2"),ask_price=Decimal("99.4"))
        router.process(hit)
        balance=self.positions.load(pid)
        stop=balance.exit_orders[0]
        at=hit.received_at_ms+500
        self.positions.append_exit_events(pid,stop.intent.intent_id,
            (PaperOrderEvent("fixture_d613_stop_fill",PaperOrderEventKind.FILL,
                at,balance.initial_confirmed_units,
                hypothetical_reference_price_quote=Decimal("99.2")),),as_of_ms=at)
        closed=self.positions.load(pid)
        self.assertEqual(closed.confirmed_remaining_units,0)
        # A new actual D447 intent for the same symbol one hour later.
        a=inputs()
        delta=3_600_000
        a["series"]=replace(a["series"],candles=tuple(replace(c,
            open_time_ms=c.open_time_ms+delta,close_time_ms=c.close_time_ms+delta)
            for c in a["series"].candles))
        a["quote"]=replace(a["quote"],exchange_at_ms=a["quote"].exchange_at_ms+delta,
                          received_at_ms=a["quote"].received_at_ms+delta)
        a["now_ms"]+=delta
        a["observation"]=replace(a["observation"],observed_at_ms=a["now_ms"])
        a["margin"]=replace(a["margin"],contract=replace(a["margin"].contract,
            observed_at_ms=a["margin"].contract.observed_at_ms+delta))
        reserved=reserve_observed_paper_entry(**a,journal=self.orders,position_journal_path=self.position_path)
        self.assertEqual(reserved.status,"paper_open_intent_reserved_only")
        new=reserved.intent_id
        self.assertNotEqual(old,new)
        self.arm(new,policy)
        later=self.fill_quote(a)
        # Model capacity rollover with one slot, using the production archive.
        with patch("crypto_intelligence_agent.j4_automatic_entry_materializer_d448._MAX_POSITIONS",1):
            self.complete(new,later,later.received_at_ms)
        archive=read_closed_route_archive(self.home,pid)
        self.assertIsNotNone(archive)
        before=(self.home/"paper-routes.json").read_bytes()
        active=load_private_paper_routes(self.home)
        self.assertEqual(active.monitored_symbols,frozenset({"BTCUSDT"}))
        self.assertNotIn(pid,active.monitored_position_ids)
        new_pid=active.monitored_position_ids[0]
        active_before=self.positions.load(new_pid)
        old_entry=self.orders.load(old)
        result=self.complete(old,None,later.received_at_ms+1)
        self.assertEqual(result["status"],"paper_closed_position_already_archived")
        self.assertFalse(result["hypothetical_open_fill_written"])
        self.assertEqual(result["positions_ready_for_held_worker"],0)
        plan=_read_plan(self.home,old_entry.intent,self.orders.read_margin_receipt(old))
        self.assertFalse(_route_position(self.home,plan))
        scope,_=scope_and_symbols()
        history=self.home/"fixture-closed.sqlite"
        SQLiteOfflineClosedStreamJournal.create(history)
        # Both prior registrations are already durable. D634 must validate
        # them, not recreate them or write an unnecessary route.
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import inspect_observed_open_recovery
        with patch.object(SQLitePaperPositionJournal,"create_position",
                          side_effect=AssertionError("already registered")):
            states=inspect_observed_open_recovery(self.home)
            self.assertEqual({state for _,state in states},{
                "paper_closed_position_already_archived",
                "paper_position_routed_for_continuous_held_monitor"})
            cycle=PublicPaperCycle(scope=scope,closed_journal_path=history,
                private_paper_directory=self.home,config=SETTINGS,
                contract_for_quote=contract,risk_for_quote=paper_risk)
        self.assertEqual(cycle._router.monitored_position_ids,(new_pid,))
        self.assertEqual(cycle.sanitized_report()["event_counts"]["recovered_archived_position"],1)
        self.assertEqual(self.positions.load(pid),closed)
        self.assertEqual(self.positions.load(new_pid),active_before)
        self.assertEqual(self.orders.load(old),old_entry)
        self.assertEqual((self.home/"paper-routes.json").read_bytes(),before)
        self.assertEqual(read_closed_route_archive(self.home,pid),archive)

        # Even a correctly hashed but altered archive must not become a
        # terminal exemption from the immutable strategy comparison.
        from hashlib import sha256
        path=next(self.home.glob("paper-closed-route-*.json"))
        original=path.read_bytes()
        obj=json.loads(original)
        obj["route"]["stop_mark_price"]="98"
        obj["sha256"]=sha256(json.dumps(obj["route"],sort_keys=True,
            ensure_ascii=True,separators=(",",":"),allow_nan=False).encode("ascii")).hexdigest()
        path.write_bytes(json.dumps(obj).encode("ascii"))
        with self.assertRaisesRegex(DataValidationError,"archived PAPER route conflicts"):
            self.complete(old,None,later.received_at_ms+2)
        with self.assertRaisesRegex(DataValidationError,"archived PAPER route conflicts"):
            inspect_observed_open_recovery(self.home)
        self.assertEqual((self.home/"paper-routes.json").read_bytes(),before)
        self.assertEqual(self.positions.load(new_pid),active_before)
        path.write_bytes(original)

    def test_d634_recovery_requires_exact_registration_and_route(self):
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import inspect_observed_open_recovery
        intent,args=self.pending()
        self.arm(intent)
        q=self.fill_quote(args)
        self.assertEqual(inspect_observed_open_recovery(self.home)[0][1],None)
        self.complete(intent,q,q.received_at_ms)
        manifest=self.home/"paper-routes.json"
        original=manifest.read_bytes()
        plan=next(self.home.glob("paper-entry-plan-*"))
        original_plan=plan.read_bytes()
        self.assertEqual(inspect_observed_open_recovery(self.home)[0][1],
                         "paper_position_routed_for_continuous_held_monitor")
        # Missing route still takes the original repair path, never creates
        # another FILL or assumes a route was restored.
        manifest.unlink()
        self.assertIsNone(inspect_observed_open_recovery(self.home)[0][1])
        recovered=self.complete(intent,None,q.received_at_ms+1)
        self.assertEqual(recovered["status"],"paper_position_routed_for_continuous_held_monitor")
        self.assertFalse(recovered["hypothetical_open_fill_written"])
        self.assertEqual(manifest.read_bytes(),original)
        from crypto_intelligence_agent.paper_position_reservations import _verify_original_registration
        with patch("crypto_intelligence_agent.paper_position_reservations._verify_original_registration",
                   side_effect=DataValidationError("fixture immutable registration conflict")):
            with self.assertRaisesRegex(DataValidationError,"immutable registration conflict"):
                inspect_observed_open_recovery(self.home)
        # A valid-looking route cannot stand in for a corrupt original plan.
        plan.write_bytes(b"{}")
        with self.assertRaises(DataValidationError):
            inspect_observed_open_recovery(self.home)
        plan.write_bytes(original_plan)
        self.assertEqual(manifest.read_bytes(),original)
        self.assertEqual(len(self.orders.load(intent).events),1)

    def test_d634_missing_autofour_registration_requires_original_recovery(self):
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import inspect_observed_open_recovery
        intent,args=self.pending()
        self.arm(intent)
        q=self.fill_quote(args)
        with patch.object(SQLitePaperPositionJournal,"create_position",side_effect=OSError("fixture crash")):
            with self.assertRaises(OSError):
                self.complete(intent,q,q.received_at_ms)
        self.assertEqual(self.orders.load(intent).snapshot.status,PaperOrderStatus.FILLED)
        self.assertIsNone(inspect_observed_open_recovery(self.home)[0][1])
        recovered=self.complete(intent,None,q.received_at_ms+1)
        self.assertEqual(recovered["status"],"paper_position_routed_for_continuous_held_monitor")
        self.assertFalse(recovered["hypothetical_open_fill_written"])
        self.assertEqual(len(self.orders.load(intent).events),1)

    def test_manifest_routes_still_get_protective_stop_first(self):
        intent, args = self.pending()
        self.arm(intent)
        quote = self.fill_quote(args)
        self.complete(intent, quote, quote.received_at_ms)
        router = load_private_paper_routes(self.home)
        position_id = router.monitored_position_ids[0]
        hit = replace(
            quote, exchange_at_ms=quote.exchange_at_ms + 800,
            received_at_ms=quote.received_at_ms + 800,
            cross_sequence=quote.cross_sequence + 1,
            mark_price=Decimal("99.3"), last_price=Decimal("99.3"),
            bid_price=Decimal("99.2"), ask_price=Decimal("99.4"),
        )
        router.process(hit)
        b = self.positions.load(position_id)
        self.assertTrue(b.protective_stop_seen)
        self.assertEqual(b.exit_orders[0].tranche_step, -1)
        self.assertEqual(b.protective_reserved_unfilled_units, Decimal("2.50"))
        self.assertEqual(b.filled_exit_units, Decimal(0))


if __name__ == "__main__":
    unittest.main()
