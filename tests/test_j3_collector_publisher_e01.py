"""E01 offline: real file transactions, fake systemd; never touches the VPS."""
from contextlib import ExitStack, nullcontext
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts import publish_j3_collector_e01 as e01


@unittest.skipUnless(os.name == "posix", "POSIX filesystem transaction")
class PublisherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        base = self.root / "base"
        dropdir = self.root / "drop"
        base.mkdir(mode=0o700)
        dropdir.mkdir(mode=0o700)
        self.launcher = b"# reviewed launcher\n"
        self.pin = e01.make_pin("d590-repo", "a" * 40, "b" * 40)
        self.nextpin = e01.make_pin("d591-repo", "c" * 40, "d" * 40)
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        values = dict(BASE=base, DROP_DIR=dropdir, PRIOR=dropdir / "prior.conf",
                      DROP=dropdir / "stable.conf", MANIFEST=base / "manifest.json",
                      LAUNCHER=base / "launcher.py", RECEIPT=base / "receipt.json",
                      LEGACY=base / "legacy-repo", LAUNCHER_BLOB=e01.blob(self.launcher))
        for name, value in values.items():
            self.stack.enter_context(patch.object(e01, name, value))
        actual_trusted = e01.trusted
        self.stack.enter_context(patch.object(e01, "trusted",
            side_effect=lambda path, uid=0, directory=False:
                actual_trusted(path, os.getuid() if uid == 0 else uid, directory)))
        self.system_calls = []
        self.stack.enter_context(patch.object(e01, "system", side_effect=self.system))
        self.stack.enter_context(patch.object(e01, "prop", side_effect=self.prop))
        self.stack.enter_context(patch.object(e01, "quiet"))
        self.stack.enter_context(patch.object(e01, "history_lock", side_effect=nullcontext))
        self.stack.enter_context(patch.object(e01, "state_digest", return_value="unchanged"))
        self.stack.enter_context(patch.object(e01, "guard_digests", return_value=("guard",)))
        self.stack.enter_context(patch.object(e01, "git", return_value=e01.LEGACY_SHA))
        self.verify = self.stack.enter_context(patch.object(e01, "verify_unit"))
        self.inspector = self.stack.enter_context(patch.object(e01, "inspect"))
        self.commands = self.stack.enter_context(patch.object(e01, "run"))
        self.active = True

    def prop(self, unit, key):
        self.assertEqual(unit, e01.TIMER)
        return {"ActiveState": "active" if self.active else "inactive",
                "UnitFileState": "enabled"}[key]

    def system(self, *args):
        self.system_calls.append(args)
        if args == ("stop", e01.TIMER):
            self.active = False
        if args == ("start", e01.TIMER):
            self.active = True

    def publish_first(self):
        return e01.apply(self.pin, self.launcher, e01.LEGACY_SHA)

    def test_initial_publication_and_followup_same_unit(self):
        result = self.publish_first()
        self.assertEqual(result["status"], "published")
        self.assertEqual(result["commit"], self.pin["commit"])
        self.assertTrue(result["code_only"])
        self.assertFalse(result["orders_sent"])
        drop = e01.DROP.read_bytes()
        self.assertEqual(drop, e01.drop_bytes())
        self.assertEqual(e01.read_pin(e01.MANIFEST.read_bytes()), self.pin)
        self.assertTrue(self.active)
        self.assertEqual(self.system_calls, [("stop", e01.TIMER),
                                             ("daemon-reload",), ("start", e01.TIMER)])
        self.system_calls.clear()
        result = e01.apply(self.nextpin, self.launcher, self.pin["commit"])
        self.assertEqual(result["previous_commit"], self.pin["commit"])
        self.assertEqual(e01.DROP.read_bytes(), drop)
        self.assertEqual(e01.read_pin(e01.MANIFEST.read_bytes()), self.nextpin)
        self.assertEqual(self.system_calls, [("stop", e01.TIMER), ("start", e01.TIMER)])

    def test_wrong_current_pin_no_service_mutation(self):
        with self.assertRaisesRegex(e01.Denied, "current_pin_mismatch"):
            e01.apply(self.pin, self.launcher, "e" * 40)
        self.assertEqual(self.system_calls, [])
        self.assertFalse(e01.MANIFEST.exists())

    def test_initial_inspect_failure_restores_legacy(self):
        self.inspector.side_effect = e01.Denied("corrupted_candidate")
        with self.assertRaisesRegex(e01.Denied, "corrupted_candidate"):
            self.publish_first()
        for path in (e01.MANIFEST, e01.LAUNCHER, e01.DROP, e01.RECEIPT):
            self.assertFalse(path.exists())
        self.assertTrue(self.active)
        self.verify.assert_called_with(False)

    def test_followup_failure_restores_all_previous_bytes(self):
        self.publish_first()
        paths = (e01.MANIFEST, e01.LAUNCHER, e01.DROP, e01.RECEIPT)
        saved = {p: p.read_bytes() for p in paths}
        self.inspector.side_effect = e01.Denied("candidate_bad")
        with self.assertRaises(e01.Denied):
            e01.apply(self.nextpin, self.launcher, self.pin["commit"])
        self.assertEqual({p: p.read_bytes() for p in paths}, saved)
        self.assertTrue(self.active)

    def test_changed_state_rolls_back_before_timer_resume(self):
        e01.state_digest.side_effect = ["before", "after"]
        with self.assertRaisesRegex(e01.Denied, "state_or_guards_changed"):
            self.publish_first()
        self.assertFalse(e01.DROP.exists())
        self.assertFalse(e01.RECEIPT.exists())
        self.assertTrue(self.active)

    def test_rollback_failure_leaves_timer_stopped(self):
        self.inspector.side_effect = e01.Denied("candidate_bad")
        self.verify.side_effect = [None, e01.Denied("legacy_restore_bad")]
        with self.assertRaisesRegex(e01.Denied, "legacy_restore_bad"):
            self.publish_first()
        self.assertFalse(self.active)
        self.assertNotIn(("start", e01.TIMER), self.system_calls)

    def test_timer_restore_failure_preserves_truthful_pending_receipt(self):
        original_system = self.system
        def fail_start(*args):
            if args == ("start", e01.TIMER):
                raise OSError("fixture timer start failed")
            return original_system(*args)
        e01.system.side_effect = fail_start
        with self.assertRaises(OSError):
            self.publish_first()
        self.assertEqual(json.loads(e01.RECEIPT.read_bytes())["status"],
                         "installed_pending_timer")
        self.assertEqual(e01.read_pin(e01.MANIFEST.read_bytes()), self.pin)
        self.assertFalse(self.active)

    def test_symlink_manifest_and_invalid_pin_refused(self):
        e01.MANIFEST.symlink_to(self.root / "elsewhere")
        with self.assertRaises(e01.Denied):
            self.publish_first()
        self.assertEqual(self.system_calls, [])
        for field, value in (("checkout", "../escape"), ("commit", "HEAD"),
                             ("tree", "not-a-tree"), ("contract", "wrong")):
            with self.assertRaises(e01.Denied):
                e01.verify_pin({**self.pin, field: value})

    def test_no_admin_approval_does_not_stage_or_apply(self):
        with patch.object(e01.os, "getuid", return_value=123), \
             patch.object(e01.os, "geteuid", return_value=123), \
             patch.object(e01, "stage") as stage:
            self.assertEqual(e01.main(["--approved-main-sha", self.pin["commit"],
                                      "--expected-current-sha", e01.LEGACY_SHA,
                                      "--checkout", self.pin["checkout"],
                                      "--confirm-admin-reviewed-code-only"]), 65)
            stage.assert_not_called()

    def test_quiet_policy_does_not_depend_on_ws_or_rest_health(self):
        # Exercise the real predicate, with no get-property calls available.
        self.stack.close()
        with patch.object(e01, "system", return_value="") as system, \
             patch.object(e01, "prop", side_effect=AssertionError("unexpected health gate")):
            e01.quiet()
            args = system.call_args.args
            self.assertIn(e01.SERVICE, args)
            self.assertNotIn("cia-j1-n50-ws.service", args)
            self.assertNotIn("cia-j1-rest-hourly.service", args)

    def test_reused_checkout_must_have_exact_main(self):
        target = e01.BASE / self.pin["checkout"]
        (target / ".git").mkdir(parents=True)
        (target / ".git" / "HEAD").write_text(self.pin["commit"] + "\n")
        e01.git.return_value = "f" * 40 + "\trefs/heads/main"
        with self.assertRaisesRegex(e01.Denied, "approved_main_changed"):
            e01.stage(self.pin["checkout"], self.pin["commit"])
        self.assertEqual(self.system_calls, [])


if __name__ == "__main__":
    unittest.main()
