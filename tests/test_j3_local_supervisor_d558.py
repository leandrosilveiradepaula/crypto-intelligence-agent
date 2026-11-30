"""D558 offline state-machine and local scheduler contracts."""
from dataclasses import replace
from pathlib import Path
import os
import shutil
import subprocess
import unittest
from contextlib import nullcontext, redirect_stdout
from io import StringIO
from unittest.mock import patch

from crypto_intelligence_agent.j3_local_supervisor_d558 import (
    Coverage, PAUSE_MS, claim, decode_state, halt, initial_state, next_action,
    rest_allowed, settle, window,
)
from crypto_intelligence_agent.market_data import DataValidationError
from scripts import run_j3_local_supervisor_d558 as runner

HOUR=3_600_000
START=500_000*HOUR+18*60_000
BASE=Coverage(2_000,5_000,0,3_000)
ROOT=Path(__file__).resolve().parents[1]


def init(coverage=BASE, not_before=0):
    return initial_state("a"*64,"b"*64,coverage,START-1,not_before)


class LocalSupervisorPolicyTests(unittest.TestCase):
    def test_canonical_state_reboot_and_duplicate_rejection(self):
        state=init()
        self.assertEqual(decode_state(state.encode()),state)
        with self.assertRaises(DataValidationError):
            decode_state(state.encode()+b"\n")
        with self.assertRaises(DataValidationError):
            decode_state(state.encode().replace(b'"mode":"ready"',b'"mode":"ready","mode":"ready"'))
        self.assertEqual(next_action(state,START),"trade-5m")
        self.assertEqual(next_action(state,START-60_000),"clock_regressed")

    def test_slots_reserve_j1_and_do_not_repeat(self):
        self.assertEqual(window(START),(START,START+16*60_000))
        self.assertIsNone(window(START+3*60_000))
        self.assertIsNone(window(START-17*60_000))
        second=START+18*60_000
        self.assertEqual(window(second),(second,second+16*60_000))
        self.assertIsNone(window(second+3*60_000))
        state=claim(init(),START)
        self.assertFalse(rest_allowed(state,START))
        self.assertEqual(next_action(decode_state(state.encode()),START+1),"interrupted")
        state=settle(state,BASE,START+100,outcome="competing_service",gets=0)
        self.assertEqual(next_action(state,START+200),"outside_slot")
        self.assertTrue(rest_allowed(state,START+200))
        self.assertEqual(next_action(state,second),"trade-5m")

    def test_rate_limit_positive_progress_waits_across_restart(self):
        state=claim(init(),START)
        stop=START+600_000
        after=settle(state,replace(BASE,trade_saved=3_000),stop,
                     outcome="rate_limit",gets=2)
        self.assertEqual(after.not_before_ms,stop+PAUSE_MS)
        self.assertEqual(after.reason,"rate_limit_progress")
        recovered=decode_state(after.encode())
        self.assertEqual(next_action(recovered,stop+PAUSE_MS-1),"cooldown")
        self.assertFalse(rest_allowed(recovered,stop+PAUSE_MS-1))
        self.assertTrue(rest_allowed(recovered,stop+PAUSE_MS))
        self.assertEqual(next_action(recovered,START+PAUSE_MS+18*60_000),"trade-5m")

    def test_zero_progress_and_unknown_failure_latch(self):
        pending=claim(init(),START)
        state=settle(pending,BASE,START+1,outcome="rate_limit",gets=1)
        self.assertEqual(state.mode,"halted")
        self.assertFalse(rest_allowed(state,START+PAUSE_MS))
        self.assertTrue(rest_allowed(state,START+PAUSE_MS+1))
        self.assertEqual(next_action(state,START+2*PAUSE_MS),"halted")
        unknown=halt(pending,START+1,"unclassified_failure")
        self.assertFalse(rest_allowed(unknown,START+2*PAUSE_MS))
        self.assertEqual(next_action(unknown,START+2*PAUSE_MS),"halted")
        with self.assertRaises(DataValidationError):
            settle(pending,replace(BASE,trade_saved=5_000),START+1,outcome="ok",gets=1)
        with self.assertRaises(DataValidationError):
            settle(pending,replace(BASE,mark_saved=1),START+1,outcome="ok",gets=1)

    def test_trade_then_mark_then_preflight(self):
        pending=claim(init(),START)
        state=settle(pending,replace(BASE,trade_saved=5_000),START+600_000,
                     outcome="ok",gets=3)
        self.assertEqual(state.dataset,"mark-5m")
        self.assertEqual(state.reason,"phase_complete")
        self.assertTrue(rest_allowed(state,START+600_001))
        self.assertEqual(next_action(state,START+600_001),"cooldown")
        self.assertEqual(next_action(state,START+18*60_000),"mark-5m")
        pending=claim(state,START+18*60_000)
        with self.assertRaises(DataValidationError):
            settle(pending,replace(state.coverage,mark_gaps=1),START+19*60_000,
                   outcome="ok",gets=1)
        complete=settle(pending,replace(state.coverage,mark_saved=3_000),
                        START+19*60_000,outcome="ok",gets=3)
        self.assertIsNone(complete.dataset)
        self.assertEqual(next_action(complete,START+24*60_000),"preflight")


