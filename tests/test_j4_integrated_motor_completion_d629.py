"""D629 integrated portfolio budget, winner management and recovery tests."""
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path
from types import SimpleNamespace
import os
import shutil
import tempfile
import unittest

from crypto_intelligence_agent.j4_portfolio_budget_d629 import (
    PortfolioBudgetPolicy,PortfolioEntryTerms,build_reference_state,budget_reason,parse_budget_policy,
)
from crypto_intelligence_agent.j4_paper_protection_finance_d622 import MarkWitness
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_traces,ExitFill,replay_portfolio
from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.j4_paper_market_context_d620 import held_concentration,HOUR
from crypto_intelligence_agent.paper_risk_gate import evaluate_paper_risk,PaperRiskReason
from crypto_intelligence_agent.synthetic_order_lifecycle import PaperOrderEffect,PaperOrderStatus,PaperOrderSide
from test_j4_paper_portfolio_finance_d619 import trade,T
from test_j2_observed_paper_entry_d447 import inputs

BUDGET=PortfolioBudgetPolicy(D(200),D(100),D(100),D(1000),D(1))
TERMS=PortfolioEntryTerms(D(5),50,D("100.1"),D(6),D(3))

def state(traces=(),marks=(),policy=BUDGET,at=T+5000):
    return build_reference_state(tuple(traces),witnesses=tuple(marks),as_of_ms=at,max_age_ms=3000,policy=policy)

