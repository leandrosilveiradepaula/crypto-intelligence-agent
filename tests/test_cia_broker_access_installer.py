"""Check installer rollback and refusal without modifying host systemd."""
import importlib.util
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SOURCE = Path(__file__).resolve().parents[1] / "deploy/vps/install_cia_broker_access_once.py"
spec = importlib.util.spec_from_file_location("cia_broker_access", SOURCE)
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


@unittest.skipUnless(os.name == "posix", "requires POSIX ownership and systemd semantics")
class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name) / "unit.d"
        self.drop = self.directory / "90-cia-authorized-access.conf"
        for name, value in (("DROP_DIR", self.directory), ("DROP", self.drop),
                            ("ROOT_UID", os.geteuid())):
            p = patch.object(installer, name, value)
            p.start()
            self.addCleanup(p.stop)
        p = patch.object(installer, "preflight")
        p.start()
        self.addCleanup(p.stop)

    def test_install_and_exact_rollback(self):
        with patch.object(installer, "reload_and_restart") as restart:
            self.assertEqual(installer.install(), "installed_service_active_readback_required")
            self.assertEqual(self.drop.read_bytes(), installer.CONTENT)
            self.assertEqual(installer.install(), "already_installed_no_restart")
            self.assertEqual(installer.rollback(), "override_removed_service_active")
            self.assertFalse(self.drop.exists())
            self.assertEqual(restart.call_count, 2)

    def test_conflicting_override_is_never_overwritten(self):
        self.directory.mkdir()
        self.drop.write_text("independent configuration\n")
        with patch.object(installer, "reload_and_restart") as restart:
            with self.assertRaisesRegex(RuntimeError, "override_changed"):
                installer.install()
            with self.assertRaisesRegex(RuntimeError, "override_changed"):
                installer.rollback()
            restart.assert_not_called()
        self.assertEqual(self.drop.read_text(), "independent configuration\n")

    def test_failed_restart_removes_new_override_and_restarts_original(self):
        with patch.object(installer, "reload_and_restart", side_effect=RuntimeError("failed")):
            with patch.object(installer, "run") as run:
                with self.assertRaisesRegex(RuntimeError, "failed"):
                    installer.install()
                self.assertFalse(self.drop.exists())
                self.assertEqual(run.call_count, 2)


if __name__ == "__main__":
    unittest.main()
