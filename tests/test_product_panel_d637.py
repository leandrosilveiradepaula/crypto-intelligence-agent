"""D637 finance projection and pagination contract without provider network."""
from decimal import Decimal
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from scripts.serve_paper_profile_lab_d487 import _paper_finance_read,_history_index
from crypto_intelligence_agent.market_data import DataGapError

class FinancePanelTests(TestCase):
    def report(self):
        return {**{k:"1" for k in (
            "reference_bankroll_quote","gross_realized_quote","modeled_fees_quote",
            "modeled_slippage_quote","cashflow_before_funding_quote",
            "reference_balance_before_funding_quote","realized_cashflow_drawdown_quote",
            "remaining_requested_margin_pro_rata_quote")},
            "positions":3,"position_results":{"closed":2,"winner":1,"loser":1},
            "fill_events":5,"funding":{"resolved_closed_positions":1,"pending_requests":2},
            "conditional_cashflow_after_funding_low_quote":None,
            "conditional_cashflow_after_funding_high_quote":None,
            "position_inventory_stable_on_readback":True,"orders_sent":False,
            "account_balance_verified":False,"funding_settlement_verified":False}
    def test_explicit_funding_cohorts_and_unknown_global(self):
        a={"schema":"d635-reviewed-funding-cohorts-v2","plan_sha256":"a"*64,"supplemental_plan_sha256s":["b"*64]}
        with patch("crypto_intelligence_agent.j4_recent_funding_supervision_d624.read_activation",return_value=a), \
             patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_portfolio",return_value=self.report()) as read:
            r=_paper_finance_read(directory=Path("paper"),bankroll=Decimal(200),funding_directory=Path("evidence"))
            read.assert_called_once_with(paper_directory=Path("paper"),bankroll=Decimal(200),
                recent_funding_directory=Path("evidence"),recent_funding_plan_sha256="a"*64,
                recent_funding_supplemental_plan_sha256s=("b"*64,))
            self.assertEqual(r["funding_resolved_closed_positions"],1)
            self.assertIsNone(r["conditional_cashflow_after_funding_low_quote"])
            self.assertFalse(r["profile_modified"])
            self.assertEqual(r["public_gets"],0)
        with patch("crypto_intelligence_agent.j4_recent_funding_supervision_d624.read_activation",side_effect=[a,None]), \
             patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_portfolio",return_value=self.report()):
            with self.assertRaises(DataGapError):
                _paper_finance_read(directory=Path("paper"),bankroll=Decimal(200),funding_directory=Path("evidence"))
    def test_no_funding_directory_never_reads_activation(self):
        report=self.report();report["funding"]={}
        with patch("crypto_intelligence_agent.j4_recent_funding_supervision_d624.read_activation") as activation, \
             patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_portfolio",return_value=report) as read:
            r=_paper_finance_read(directory=Path("paper"),bankroll=Decimal(200))
            activation.assert_not_called()
            read.assert_called_once_with(paper_directory=Path("paper"),bankroll=Decimal(200))
            self.assertFalse(r["funding_evidence_configured"])
            self.assertIsNone(r["funding_resolved_closed_positions"])
    def test_history_revision_changes_even_if_position_order_is_unchanged(self):
        import sqlite3
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE paper_positions(position_id TEXT, checkpoint_at_ms INTEGER,digest TEXT)")
            db.executemany("INSERT INTO paper_positions VALUES(?,?,?)",(("a",100,"d1"),("b",200,"d2")))
            ids,revision=_history_index(db)
            db.execute("UPDATE paper_positions SET checkpoint_at_ms=201,digest='d3' WHERE position_id='b'")
            self.assertEqual(_history_index(db)[0],ids)
            self.assertNotEqual(_history_index(db)[1],revision)
