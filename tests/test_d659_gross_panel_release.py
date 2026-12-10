"""D659: exact panel/backup pair, gross accounting and local gate."""
import importlib.util
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch
from scripts import create_paper_recovery_d655 as recovery
from scripts import run_j3_local_supervisor_d558 as supervisor
from crypto_intelligence_agent.market_data import DataValidationError

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("d659",ROOT/"deploy/vps/publish_d659_gross_panel_once.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class GrossReleaseTests(TestCase):
    def test_phases_require_backup_first(self):
        self.assertEqual([m.phase(False,False),m.phase(False,True),m.phase(True,True)],[0,1,2])
        with self.assertRaises(m.Stop):m.phase(True,False)

    def test_gate_precedes_network_or_admin(self):
        with patch.object(m,"gate",side_effect=m.Stop("not_local")),patch.object(m,"load_previous") as loader:
            self.assertEqual(m.main(["--confirm-gross-panel","srv1319424",m.PANEL_PIN,m.BACKUP_PIN]),65)
            loader.assert_not_called()

    def test_gross_reconciles_positive_before_fees(self):
        r={"rows":[{"symbol":"BTCUSDT","status":"CLOSED","closed_at_ms":100,"gross_quote":"0.01","gross_outcome":"winner"},
                   {"symbol":"BTCUSDT","status":"CLOSED","closed_at_ms":200,"gross_quote":"-0.25","gross_outcome":"loser"},
                   {"symbol":"ETHUSDT","status":"PARTIAL","gross_quote":"0.10","gross_outcome":"active"}],
           "closed":2,"positions":3,"open":1,"gross_realized_quote":"-0.14",
           "gross_view":{"winner":1,"loser":1,"flat":0,"closed_result_quote":"-0.24","closed_profit_quote":"0.01",
                         "closed_loss_quote":"-0.25","active_realized_quote":"0.10",
                         "assets":[{"symbol":"BTCUSDT","closed":2,"gross_quote":"-0.24"}],
                         "curve":[{"closed_at_ms":100,"closed_gross_quote":"0.01"},{"closed_at_ms":200,"closed_gross_quote":"-0.24"}]}}
        self.assertTrue(m.check_gross(r))
        for key,val in (("winner",0),("closed_result_quote","0"),("curve",[]),("assets",[])):
            with self.assertRaises(m.Stop):m.check_gross({**r,"gross_view":{**r["gross_view"],key:val}})

    def test_recovery_accepts_only_exact_pairs_and_real_runtime(self):
        base=Path("/opt/cia-paper-product")
        for motor,pin,motor_dir,panel_dir,valid in (
            (recovery.MOTOR_PIN,recovery.PANEL_PIN,"d650-motor-repo","d649-panel-repo",True),
            (recovery.SUCCESSOR_MOTOR,recovery.SUCCESSOR_PANEL,"d655-motor-repo","d655-panel-repo",True),
            (recovery.SUCCESSOR_MOTOR,recovery.GROSS_PANEL,"d655-motor-repo","d659-panel-repo",True),
            (recovery.MOTOR_PIN,recovery.GROSS_PANEL,"d650-motor-repo","d659-panel-repo",False),
            (recovery.SUCCESSOR_MOTOR,"f"*40,"d655-motor-repo","d659-panel-repo",False),
            (recovery.SUCCESSOR_MOTOR,recovery.GROSS_PANEL,"d650-motor-repo","d659-panel-repo",False),
            (recovery.SUCCESSOR_MOTOR,recovery.GROSS_PANEL,"d655-motor-repo","unknown",False)):
            def command(*args):
                if args[-2]=="WorkingDirectory":
                    return str(base/(panel_dir if args[-1]=="cia-paper-config-d498.service" else motor_dir))
                return "argv"
            with patch.object(supervisor,"command",side_effect=command),patch.object(recovery.sup,"verify_installed_interlock",return_value=True),patch.object(recovery.subprocess,"run",return_value=SimpleNamespace(stdout=pin+"\n")),patch.object(recovery.sup,"observed_motor_runtime",return_value=True) as live:
                if valid:
                    self.assertEqual(recovery.runtime_pair({"motor_commit":motor}),(motor,pin))
                    live.assert_called_once()
                else:
                    with self.assertRaises(DataValidationError):recovery.runtime_pair({"motor_commit":motor})
        with patch.object(supervisor,"command",side_effect=lambda *a:str(base/("d659-panel-repo" if a[-1]=="cia-paper-config-d498.service" else "d655-motor-repo"))),patch.object(recovery.sup,"verify_installed_interlock",return_value=True),patch.object(recovery.subprocess,"run",return_value=SimpleNamespace(stdout=recovery.GROSS_PANEL+"\n")),patch.object(recovery.sup,"observed_motor_runtime",return_value=False):
            with self.assertRaises(DataValidationError):recovery.runtime_pair({"motor_commit":recovery.SUCCESSOR_MOTOR})
