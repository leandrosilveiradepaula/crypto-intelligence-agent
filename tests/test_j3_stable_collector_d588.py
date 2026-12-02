"""Offline release tests: disposable Git checkouts, never the VPS or Bybit."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import run_j3_stable_collector_d588 as release


@unittest.skipUnless(os.name == "posix" and Path("/usr/bin/git").is_file(),
                     "POSIX fixed Git executable required")
class StableCollectorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.uid = os.getuid()
        (self.base / "activated").touch(mode=0o644)
        self.first = self.stage("d587-repo", "first")
        self.second = self.stage("d588-repo", "second")
        self.publish(self.first)

    def git(self, repo, *args):
        return subprocess.check_output(["/usr/bin/git", "-C", str(repo), *args],
                                       stderr=subprocess.DEVNULL).strip().decode("ascii")

    def stage(self, name, content):
        repo = self.base / name
        repo.mkdir(mode=0o700)
        self.git(repo, "init", "-q")
        self.git(repo, "config", "user.name", "Fixture")
        self.git(repo, "config", "user.email", "fixture@example.invalid")
        entry = repo / release.ENTRY
        entry.parent.mkdir()
        entry.write_text("# " + content + "\n", encoding="ascii")
        self.git(repo, "add", ".")
        self.git(repo, "commit", "-qm", "fixture")
        commit = self.git(repo, "rev-parse", "HEAD")
        self.git(repo, "checkout", "--detach", "-q", commit)
        return {"schema": "cia-collector-release-v1", "contract": release.CONTRACT,
                "checkout": name, "commit": commit,
                "tree": self.git(repo, "rev-parse", "HEAD^{tree}")}

    def publish(self, pin):
        temp = self.base / "next.json"
        temp.write_bytes(release.canonical(pin))
        temp.chmod(0o644)
        os.replace(temp, self.base / release.MANIFEST)

    def selected(self):
        return release.select_release(self.base, self.uid)

    def test_next_tick_selects_new_pin_old_entry_unchanged(self):
        old, entry = self.selected()
        self.publish(self.second)
        new, next_entry = self.selected()
        self.assertEqual((old, new), (self.first, self.second))
        self.assertNotEqual(entry, next_entry)
        self.assertEqual(entry.read_text(), "# first\n")
        self.publish(self.first)
        self.assertEqual(self.selected(), (old, entry))
        self.assertEqual((self.base / "activated").read_bytes(), b"")

    def test_wrong_tree_or_commit_no_fallback(self):
        for key in ("commit", "tree"):
            self.publish({**self.first, key: "0" * 40})
            with self.assertRaises(release.ReleaseError):
                self.selected()

    def test_manifest_rejects_traversal_unknown_and_noncanonical(self):
        for pin in ({**self.first, "checkout": "../d587-repo"},
                    {**self.first, "contract": "new-state-schema"},
                    {**self.first, "command": "/bin/bash"},
                    {**self.first, "checkout": "/tmp/d587-repo"}):
            self.publish(pin)
            with self.assertRaises(release.ReleaseError):
                self.selected()
        (self.base / release.MANIFEST).write_text(json.dumps(self.first))
        with self.assertRaises(release.ReleaseError):
            self.selected()

    def test_checkout_modified_or_extra_file_rejected(self):
        _, entry = self.selected()
        entry.write_text("# tampered\n")
        with self.assertRaises(release.ReleaseError):
            self.selected()
        entry.write_text("# first\n")
        extra = entry.parent / "shadow.py"
        extra.write_text("# untracked\n")
        with self.assertRaises(release.ReleaseError):
            self.selected()

    def test_writable_and_symlink_paths_rejected(self):
        _, entry = self.selected()
        entry.chmod(0o666)
        with self.assertRaises(release.ReleaseError):
            self.selected()
        entry.chmod(0o644)
        entry.unlink()
        entry.symlink_to(self.base / self.second["checkout"] / release.ENTRY)
        with self.assertRaises(release.ReleaseError):
            self.selected()

    def test_manifest_symlink_and_wrong_owner_rejected(self):
        with self.assertRaises(release.ReleaseError):
            release.select_release(self.base, self.uid + 1)
        manifest = self.base / release.MANIFEST
        renamed = manifest.with_name("other.json")
        manifest.rename(renamed)
        manifest.symlink_to(renamed)
        with self.assertRaises(release.ReleaseError):
            self.selected()

    def test_inspect_does_not_launch_and_tick_uses_fixed_argv(self):
        pin, entry = self.selected()
        with patch.object(release, "BASE", self.base), \
             patch.object(release, "trusted"), \
             patch.object(release, "select_release", return_value=(pin, entry)), \
             patch.object(release.os, "getuid", return_value=123), \
             patch.object(release.os, "geteuid", return_value=123), \
             patch.object(release.os, "chdir") as cd, \
             patch.object(release.os, "execv") as execute:
            self.assertEqual(release.main(["inspect"]), 0)
            execute.assert_not_called()
            cd.assert_not_called()
            self.assertEqual(release.main(["tick"]), 0)
            cd.assert_called_once_with(entry.parents[1])
            execute.assert_called_once_with(release.sys.executable,
                [release.sys.executable, "-I", "-B", str(entry), "tick"])

    def test_root_execution_rejected(self):
        with patch.object(release.os, "getuid", return_value=0), \
             patch.object(release.os, "geteuid", return_value=0), \
             patch.object(release, "select_release") as select:
            self.assertEqual(release.main(["tick"]), 65)
            select.assert_not_called()


if __name__ == "__main__":
    unittest.main()