class ReferenceBudgetTests(unittest.TestCase):
    def test_explicit_policy_roundtrip_and_invalids(self):
        self.assertEqual(parse_budget_policy(BUDGET.as_json()),BUDGET)
        for bad in ({}, {**BUDGET.as_json(),"funding_reserve_quote":False},
                    {**BUDGET.as_json(),"max_committed_margin_quote":"201"},
                    {**BUDGET.as_json(),"max_reference_drawdown_quote":"NaN"}):
            with self.assertRaises(DataValidationError):parse_budget_policy(bad)

    def test_conservation_margin_and_no_credit_for_unrealized_profit(self):
        t=trade(exits=(ExitFill(T+1000,D(".25"),D(110)),),remaining=D(".75"))
        s=state((t,),(MarkWitness(t.symbol,D(120),T+4900,T+4950),))
        self.assertEqual(s.committed_margin,D("1.5"))
        self.assertEqual(s.cash,D("202.38525"))
        self.assertEqual(s.unrealized,D(15))
        self.assertEqual(s.conservative_equity,s.cash)
        self.assertEqual(s.realized_peak,s.cash)
        self.assertEqual(s.long_notional,D(90))
        self.assertEqual(s.short_notional,0)
        self.assertEqual(D(s.report(BUDGET)["free_reference_capital_quote"]),D("199.88525"))
        short=replace(trade("short","SHORT",exits=(),remaining=D(1)),symbol="ETHUSDT")
        s2=state((t,short),(MarkWitness(t.symbol,D(100),T+4900,T+4950),
                           MarkWitness(short.symbol,D(110),T+4900,T+4950)))
        self.assertLess(s2.conservative_equity,s2.cash)
        self.assertEqual(s2.short_notional,D(110))
        self.assertEqual(s2.committed_margin,D("3.5"))
        self.assertIsNone(state((t,),()))
        self.assertIsNone(state((t,),(MarkWitness(t.symbol,D(100),T+1000,T+4950),)))
        with self.assertRaises(DataValidationError):
            state((t,t),(MarkWitness(t.symbol,D(100),T+4900,T+4950),))

    def test_budget_caps_and_conservative_fill_price(self):
        def reason(policy,**over):
            s=state(policy=policy)
            return budget_reason(**{**dict(policy=policy,state=s,terms=TERMS,side="LONG",
                units=D("2.5"),mark=D(100),observed_at_ms=s.as_of_ms,gross=D(0)),**over})
        self.assertIsNone(reason(BUDGET))
        self.assertEqual(reason(replace(BUDGET,max_committed_margin_quote=D(5))),
                         "paper_committed_margin_exceeded")
        self.assertEqual(reason(replace(BUDGET,funding_reserve_quote=D(199))),
                         "paper_reference_capital_insufficient")
        self.assertEqual(reason(replace(BUDGET,max_reference_drawdown_quote=D(".1"))),
                         "paper_reference_drawdown_exceeded")
        self.assertEqual(reason(replace(BUDGET,max_abs_directional_exposure_quote=D(250))),
                         "paper_directional_exposure_exceeded")
        self.assertEqual(reason(BUDGET,state=None),"paper_portfolio_budget_unavailable")
        self.assertEqual(reason(BUDGET,observed_at_ms=T+6000),"paper_portfolio_budget_unavailable")
        self.assertEqual(reason(BUDGET,gross=D(1)),"paper_portfolio_budget_unavailable")

    def test_cross_shared_maintenance_reservation_and_admission(self):
        p=replace(BUDGET,cross_maintenance_bps=D(50))
        self.assertEqual(parse_budget_policy(p.as_json()),p)
        t=trade(exits=(),remaining=D(1))
        b=replace(trade("short","SHORT",exits=(),remaining=D(1)),symbol="ETHUSDT")
        s=state((t,b),(MarkWitness(t.symbol,D(80),T+4900,T+4950),
                       MarkWitness(b.symbol,D(120),T+4900,T+4950)),policy=p)
        self.assertEqual(s.committed_margin,D(4))
        self.assertEqual(s.cross_reserved_margin,D("4.4"))
        self.assertEqual(s.cross_maintenance_margin,D(1))
        self.assertEqual(s.unrealized,D(-40))
        self.assertGreater(s.cash,D(199))
        report=s.report(p)
        self.assertEqual(report["margin_mode"],"cross")
        self.assertFalse(report["liquidation_verified"])
        self.assertFalse(report["cross_reference_admission_stress"])
        self.assertIsNone(budget_reason(policy=p,state=s,terms=TERMS,side="LONG",
            units=D("2.5"),mark=D(100),observed_at_ms=s.as_of_ms,gross=D(200)))
        tight=replace(p,reference_bankroll_quote=D(41),max_committed_margin_quote=D(41),
                      max_reference_drawdown_quote=D(41),funding_reserve_quote=D(0))
        limited=state((t,b),(MarkWitness(t.symbol,D(80),T+4900,T+4950),
                             MarkWitness(b.symbol,D(120),T+4900,T+4950)),policy=tight)
        self.assertTrue(limited.report(tight)["cross_reference_admission_stress"])
        self.assertEqual(budget_reason(policy=tight,state=limited,terms=TERMS,side="LONG",
            units=D("2.5"),mark=D(100),observed_at_ms=limited.as_of_ms,gross=D(200)),
            "paper_reference_capital_insufficient")
        self.assertIsNone(state((t,),(),policy=p))
        with self.assertRaises(DataValidationError):
            parse_budget_policy({**BUDGET.as_json(),"cross_maintenance_bps":"10000"})

    def test_held_correlation_does_not_convert_missing_to_zero(self):
        t=trade(exits=(),remaining=D(1))
        b=replace(trade("two","SHORT",exits=(),remaining=D(1)),symbol="ETHUSDT")
        cutoff=T+5000;end=cutoff//HOUR*HOUR
        def bars(symbol,seq):
            return tuple(SimpleNamespace(symbol=symbol,interval="1h",close=D(x),
                open_time_ms=end-(len(seq)-i)*HOUR) for i,x in enumerate(seq))
        a=SimpleNamespace(source_mode="public_rest_observed_unverified",captured_at_ms=cutoff-1,
            window_end_ms=end,symbols=(t.symbol,b.symbol),digest_sha256="a"*64,
            series=((t.symbol,bars(t.symbol,[100,101,100,102])),
                    (b.symbol,bars(b.symbol,[100,101,100,102]))))
        r=held_concentration((t,b),(a,),cutoff_ms=cutoff,returns=3)
        self.assertEqual(r["evaluated_pairs"],1)
        self.assertEqual(D(r["complete_weighted_directional_correlation"]),-1)
        self.assertEqual(D(r["largest_symbol_share_pct"]),50)
        for archives in ((),(SimpleNamespace(**{**vars(a),"captured_at_ms":cutoff+1}),)):
            r=held_concentration((t,b),archives,cutoff_ms=cutoff,returns=3)
            self.assertEqual(r["missing_pairs"],1)
            self.assertIsNone(r["complete_weighted_directional_correlation"])
            self.assertIsNone(r["covered_weighted_directional_correlation"])

