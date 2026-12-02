"""D586 public funding observations and closed fill bounds, fully offline."""
from decimal import Decimal as D
from dataclasses import replace
import os
from pathlib import Path
import tempfile
import unittest

from crypto_intelligence_agent.j4_public_funding_capture_d586 import (
    FundingObservationCapture, read_observation_archive, MAX_RECORDS,
)
from crypto_intelligence_agent.j4_paper_funding_reconciliation_d586 import closed_fill_funding_bounds
from crypto_intelligence_agent.j3_funding_replay_d537 import ObservedFundingHistory
from crypto_intelligence_agent.market_data import DataValidationError
from test_bybit_public_ticker_state_d385 import book, ticker, NOW

HOUR = 3_600_000
T = NOW // HOUR * HOUR


def source(*, rate="0.0001", events=None, omit_mark=False, complete=True):
    times = (T - HOUR, T, T + HOUR)
    rows = [(t, "100", "102", "98", "100") for t in times if not (omit_mark and t == T-HOUR)]
    return ObservedFundingHistory(start=T-HOUR, end=T+2*HOUR, resolution="1h",
        funding={"query_coverage_complete":complete,"rows":[(T,rate)] if events is None else events},
        mark={"query_coverage_complete":not omit_mark,"rows":rows})


def closed(h, side="LONG", opened=T-60000, fills=None):
    return closed_fill_funding_bounds(history=h, side=side, opened_at_ms=opened,
        initial_units=D("10"), exit_fills=fills or ((T+60000,D("10")),))


class FundingBoundsTests(unittest.TestCase):
    def test_positive_rate_long_debit_short_credit(self):
        a=closed(source())
        b=closed(source(),side="SHORT")
        self.assertEqual(D(a["conditional_signed_funding_cost_low_quote"]),D("0.098"))
        self.assertEqual(D(a["conditional_signed_funding_cost_high_quote"]),D("0.102"))
        self.assertEqual(D(b["conditional_signed_funding_cost_low_quote"]),D("-0.102"))
        self.assertEqual(D(b["conditional_signed_funding_cost_high_quote"]),D("-0.098"))
        self.assertEqual(a["observed_exposed_events"],1)
        self.assertFalse(a["funding_settlement_verified"])

    def test_negative_rate_reverses_direction(self):
        r=closed(source(rate="-0.0001"),side="SHORT")
        self.assertEqual(D(r["conditional_signed_funding_cost_low_quote"]),D("0.098"))

    def test_partial_before_window_changes_remaining_quantity(self):
        r=closed(source(),fills=((T-10000,D("4")),(T+60000,D("6"))))
        self.assertEqual(D(r["conditional_signed_funding_cost_low_quote"]),D("0.0588"))
        self.assertEqual(D(r["conditional_signed_funding_cost_high_quote"]),D("0.0612"))

    def test_partial_at_boundary_and_open_boundary_are_uncertain(self):
        r=closed(source(),fills=((T,D("4")),(T+60000,D("6"))))
        self.assertEqual(D(r["conditional_signed_funding_cost_low_quote"]),D("0.0588"))
        self.assertEqual(D(r["conditional_signed_funding_cost_high_quote"]),D("0.102"))
        r=closed(source(),opened=T+1000)
        self.assertEqual(D(r["conditional_signed_funding_cost_low_quote"]),D(0))
        self.assertEqual(D(r["conditional_signed_funding_cost_high_quote"]),D("0.102"))
        r=closed(source(),fills=((T-1000,D("10")),))
        self.assertEqual(D(r["conditional_signed_funding_cost_low_quote"]),D(0))
        self.assertEqual(D(r["conditional_signed_funding_cost_high_quote"]),D("0.102"))

    def test_unknown_query_or_mark_is_not_zero(self):
        for h,label in ((source(complete=False),"funding_query_incomplete"),
                        (source(omit_mark=True),"mark_window_incomplete")):
            r=closed(h)
            self.assertEqual(r["status"],label)
            self.assertIsNone(r["conditional_signed_funding_cost_low_quote"])
        r=closed(source(events=[]))
        self.assertEqual(r["status"],"no_observed_event_in_covered_query")
        self.assertFalse(r["funding_calendar_verified"])
        self.assertEqual(r["observed_exposed_events"],0)

    def test_invalid_opening_or_exit_quantity_rejected(self):
        for fills in (((T+60000,D("9")),),((T+60000,D("11")),),
                      ((T+60000,D("5")),(T+1000,D("5")))):
            with self.subTest(fills=fills),self.assertRaises(DataValidationError):
                closed(source(),fills=fills)


