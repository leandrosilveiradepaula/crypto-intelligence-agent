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
