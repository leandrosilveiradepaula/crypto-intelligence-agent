"""Offline tests of coordinated selection and its rollback."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "paper_mark_refresh", Path(__file__).resolve().parents[1] /
    "deploy/vps/select_paper_mark_refresh_once.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CutoverTests(unittest.TestCase):
    def make_helper(self):
        old = {p: ("old:" + str(p)).encode() for p in
               (module.BACKUP_UNIT, module.ACTIVATION, module.DROP)}
        new = {p: ("new:" + str(p)).encode() for p in old}
        files = dict(old)
        calls = []
        h = {"motor_identity": lambda: "old_process",
             "root_bytes": lambda p: files[p],
             "atomic_file": lambda p, raw, replace: files.__setitem__(p, raw),
             "cmd": lambda *a, **k: calls.append(a), "CTL": "/usr/bin/systemctl",
             "show": lambda *a: "inactive"}
        return old, new, files, h

    def test_selection_and_old_pair_are_checked(self):
        old, new, files, h = self.make_helper()
        checks = []
        out = module.execute_transaction(h, old, new, "old_process",
                lambda: checks.append("old"), lambda: checks.append("selected"))
        self.assertEqual(out, "selected_pending_rollover")
        self.assertEqual(files, new)
        self.assertEqual(checks, ["old", "selected"])

    def test_selection_failure_restores_all_original_bytes(self):
        old, new, files, h = self.make_helper()
        def fail():
            raise RuntimeError("failure")
        with self.assertRaisesRegex(module.Stop, "selection_rolled_back"):
            module.execute_transaction(h, old, new, "old_process", lambda: None, fail)
        self.assertEqual(files, old)

    def test_process_change_refuses_unsafe_rollback(self):
        old, new, files, h = self.make_helper()
        def change_process():
            h["motor_identity"] = lambda: "new_process"
            raise RuntimeError("rollover")
        with self.assertRaisesRegex(module.Stop, "rollback_requires_owner_review"):
            module.execute_transaction(h, old, new, "old_process", lambda: None, change_process)
        self.assertEqual(files, new)


if __name__ == "__main__":
    unittest.main()
