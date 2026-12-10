"""D663 cross wallet diagnostics, no market calls or journal mutations."""
from decimal import Decimal as D
from pathlib import Path
from threading import RLock
from types import SimpleNamespace
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
import json,os

from crypto_intelligence_agent import j4_cross_paper_reference_d663 as c
from crypto_intelligence_agent.j4_portfolio_budget_d629 import PortfolioBudgetPolicy
from crypto_intelligence_agent.j4_paper_protection_finance_d622 import MarkWitness
from crypto_intelligence_agent.market_data import DataValidationError
from test_j4_paper_portfolio_finance_d619 import trade,T

P=PortfolioBudgetPolicy(D(200),D(100),D(100),D(1000),D(1),D(50))
NOW=T+5000

class CrossReference(TestCase):
    def test_complete_shared_account_marks(self):
        a=trade(exits=(),remaining=D(1))
        b=trade("two",side="SHORT",symbol="ETHUSDT",exits=(),remaining=D(1))
        r=c.cross_report((a,b),P,(MarkWitness(a.symbol,D(80),NOW-100,NOW-50),
                    MarkWitness(b.symbol,D(120),NOW-100,NOW-50)),now_ms=NOW,max_age_ms=3000,
                    runtime_policy_confirmed=True,projection_at_ms=NOW)
        self.assertTrue(r["mark_coverage_complete"])
        self.assertEqual(D(r["unrealized_mark_pnl_quote"]),-40)
        self.assertEqual(D(r["gross_mark_exposure_quote"]),200)
        self.assertEqual(D(r["cross_current_initial_margin_quote"]),4)
        self.assertEqual(D(r["cross_reserved_margin_quote"]),D("4.4"))
        self.assertEqual(D(r["cross_maintenance_margin_quote"]),1)
        self.assertFalse(r["liquidation_verified"])
        self.assertFalse(r["orders_sent"])
    def test_stale_or_partial_marks_never_create_zero_exposure(self):
        a=trade(exits=(),remaining=D(1))
        for marks in ((),(MarkWitness(a.symbol,D(80),NOW-4000,NOW-100),)):
            r=c.cross_report((a,),P,marks,now_ms=NOW,max_age_ms=3000,
                             runtime_policy_confirmed=False,projection_at_ms=None)
            self.assertFalse(r["mark_coverage_complete"])
            self.assertIsNone(r["gross_mark_exposure_quote"])
            self.assertIsNone(r["reference_equity_quote"])
            self.assertEqual(D(r["committed_requested_margin_quote"]),2)
    def test_projection_excludes_old_marks_and_validates_clocks(self):
        def q(symbol,at):
            return SimpleNamespace(symbol=symbol,mark_price=D("100"),mark_observed_at_ms=at,
                            exchange_at_ms=NOW-10,received_at_ms=NOW-5)
        risk=SimpleNamespace(_lock=RLock(),_portfolio_budget=P,_limit=3000,
                             _quotes={"BTCUSDT":q("BTCUSDT",NOW-100),"ETHUSDT":q("ETHUSDT",NOW-4000)})
        raw=c.build_payload(risk,NOW);d,p,marks=c.decode(raw)
        self.assertEqual(p,P);self.assertEqual([m.symbol for m in marks],["BTCUSDT"])
        d["marks"][0]["exchange_ms"]=NOW+1
        with self.assertRaises(DataValidationError):c.decode(json.dumps(d).encode())
    @skipUnless(os.name=="posix" and os.geteuid()!=0,"owner fixture")
    def test_ephemeral_projection_replaces_atomically_and_rejects_symlink(self):
        risk=SimpleNamespace(_lock=RLock(),_portfolio_budget=P,_limit=3000,_quotes={})
        with TemporaryDirectory() as tmp:
            home=Path(tmp);home.chmod(0o700)
            c.publish_ephemeral(home,c.build_payload(risk,NOW))
            c.publish_ephemeral(home,c.build_payload(risk,NOW+1))
            self.assertEqual(c.read_projection(home)[0]["captured_at_ms"],NOW+1)
            (home/c.FILE).unlink();(home/c.FILE).symlink_to(home/"missing")
            with self.assertRaises((DataValidationError,OSError)):c.publish_ephemeral(home,c.build_payload(risk,NOW))
