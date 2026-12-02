"""E02 fixed scheduled recovery: unit/owner fixtures only, no market or host IO."""
import json
from pathlib import Path
from datetime import datetime, timezone
from types import SimpleNamespace
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import advance_j1_n50_e02_once as e


class E02AdvancedRecoveryTests(unittest.TestCase):
    def test_exact_single_window(self):
        for bad in (None, True, e.NOT_BEFORE - 1, e.NOT_BEFORE,
                    e.TARGET+59999, e.TARGET + 112001,
                    e.TARGET + e.HOUR + 80000):
            self.assertFalse(e.start_window(bad))
        self.assertTrue(e.start_window(e.TARGET+60000))
        self.assertTrue(e.start_window(e.TARGET + 112000))

    def test_fresh_epoch_requires_exact_reviewed_claim_and_no_orders(self):
        p = {"status":"n50_ws_epoch_rotation_complete",
             "reviewed_recovery":True, "prior_rotation_claim_preserved":True,
             "new_epoch_activated":True, "attempt_claimed":True,
             "orders_sent":False, "live_trading_authorized":False,
             "systemd_modified":False, "rest_database_modified":False}
        self.assertTrue(e.fresh_epoch(p))
        for k in p:
            self.assertFalse(e.fresh_epoch({x:y for x,y in p.items() if x!=k}))

    def exercise(self, *, report=None, ready=True, verify_old=True,
                 restore=True, now=None, invocation=True, capture_error=False,
                 quiescent=True, error_after_window=False, original_active=False):
        with tempfile.TemporaryDirectory() as d:
            marker = Path(d)/"receipt.json"
            state = {"n2": "active", "file": "enabled", "service": "failed"}
            events = []
            invocation_id="a"*32
            clock=[e.TARGET+80000 if now is None else now]
            def prop(unit,key):
                if key=="InvocationID": return invocation_id if invocation else "b"*32
                if unit==e.ORIGINAL_UNIT+".timer":
                    return "active" if original_active else "inactive"
                if unit==e.ORIGINAL_UNIT+".service": return "inactive"
                if unit==e.N2+".timer":
                    return state["n2"] if key=="ActiveState" else state["file"]
                if unit==e.N2+".service":
                    return state["service"]
                if unit in (e.WS+".timer",e.ROT+".timer"):
                    return "inactive" if key=="ActiveState" else "disabled"
                raise AssertionError((unit,key))
            def system(*args):
                events.append(args)
                if args[0]=="disable":
                    state.update(n2="inactive",file="disabled")
                elif args[0]=="reset-failed":
                    state["service"]="inactive"
                elif args[0]=="enable" and restore:
                    state.update(n2="active",file="enabled")
            def owner(mode,**_):
                events.append((mode,))
                if mode=="_owner_ready":
                    return {"status":"owner_ready_no_get" if ready else "blocked"}
                if mode=="_owner_capture":
                    if capture_error:
                        if error_after_window: clock[0]=e.TARGET+121000
                        raise subprocess.TimeoutExpired("capture",1020)
                    return report if report is not None else {
                        "status":"n50_ws_epoch_rotation_complete",
                        "reviewed_recovery":True,"prior_rotation_claim_preserved":True,
                        "new_epoch_activated":True,"attempt_claimed":True,
                        "orders_sent":False,"live_trading_authorized":False,
                        "systemd_modified":False,"rest_database_modified":False}
                if mode=="_owner_quiescent":
                    return {"status":"history_lease_free_no_get" if quiescent else "busy","orders_sent":False}
                if mode=="_owner_verify_old":
                    return {"status":"new_epoch_legacy_reader_verified" if verify_old else "blocked"}
                raise AssertionError(mode)
            def cmd(*args,**_):
                events.append(args)
                if args[:2]==("/bin/bash",str(e.CUTOVER)):
                    return "D384_WS_TIMERS_ENABLED_WITH_N2_PREFLIGHT_PASS_NO_ORDERS"
                raise AssertionError(args)
            with patch.object(e,"MARKER",marker), \
                 patch.dict(e.os.environ,{"INVOCATION_ID":invocation_id}), \
                 patch.object(e,"now_ms",side_effect=lambda:clock[0]), \
                 patch.object(e,"verify_release"),patch.object(e,"verify_review_code"),patch.object(e,"initial_units"), \
                 patch.object(e,"prop",side_effect=prop),patch.object(e,"system",side_effect=system), \
                 patch.object(e,"owner",side_effect=owner),patch.object(e,"command",side_effect=cmd), \
                 patch.object(e,"emit"):
                try:
                    e.execute()
                    error=None
                except (e.Denied,subprocess.SubprocessError) as exc:
                    error=str(exc)
            return events,state,error,marker.exists()

    def test_success_restores_n2_then_reuses_existing_cutover(self):
        events,state,error,marked=self.exercise()
        self.assertIsNone(error)
        self.assertTrue(marked)
        self.assertEqual(events,[
            ("_owner_ready",),("disable","--now",e.N2+".timer"),
            ("reset-failed",e.N2+".service"),("_owner_capture",),("_owner_quiescent",),
            ("enable","--now",e.N2+".timer"),("_owner_verify_old",),
            ("/bin/bash",str(e.CUTOVER),e.OLD_PIN)])

    def test_failure_keeps_n2_and_no_cutover(self):
        for kw in ({"report":{"status":"n50_ws_rotation_rank_abstain_no_retry"}},
                   {"capture_error":True,"error_after_window":True},{"verify_old":False}):
            events,state,error,marked=self.exercise(**kw)
            self.assertTrue(error)
            self.assertTrue(marked)
            self.assertEqual(state["n2"],"active")
            self.assertNotIn(("/bin/bash",str(e.CUTOVER),e.OLD_PIN),events)

    def test_uncertain_capture_never_restores_n2_while_worker_may_run(self):
        for kw in ({"capture_error":True},{"quiescent":False},
                   {"capture_error":True,"error_after_window":True,"quiescent":False}):
            events,state,error,marked=self.exercise(**kw)
            self.assertTrue(error)
            self.assertTrue(marked)
            self.assertEqual(state["n2"],"inactive")
            self.assertNotIn(("enable","--now",e.N2+".timer"),events)
            self.assertNotIn(("_owner_verify_old",),events)

    def test_restore_failure_never_cuts_over(self):
        events,state,error,marked=self.exercise(restore=False)
        self.assertIn("n2_restore_not_confirmed",error)
        self.assertTrue(marked)
        self.assertNotIn(("_owner_verify_old",),events)

    def test_no_mutation_if_missed_window_or_not_ready_or_wrong_unit(self):
        for kw in ({"now":e.NOT_BEFORE-1},{"ready":False},{"invocation":False},{"original_active":True}):
            events,state,error,marked=self.exercise(**kw)
            self.assertTrue(error)
            self.assertFalse(marked)
            self.assertEqual(state["n2"],"active")
            self.assertFalse(any(x[0] in ("disable","reset-failed","_owner_capture") for x in events))

    def test_previous_n2_terminal_requires_current_schedule_and_local_proof(self):
        def stamp(ms):
            return datetime.fromtimestamp(ms/1000,timezone.utc).strftime(
                "%a %Y-%m-%d %H:%M:%S UTC")
        timer,service=e.N2+".timer",e.N2+".service"
        last=e.TARGET-e.HOUR+120000
        next_raw=stamp(e.TARGET+120000)
        values={(timer,k):v for k,v in {
            "ActiveState":"active","UnitFileState":"enabled","Unit":service,
            "AccuracyUSec":"1s","RandomizedDelayUSec":"0","Persistent":"no",
            "NextElapseUSecRealtime":next_raw,
            "TimersCalendar":"{ OnCalendar=*-*-* *:02:00 UTC ; next_elapse="+next_raw+" }",
            "LastTriggerUSec":stamp(last),
        }.items()}
        values.update({(service,k):v for k,v in {
            "User":e.OWNER,"WorkingDirectory":"/agent/repo","TimeoutStartUSec":"15min",
            "ExecMainCode":"1","ExecCondition":"guard","ExecStart":"rest",
            "ExecMainStartTimestamp":stamp(last+1000),
            "ExecMainExitTimestamp":stamp(last+2000),
            "ActiveState":"failed","Result":"exit-code","ExecMainStatus":"65",
        }.items()})
        runner=SimpleNamespace(
            command=lambda *a: values[(a[3],a[2])],
            _utc_systemd_ms=lambda raw:int(datetime.strptime(raw[4:],"%Y-%m-%d %H:%M:%S UTC").replace(tzinfo=timezone.utc).timestamp())*1000,
            _exact_systemd_command=lambda raw,expected:raw==expected,
            BASE=Path("/agent"),EXPECTED_ROTATION_GUARD="guard",EXPECTED_REST_EXEC="rest",
            stale_n2_local_no_get_proven=lambda decision:decision==e.TARGET-e.HOUR,
        )
        values[(service,"WorkingDirectory")]=str(runner.BASE/"repo")
        with patch.object(e,"now_ms",return_value=e.TARGET+80000):
            self.assertTrue(e.previous_n2_terminal(runner))
            runner.stale_n2_local_no_get_proven=lambda _:False
            self.assertFalse(e.previous_n2_terminal(runner))
            values.update({(service,"ActiveState"):"inactive",
                           (service,"Result"):"success",(service,"ExecMainStatus"):"0"})
            self.assertTrue(e.previous_n2_terminal(runner))
            for key,bad in [((timer,"LastTriggerUSec"),stamp(last-e.HOUR)),
                            ((timer,"Persistent"),"yes"),
                            ((service,"ExecCondition"),"other"),
                            ((service,"ExecMainStartTimestamp"),stamp(last+11000))]:
                old=values[key]
                values[key]=bad
                self.assertFalse(e.previous_n2_terminal(runner))
                values[key]=old

    def test_history_health_requires_positive_evidence_and_actual_pause(self):
        state=SimpleNamespace(mode="ready",updated_ms=e.HEALTH_AT_MS,
                              coverage=SimpleNamespace(trade_saved=e.HEALTH_TRADE_ROWS))
        runner=SimpleNamespace(rest_allowed=lambda st,now:True)
        self.assertTrue(e.prior_history_health(state,runner,e.TARGET+80000))
        for key,bad in (("mode","halted"),("updated_ms",e.HEALTH_AT_MS-1),
                        ("coverage",SimpleNamespace(trade_saved=e.HEALTH_TRADE_ROWS-1))):
            old=getattr(state,key)
            setattr(state,key,bad)
            self.assertFalse(e.prior_history_health(state,runner,e.TARGET+80000))
            setattr(state,key,old)
        runner.rest_allowed=lambda st,now:False
        self.assertFalse(e.prior_history_health(state,runner,e.TARGET+80000))

    def test_arm_activates_earlier_timer_before_stopping_original(self):
        events=[]
        active={"old":"active","new":"inactive"}
        def prop(unit,key):
            if key=="LoadState": return "not-found"
            if unit==e.ORIGINAL_UNIT+".timer": return active["old"]
            return active["new"]
        def cmd(*args,**kwargs):
            events.append(args)
            active["new"]="active"
        def system(*args):
            self.assertEqual(active["new"],"active")
            events.append(args)
            active["old"]="inactive"
        with patch.object(e.sys.stdin,"isatty",return_value=True), \
             patch.object(e,"now_ms",return_value=e.TARGET-10000), \
             patch.object(e,"verify_release"),patch.object(e,"verify_original_schedule"), \
             patch.object(e,"prepare_review_code"),patch.object(e,"initial_units") as units, \
             patch.object(e,"owner",return_value={"status":"owner_preflight_no_get"}) as owner, \
             patch.object(e,"prop",side_effect=prop),patch.object(e,"command",side_effect=cmd), \
             patch.object(e,"system",side_effect=system),patch.object(e,"emit"):
            e.arm()
        owner.assert_called_once_with("_owner_preflight")
        units.assert_called_once_with(runtime=False)
        args=events[0]
        self.assertEqual(args[0],"/usr/bin/systemd-run")
        self.assertIn("--on-calendar="+e.CALENDAR,args)
        self.assertIn("--timer-property=Persistent=no",args)
        self.assertEqual(args[-1],"_execute")
        self.assertEqual(events[1],("stop",e.ORIGINAL_UNIT+".timer"))
        self.assertNotIn("_owner_capture",args)

    def test_failed_new_timer_does_not_stop_original(self):
        with patch.object(e.sys.stdin,"isatty",return_value=True), \
             patch.object(e,"now_ms",return_value=e.TARGET-10000), \
             patch.object(e,"verify_release"),patch.object(e,"verify_original_schedule"), \
             patch.object(e,"prepare_review_code"),patch.object(e,"initial_units"), \
             patch.object(e,"owner",return_value={"status":"owner_preflight_no_get"}), \
             patch.object(e,"prop",side_effect=lambda u,k:"not-found" if k=="LoadState" else "inactive"), \
             patch.object(e,"command"),patch.object(e,"system") as system:
            with self.assertRaisesRegex(e.Denied,"timer_not_confirmed"):
                e.arm()
        system.assert_not_called()


if __name__=="__main__":
    unittest.main()
