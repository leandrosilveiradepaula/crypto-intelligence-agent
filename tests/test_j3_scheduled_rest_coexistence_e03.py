"""E03 scheduled N2 coexistence: no network, no real systemd or state."""
from datetime import datetime, timezone
from contextlib import redirect_stdout
from io import StringIO
import subprocess
import unittest
from unittest.mock import patch

from scripts import run_j3_local_supervisor_d558 as runner


def ms(hour,minute,second=0):
    return int(datetime(2026,12,2,hour,minute,second,tzinfo=timezone.utc).timestamp())*1000


def stamp(hour,minute,second=0):
    return datetime(2026,12,2,hour,minute,second,tzinfo=timezone.utc).strftime(
        "%a %Y-%m-%d %H:%M:%S UTC")


class ScheduledFallbackTests(unittest.TestCase):
    def setUp(self):
        self.now=ms(16,18,15)
        self.rest=runner.J1_REST+".service"
        self.timer=runner.J1_REST+".timer"
        self.ws=runner.J1_WS+".timer"
        self.rotate=runner.J1_ROTATE+".timer"
        self.competing=""
        self.values={}
        for name in (self.ws,self.rotate):
            self.values.update({(name,"ActiveState"):"inactive",
                                (name,"UnitFileState"):"disabled"})
        next_raw=stamp(17,2)
        self.values.update({(self.timer,k):v for k,v in {
            "ActiveState":"active","UnitFileState":"enabled","Unit":self.rest,
            "AccuracyUSec":"1s","RandomizedDelayUSec":"0","Persistent":"no",
            "NextElapseUSecRealtime":next_raw,
            "TimersCalendar":"{ OnCalendar=*-*-* *:02:00 UTC ; next_elapse="+next_raw+" }",
            "LastTriggerUSec":stamp(16,2),
        }.items()})
        self.values.update({(self.rest,k):v for k,v in {
            "ActiveState":"inactive","User":"cia-probe",
            "WorkingDirectory":str(runner.BASE/"repo"),"TimeoutStartUSec":"15min",
            "Result":"success","ExecMainCode":"1","ExecMainStatus":"0",
            "ExecCondition":runner.EXPECTED_ROTATION_GUARD+" ; start_time=[n/a] ; pid=0 }",
            "ExecStart":runner.EXPECTED_REST_EXEC+" ; start_time=[n/a] ; pid=0 }",
            "ExecMainStartTimestamp":stamp(16,2,1),
            "ExecMainExitTimestamp":stamp(16,3),
        }.items()})

    def cmd(self,*a):
        if a[0]=="list-units":
            return self.competing
        if a[:2]==("show","-P"):
            return self.values[(a[3],a[2])]
        raise AssertionError(a)

    def gate(self):
        with patch.object(runner,"command",side_effect=self.cmd), \
             patch.object(runner,"now_ms",return_value=self.now), \
             patch.object(runner,"load_active_n50_ws_epoch") as load, \
             redirect_stdout(StringIO()):
            result=runner.j1_quiescent_and_healthy()
        load.assert_not_called()
        return result

    def test_both_existing_history_slots_after_verified_current_hour_rest(self):
        self.assertTrue(self.gate())
        self.now=ms(16,36,15)
        self.assertTrue(self.gate())
        for t in (ms(16,17,59),ms(16,21),ms(16,39),ms(16,52)):
            self.now=t
            self.assertFalse(self.gate())

    def test_mixed_or_unverified_timer_mode_denied(self):
        for key,bad in [((self.ws,"ActiveState"),"active"),
                        ((self.rotate,"UnitFileState"),"enabled"),
                        ((self.timer,"ActiveState"),"inactive"),
                        ((self.timer,"UnitFileState"),"disabled"),
                        ((self.timer,"Persistent"),"yes"),
                        ((self.timer,"AccuracyUSec"),"1min"),
                        ((self.timer,"RandomizedDelayUSec"),"5s"),
                        ((self.timer,"Unit"),"other.service"),
                        ((self.timer,"TimersCalendar"),"unexpected")]:
            old=self.values[key]
            self.values[key]=bad
            with self.subTest(key=key):
                self.assertFalse(self.gate())
            self.values[key]=old

    def test_rest_success_and_fixed_guard_required(self):
        for key,bad in [("ActiveState","activating"),("Result","exec-condition"),
                        ("Result","exit-code"),("ExecMainCode","0"),
                        ("ExecMainStatus","65"),("User","root"),
                        ("WorkingDirectory","/other"),("TimeoutStartUSec","1h"),
                        ("ExecCondition","{ path=/bin/true }"),
                        ("ExecStart",runner.EXPECTED_REST_EXEC.replace("--max-assets 2","--max-assets 50")
                         +" ; start_time=[n/a] }"),
                        ("ExecStart",self.values[(self.rest,"ExecStart")]+" { second command }")]:
            old=self.values[(self.rest,key)]
            self.values[(self.rest,key)]=bad
            with self.subTest(key=key,bad=bad):
                self.assertFalse(self.gate())
            self.values[(self.rest,key)]=old

    def test_stale_or_ambiguous_run_and_next_trigger_denied(self):
        cases=[
            ((self.timer,"LastTriggerUSec"),stamp(15,2)),
            ((self.timer,"LastTriggerUSec"),stamp(16,2,5)),
            ((self.rest,"ExecMainStartTimestamp"),stamp(15,2)),
            ((self.rest,"ExecMainStartTimestamp"),stamp(16,2,11)),
            ((self.rest,"ExecMainExitTimestamp"),stamp(16,1)),
            ((self.rest,"ExecMainExitTimestamp"),stamp(16,18,10)),
            ((self.rest,"ExecMainExitTimestamp"),""),
            ((self.rest,"ExecMainExitTimestamp"),"Wed 2026-12-02 16:03:00 BRT"),
        ]
        for key,bad in cases:
            old=self.values[key]
            self.values[key]=bad
            with self.subTest(key=key,bad=bad):
                self.assertFalse(self.gate())
            self.values[key]=old
        for next_raw in (stamp(16,40),stamp(17,3),"n/a"):
            self.values[(self.timer,"NextElapseUSecRealtime")]=next_raw
            self.values[(self.timer,"TimersCalendar")]=(
                "{ OnCalendar=*-*-* *:02:00 UTC ; next_elapse="+next_raw+" }")
            self.assertFalse(self.gate())

    def test_competitor_denied_before_schedule_proof(self):
        self.competing="cia-j1-rest-hourly.service active"
        with patch.object(runner,"scheduled_rest_fallback_quiescent") as proof:
            self.assertFalse(self.gate())
        proof.assert_not_called()

    def test_systemd_query_failure_fails_closed(self):
        with patch.object(runner,"command",side_effect=subprocess.TimeoutExpired("systemctl",10)), \
             patch.object(runner,"now_ms",return_value=self.now):
            self.assertFalse(runner.scheduled_rest_fallback_quiescent())


if __name__=="__main__":
    unittest.main()
