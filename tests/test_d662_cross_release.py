"""D662 package gates, additive runtime deltas and backup runtime compatibility."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from crypto_intelligence_agent.market_data import DataValidationError
from scripts import create_paper_recovery_d655 as backup
from scripts import run_j3_local_supervisor_d558 as supervisor

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("d662",ROOT/"deploy/vps/publish_d662_cross_once.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class ReleaseTests(TestCase):
    def test_monotonic_backup_panel_marker_motor(self):
        for i in range(5):
            self.assertEqual(m.phase(tuple(j<i for j in range(4))),i)
        for bad in ((False,True,False,False),(True,False,True,False),(True,True,False,True)):
            with self.assertRaises(m.Stop):m.phase(bad)

    def test_delta_allows_only_named_additions(self):
        a={"keep":("100644","k"),"change":("100644","x")}
        b={**a,"change":("100644","y"),"new":("100644","z")}
        m.exact_delta(a,b,{"change":"y","new":"z"})
        for invalid in ({**b,"keep":("100644","oops")},{**b,"new":("100755","z")}, {"new":b["new"],"change":b["change"]}):
            with self.assertRaises(m.Stop):m.exact_delta(a,invalid,{"change":"y","new":"z"})

    def test_local_gate_before_load_or_stage(self):
        with patch.object(m,"gate",side_effect=m.Stop("no_tty")),patch.object(m,"load_previous") as helper:
            self.assertEqual(m.main(["--confirm-reviewed-cross-paper","srv1319424",
                                    m.MOTOR_PIN,m.PANEL_PIN,m.BACKUP_PIN,m.WORKER_PIN]),65)
            helper.assert_not_called()

    def test_acceptance_flag_only_on_execstart(self):
        self.assertEqual(m.panel_variant(b"[Service]\nExecStart=\nExecStart=/python -m server\n"),
                        b"[Service]\nExecStart=\nExecStart=/python -m server --enable-cross-benchmark-requests\n")
        with self.assertRaises(m.Stop):m.panel_variant(b"[Service]\nWorkingDirectory=/bad\n")

    def test_backup_exact_new_and_old_transition_pairs(self):
        for motor,pin,md,pd,valid in (
            (backup.SUCCESSOR_MOTOR,backup.SUCCESSOR_PANEL,"d655-motor-repo","d655-panel-repo",True),
            (backup.SUCCESSOR_MOTOR,backup.CROSS_PANEL,"d655-motor-repo","d661-panel-repo",True),
            (backup.CROSS_MOTOR,backup.CROSS_PANEL,"d661-motor-repo","d661-panel-repo",True),
            (backup.CROSS_MOTOR,backup.SUCCESSOR_PANEL,"d661-motor-repo","d655-panel-repo",False),
            (backup.CROSS_MOTOR,backup.CROSS_PANEL,"d655-motor-repo","d661-panel-repo",False),
            (backup.SUCCESSOR_MOTOR,"a"*40,"d655-motor-repo","d661-panel-repo",False)):
            def command(*args):
                return str(Path("/opt/cia-paper-product")/(pd if args[-1]=="cia-paper-config-d498.service" else md)) if args[-2]=="WorkingDirectory" else "argv"
            with patch.object(supervisor,"command",side_effect=command),patch.object(backup.sup,"verify_installed_interlock",return_value=True),patch.object(backup.subprocess,"run",return_value=SimpleNamespace(stdout=pin+"\n")),patch.object(backup.sup,"observed_motor_runtime",return_value=True):
                if valid:self.assertEqual(backup.runtime_pair({"motor_commit":motor}),(motor,pin))
                else:
                    with self.assertRaises(DataValidationError):backup.runtime_pair({"motor_commit":motor})
