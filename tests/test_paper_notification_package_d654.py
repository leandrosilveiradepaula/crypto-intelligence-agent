"""D654 release gate and isolation contract, without system changes."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless
from unittest.mock import patch
import importlib.util

ROOT=Path(__file__).resolve().parents[1]


class NotificationPackage(TestCase):
    def test_unit_is_independent_and_has_private_credentials(self):
        service=(ROOT/"deploy/vps/cia-paper-alerts-d654.service").read_text()
        timer=(ROOT/"deploy/vps/cia-paper-alerts-d654.timer").read_text()
        for value in ("User=cia-probe","StateDirectoryMode=0700","UMask=0077",
                      "ProtectSystem=strict","ProtectHome=yes","NoNewPrivileges=yes",
                      "LoadCredential=telegram.json:/etc/cia-paper-alerts-d654/telegram.json",
                      "TimeoutStartSec=55"):
            self.assertIn(value,service)
        for value in ("OnUnitInactiveSec=60s","Unit=cia-paper-alerts-d654.service"):
            self.assertIn(value,timer)
        for forbidden in ("ExecStartPre=", "ExecStop=", "Wants=cia-paper-research", "Requires=",
                          "Restart=always","token=","agente-financeiro-admin"):
            self.assertNotIn(forbidden,service+timer)

    @skipUnless(os.name=="posix","Linux-only deployment")
    def test_gate_refuses_noninteractive_and_wrong_host(self):
        spec=importlib.util.spec_from_file_location("installer",ROOT/"deploy/vps/publish_d654_private_notifications_once.py")
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        with patch.object(mod.os,"getuid",return_value=0),patch.object(mod.os,"geteuid",return_value=0),patch.object(mod.socket,"gethostname",return_value="wrong"):
            with self.assertRaises(mod.Stop):mod.gate()
        with patch.object(mod.os,"getuid",return_value=0),patch.object(mod.os,"geteuid",return_value=0),patch.object(mod.socket,"gethostname",return_value="srv1319424"),patch.object(mod.sys.stdin,"isatty",return_value=False):
            with self.assertRaises(mod.Stop):mod.gate()
        with patch.object(mod,"gate"),patch.object(mod,"preflight") as pre:
            self.assertEqual(mod.main(["--confirm-private-telegram","srv1319424","a"*40,mod.TREE]),65)
            pre.assert_not_called()

    @skipUnless(os.name=="posix","Linux-only deployment")
    def test_mixed_successor_pair_is_refused(self):
        spec=importlib.util.spec_from_file_location("installer",ROOT/"deploy/vps/publish_d654_private_notifications_once.py")
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        with patch.object(mod,"run",side_effect=[str(mod.MOTOR),str(mod.RUNTIME_PAIRS[1][1][0])]):
            with self.assertRaises(mod.Stop):mod.check_runtime_pair()
