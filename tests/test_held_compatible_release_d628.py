"""D628: separately approved compatible-held release evidence, no services."""
from decimal import Decimal
from types import SimpleNamespace as NS
import unittest
from scripts.preflight_coordinated_paper_d627 import compatible_held_report
from crypto_intelligence_agent.paper_open_health import PaperProtectionState as S

class HeldSelectionEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.traces=(NS(position_id="a",remaining=Decimal("1")),NS(position_id="b",remaining=Decimal(0)))
        self.route={"position_id":"a","stop_mark_price":"99","target_prices":["101","103"],"runner":None}
        self.closed={"position_id":"b","stop_mark_price":"99","target_prices":["101","103"],"runner":None}
        self.health=NS(fills=(NS(position_id="a",protection_state=S.PROTECTED_HYPOTHETICAL_ONLY),
                              NS(position_id="b",protection_state=S.CLOSED_FLAT_HYPOTHETICAL_ONLY)))
    def check(self,**changes):
        return compatible_held_report(**{**dict(traces=self.traces,health=self.health,
                 manifest=[self.route,self.closed],expected={"a":self.route}),**changes})
    def test_exact_legacy_route_and_entire_health(self):
        r=self.check()
        self.assertTrue(r["eligible"]);self.assertEqual(r["matching_legacy_held_routes"],1)
        self.assertFalse(r["native_stop_verified"]);self.assertFalse(r["continuous_coverage_verified"])
    def test_unknown_pending_or_missing_financial_state_denied(self):
        for status in (S.UNKNOWN,S.UNPROTECTED,S.CLOSED_FLAT_HYPOTHETICAL_ONLY):
            self.assertFalse(self.check(health=NS(fills=(NS(position_id="a",protection_state=status),
                                                    self.health.fills[1])))["eligible"])
        for fills in ((self.health.fills[0],),self.health.fills+(self.health.fills[0],),
                      self.health.fills+(NS(position_id=None,protection_state=S.UNKNOWN),)):
            self.assertFalse(self.check(health=NS(fills=fills))["eligible"])
    def test_missing_mismatched_duplicate_and_new_policy_denied(self):
        for routes in ([],[self.closed],[{**self.route,"stop_mark_price":"98"}],
                       [self.route,self.route],[self.route,{"position_id":"unknown"}]):
            self.assertFalse(self.check(manifest=routes)["eligible"])
        for route in ({**self.route,"protect_partial_profit":True},{**self.route,"runner":{"file":"runner"}}):
            self.assertFalse(self.check(manifest=[route],expected={"a":route})["eligible"])


    def test_owner_report_keeps_funding_digest_not_private_entry_plan(self):
        from contextlib import nullcontext, ExitStack
        from pathlib import Path
        from unittest.mock import patch, Mock
        import tempfile
        from scripts import preflight_coordinated_paper_d627 as p
        private_entry={"private_entry_plan":"must-not-be-in-report"}
        profile=NS(exits=NS(protect_partial_profit=False))
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp)
            policy=home/"strategy.json";policy.write_bytes(b"fixture policy")
            replacements={
                "PAPER":home,"POLICY":policy,
                "_private_directory":Mock(return_value=home),
                "read_owner_paper_policy":Mock(return_value=profile),
                "preflight_paper_owner":Mock(return_value={
                    "historical_position_count":2,"current_session_open_positions":1}),
                "read_traces":Mock(return_value=(self.traces,"i"*64)),
                "read_frozen_plan":Mock(return_value=((None,)*219,1796685600000,p.PLAN,"o"*64)),
                "confirm_frozen_inventory":Mock(),
                "assess_recent_funding":Mock(return_value=({
                    "planned_funding_root_requests":47,"pending_requests":47,"public_gets":0},())),
                "read_state":Mock(return_value=NS(mode="halted",reason="no_progress")),
                "read_review":Mock(return_value=None),
                "rest_allowed":Mock(return_value=True),
                "load_batch":Mock(return_value=NS(mode="ready",batches=0,public_gets=0)),
                "read_activation":Mock(return_value=None),
                "intent_inventory":Mock(return_value=(2,0,"j"*64)),
                "_read_routes":Mock(return_value=[self.route,self.closed]),
                "audit_paper_open_health":Mock(return_value=self.health),
                "_read_database":Mock(side_effect=lambda *a:nullcontext(None)),
                "_inventory":Mock(return_value=()),
                "_inventory_digest":Mock(return_value="i"*64),
                "_trace_from_checked":Mock(return_value=(self.traces[0],private_entry)),
                "_expected_route":Mock(return_value=self.route),
            }
            with ExitStack() as stack:
                stack.enter_context(patch.multiple(p,**replacements))
                stack.enter_context(patch.object(p.os,"name","posix"))
                for name in ("getuid","geteuid"):
                    stack.enter_context(patch.object(p.os,name,return_value=1000,create=True))
                result=p.check(compatible_held=True)
            self.assertEqual(result["funding_plan_sha256"],p.PLAN)
            self.assertNotIn("private_entry_plan",repr(result))
            self.assertTrue(result["ready_for_compatible_held_selection"])
            self.assertFalse(result["ready_for_motor_selection"])


