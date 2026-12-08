"""D632 deterministic contention tests; no market network or service changes."""
from threading import Thread
from unittest import TestCase, skipUnless
import os
from unittest.mock import patch
import time

from crypto_intelligence_agent.j2_j4_public_paper_cycle_d449 import _FairCycleLock
from scripts import run_j3_local_supervisor_d558 as supervisor


class CycleLockTests(TestCase):
    def test_waiting_close_not_overtaken_by_hot_ticker_and_reentrancy(self):
        lock=_FairCycleLock()
        order=[]
        errors=[]
        def worker(label):
            try:
                with lock:
                    with lock:
                        order.append(label)
            except BaseException as exc:
                errors.append(exc)
        threads=[]
        try:
            with lock:
                for label in ("close","ticker","ticker2"):
                    t=Thread(target=worker,args=(label,))
                    threads.append(t)
                    t.start()
                    until=time.monotonic()+3
                    while True:
                        with lock._condition:
                            if len(lock._waiters)==len(threads):
                                break
                        if time.monotonic()>=until:
                            self.fail("queued callback did not arrive")
                        time.sleep(.001)
                with lock:
                    self.assertEqual(order,[])
        finally:
            for t in threads:
                t.join(3)
        self.assertFalse(errors)
        self.assertFalse(any(t.is_alive() for t in threads))
        self.assertEqual(order,["close","ticker","ticker2"])

    def test_exception_releases_owner(self):
        lock=_FairCycleLock()
        with self.assertRaisesRegex(RuntimeError,"fixture"):
            with lock:
                raise RuntimeError("fixture")
        with lock:
            pass


@skipUnless(os.name=="posix", "POSIX history flock")
class FundingLockTests(TestCase):
    def test_retry_same_slot_immediately_on_release(self):
        # Epoch hour + 18m15s is in the existing D558 start slot.
        start=1796688000000//3600000*3600000+18*60000+15000
        wall=[start]
        mono=[0.]
        tries=[]
        def acquire(fd,flags):
            tries.append(fd)
            if len(tries)<4:
                raise BlockingIOError()
        def sleep(seconds):
            mono[0]+=seconds
            wall[0]+=int(seconds*1000)
        with patch.object(supervisor,"_funding_retry_slot",
                          side_effect=lambda at:supervisor.window(at)):
            supervisor._acquire_history_fd(7,retry_funding=True,acquire=acquire,
                wall_ms=lambda:wall[0],monotonic=lambda:mono[0],sleeper=sleep)
        self.assertEqual(tries,[7]*4)
        self.assertEqual(mono[0],.75)

    def test_no_retry_without_plan_or_outside_start_window(self):
        def busy(fd,flags):
            raise BlockingIOError()
        def sleep(seconds):
            self.fail("must not wait without eligible funding hint")
        with patch.object(supervisor,"_funding_retry_slot",return_value=None):
            with self.assertRaises(BlockingIOError):
                supervisor._acquire_history_fd(7,retry_funding=True,acquire=busy,sleeper=sleep)
            with self.assertRaises(BlockingIOError):
                supervisor._acquire_history_fd(7,retry_funding=False,acquire=busy,sleeper=sleep)

    def test_never_claim_after_slot_closes(self):
        start=1796688000000//3600000*3600000+21*60000-100
        wall=[start]
        mono=[0.]
        tries=[]
        def acquire(fd,flags):
            tries.append(fd)
            raise BlockingIOError()
        def sleep(seconds):
            mono[0]+=seconds
            wall[0]+=int(seconds*1000)
        with patch.object(supervisor,"_funding_retry_slot",
                          side_effect=lambda at:supervisor.window(at)):
            with self.assertRaises(BlockingIOError):
                supervisor._acquire_history_fd(7,retry_funding=True,acquire=acquire,
                    wall_ms=lambda:wall[0],monotonic=lambda:mono[0],sleeper=sleep)
        self.assertEqual(tries,[7])

    def test_hint_requires_ready_unclaimed_activation(self):
        from types import SimpleNamespace
        from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as recent
        start=1796688000000//3600000*3600000+18*60000+15000
        slot=supervisor.window(start)
        with patch.object(recent,"read_activation",return_value={"plan_sha256":"a"*64}), \
             patch.object(recent,"load_batch",return_value=SimpleNamespace(mode="ready",last_slot_ms=0)):
            self.assertEqual(supervisor._funding_retry_slot(start),slot)
        with patch.object(recent,"read_activation",return_value={"plan_sha256":"a"*64}), \
             patch.object(recent,"load_batch",return_value=SimpleNamespace(mode="inflight",last_slot_ms=0)):
            self.assertIsNone(supervisor._funding_retry_slot(start))
        with patch.object(recent,"read_activation",return_value=None):
            self.assertIsNone(supervisor._funding_retry_slot(start))


    def test_d640_retry_for_new_cohort_but_not_exhausted_or_halted(self):
        from types import SimpleNamespace
        from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as recent
        from crypto_intelligence_agent import j4_rolling_funding_d640 as rolling
        start=1796688000000//3600000*3600000+18*60000+15000
        slot=supervisor.window(start)
        marker={"schema":recent.ROLLING_ACTIVATION_SCHEMA}
        for mode,can_append,remaining,prior,expected in (
                ("complete",True,50,0,slot),("complete",False,50,0,None),
                ("ready",False,1,0,slot),("ready",False,0,0,None),
                ("halted",True,50,0,None),("complete_with_gaps",True,50,0,None),
                ("complete",True,50,slot[0],None)):
            with self.subTest(mode=mode,remaining=remaining,prior=prior), \
                 patch.object(recent,"read_activation",return_value=marker), \
                 patch.object(rolling,"read_states",return_value=()), \
                 patch.object(rolling,"active",return_value=(SimpleNamespace(mode=mode,last_slot_ms=0),True,prior)), \
                 patch.object(rolling,"can_append",return_value=can_append), \
                 patch.object(rolling,"remaining_gets",return_value=remaining):
                self.assertEqual(supervisor._funding_retry_slot(start),expected)
