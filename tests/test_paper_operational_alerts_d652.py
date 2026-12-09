"""D652 alerts use the actual checked trade projection, with no trading action."""
from contextlib import redirect_stdout
from dataclasses import replace
from decimal import Decimal as D
from io import StringIO
import json
from unittest import TestCase
from unittest.mock import patch
from urllib.error import URLError

from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import replay_portfolio
from crypto_intelligence_agent.paper_trade_dashboard_d649 import build_trade_dashboard
from scripts import read_paper_operational_alerts_d652 as a
from test_j4_paper_portfolio_finance_d619 import trade, T, ExitFill


class OperationalAlerts(TestCase):
    def fixture(self):
        # One position opens, exits partially, then closes beyond the first
        # requested cutoff. A second opens and closes entirely in-window.
        first=replace(trade("private-a",opened=T+1000,
                    exits=(ExitFill(T+2000,D(".5"),D("110")),
                           ExitFill(T+6000,D(".5"),D("115")))),checkpoint_ms=T+7000)
        second=trade("private-b","SHORT",T+3000,
                     exits=(ExitFill(T+4000,D(1),D(105)),))
        traces=(first,second)
        report=replay_portfolio(traces,bankroll=D(1))
        t=build_trade_dashboard(traces,report,{}, {})
        t.update(observed_at_ms=T+8000,history_revision="a"*64,
                 position_inventory_stable_on_readback=True)
        session={"history_revision":"a"*64,"position_count":2,
                 "closed_position_count":2,"open_position_count":0,"orders_sent":False}
        decision={"schema_version":"d509-paper-decision-funnel-v1","orders_sent":False,
                  "source":"previous_completed_public_lease_only","status":"last_lease_abstained",
                  "last_lease_at_ms":T+3500,"sampled_at_ms":T+8000,
                  "primary_failure_stage":"rest_warmup",
                  "primary_failure_category":"provider_rate_limit_no_retry",
                  "research_cohort_complete":None}
        operator={"schema_version":"j5-resident-paper-readonly-d456-v1","real_orders_sent":False,
                  "status":"observing_public_lease","last_reported_at_ms":T+7900,
                  "sampled_at_ms":T+8000}
        return t,session,decision,operator

    def test_half_open_window_detects_entry_exit_between_samples(self):
        data=self.fixture()
        report=a.build_report(*data,since_ms=T,until_ms=T+4000)
        self.assertEqual((report["entries"],report["partial_exits"],report["closures"]),(2,1,1))
        self.assertEqual([e["kind"] for e in report["events"]],
                         ["ENTRY","PARTIAL_EXIT","ENTRY","CLOSED"])
        part=report["events"][1]
        self.assertEqual(D(part["remaining_units_at_cutoff"]),D(".5"))
        self.assertNotIn("net_before_funding_quote",part)
        self.assertEqual(report["events"][-1]["funding_status"],"pending")
        self.assertIsNone(report["events"][-1]["net_after_funding_low_quote"])
        self.assertTrue(report["lease"]["new_terminal_in_window"])
        self.assertFalse(report["lease"]["all_intermediate_failures_available"])
        self.assertNotIn("private-a",json.dumps(report))
        self.assertFalse(report["external_delivery_verified"])
        next_report=a.build_report(*data,since_ms=T+4000,until_ms=T+8000)
        self.assertEqual((next_report["entries"],next_report["partial_exits"],
                          next_report["closures"]),(0,0,1))
        self.assertEqual(D(next_report["events"][0]["remaining_units_at_cutoff"]),0)
        self.assertFalse(next_report["lease"]["new_terminal_in_window"])
        self.assertEqual(D(next_report["events"][0]["net_before_funding_quote"]),
                         D(next(r["net_before_funding_quote"] for r in data[0]["rows"]
                                if r["side"]=="LONG")))

    def test_valid_empty_window_is_not_all_clear(self):
        report=a.build_report(*self.fixture(),since_ms=T+7000,until_ms=T+8000)
        self.assertEqual(report["events"],[])
        self.assertFalse(report["uninterrupted_market_coverage_verified"])
        self.assertFalse(report["orders_sent"])

    def test_mismatch_invalid_clock_and_duplicate_or_unsafe_trade(self):
        for edit in (
            lambda t,s: s.update(history_revision="b"*64),
            lambda t,s: t.update(orders_sent=True),
            lambda t,s: t.update(position_inventory_stable_on_readback=False),
            lambda t,s: t["rows"][0].update(remaining_units="0.1"),
            lambda t,s: t["rows"][0].update(key=t["rows"][1]["key"]),
            lambda t,s: t["rows"][0].update(symbol="<script>"),
            lambda t,s: t["rows"][0].update(net_before_funding_quote="NaN"),
            lambda t,s: t["rows"][0]["exit_fills"][0].update(at_ms=T-1),
            lambda t,s: t["rows"][0].update(net_after_funding_low_quote="0"),
        ):
            t,s,d,o=self.fixture();edit(t,s)
            with self.assertRaises(a.Unavailable):
                a.build_report(t,s,d,o,since_ms=T,until_ms=T+8000)
        for since,until in ((T,T),(T,T+8001),(T-a.DAY,T+1)):
            with self.assertRaises(a.Unavailable):
                a.build_report(*self.fixture(),since_ms=since,until_ms=until)

    def test_optional_health_sources_unavailable_does_not_invent_alerts(self):
        t,s,_,_=self.fixture()
        report=a.build_report(t,s,None,None,since_ms=T,until_ms=T+8000)
        self.assertEqual(report["closures"],2)
        self.assertIsNone(report["lease"]["new_terminal_in_window"])
        self.assertEqual(report["operator"]["status"],"unavailable")

    def test_cli_only_fixed_reads_and_no_untrusted_error_text(self):
        t,s,d,o=self.fixture()
        values={"paper-trades":t,"paper-session?limit=10":s,
                "paper-decision-funnel":d,"paper-operator":o}
        out=StringIO()
        with patch.object(a,"read_json",side_effect=values.__getitem__) as read,redirect_stdout(out):
            result=a.main(["--since-ms",str(T),"--until-ms",str(T+8000)])
        self.assertEqual(result,0)
        self.assertEqual(set(x.args[0] for x in read.call_args_list),set(values))
        self.assertEqual(json.loads(out.getvalue())["closures"],2)
        out=StringIO()
        with patch.object(a,"read_json",side_effect=URLError("private info")),redirect_stdout(out):
            result=a.main(["--since-ms",str(T),"--until-ms",str(T+8000)])
        self.assertEqual(result,65)
        self.assertNotIn("private info",out.getvalue())
        with self.assertRaises(a.Unavailable):a.read_json("https://example.com")
        with self.assertRaises(a.Unavailable):a.NoRedirect().redirect_request()
        with self.assertRaises(a.Unavailable):a.unique([("a",1),("a",2)])
