"""D558 offline state-machine and local scheduler contracts."""
from dataclasses import replace
from pathlib import Path
import os
import shutil
import subprocess
import unittest

from crypto_intelligence_agent.j3_local_supervisor_d558 import (
    Coverage, PAUSE_MS, claim, decode_state, halt, initial_state, next_action,
    rest_allowed, settle, window,
)
from crypto_intelligence_agent.market_data import DataValidationError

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
        self.assertEqual(next_action(state,START+18*60_000),"mark-5m")
        pending=claim(state,START+18*60_000)
        with self.assertRaises(DataValidationError):
            settle(pending,replace(state.coverage,mark_gaps=1),START+19*60_000,
                   outcome="ok",gets=1)
        complete=settle(pending,replace(state.coverage,mark_saved=3_000),
                        START+19*60_000,outcome="ok",gets=3)
        self.assertIsNone(complete.dataset)
        self.assertEqual(next_action(complete,START+24*60_000),"preflight")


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
