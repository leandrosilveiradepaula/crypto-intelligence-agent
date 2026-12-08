"""D627 release contracts: no real systemd, market I/O or deployment."""
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("d627_release",ROOT/"deploy/vps/publish_d627_financial_once.py")
release=importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)
COMMIT="b"*40
TREE="c"*40

class ReleaseTests(unittest.TestCase):
    def test_exact_selection_flags_and_preserved_old_arguments(self):
        lines=release.motor_drop().decode().splitlines()
        self.assertEqual(lines[:3],["[Service]","WorkingDirectory="+str(release.NEW_MOTOR),"ExecStart="])
        actual=tuple(lines[3].split("=",1)[1].split())
        self.assertEqual(actual,release.OLD_ARGS+release.FLAGS)
        self.assertEqual(len(set(release.FLAGS)),3)
        self.assertFalse(any("protect-partial" in x for x in actual))
        self.assertEqual(release.supervisor_drop().decode().splitlines(),
                         ["[Service]","ReadWritePaths="+str(release.HOME/"d621-recent-paper-funding")])

    def test_pins_and_activation_not_runtime(self):
        self.assertEqual(sup.decode_activation(release.activation(COMMIT))["motor_commit"],COMMIT)
        m=json.loads(release.manifest(COMMIT,TREE))
        self.assertEqual(m["checkout"],"d627-repo")
        self.assertEqual(m["tree"],TREE)
        self.assertEqual(m["commit"],COMMIT)
        self.assertTrue(release.manifest(COMMIT,TREE).endswith(b"\n"))

    def test_exact_systemd_parser_and_reject_multiple_commands(self):
        raw="{ path="+str(release.VENV)+" ; argv[]="+" ".join(release.OLD_ARGS)+" ; ignore_errors=no ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }"
        self.assertEqual(release.unit_args(raw),release.OLD_ARGS)
        for bad in (raw+" "+raw,raw.replace("ignore_errors=no","ignore_errors=yes"),raw+"\n"):
            with self.assertRaises(release.ReleaseStop):
                release.unit_args(bad)

    def test_denied_without_local_root_terminal(self):
        with patch.object(release.os,"geteuid",return_value=1000),patch.object(release,"baseline") as check:
            with self.assertRaises(release.ReleaseStop):
                release.publish(COMMIT,TREE)
            check.assert_not_called()

    def test_atomic_directory_exchange_and_no_replace_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp);a=home/"a";b=home/"b";a.mkdir();b.mkdir()
            (a/"old").write_text("old");(b/"new").write_text("new")
            with patch.object(release,"root_path",return_value=None):
                try:release.exchange(a,b)
                except (AttributeError,OSError) as exc:
                    self.skipTest("Linux renameat2 exchange unavailable: "+type(exc).__name__)
                self.assertEqual((a/"new").read_text(),"new")
                self.assertEqual((b/"old").read_text(),"old")
                release.exchange(a,b)
                self.assertTrue((a/"old").is_file())
                p=home/"manifest"
                release.atomic_file(p,b"old")
                with self.assertRaises(FileExistsError):release.atomic_file(p,b"new")
                self.assertEqual(p.read_bytes(),b"old")
                release.atomic_file(p,b"new",replace=True)
                self.assertEqual(p.read_bytes(),b"new")
