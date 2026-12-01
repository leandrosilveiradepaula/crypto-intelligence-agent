"""D566 long runner checkpoint, actual AUTO4 fixture and no exchange traffic."""
from contextlib import closing
from decimal import Decimal as D
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.paper_runner_trailing import (
    CONTINUOUS_CHECKPOINT, PaperRunnerMark, PaperRunnerTrailPolicy,
    PaperRunnerTrailState, inspect_paper_runner_trail,
)
from crypto_intelligence_agent.paper_runner_journal import (
    start_paper_runner_journal, append_paper_runner_mark, load_paper_runner_journal,
    _fingerprint,
)
from crypto_intelligence_agent.paper_runner_checkpoint_d566 import (
    checkpoint_start, checkpoint_report, checkpoint_advance,
)
from crypto_intelligence_agent.paper_position_reservations import SQLitePaperPositionJournal
from crypto_intelligence_agent.paper_runner_close_step import (
    step_durable_paper_runner_close, PaperRunnerCloseStepState,
)
from crypto_intelligence_agent.synthetic_order_lifecycle import PaperOrderEventKind
from test_paper_position_reservations import T, e, opened_order, plan, exit_order


class ContinuousRunnerCheckpointTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        self.position_path=self.root/"positions.sqlite"
        self.path=self.root/"runner.sqlite"
        self.position=SQLitePaperPositionJournal(self.position_path)
        b=self.position.create_position(
            position_id="fixture_d566_runner", opening_intent=opened_order(),
            opening_events=(e("d566_open",PaperOrderEventKind.FILL,1,"100"),),
            exit_plan=plan(),plan_version="fixture_d566_v1",
            synthetic_lot_step_units=D(1),as_of_ms=T+1)
        for i,amount in enumerate(("50","30","14"),1):
            order=exit_order(f"d566_exit{i}",amount,b.as_of_ms-T,
                             cap=str(b.confirmed_remaining_units))
            b=self.position.reserve_exit(b.position_id,i,order,as_of_ms=b.as_of_ms)
            b=self.position.append_exit_events(
                b.position_id,order.intent_id,
                (e(f"d566_fill{i}",PaperOrderEventKind.FILL,b.as_of_ms-T+1,amount),),
                as_of_ms=b.as_of_ms+1)
        self.b=b
        self.id=b.position_id
        self.policy=PaperRunnerTrailPolicy(D(100),D(50),5000,5000,CONTINUOUS_CHECKPOINT)

    def mark(self,price,n):
        return PaperRunnerMark(self.b.symbol,T+100+n*1000,D(price))

    def start(self):
        mark=self.mark("100",0)
        return start_paper_runner_journal(self.path,self.position_path,self.id,
            policy=self.policy,first_mark=mark,as_of_ms=mark.at_ms)

    def append(self,price,n):
        mark=self.mark(price,n)
        return append_paper_runner_mark(self.path,self.position_path,self.id,mark,
            policy=self.policy,as_of_ms=mark.at_ms)

    def load(self,n):
        return load_paper_runner_journal(self.path,self.position_path,self.id,
            policy=self.policy,as_of_ms=self.mark("100",n).at_ms)

    def test_matches_legacy_replay_and_handles_many_observations(self):
        f=_fingerprint(self.b)
        marks=tuple(self.mark(str(D("100")+D(i)/100),i) for i in range(200))
        data=checkpoint_start(f,self.policy,marks[0])
        report=checkpoint_report(data,self.b,f,self.policy,marks[0].at_ms)
        for m in marks[1:]:
            data=checkpoint_advance(data,report,self.policy,m,side=self.b.side)
            report=checkpoint_report(data,self.b,f,self.policy,m.at_ms)
        reference=inspect_paper_runner_trail(self.b,marks,policy=self.policy,
                                            as_of_ms=marks[-1].at_ms)
        self.assertEqual(report.state,reference.state)
        self.assertEqual(report.last_stop_mark_quote,reference.last_stop_mark_quote)
        for i in range(200,2000):
            m=self.mark("103",i)
            data=checkpoint_advance(data,report,self.policy,m,side=self.b.side)
            report=checkpoint_report(data,self.b,f,self.policy,m.at_ms)
        self.assertEqual(report.observed_tick_count,2000)
        self.assertEqual(report.last_stop_mark_quote,D("102.485"))
        self.assertFalse(report.sanitized_report()["full_mark_replay_retained"])

    def test_durable_beyond_256_and_gap_preserves_ratchet(self):
        before=self.position.load(self.id)
        with patch("socket.create_connection",side_effect=AssertionError("network")):
            self.start()
            self.append("103",1)
            for n in range(2,302):
                r=self.append("103",n)
            self.assertEqual(r.observed_tick_count,302)
            self.assertEqual(self.load(301),r)
            self.assertLessEqual(self.path.stat().st_size,65536)
            gap=self.append("103",360)
            self.assertEqual(gap.observation_gap_count,1)
            self.assertEqual(gap.max_observed_gap_ms,59000)
            self.assertEqual(gap.last_stop_mark_quote,D("102.485"))
            self.assertEqual(self.append("103",360),gap)
            with self.assertRaises(DataValidationError):
                self.append("104",360)
            with self.assertRaises(DataValidationError):
                self.append("103",359)
            self.assertEqual(self.load(360),gap)
        self.assertEqual(before,self.position.load(self.id))

    def test_latched_trigger_recovers_after_gap_without_inferred_fill(self):
        self.start()
        self.append("103",1)
        first=self.append("102",2)
        self.assertEqual(first.triggered_tick_number,3)
        self.assertEqual(first.state,PaperRunnerTrailState.TRIGGERED_HYPOTHETICAL_ONLY)
        with self.assertRaises(DataValidationError):
            self.load(80)
        # New fresh observed mark after a crash before reservation. The
        # prior confirmed trigger remains, even when market rebounded.
        recovered=self.append("104",80)
        self.assertEqual(recovered.triggered_tick_number,3)
        self.assertEqual(recovered.last_stop_mark_quote,first.last_stop_mark_quote)
        self.assertEqual(recovered.observation_gap_count,1)
        reserved=step_durable_paper_runner_close(self.path,self.position_path,self.id,
            policy=self.policy,as_of_ms=self.mark("104",80).at_ms)
        self.assertEqual(reserved.state,PaperRunnerCloseStepState.RESERVED_PAPER_ONLY)
        repeated=step_durable_paper_runner_close(self.path,self.position_path,self.id,
            policy=self.policy,as_of_ms=self.mark("104",81).at_ms)
        self.assertEqual(repeated.state,PaperRunnerCloseStepState.PENDING_RECONCILIATION_PAPER_ONLY)
        self.assertEqual(repeated.runner_order_count,1)
        self.assertFalse(repeated.orders_sent)

    def test_policy_and_digest_mismatch_fail_closed(self):
        self.start()
        with self.assertRaises(DataValidationError):
            load_paper_runner_journal(self.path,self.position_path,self.id,
                policy=PaperRunnerTrailPolicy(D(100),D(50),5000,5000),as_of_ms=T+100)
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("UPDATE paper_runner_state SET digest='bad'")
        with self.assertRaises(DataValidationError):
            self.load(0)
