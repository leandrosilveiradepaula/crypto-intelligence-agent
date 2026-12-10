"""D658 gross lifecycle: no clock exit, four partials, terminal liquidation."""
from decimal import Decimal as D
from dataclasses import replace
from unittest import TestCase
from crypto_intelligence_agent.j3_annual_lifecycle_d658 import Terms,Position,replay_signals,aggregate,mark_read_start
from crypto_intelligence_agent.j3_intrahour_replay_d518 import FIVE_MS
from crypto_intelligence_agent.j3_long_history_d528 import HOUR_MS
from crypto_intelligence_agent.market_data import DataValidationError
from test_j3_observed_exit_scenarios_d517 import bar,END

T=END
TERMS=Terms(D(1),50,tuple(map(D,(150,300,500,1000))),tuple(map(D,(25,25,25,25))),D(50))
def candle(at,op="100",hi="100.1",lo="99.9",cl="100"):
    return replace(bar(0),interval="5m",open_time_ms=at,close_time_ms=at+FIVE_MS-1,
                   open=D(op),high=D(hi),low=D(lo),close=D(cl))
def mark(b):return (b.open_time_ms,b.open,b.high,b.low,b.close)

class LifecycleTests(TestCase):
    def test_all_four_targets_after_weeks_no_time_exit(self):
        p=Position(TERMS,"LONG",None,T,D(100),"adverse_first")
        for i in range(22*24*12):
            b=candle(T+i*FIVE_MS)
            p.step(b,mark(b))
        self.assertIsNone(p.terminal);self.assertEqual(p.remaining,1)
        b=candle(p.next_at,hi="111",lo="99.9",cl="110")
        p.step(b,mark(b))
        self.assertEqual(p.terminal,"tp4")
        self.assertEqual(p.hits,4);self.assertEqual(p.gross,D("2.4375"))
        self.assertEqual(p.report()["duration_observed_ms"],(22*24*12+1)*FIVE_MS)
    def test_short_all_targets(self):
        p=Position(TERMS,"SHORT",None,T,D(100),"adverse_first")
        b=candle(T,hi="100.1",lo="89",cl="90")
        p.step(b,mark(b));self.assertEqual(p.gross,D("2.4375"));self.assertEqual(p.terminal,"tp4")
    def test_liquidation_prevents_fictitious_recovery_even_no_stop(self):
        for stop in (400,500,600,None):
            p=Position(TERMS,"LONG",stop,T,D(100),"adverse_first")
            b=candle(T,hi="112",lo="95",cl="110")
            p.step(b,mark(b))
            self.assertEqual(p.terminal,"liquidation");self.assertEqual(p.gross,-1);self.assertEqual(p.hits,0)
            with self.assertRaises(DataValidationError):p.step(candle(T+FIVE_MS),mark(candle(T+FIVE_MS)))
    def test_same_bar_order_and_partial_capital(self):
        b=candle(T,hi="103.1",lo="98",cl="100")
        p=Position(TERMS,"LONG",None,T,D(100),"favorable_first")
        p.step(b,mark(b))
        self.assertEqual(p.hits,2);self.assertEqual(p.terminal,"liquidation")
        self.assertEqual(p.gross,D(".0625"))
    def test_stop_before_liquidation_when_trade_mark_diverge(self):
        b=candle(T,hi="100",lo="95",cl="96")
        p=Position(TERMS,"LONG",400,T,D(100),"adverse_first")
        p.step(b,(T,D(100),D(100),D(99),D(99)))
        self.assertEqual(p.terminal,"stop");self.assertEqual(p.gross,D(-2))
    def test_gap_not_fake_close_resume_exact_bar(self):
        p=Position(TERMS,"LONG",None,T,D(100),"adverse_first")
        b=candle(T);p.step(b,mark(b))
        rec=p.report("unresolved_gap")
        self.assertEqual(rec["remaining"],1);self.assertIsNone(rec["closed_bar_end_exclusive_ms"])
        later=candle(T+2*FIVE_MS)
        with self.assertRaises(DataValidationError):p.step(later,mark(later))
        b=candle(T+FIVE_MS,hi="111",cl="110")
        p.step(b,mark(b));self.assertEqual(p.terminal,"tp4")
    def test_late_entry_and_occupied_signal_not_dropped(self):
        b=candle(T);b2=candle(T+FIVE_MS)
        res=replay_signals([(T,"LONG","BTC_up"),(T+FIVE_MS,"LONG","BTC_up")],
            trade={T:b,T+FIVE_MS:b2},marks={T:mark(b),T+FIVE_MS:mark(b2)},good_hours={T//HOUR_MS*HOUR_MS},
            terms=TERMS,stop_bps=None,order="adverse_first",end=T+2*FIVE_MS)
        # Unknown future at the end is not a closed trade. Subsequent opportunity
        # occurs before the last valid observed end, so it is occupied, not lost.
        self.assertEqual(res["admitted"],1);self.assertEqual(res["records"][0]["status"],"open_at_data_end")
        self.assertEqual(res["opportunities"],2)
        self.assertEqual(res["occupied"],1)
        self.assertEqual(res["unavailable"],0)

    def test_launch_mark_read_boundary_matches_hourly_signals(self):
        self.assertEqual(mark_read_start(T,T-FIVE_MS),T)
        self.assertEqual(mark_read_start(T,T+FIVE_MS),T+HOUR_MS)
        self.assertEqual(mark_read_start(T,T+HOUR_MS),T+HOUR_MS)
