"""Verify the pinned successor is the only new D655 runtime pair."""
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from crypto_intelligence_agent.market_data import DataValidationError
from scripts import create_paper_recovery_d655 as backup
from scripts import run_j3_local_supervisor_d558 as supervisor


class MarkBackupPairTests(TestCase):
    def test_exact_successor_with_checked_panel_and_live_interlock(self):
        base=Path('/opt/cia-paper-product')
        def command(*args):
            prop,unit=args[-2:]
            if prop=='WorkingDirectory':
                return str(base/(backup.RETURN_PANEL_NAME
                    if unit=='cia-paper-config-d498.service' else backup.MARK_MOTOR_NAME))
            if prop=='ExecStart': return 'fixture'
            raise AssertionError((prop,unit))
        with patch.object(supervisor,'command',side_effect=command), \
             patch.object(backup.sup,'verify_installed_interlock',return_value=True), \
             patch.object(backup.sup,'observed_motor_runtime',return_value=True), \
             patch.object(backup.subprocess,'run',return_value=SimpleNamespace(stdout=backup.RETURN_PANEL+'\n')):
            self.assertEqual(backup.runtime_pair({'motor_commit':backup.MARK_MOTOR}),
                             (backup.MARK_MOTOR,backup.RETURN_PANEL))
            with patch.object(backup.sup,'verify_installed_interlock',return_value=False):
                with self.assertRaises(DataValidationError):
                    backup.runtime_pair({'motor_commit':backup.MARK_MOTOR})
            with patch.object(backup.subprocess,'run',return_value=SimpleNamespace(stdout='0'*40+'\n')):
                with self.assertRaises(DataValidationError):
                    backup.runtime_pair({'motor_commit':backup.MARK_MOTOR})
            def wrong_motor(*args):
                return str(base/'d663-motor-repo') if args[-1]==backup.sup.PAPER_SERVICE else command(*args)
            with patch.object(supervisor,'command',side_effect=wrong_motor):
                with self.assertRaises(DataValidationError):
                    backup.runtime_pair({'motor_commit':backup.MARK_MOTOR})

    def test_unknown_commit_still_rejected(self):
        with self.assertRaises(DataValidationError):
            backup.runtime_pair({'motor_commit':'f'*40})
