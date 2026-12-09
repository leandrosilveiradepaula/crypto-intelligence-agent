"""D643: capacity follows positions, with unchanged cumulative request budget."""
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import patch
import os

from crypto_intelligence_agent import j4_funding_cohorts_d635 as cohorts
from crypto_intelligence_agent import j4_rolling_funding_d640 as roll
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import _atomic_private_write
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import MAX_POSITIONS
from crypto_intelligence_agent.market_data import DataValidationError,DataGapError
from test_rolling_funding_d640 import ACT,BASES,NOW,A,B,C,D,F
from test_funding_cohorts_d635 import marker
from test_j4_paper_funding_protection_d621_d622 import closed,active
from test_product_panel_d637 import FinancePanelTests
from scripts.serve_paper_profile_lab_d487 import _paper_finance_read


def larger(n):
    return {**ACT,"rolling":{**ACT["rolling"],"max_new_cohorts":n,
        "max_new_positions":n,"max_public_gets":500}}


def batch(i):
    return sup.settle_batch(sup.claim_batch(sup.BatchState(format(i+1,"064x")),
        NOW+i*3600000),gets=1 if i<13 else 0,pending=0,resolved_complete=True)


class LimitsTests(TestCase):
    def test_legacy_and_position_scaled_policies(self):
        for n in (30,128,512,MAX_POSITIONS-2):
            a=larger(n)
            self.assertEqual(sup.decode_activation(canonical(a)),a)
        legacy_redundant={**ACT,"rolling":{**ACT["rolling"],"max_new_cohorts":30}}
        self.assertEqual(sup.decode_activation(canonical(legacy_redundant)),legacy_redundant)
        for a in (
            larger(MAX_POSITIONS-1),
            {**larger(128),"rolling":{**larger(128)["rolling"],"max_new_cohorts":129}},
            {**larger(128),"rolling":{**larger(128)["rolling"],
                                     "max_public_gets":roll.MAX_AUTHORIZED_GETS+1}},
        ):
            with self.assertRaises(DataValidationError):
                sup.decode_activation(canonical(a))
        with self.assertRaises(DataValidationError):
            sup.decode_activation(canonical(marker(*(format(i+1,"064x") for i in range(32)))))

    def test_more_than_old_ceiling_and_full_bound_roundtrip(self):
        for n in (128,512,MAX_POSITIONS-2):
            states=tuple(batch(i) for i in range(n))
            a=larger(n)
            raw=roll.encode_states(a,BASES,states)
            self.assertLessEqual(len(raw),roll.MAX_STATE_BYTES)
            self.assertEqual(roll.decode_states(raw,a,BASES),states)
            self.assertEqual(roll.remaining_gets(a,states),487)
            self.assertFalse(roll.can_append(a,states))
        with self.assertRaises(DataValidationError):
            roll.encode_states(larger(128),BASES,tuple(batch(i) for i in range(129)))

    def test_single_validated_index_for_many_cohorts(self):
        rows=tuple(replace(closed(),position_id="p"+str(i)) for i in range(128))
        pins=tuple(format(i+1,"064x") for i in range(len(rows)))
        plans=tuple(((row,),NOW,pin,F) for row,pin in zip(rows,pins))
        with patch.object(cohorts,"read_frozen_plan",side_effect=plans), \
             patch.object(cohorts,"_closed",wraps=cohorts._closed) as check:
            self.assertEqual(cohorts.read_cohorts(rows,evidence_directory=Path("."),
                plan_sha256s=pins),plans)
            check.assert_called_once_with(rows)
        with patch.object(cohorts,"read_frozen_plan",side_effect=plans):
            with self.assertRaises(DataValidationError):
                cohorts.read_cohorts(rows[:-1],evidence_directory=Path("."),plan_sha256s=pins)
        wrong=(*plans[:-1],((rows[0],),NOW,pins[-1],F))
        with patch.object(cohorts,"read_frozen_plan",side_effect=wrong):
            with self.assertRaises(DataValidationError):
                cohorts.read_cohorts(rows,evidence_directory=Path("."),plan_sha256s=pins)

    def test_capacity_never_overstates_available_after_failure(self):
        a=larger(128);state=batch(0)
        details=[{"plan_sha256":p,"frozen_positions":1} for p in (A,B,state.plan_sha256)]
        f={"cohorts":details}
        summary=roll.capacity_summary(a,(state,),f)
        self.assertEqual(summary,{"status":"available","batch_mode":"complete",
            "cohorts_used":1,"cohorts_limit":128,"positions_used":1,"positions_limit":128,
            "public_gets_used":1,"public_gets_limit":500})
        blocked=replace(state,mode="halted",reason="network_or_evidence_failure")
        self.assertEqual(roll.capacity_summary(a,(blocked,),f)["status"],"blocked")
        pending=sup.BatchState(state.plan_sha256)
        self.assertEqual(roll.capacity_summary(a,(pending,),f)["status"],"processing")
        small={**a,"rolling":{**a["rolling"],"max_public_gets":1}}
        self.assertEqual(roll.capacity_summary(small,(state,),f)["status"],"capacity_exhausted")
        for invalid in ([],[dict(x) for x in details[:-1]],
                        [*details[:-1],{**details[-1],"frozen_positions":True}]):
            with self.assertRaises(DataValidationError):
                roll.capacity_summary(a,(state,),{"cohorts":invalid})

    def test_closed_result_when_active_and_unknown_when_any_closed_gap(self):
        a=larger(128);state=batch(0)
        data=FinancePanelTests().report()
        data["positions"]=4;data["position_results"]={"closed":3,"winner":1,"loser":2,"open":1}
        data["funding"]={"resolved_closed_positions":3,"outside_frozen_cohort_closed":0,
            "pending_requests":0,"covered_subset_conditional_net_after_funding_low_quote":"-2.01",
            "covered_subset_conditional_net_after_funding_high_quote":"-2.00",
            "cohorts":[{"plan_sha256":x,"frozen_positions":1} for x in (A,B,state.plan_sha256)]}
        args=dict(directory=Path("paper"),bankroll=Decimal(200),funding_directory=Path("ev"))
        for gap in (False,True):
            f={**data["funding"],"pending_requests":1 if gap else 0,
                "resolved_closed_positions":2 if gap else 3}
            with patch.object(sup,"read_activation",return_value=a), \
                 patch.object(roll,"read_states",return_value=(state,)), \
                 patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_portfolio",
                       return_value={**data,"funding":f}):
                result=_paper_finance_read(**args)
                self.assertIsNone(result["conditional_cashflow_after_funding_low_quote"])
                self.assertEqual(result["closed_conditional_net_after_funding_low_quote"],
                    None if gap else "-2.01")
                self.assertEqual(result["funding_capacity"]["cohorts_used"],1)
        with patch.object(sup,"read_activation",return_value=a), \
             patch.object(roll,"read_states",side_effect=[(state,),(replace(state,public_gets=2),)]), \
             patch("crypto_intelligence_agent.j4_paper_portfolio_finance_d619.read_portfolio",return_value=data):
            with self.assertRaises(DataGapError):
                _paper_finance_read(**args)


@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"owner POSIX")
class AtomicStateTests(TestCase):
    def test_large_state_writer_without_relaxing_legacy_manifest_bound(self):
        with TemporaryDirectory() as d:
            home=Path(d);home.chmod(0o700)
            a=larger(512);states=tuple(batch(i) for i in range(512))
            raw=roll.encode_states(a,BASES,states)
            self.assertGreater(len(raw),32768)
            with self.assertRaises(DataValidationError):
                _atomic_private_write(home,"legacy.json",raw)
            name=roll.state_name(a)
            _atomic_private_write(home,name,raw,max_bytes=roll.MAX_STATE_BYTES)
            with patch.object(roll,"base_states",return_value=BASES):
                self.assertEqual(roll.read_states(home,a),states)
                with patch.object(sup,"read_activation",return_value=a):
                    self.assertEqual(roll._write(home,a,states,states),states)
            self.assertFalse((home/"legacy.json").exists())
            self.assertEqual((home/name).stat().st_mode&0o777,0o600)
            with self.assertRaises(DataValidationError):
                _atomic_private_write(home,"bad.json",b"{}",max_bytes=roll.MAX_STATE_BYTES+1)
