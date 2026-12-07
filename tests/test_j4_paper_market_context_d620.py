"""D620 causal market-context regressions."""
from dataclasses import replace
from decimal import Decimal as D
from types import SimpleNamespace as NS
import unittest
from test_j4_paper_portfolio_finance_d619 import trade, T, ExitFill
from crypto_intelligence_agent.j4_paper_market_context_d620 import (
    causal_entry_correlation,schedule_exposure,HOUR,
)
from crypto_intelligence_agent.market_data import DataValidationError

E=T//HOUR*HOUR
A=E+10000

def archive(captured,prices=(100,110,100,120),other=(100,110,100,120)):
    def series(symbol,values):
        return (symbol,tuple(NS(symbol=symbol,interval="1h",open_time_ms=E-(len(values)-i)*HOUR,close=D(v))
                             for i,v in enumerate(values)))
    return NS(source_mode="public_rest_observed_unverified",captured_at_ms=captured,
              window_end_ms=E,digest_sha256="a"*64,
              symbols=("BTCUSDT","ETHUSDT"),
              series=(series("BTCUSDT",prices),series("ETHUSDT",other)))

def pair(side="SHORT"):
    return (trade(opened=A),trade("two",side=side,opened=A+500,symbol="ETHUSDT"))

def observation(epoch,mode="public_ws_observed_unverified"):
    def sample(at,advertised):
        return {"exchange_at_ms":at,"received_at_ms":at+1,"next_funding_at_ms":advertised}
    return {"source_mode":mode,"records":[{"symbol":"BTCUSDT","advertised_funding_at_ms":epoch,
      "first":sample(epoch-20000,epoch),"before":sample(epoch-1000,epoch),
      "after":sample(epoch+1000,epoch+HOUR)}]}

class MarketContextTests(unittest.TestCase):
    def test_causal_direction_and_no_future(self):
        a=archive(A-1)
        b=archive(A+1000,other=(120,100,110,100))
        r=causal_entry_correlation(pair(),(a,b),returns=3)
        self.assertEqual(r["evaluated_pairs"],1)
        self.assertEqual(D(r["max_direction_adjusted_correlation"]),-1)
        self.assertFalse(r["risk_gate_applied"])
        s=causal_entry_correlation(pair("LONG"),(a,),returns=3)
        self.assertEqual(D(s["max_direction_adjusted_correlation"]),1)
        missing=causal_entry_correlation(pair(),(b,),returns=3)
        self.assertEqual(missing["missing_causal_archive"],1)
        self.assertIsNone(missing["max_direction_adjusted_correlation"])

    def test_constant_and_no_overlap(self):
        r=causal_entry_correlation(pair(),(archive(A-1,other=(100,100,100,100)),),returns=3)
        self.assertEqual(r["insufficient_or_constant_returns"],1)
        a,b=pair()
        r=causal_entry_correlation((a,trade("two",opened=A+3000,symbol="ETHUSDT")),
                                   (archive(A-1),),returns=3)
        self.assertEqual(r["same_ms_close_open_ambiguous"],1)
        self.assertIsNone(r["max_direction_adjusted_correlation"])

    def test_dedupe_and_boundary_exposure(self):
        a=trade(opened=A,exits=(ExitFill(A+30000,D("0.5"),D(110)),
                               ExitFill(A+60000,D("0.5"),D(120))))
        a=replace(a,checkpoint_ms=A+60000)
        x=observation(A+20000)
        r=schedule_exposure((a,),(x,x,observation(A+50000,"injected_offline_protocol_replay")),
                            cutoff_ms=A+70000)
        self.assertEqual(r["possible_position_events"],1)
        self.assertEqual(r["both_near_samples"],1)
        self.assertEqual(r["positive_minimum_quantity"],1)
        self.assertIsNone(r["funding_cost_quote"])
        y=observation(A+30000)
        r=schedule_exposure((a,),(y,),cutoff_ms=A+70000)
        self.assertEqual(r["quantity_boundary_uncertain"],1)
        self.assertFalse(r["missing_schedule_implies_zero"])

    def test_unknown_schedule_not_zero(self):
        a=trade(opened=A)
        r=schedule_exposure((a,),(),cutoff_ms=A+10000)
        self.assertEqual(r["positions_without_observed_possible_event"],1)
        self.assertIsNone(r["funding_cost_quote"])
        self.assertFalse(r["funding_settlement_verified"])
        with self.assertRaises(DataValidationError):
            schedule_exposure((a,),(),cutoff_ms=A+1)

    def test_open_leg_remains_active_past_last_fill_checkpoint(self):
        a=replace(trade(opened=A,exits=(),remaining=D(1)),checkpoint_ms=A)
        b=trade("two",opened=A+500,symbol="ETHUSDT")
        r=causal_entry_correlation((a,b),(archive(A-1),),returns=3)
        self.assertEqual(r["overlap_pairs"],1)
        self.assertEqual(r["evaluated_pairs"],1)