@unittest.skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,
                     "owner-only PAPER journals")
class OwnerBudgetLifecycleTests(unittest.TestCase):
    def setUp(self):
        from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal
        from crypto_intelligence_agent.paper_position_reservations import SQLitePaperPositionJournal
        self.tmp=tempfile.TemporaryDirectory(prefix="cia-d629-")
        self.addCleanup(self.tmp.cleanup)
        self.home=Path(self.tmp.name);self.home.chmod(0o700)
        self.op=self.home/"paper-orders.sqlite";self.pp=self.home/"paper-positions.sqlite"
        self.orders=SQLitePaperOrderJournal(self.op);self.positions=SQLitePaperPositionJournal(self.pp)
        self.op.chmod(0o600);self.pp.chmod(0o600)
        self.args=inputs()
        q=self.args["quote"]
        self.q=replace(q,mark_observed_at_ms=q.exchange_at_ms)
        self.args["quote"]=self.q

    def source(self,budget):
        from crypto_intelligence_agent.j4_durable_paper_risk_d452 import DurablePaperRiskSource
        return DurablePaperRiskSource(private_paper_directory=self.home,
                allow_conditional_daily_loss=True,portfolio_budget=budget)

    def reserve(self,budget,source):
        from crypto_intelligence_agent.j2_observed_paper_entry_d447 import reserve_observed_paper_entry
        source.observe_public_quote(self.q)
        args={**self.args,"limits":replace(self.args["limits"],portfolio_budget=budget),
              "observation":source(self.q)}
        return reserve_observed_paper_entry(**args,journal=self.orders,position_journal_path=self.pp)

    def quote(self,prev,mark,ms=500):
        at=prev.received_at_ms+ms
        return replace(prev,received_at_ms=at,exchange_at_ms=at-1,mark_observed_at_ms=at-1,
            cross_sequence=prev.cross_sequence+1,mark_price=D(mark),last_price=D(mark),
            bid_price=D(mark)-D(".1"),ask_price=D(mark)+D(".1"),
            bid_size=D(20),ask_size=D(20))

    def test_admission_recheck_receipt_and_exit_independent_of_caps(self):
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import (
            arm_observed_paper_entry,materialize_observed_paper_entry)
        from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import load_private_paper_routes
        from test_j4_automatic_entry_materializer_d448 import POLICY
        strict=replace(BUDGET,max_committed_margin_quote=D(5))
        denied=self.reserve(strict,self.source(strict))
        self.assertEqual(denied.status,"paper_risk_denied_paper_committed_margin_exceeded")
        src=self.source(BUDGET)
        r=self.reserve(BUDGET,src)
        self.assertEqual(r.status,"paper_open_intent_reserved_only")
        arm_observed_paper_entry(private_paper_directory=self.home,intent_id=r.intent_id,
                policy=POLICY,allow_paper_entry_strategy=True)
        q=self.quote(self.q,"100")
        fill_src=self.source(strict);fill_src.observe_public_quote(q)
        limited=replace(self.args["limits"],portfolio_budget=strict)
        result=materialize_observed_paper_entry(private_paper_directory=self.home,intent_id=r.intent_id,
            quote=q,as_of_ms=q.received_at_ms,enable_hypothetical_open_fill=True,
            concurrent_risk_source=fill_src,concurrent_risk_limits=limited)
        self.assertEqual(result["status"],"paper_entry_fill_risk_denied")
        self.assertEqual(self.orders.load(r.intent_id).snapshot.status,PaperOrderStatus.PENDING)
        src.observe_public_quote(q)
        result=materialize_observed_paper_entry(private_paper_directory=self.home,intent_id=r.intent_id,
            quote=q,as_of_ms=q.received_at_ms,enable_hypothetical_open_fill=True,
            concurrent_risk_source=src,concurrent_risk_limits=replace(self.args["limits"],portfolio_budget=BUDGET))
        self.assertTrue(result["hypothetical_open_fill_written"])
        self.assertEqual(self.orders.read_margin_receipt(r.intent_id).leverage_at_intent,50)
        src.observe_public_quote(self.quote(q,"99.9"))
        t,_=read_traces(self.home)
        self.assertEqual(len(t),1)
        self.assertEqual(t[0].leverage,50)
        router=load_private_paper_routes(self.home,enable_hypothetical_exit_fills=True)
        hit=self.quote(q,"98.5",1200)
        router.process(hit)
        router.process(self.quote(hit,"98.5"))
        self.assertEqual(self.positions.load(router.monitored_position_ids[0]).confirmed_remaining_units,0)

    def test_d630_checked_once_and_daily_parity_after_partials_midnight(self):
        from unittest.mock import patch
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import (
            arm_observed_paper_entry,materialize_observed_paper_entry,_plan_filename)
        from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import load_private_paper_routes
        from crypto_intelligence_agent.j4_durable_paper_risk_d452 import PaperRiskUnavailable
        from crypto_intelligence_agent.j4_paper_conditional_pnl_d454 import _read_plan
        from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal
        from crypto_intelligence_agent.paper_position_reservations import SQLitePaperPositionJournal
        from test_j4_automatic_entry_materializer_d448 import POLICY

        source=self.source(BUDGET)
        r=self.reserve(BUDGET,source)
        arm_observed_paper_entry(private_paper_directory=self.home,intent_id=r.intent_id,
                                 policy=POLICY,allow_paper_entry_strategy=True)
        q=self.quote(self.q,"100")
        source.observe_public_quote(q)
        result=materialize_observed_paper_entry(private_paper_directory=self.home,intent_id=r.intent_id,
            quote=q,as_of_ms=q.received_at_ms,enable_hypothetical_open_fill=True)
        self.assertTrue(result["hypothetical_open_fill_written"])
        legacy=self.source(None)

        def check(current):
            source.observe_public_quote(current)
            legacy.observe_public_quote(current)
            with patch("crypto_intelligence_agent.j4_paper_conditional_pnl_d454._read_plan",
                       wraps=_read_plan) as plan_read, \
                 patch.object(SQLitePaperPositionJournal,"_read",
                       wraps=SQLitePaperPositionJournal._read) as position_read, \
                 patch.object(SQLitePaperOrderJournal,"_checked_entry",
                       wraps=SQLitePaperOrderJournal._checked_entry) as order_read:
                a=source.inspect(current)
                self.assertEqual(plan_read.call_count,1)
                self.assertEqual(position_read.call_count,1)
                self.assertEqual(order_read.call_count,1)
            b=legacy.inspect(current)
            self.assertEqual(replace(a,portfolio_reference=None),b)
            self.assertIsNotNone(a.portfolio_reference)
            traces,_=read_traces(self.home)
            expected=build_reference_state(traces,witnesses=(
                MarkWitness(current.symbol,current.mark_price,
                            current.mark_observed_at_ms,current.received_at_ms),),
                as_of_ms=current.received_at_ms,max_age_ms=3000,policy=BUDGET)
            self.assertEqual(a.portfolio_reference,expected)
            return a

        q=self.quote(q,"100")
        opening=check(q)
        self.assertGreater(opening.conditional_daily_loss_quote,0)
        router=load_private_paper_routes(self.home,enable_hypothetical_exit_fills=True)
        q=self.quote(q,"102.5",1200);router.process(q)
        q=self.quote(q,"102.5");router.process(q)
        partial=check(q)
        self.assertGreater(partial.portfolio_reference.cash,opening.portfolio_reference.cash)
        self.assertLess(partial.portfolio_reference.committed_margin,
                        opening.portfolio_reference.committed_margin)
        q=self.quote(q,"98.5",1200);router.process(q)
        q=self.quote(q,"98.5");router.process(q)
        closed=check(q)
        self.assertEqual(closed.portfolio_reference.committed_margin,0)
        tomorrow=(q.received_at_ms//86_400_000+1)*86_400_000+100
        q=self.quote(q,"98.5",tomorrow-q.received_at_ms)
        rolled=check(q)
        self.assertEqual(rolled.conditional_daily_loss_quote,0)
        self.assertEqual(rolled.portfolio_reference.cash,closed.portfolio_reference.cash)
        # Do not reuse a good plan or good financial result after tampering.
        (self.home/_plan_filename(r.intent_id)).unlink()
        failed=source.inspect(q)
        self.assertIsNone(failed.portfolio_reference)
        self.assertIsNone(failed.conditional_daily_loss_quote)
        self.assertFalse(failed.mark_coverage_complete)
        with self.assertRaises(PaperRiskUnavailable):
            source(q)

    def test_stale_candidate_mark_not_replaced_by_bbo_timestamp(self):
        from crypto_intelligence_agent.j4_durable_paper_risk_d452 import PaperRiskUnavailable
        s=self.source(BUDGET)
        q=replace(self.q,mark_observed_at_ms=self.q.exchange_at_ms-4000)
        s.observe_public_quote(q)
        with self.assertRaises(PaperRiskUnavailable):
            s(q)

    def test_profile_roundtrip_and_legacy_unchanged(self):
        from crypto_intelligence_agent.paper_profile_d487 import snapshot,save
        from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
        sample=Path(__file__).resolve().parents[1]/"docs/examples/d453_public_paper_policy.example.json"
        p=self.home/"strategy.json";shutil.copyfile(sample,p);p.chmod(0o600)
        first=snapshot(p)
        self.assertNotIn("risk",first)
        self.assertIsNone(read_owner_paper_policy(p).limits.portfolio_budget)
        new=save(p,revision=first["revision"],edits={"risk":{"portfolio_budget":BUDGET.as_json()}})
        self.assertEqual(read_owner_paper_policy(p).limits.portfolio_budget,BUDGET)
        self.assertEqual(new["risk"]["portfolio_budget"],BUDGET.as_json())
        old=save(p,revision=new["revision"],edits={"risk":{"portfolio_budget":None}})
        self.assertNotIn("risk",old)
        self.assertIsNone(read_owner_paper_policy(p).limits.portfolio_budget)


@unittest.skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,
                     "owner-only combined exit lifecycle")