class SuccessorFundingEvidenceTests(unittest.TestCase):
    def test_exact_activated_plan_and_non_inflight_state_preserved(self):
        from dataclasses import replace
        from hashlib import sha256
        from scripts import preflight_coordinated_paper_d627 as p
        from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import BatchState,ACTIVATION_SCHEMA
        base=BatchState(p.PLAN)
        activation={"schema":ACTIVATION_SCHEMA,"plan_sha256":p.PLAN,"motor_commit":p.D628_PREDECESSOR}
        for batch in (base,replace(base,mode="ready",reason="batch_completed",last_slot_ms=1000,
                                    deadline_ms=2000,batches=1,public_gets=21),
                      replace(base,mode="halted",reason="network_or_evidence_failure",last_slot_ms=1000,
                              deadline_ms=2000,batches=1,public_gets=7),
                      replace(base,mode="complete",reason="no_pending_requests"),
                      replace(base,mode="complete_with_gaps",reason="no_pending_requests")):
            with self.subTest(mode=batch.mode):
                raw=batch.encode()
                evidence=p.successor_funding_snapshot(batch,activation,p.D628_PREDECESSOR)
                self.assertEqual(evidence["funding_batch_sha256"],sha256(raw).hexdigest())
                self.assertEqual(evidence["historical_funding_gets"],batch.public_gets)
                self.assertEqual(evidence["funding_batch_mode"],batch.mode)
                self.assertFalse(evidence["funding_reset_authorized"])
                self.assertFalse(evidence["funding_retry_authorized"])
                self.assertEqual(batch.encode(),raw)
    def test_wrong_activation_plan_or_inflight_denied(self):
        from dataclasses import replace
        from scripts import preflight_coordinated_paper_d627 as p
        from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import BatchState,ACTIVATION_SCHEMA
        from crypto_intelligence_agent.market_data import DataValidationError
        base=BatchState(p.PLAN)
        activation={"schema":ACTIVATION_SCHEMA,"plan_sha256":p.PLAN,"motor_commit":p.D628_PREDECESSOR}
        for batch,marker,predecessor in (
                (base,None,p.D628_PREDECESSOR),
                (base,{**activation,"motor_commit":"0"*40},p.D628_PREDECESSOR),
                (base,{**activation,"plan_sha256":"0"*64},p.D628_PREDECESSOR),
                (replace(base,plan_sha256="0"*64),activation,p.D628_PREDECESSOR),
                (base,activation,"0"*40),
                (replace(base,mode="inflight",reason="batch_claimed",last_slot_ms=1000,
                         deadline_ms=2000,batches=1),activation,p.D628_PREDECESSOR)):
            with self.assertRaises(DataValidationError):
                p.successor_funding_snapshot(batch,marker,predecessor)
