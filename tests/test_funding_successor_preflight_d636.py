"""D636 owner rehearsal never changes the primary or approved cohort state."""
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from contextlib import ExitStack
from unittest import TestCase
from unittest.mock import patch,Mock

from scripts import preflight_funding_successor_d636 as pre
from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import (
    ACTIVATION_SCHEMA,COHORT_ACTIVATION_SCHEMA,BatchState,
)
from crypto_intelligence_agent.market_data import DataValidationError

class RehearsalTests(TestCase):
    def test_readonly_initialize_and_existing_initial_state(self):
        primary=replace(BatchState(pre.PRIMARY),mode="complete",reason="no_pending_requests",
                        public_gets=75,batches=2,last_slot_ms=1000,deadline_ms=2000)
        digest=sha256(primary.encode()).hexdigest()
        activation={"schema":ACTIVATION_SCHEMA,"plan_sha256":pre.PRIMARY,
                    "motor_commit":pre.original.D633_PREDECESSOR}
        before={"profile_sha256":sha256(b"policy").hexdigest(),"inventory_sha256":"a"*64,
                "ready_for_compatible_held_selection":True,
                "successor_funding_evidence":{"funding_batch_sha256":digest},
                "public_gets":0,"orders_sent":False}
        report={"cohorts":[{"conditionally_covered":True,"resolved_closed_positions":219,
                          "pending_requests":0},{"resolved_closed_positions":0,"pending_requests":17}]}
        with TemporaryDirectory() as tmp,ExitStack() as stack:
            home=Path(tmp);policy=home/"policy";policy.write_bytes(b"policy")
            state=BatchState(pre.SUPPLEMENT)
            target=home/pre._batch_name(pre.SUPPLEMENT,supplemental=True)
            def enter(obj,**kwargs):return stack.enter_context(patch.multiple(obj,**kwargs))
            enter(pre.original,STATE=home,POLICY=policy,check=Mock(return_value=before))
            init=Mock(return_value=state)
            enter(pre,PRIMARY_BATCH=digest,PROFILE=before["profile_sha256"],
                  read_activation=Mock(return_value=activation),
                  load_batch=Mock(side_effect=lambda h,p,**kw:state if kw else primary),
                  read_traces=Mock(return_value=((),"a"*64)),
                  read_cohorts=Mock(return_value=(((None,)*219,0,pre.PRIMARY,None),
                    ((None,)*23,1796737500000,pre.SUPPLEMENT,None))),
                  assess_frozen_cohorts=Mock(return_value=report),
                  initialize_supplemental_batch=init)
            stack.enter_context(patch.object(pre.os,"name","posix"))
            for key in ("getuid","geteuid"):
                stack.enter_context(patch.object(pre.os,key,return_value=1000,create=True))
            r=pre.check()
            self.assertTrue(r["read_only"])
            self.assertFalse(r["supplement_state_initialized"])
            init.assert_not_called()
            r=pre.check(initialize=True)
            self.assertTrue(r["supplement_state_initialized"])
            init.assert_called_once()
            target.write_bytes(state.encode())
            init.reset_mock()
            self.assertTrue(pre.check(initialize=True)["supplement_state_initialized"])
            init.assert_not_called()
            pre.load_batch.side_effect=lambda h,p,**kw:replace(state,mode="halted") if kw else primary
            with self.assertRaises(DataValidationError):pre.check(initialize=True)
            init.assert_not_called()

    def test_selected_readback_permits_progress_but_no_reinit(self):
        primary=replace(BatchState(pre.PRIMARY),mode="complete",reason="no_pending_requests",
                        public_gets=75,batches=2,last_slot_ms=1000,deadline_ms=2000)
        digest=sha256(primary.encode()).hexdigest()
        a={"schema":COHORT_ACTIVATION_SCHEMA,"plan_sha256":pre.PRIMARY,
           "motor_commit":"a"*40,"primary_batch_sha256":digest,
           "supplemental_plan_sha256s":[pre.SUPPLEMENT]}
        state=replace(BatchState(pre.SUPPLEMENT),mode="ready",reason="batch_completed",
                      batches=1,public_gets=17,last_slot_ms=3000,deadline_ms=4000)
        with ExitStack() as stack:
            stack.enter_context(patch.multiple(pre,PRIMARY_BATCH=digest,read_activation=Mock(return_value=a),
                load_batch=Mock(return_value=primary),active_funding_batch=Mock(return_value=(state,True,1000)),
                initialize_supplemental_batch=Mock()))
            stack.enter_context(patch.object(pre.os,"name","posix"))
            for key in ("getuid","geteuid"):
                stack.enter_context(patch.object(pre.os,key,return_value=1000,create=True))
            r=pre.check(selected=True)
            self.assertEqual(r["status"],"d636_selected_cohorts_verified")
            self.assertEqual(r["supplement_state_mode"],"ready")
            pre.initialize_supplemental_batch.assert_not_called()
            with self.assertRaises(DataValidationError):pre.check(initialize=True,selected=True)