class CombinedWinnerLifecycleTests(unittest.TestCase):
    def test_partial_protection_and_residual_trail_after_restart_and_gap(self):
        from crypto_intelligence_agent.paper_order_store import SQLitePaperOrderJournal
        from crypto_intelligence_agent.paper_position_reservations import SQLitePaperPositionJournal
        from crypto_intelligence_agent.j2_observed_paper_entry_d447 import reserve_observed_paper_entry
        from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import (
            arm_observed_paper_entry,materialize_observed_paper_entry)
        from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import load_private_paper_routes
        from crypto_intelligence_agent.paper_runner_trailing import PaperRunnerTrailPolicy,CONTINUOUS_CHECKPOINT
        from crypto_intelligence_agent.paper_intrahour_runner_bridge_d395 import PaperRunnerTickDecision
        from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_protected_trace
        from crypto_intelligence_agent.paper_runner_journal import load_paper_runner_journal
        from test_j4_automatic_entry_materializer_d448 import POLICY
        from crypto_intelligence_agent.synthetic_partial_exits import (
            ExitBasis,SyntheticExitTranche)
        for side,three in (("LONG",False),("SHORT",False),("LONG",True),("SHORT",True)):
            with self.subTest(side=side,three=three),tempfile.TemporaryDirectory(prefix="cia-d629-winner-") as tmp:
                home=Path(tmp);home.chmod(0o700)
                op=home/"paper-orders.sqlite";pp=home/"paper-positions.sqlite"
                orders=SQLitePaperOrderJournal(op);positions=SQLitePaperPositionJournal(pp)
                op.chmod(0o600);pp.chmod(0o600)
                args=inputs(side)
                r=reserve_observed_paper_entry(**args,journal=orders,position_journal_path=pp)
                policy=replace(POLICY,stop_distance_bps=D(150),protect_partial_profit=True)
                if three:
                    policy=replace(policy,target_distances_bps=(D(200),D(300),D(400)),
                        tranches=(SyntheticExitTranche(ExitBasis.INITIAL_POSITION,D(20)),
                                  SyntheticExitTranche(ExitBasis.REMAINING_BALANCE,D(25)),
                                  SyntheticExitTranche(ExitBasis.INITIAL_POSITION,D(40))),
                        runner_floor_percent=D(20))
                trail=PaperRunnerTrailPolicy(D(0),D(50),5000,5000,CONTINUOUS_CHECKPOINT)
                arm_observed_paper_entry(private_paper_directory=home,intent_id=r.intent_id,
                    policy=policy,runner_trailing=trail,allow_paper_entry_strategy=True)
                q=args["quote"]
                def nextq(mark,ms=500):
                    nonlocal q
                    at=q.received_at_ms+ms
                    q=replace(q,received_at_ms=at,exchange_at_ms=at-1,mark_observed_at_ms=at-1,
                        cross_sequence=q.cross_sequence+1,mark_price=D(mark),last_price=D(mark),
                        bid_price=D(mark)-D(".1"),ask_price=D(mark)+D(".1"),bid_size=D(100),ask_size=D(100))
                    return q
                done=materialize_observed_paper_entry(private_paper_directory=home,intent_id=r.intent_id,
                        quote=nextq("100"),as_of_ms=q.received_at_ms,enable_hypothetical_open_fill=True)
                self.assertTrue(done["hypothetical_open_fill_written"])
                router=load_private_paper_routes(home,enable_hypothetical_exit_fills=True)
                pid=router.monitored_position_ids[0];route=router.route_for_position(pid)
                prices=("102.5","103.5","104.5") if side=="LONG" else ("97.5","96.5","95.5")
                for price in prices if three else prices[:2]:
                    router.process(nextq(price,1200));router.process(nextq(price))
                b=positions.load(pid)
                self.assertEqual(b.confirmed_remaining_units,b.runner_floor_units)
                self.assertGreater(b.confirmed_remaining_units,0)
                stop=router._effective_stop(route).stop_mark_price
                self.assertTrue(stop>=route.stop_rule.stop_mark_price if side=="LONG" else stop<=route.stop_rule.stop_mark_price)
                high="105" if side=="LONG" else "95"
                router.process(nextq(high))
                router.process(nextq("106" if side=="LONG" else "94"))
                self.assertTrue(route.runner_path.is_file())
                before=load_paper_runner_journal(route.runner_path,pp,pid,policy=trail,as_of_ms=q.received_at_ms)
                self.assertIsNotNone(before.last_stop_mark_quote)
                restarted=load_private_paper_routes(home,enable_hypothetical_exit_fills=True)
                rr=restarted.route_for_position(pid)
                self.assertEqual(restarted._effective_stop(rr).stop_mark_price,stop)
                # Resume a fresh causal witness after a known gap; retain high water.
                restarted.process(nextq("106" if side=="LONG" else "94",60_000))
                after=load_paper_runner_journal(rr.runner_path,pp,pid,policy=trail,as_of_ms=q.received_at_ms)
                self.assertGreaterEqual(after.observation_gap_count,1)
                self.assertEqual(after.last_stop_mark_quote,before.last_stop_mark_quote)
                result=restarted.process(nextq("105" if side=="LONG" else "95"))
                self.assertEqual(result.runner_decision,PaperRunnerTickDecision.EXIT_RESERVED)
                restarted.process(nextq("105" if side=="LONG" else "95"))
                b=positions.load(pid)
                self.assertEqual(b.confirmed_remaining_units,0)
                self.assertEqual(b.filled_exit_units,b.initial_confirmed_units)
                self.assertEqual([x.tranche_step for x in b.exit_orders],
                                 [1,2,3,0] if three else [1,2,0])
                t=read_protected_trace(home,pid)
                self.assertGreater(t.runner_filled,0)
                self.assertGreater(D(replay_portfolio((t,),bankroll=D(200))["cashflow_before_funding_quote"]),0)
                self.assertFalse(restarted.sanitized_report()["orders_sent"])