class FundingCaptureTests(unittest.TestCase):
    def capture(self):
        c=FundingObservationCapture(symbols=frozenset(("BTCUSDT","ETHUSDT")),
             scope_sha256="a"*64,data_mode="injected_offline_protocol_replay")
        c.reset_session()
        return c

    def test_transition_preserves_original_schedule_and_no_session_bridge(self):
        c=self.capture(); b=book(); epoch=NOW+1000
        q=b.ingest(ticker(nextFundingTime=str(epoch)),received_at_ms=NOW)
        c.observe(q)
        before=b.ingest(ticker(kind="delta",cs=11,ts=NOW+800,markPrice="101"),
                        received_at_ms=NOW+810)
        c.observe(before)
        after=b.ingest(ticker(kind="delta",cs=12,ts=NOW+1100,nextFundingTime=str(epoch+HOUR),
                              fundingRate="0.0002"),received_at_ms=NOW+1110)
        c.observe(after)
        row=c.payload("lease_completed")["records"][0]
        self.assertEqual(row["before"]["exchange_at_ms"],NOW+800)
        self.assertEqual(row["after"]["next_funding_at_ms"],epoch+HOUR)
        self.assertEqual(row["after"]["indicated_funding_rate"],"0.0002")
        c.reset_session()
        c.observe(replace(after,next_funding_at_ms=epoch,
                          next_funding_observed_at_ms=NOW+1100))
        self.assertEqual(len(c.records),3)
        self.assertEqual(row["after"]["exchange_at_ms"],NOW+1100)

    def test_no_schedule_and_cap_are_explicit(self):
        c=self.capture();b=book()
        q=b.ingest(ticker(),received_at_ms=NOW)
        c.observe(q)
        self.assertEqual(c.missing_schedule_frames,1)
        for i in range(MAX_RECORDS+1):
            c.observe(replace(q,next_funding_at_ms=NOW+1000+i,
                              next_funding_observed_at_ms=q.exchange_at_ms))
        self.assertEqual(len(c.records),MAX_RECORDS)
        self.assertTrue(c.truncated)

    @unittest.skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,
                         "owner-only POSIX archive")
    def test_archive_is_immutable_owner_only_and_digest_checked(self):
        c=self.capture();b=book()
        q=b.ingest(ticker(nextFundingTime=str(NOW+1000)),received_at_ms=NOW)
        c.observe(q)
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp);home.chmod(0o700)
            r=c.archive(home,lease_status="lease_completed")
            self.assertEqual(r["status"],"archived_observations")
            digest=r["archive_sha256"]
            self.assertEqual(c.archive(home,lease_status="lease_completed"),r)
            p=read_observation_archive(home,digest)
            self.assertEqual(p["source_mode"],"injected_offline_protocol_replay")
            self.assertFalse(p["funding_settlement_verified"])
            path=home/("d586-funding-lease-"+digest+".json")
            self.assertEqual(path.stat().st_mode & 0o777,0o600)
            path.write_bytes(b'{}')
            with self.assertRaises(DataValidationError):
                read_observation_archive(home,digest)
            self.assertEqual(c.archive(home,lease_status="lease_completed")["status"],
                             "archive_unavailable")