class RunnerTests(unittest.TestCase):
    def exercise(self, state, *, result=None, failure=None, healthy=True):
        saved=[]
        def collect(home,plan,permit,pending,deadline):
            self.assertEqual(saved[-1],pending)
            self.assertEqual(pending.mode,"inflight")
            self.assertFalse(rest_allowed(pending,START))
            if failure is not None:
                raise failure
            return result
        with patch.object(runner,"history_lease",return_value=nullcontext()), \
             patch.object(runner,"owner_lock",return_value=nullcontext()), \
             patch.object(runner,"read_state",return_value=state), \
             patch.object(runner,"save_state",side_effect=saved.append), \
             patch.object(runner,"now_ms",return_value=START), \
             patch.object(runner,"j1_quiescent_and_healthy",return_value=healthy), \
             patch.object(runner,"bind_plan",return_value=(None,None,None)), \
             patch.object(runner,"snapshot",return_value=state.coverage), \
             patch.object(runner,"collect_one",side_effect=collect) as fetch, \
             redirect_stdout(StringIO()):
            rc=runner.tick()
        return rc,saved,fetch.call_count

    def test_claim_before_io_and_durable_cooldown(self):
        rc,saved,gets=self.exercise(init(),result=(replace(BASE,trade_saved=3000),"rate_limit",2))
        self.assertEqual((rc,gets),(0,1))
        self.assertEqual(len(saved),2)
        self.assertEqual(saved[-1].not_before_ms,START+PAUSE_MS)
        self.assertFalse(rest_allowed(saved[-1],START))
        self.assertEqual(decode_state(saved[-1].encode()),saved[-1])

    def test_interrupted_competing_and_unknown_do_not_retry(self):
        rc,saved,gets=self.exercise(claim(init(),START))
        self.assertEqual((rc,gets),(0,0))
        self.assertEqual(saved[-1].reason,"ambiguous_interrupted_batch")
        rc,saved,gets=self.exercise(init(),healthy=False)
        self.assertEqual((rc,saved,gets),(0,[],0))
        rc,saved,gets=self.exercise(init(),failure=DataValidationError("fixture"))
        self.assertEqual((rc,gets),(1,1))
        self.assertEqual(saved[-1].mode,"halted")
        self.assertFalse(rest_allowed(saved[-1],START+PAUSE_MS))


class LocalUnitTests(unittest.TestCase):
    def test_unit_scope_and_persistent_schedule(self):
        base=ROOT/"deploy/vps/research/local_supervisor"
        unit=(base/"cia-collection-supervisor.service").read_text()
        timer=(base/"cia-collection-supervisor.timer").read_text()
        guard=(base/"rest-gate.conf").read_text()
        self.assertIn("User=cia-probe",unit)
        self.assertIn("NoNewPrivileges=yes",unit)
        self.assertIn("CapabilityBoundingSet=\n",unit)
        self.assertIn("TimeoutStartSec=17min",unit)
        self.assertIn("ProtectSystem=strict",unit)
        self.assertIn("ConditionPathExists=/opt/cia-collection-supervisor/activated",unit)
        self.assertIn("Persistent=true",timer)
        self.assertIn("OnCalendar=*-*-* *:18,36:15 UTC",timer)
        self.assertIn("ExecCondition=",guard)
        self.assertNotIn("ExecStart=",guard)

    @unittest.skipUnless(os.name=="posix" and shutil.which("bash"),"POSIX Bash")
    def test_install_syntax(self):
        path=ROOT/"deploy/vps/research/install_local_supervisor_d558_once.sh"
        subprocess.run([shutil.which("bash"),"-n",str(path)],check=True)


if __name__=="__main__":
    unittest.main()