class MarkClockContinuityTests(unittest.TestCase):
    def test_bbo_delta_cannot_refresh_stale_mark_or_new_ratchet(self):
        from crypto_intelligence_agent.paper_intrahour_proof_d392 import _new_position,POSITION_ID
        from crypto_intelligence_agent.paper_intrahour_emergency_stop_d388 import (
            PaperEmergencyStopRule,PaperEmergencyStopState,step_paper_emergency_stop)
        with tempfile.TemporaryDirectory() as tmp:
            db=Path(tmp)/"positions.sqlite"
            positions=_new_position(db,short=False)
            b=positions.load(POSITION_ID)
            at=b.as_of_ms+10000
            q=replace(inputs()["quote"],exchange_at_ms=at-1,received_at_ms=at,
                mark_observed_at_ms=at-6000,mark_price=D(98),last_price=D(98),
                bid_price=D("97.9"),ask_price=D("98.1"))
            s=step_paper_emergency_stop(db,POSITION_ID,rule=PaperEmergencyStopRule(D(99)),
                                      quote=q,as_of_ms=at)
            self.assertEqual(s.state,PaperEmergencyStopState.STALE)
            self.assertEqual(len(positions.load(POSITION_ID).exit_orders),0)
            # Fresh, but preceding the new protection's checkpoint.
            q=replace(q,mark_observed_at_ms=at-100)
            rule=PaperEmergencyStopRule(D(99),minimum_mark_at_ms=at-50)
            s=step_paper_emergency_stop(db,POSITION_ID,rule=rule,quote=q,as_of_ms=at)
            self.assertEqual(s.state,PaperEmergencyStopState.STALE)
            fresh=replace(q,mark_observed_at_ms=at-1)
            s=step_paper_emergency_stop(db,POSITION_ID,rule=rule,quote=fresh,as_of_ms=at)
            self.assertEqual(s.state,PaperEmergencyStopState.RESERVED)
            self.assertEqual(len(positions.load(POSITION_ID).exit_orders),1)

    def test_d385_real_mark_clock_not_refreshed_on_book_only_delta(self):
        from crypto_intelligence_agent.bybit_public_ticker_state_d385 import BybitPublicTickerBook,causal_mark_clock
        from crypto_intelligence_agent.paper_intrahour_proof_d392 import _frame,HOUR_START_MS
        at=HOUR_START_MS+600000
        book=BybitPublicTickerBook(ranked_symbols=("BTCUSDT",),universe_at_ms=at-1)
        book.begin_acknowledged_session()
        first=book.ingest(_frame(at_ms=at,cs=1,kind="snapshot",mark="100",bid="99.9",ask="100.1"),received_at_ms=at)
        import json
        raw=json.loads(_frame(at_ms=at+5000,cs=2,kind="delta",mark="100",bid="99.8",ask="100.2"))
        raw["data"].pop("markPrice")
        second=book.ingest(json.dumps(raw),received_at_ms=at+5000)
        self.assertEqual(second.mark_observed_at_ms,first.mark_observed_at_ms)
        self.assertIsNone(causal_mark_clock(second,as_of_ms=at+5000,max_age_ms=3000))


