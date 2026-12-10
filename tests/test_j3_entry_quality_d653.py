"""D653 quality veto: causal prefix, subset identity, and default isolation."""
from dataclasses import replace
from decimal import Decimal as D
import json
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from crypto_intelligence_agent.j3_entry_quality_d653 import (
    parse_quality, quality_features, passes_quality,
)
from crypto_intelligence_agent.j3_long_replay_d529 import run_long_replay, partitions
from crypto_intelligence_agent.market_data import DataValidationError
from test_j3_long_replay_d529 import PLAN, OWNER, START, HOUR_MS, bars
from test_j3_combination_research_d520 import matrix, row


def raw(gates=None, lookback=2):
    return json.dumps({"schema":"d653-entry-quality-v1","lookback_hours":lookback,
        "gates":gates if gates is not None else [
            {"name":"q_all","min_room_cost_multiple":"0.1","min_directional_close_location":"0"},
            {"name":"q_none","min_room_cost_multiple":"0.1","min_directional_close_location":"0.75"}
        ]}).encode()


class EntryQualityTests(TestCase):
    def test_directional_features_exclude_signal_from_room(self):
        cs=bars("ETHUSDT",START,START+3*HOUR_MS)
        p=tuple(replace(b,open=D(100),high=D(102),low=D(99),close=D(100)) for b in cs[:2])
        c=replace(cs[2],open=D(100),high=D(120),low=D(80),close=D(110))
        args=dict(decision_at_ms=c.close_time_ms+1,lookback_hours=2,roundtrip_cost_bps=D(20))
        self.assertEqual(quality_features(p+(c,),side="LONG",**args),(D(10),D(".75")))
        self.assertEqual(quality_features(p+(c,),side="SHORT",**args),(D(5),D(".25")))
        altered=replace(c,high=D(200),low=D(50),close=D(80))
        self.assertEqual(quality_features(p+(altered,),side="LONG",**args)[0],D(10))
        self.assertTrue(passes_quality(parse_quality(raw()).gates[1],(D(10),D(".75"))))
        self.assertFalse(passes_quality(parse_quality(raw()).gates[1],(D(10),None)))
        for bad in (p+(replace(c,close_time_ms=c.close_time_ms+1),),
                    p[:1]+(replace(p[1],symbol="BTCUSDT"),c),
                    p[:1]+(c,c),p+(c,cs[0])):
            with self.assertRaises(DataValidationError):
                quality_features(bad,side="LONG",**args)
        with self.assertRaises(DataValidationError):
            quality_features(p+(c,),side="LONG",**{**args,"roundtrip_cost_bps":D(0)})

    def test_matrix_is_explicit_unique_and_bounded(self):
        self.assertEqual(len(parse_quality(raw()).gates),2)
        for invalid in (raw(lookback=True),raw(lookback=121),raw(gates=[]),
                        raw(gates=[{"name":"q_x","min_room_cost_multiple":"0",
                                   "min_directional_close_location":"0"}]),
                        raw(gates=[{"name":"q_x","min_room_cost_multiple":"2",
                                   "min_directional_close_location":"1.1"}]),
                        raw(gates=[{"name":"q_x","min_room_cost_multiple":"2",
                                   "min_directional_close_location":"0"}]*2),
                        b'{"schema":"d653-entry-quality-v1","schema":"d653-entry-quality-v1"}'):
            with self.assertRaises(DataValidationError):parse_quality(invalid)

    @patch("crypto_intelligence_agent.j3_long_replay_d529.evaluate_observed_bybit_research")
    @patch("crypto_intelligence_agent.j3_long_replay_d529.read_window")
    def test_same_signal_path_and_cost_when_gate_accepts_all(self,read,evaluate):
        limit=partitions(PLAN,30)["development"][1]
        def load(home,plan,symbol,interval,start,end,**kw):
            self.assertLessEqual(end,limit)
            return bars(symbol,start,end,interval)
        read.side_effect=load
        def signals(series,**kw):
            return SimpleNamespace(hypotheses=tuple(SimpleNamespace(
                earliest_research_at_ms=b.close_time_ms+1,side=SimpleNamespace(value="LONG"))
                for b in series.candles))
        evaluate.side_effect=signals
        args=dict(home=Path("."),plan=PLAN,owner_policy=OWNER,matrix_raw=matrix([row("sma_fast")]),
                  days=30,horizons=(1,),stops=(100,),strategy_names=("breakout",))
        base=run_long_replay(**args)
        report=run_long_replay(**args,entry_quality_raw=raw())
        self.assertEqual(base["scenario_count"],1)
        self.assertNotIn("entry_quality",base)
        self.assertEqual(report["scenario_count"],3)
        self.assertEqual(base["eligible_symbol_hours"],report["eligible_symbol_hours"])
        base_row=base["scenarios"][0]["rows"][0]
        rows={r["name"]:r for r in report["scenarios"][0]["rows"]}
        b=rows["breakout"];a=rows["breakout__q_all"];n=rows["breakout__q_none"]
        self.assertGreater(b["candidate_count"],0)
        self.assertEqual(b["candidate_count"],a["candidate_count"])
        self.assertEqual(n["candidate_count"],0)
        for k in ("adverse_first","favorable_first","candidate_count","complete_path_count","directions",
                  "by_month","by_btc_regime"):
            self.assertEqual(base_row[k],b[k])
            self.assertEqual(b[k],a[k])
        self.assertEqual(a["entry_quality"]["rejected"],0)
        self.assertEqual(n["entry_quality"]["rejected"],b["candidate_count"])
        self.assertEqual(b["by_side"]["LONG"]["candidate_count"],b["candidate_count"])
        self.assertEqual(b["by_side"]["SHORT"]["candidate_count"],0)
        with self.assertRaises(DataValidationError):
            run_long_replay(**args,entry_quality_raw=raw(),partition="validation")
        with self.assertRaises(DataValidationError):
            run_long_replay(**args,entry_quality_raw=raw(),expected_frozen_sha256="a"*64)

        pilot_plan=replace(PLAN,members=PLAN.members+(("SOLUSDT",PLAN.members[-1][1]),))
        read.reset_mock()
        pilot=run_long_replay(**{**args,"plan":pilot_plan},entry_quality_raw=raw(),
                              entry_quality_symbols=("ETHUSDT",))
        self.assertEqual({call.args[2] for call in read.call_args_list},{"BTCUSDT","ETHUSDT"})
        self.assertEqual(pilot["manifest"]["plan_sha256"],pilot_plan.digest)
        self.assertEqual(pilot["manifest"]["entry_quality_pilot_symbols"],["ETHUSDT"])
        self.assertEqual(pilot["entry_quality"]["original_plan_member_count"],3)
        self.assertTrue(pilot["entry_quality"]["cohort_pilot_only"])
        self.assertEqual(pilot["entry_quality"]["evaluated_non_btc_member_count"],1)
        self.assertEqual(pilot["scenarios"],report["scenarios"])
        for symbols in (("BTCUSDT",),("ETHUSDT","ETHUSDT"),("UNKNOWNUSDT",),()):
            with self.assertRaises(DataValidationError):
                run_long_replay(**args,entry_quality_raw=raw(),entry_quality_symbols=symbols)
        with self.assertRaises(DataValidationError):
            run_long_replay(**args,entry_quality_symbols=("ETHUSDT",))
