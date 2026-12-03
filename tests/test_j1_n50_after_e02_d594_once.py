"""D594 administrative timing and isolated transaction (offline fixtures)."""
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from scripts import recover_j1_n50_after_e02_d594_once as d


class D594Tests(unittest.TestCase):
    def test_earliest_window_without_day_cooldown(self):
        hour=1_800_000_000_000//d.HOUR*d.HOUR
        self.assertEqual(d.next_target(hour+20_000),hour)
        self.assertEqual(d.next_target(hour+35_000),hour+d.HOUR)
        self.assertEqual(d.next_target(hour+180_000),hour+d.HOUR)
        self.assertTrue(d.in_window(hour,hour+80_000))
        for now in (hour+59_999,hour+112_001,hour+d.HOUR+80_000):
            self.assertFalse(d.in_window(hour,now))

    def test_previous_success_and_both_reviewed_claims_required(self):
        a=SimpleNamespace(fresh_epoch=lambda result:result.get("status")=="ok")
        self.assertFalse(d.fresh(a,{"status":"ok","reviewed_successor":True}))
        self.assertTrue(d.fresh(a,{"status":"ok","reviewed_successor":True,
                                  "prior_recovery_claim_preserved":True}))
        with self.assertRaises(d.Denied):
            d.pin_for("a"*39,"b"*40)

    def test_capture_failure_restores_fallback_without_cutover(self):
        t=1_800_000_000_000//d.HOUR*d.HOUR
        log=[]
        unit={"timer":"active","file":"enabled","service":"failed"}
        def prop(name,key):
            if key=="InvocationID":return "a"*32
            if name=="n2.timer":return unit["timer"] if key=="ActiveState" else unit["file"]
            if name=="n2.service":return unit["service"]
            raise AssertionError((name,key))
        def system(*args):
            log.append(args)
            if args[0]=="disable":unit.update(timer="inactive",file="disabled")
            if args[0]=="reset-failed":unit.update(service="inactive")
        def restore():
            log.append(("restore",))
            unit.update(timer="active",file="enabled")
        def owner(a,mode,pin,target,**kw):
            log.append((mode,))
            return {"_owner_ready":{"status":"owner_ready_no_get"},
                    "_owner_capture":{"status":"n50_ws_rotation_rank_abstain_no_retry",
                                       "rank_network_requests":4},
                    "_owner_quiescent":{"status":"history_lease_free_no_get",
                                       "orders_sent":False}}[mode]
        a=SimpleNamespace(prop=prop,system=system,N2="n2",restore_n2=restore,
                          initial_units=lambda:None,fresh_epoch=lambda result:False)
        p=SimpleNamespace(fsync_dir=lambda _:None)
        with tempfile.TemporaryDirectory() as tmp, \
             patch.object(d,"MARKER",Path(tmp)/"once.json"), \
             patch.object(d,"now_ms",return_value=t+80_000), \
             patch.object(d,"verify_installed"),patch.object(d,"verified_terminal_and_health"), \
             patch.object(d,"owner",side_effect=owner),patch.object(d,"emit"), \
             patch.dict(d.os.environ,{"INVOCATION_ID":"a"*32}):
            with self.assertRaisesRegex(d.Denied,"reviewed_successor_did_not_activate"):
                d.execute(a,p,d.pin_for("a"*40,"b"*40),t)
            self.assertTrue(d.MARKER.exists())
        self.assertEqual(unit["timer"],"active")
        self.assertIn(("_owner_capture",),log)
        self.assertIn(("restore",),log)
        self.assertNotIn(("_owner_verify_legacy",),log)


if __name__=="__main__":
    unittest.main()