@unittest.skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,
                     "owner-only frozen plan and profile")
class FrozenFundingAndFlexibleExitTests(unittest.TestCase):
    def test_reuse_exact_frozen_cohort_with_new_positions(self):
        from crypto_intelligence_agent.j4_paper_recent_funding_d621 import (
            BAR,build_funding_plan,frozen_plan,persist_frozen_plan,assess_frozen_funding_against_inventory)
        from test_j4_paper_funding_protection_d621_d622 import closed,E
        a=closed()
        b=replace(closed(),position_id="new")
        with tempfile.TemporaryDirectory(prefix="cia-d629-funding-") as tmp:
            home=Path(tmp);home.chmod(0o700)
            raw=frozen_plan((a,),inventory_sha256="a"*64,closed_before_ms=E+2*BAR)
            digest,_=persist_frozen_plan(home,raw)
            r=assess_frozen_funding_against_inventory((a,b),evidence_directory=home,plan_sha256=digest)
            self.assertEqual(r["frozen_positions"],1)
            self.assertEqual(r["outside_frozen_cohort_closed"],1)
            self.assertEqual(r["planned_funding_root_requests"],len(build_funding_plan((a,),closed_before_ms=E+2*BAR)))
            self.assertEqual(r["public_gets"],0)
            self.assertIsNone(r["conditional_net_after_funding_low_quote"])
            with self.assertRaises(DataValidationError):
                assess_frozen_funding_against_inventory((replace(a,entry_price=D(101)),b),
                    evidence_directory=home,plan_sha256=digest)

    def test_variable_tranches_backend_and_conservation(self):
        from crypto_intelligence_agent.paper_profile_d487 import snapshot,save
        from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
        from crypto_intelligence_agent.synthetic_partial_exits import SyntheticExitPlan,plan_synthetic_partial_exits
        sample=Path(__file__).resolve().parents[1]/"docs/examples/d453_public_paper_policy.example.json"
        with tempfile.TemporaryDirectory(prefix="cia-d629-profile-") as tmp:
            home=Path(tmp);home.chmod(0o700);p=home/"strategy.json"
            shutil.copyfile(sample,p);p.chmod(0o600)
            first=snapshot(p)
            new=save(p,revision=first["revision"],edits={"paper":{
                "target_distances_bps":["100","200","300"],
                "tranches":[{"basis":"INITIAL_POSITION","percent":"20"},
                            {"basis":"REMAINING_BALANCE","percent":"25"},
                            {"basis":"INITIAL_POSITION","percent":"40"}],
                "runner_floor_percent":"20"}})
            cfg=read_owner_paper_policy(p)
            allocation=plan_synthetic_partial_exits(SyntheticExitPlan(D(100),cfg.exits.tranches,
                                                        cfg.exits.runner_floor_percent))
            self.assertEqual([a.exit_units for a in allocation.allocations],[20,20,40])
            self.assertEqual(allocation.remaining_units,20)
            old=p.read_bytes()
            with self.assertRaises(DataValidationError):
                save(p,revision=new["revision"],edits={"paper":{"target_distances_bps":["100"]}})
            self.assertEqual(p.read_bytes(),old)
            new=save(p,revision=new["revision"],edits={"paper":{
                "target_distances_bps":["100"],"tranches":[{"basis":"INITIAL_POSITION","percent":"100"}],
                "runner_floor_percent":"0"}})
            self.assertEqual(len(read_owner_paper_policy(p).exits.tranches),1)
