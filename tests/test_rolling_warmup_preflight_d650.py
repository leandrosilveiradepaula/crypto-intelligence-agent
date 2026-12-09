"""D650 preflight receipt and funding pin regressions (no live writes)."""
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from unittest import TestCase
from unittest.mock import patch

from scripts import preflight_rolling_warmup_d650 as pre
from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import BatchState
from crypto_intelligence_agent.market_data import DataValidationError
from test_durable_funding_release_d643 import previous_marker


class PredecessorTests(TestCase):
    def setUp(self):
        p=previous_marker()
        p={**p,"motor_commit":pre.prior.PREDECESSOR,
           "rolling":{**p["rolling"],"max_new_cohorts":128}}
        self.base={"marker":p,"prefix":{"preserved_cohorts":8,
            "preserved_positions":13,"preserved_gets":13}}
        self.old={**p,"motor_commit":pre.PREDECESSOR}
        self.receipt={"schema":"d644-local-warmup-motor-v1",
            "commit":pre.PREDECESSOR,"tree":pre.TREE,
            "predecessor":pre.prior.PREDECESSOR,"marker":self.old,
            "prefix":{"authorization_sha256":pre.roll.authorization_digest(self.old),
            "prefix_sha256":"b"*64,"prefix_cohorts":9,"prefix_positions":17,"prefix_gets":17},
            **{k:False for k in ("state_migration","funding_reset","motor_restart_requested",
                 "panel_changed","supervisor_changed","profile_modified","orders_sent")}}

    def inspect(self,value,*,pin=None):
        raw=pre.canonical(value)
        with patch.object(pre.prior,"predecessor",return_value=self.base), \
                patch.object(pre.sup,"_root_bytes",return_value=raw), \
                patch.object(pre,"RECEIPT_SHA",pin or sha256(raw).hexdigest()):
            return pre.predecessor()

    def test_exact_prior_and_unchanged_authorization(self):
        self.assertEqual(self.inspect(self.receipt),self.receipt)
        new={**self.old,"motor_commit":"a"*40}
        self.assertEqual(pre.roll.state_name(self.old),pre.roll.state_name(new))
        self.assertEqual(pre.roll.authorization_digest(self.old),pre.roll.authorization_digest(new))

    def test_hash_and_semantic_mismatch_fail_closed(self):
        with self.assertRaises(DataValidationError):self.inspect(self.receipt,pin="0"*64)
        for key,value in (("tree","c"*40),("funding_reset",True),("orders_sent",True),
                          ("predecessor","d"*40)):
            with self.subTest(key=key):
                bad={**self.receipt,key:value}
                with self.assertRaises(DataValidationError):self.inspect(bad)
        for key,value in (("prefix_cohorts",7),("prefix_positions",129),
                          ("prefix_gets",501),("authorization_sha256","0"*64)):
            with self.subTest(key=key):
                bad=deepcopy(self.receipt);bad["prefix"][key]=value
                with self.assertRaises(DataValidationError):self.inspect(bad)
        bad=deepcopy(self.receipt);bad["marker"]["rolling"]["max_public_gets"]+=1
        with self.assertRaises(DataValidationError):self.inspect(bad)

    def test_existing_owner_rehearsal_accepts_only_exact_predecessor_and_primary(self):
        primary=replace(BatchState(pre.original.PLAN),mode="complete",reason="no_pending_requests",
                        public_gets=75,batches=2,last_slot_ms=1000,deadline_ms=2000)
        marker={**self.old,"primary_batch_sha256":sha256(primary.encode()).hexdigest()}
        report=pre.original.successor_funding_snapshot(primary,marker,pre.PREDECESSOR)
        self.assertEqual(report["predecessor_commit"],pre.PREDECESSOR)
        self.assertFalse(report["funding_reset_authorized"])
        self.assertFalse(report["funding_retry_authorized"])
        for bad in ({**marker,"motor_commit":"e"*40},{**marker,"primary_batch_sha256":"0"*64}):
            with self.assertRaises(DataValidationError):
                pre.original.successor_funding_snapshot(primary,bad,pre.PREDECESSOR)
