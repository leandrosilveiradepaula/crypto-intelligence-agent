"""D627 release contracts: no real systemd, market I/O or deployment."""
from hashlib import sha256
import importlib.util
import json
import os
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
        with patch.object(release.os,"geteuid",return_value=1000,create=True),patch.object(release,"baseline") as check:
            with self.assertRaises(release.ReleaseStop):
                release.publish(COMMIT,TREE)
            check.assert_not_called()

    @unittest.skipUnless(os.name=="posix","Linux publication primitives")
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


    def test_rollover_requires_actual_new_process_and_full_argv(self):
        new=release.NEW_MOTOR
        args=release.OLD_ARGS+release.FLAGS
        raw="{ path="+str(release.VENV)+" ; argv[]="+" ".join(args)+" ; ignore_errors=no ; start_time=[n/a] }"
        fields={"ActiveState":"active","MainPID":"1234","ExecMainStartTimestampMonotonic":"987"}
        def command(*a):
            return fields[a[-2]]
        expected=release.expected_argv(args)
        with patch.object(sup,"_process_runtime",return_value=(new,expected)):
            self.assertTrue(sup.observed_motor_runtime(command,new,raw))
        for cwd,argv in ((release.OLD_MOTOR,expected),(new,release.expected_argv(release.OLD_ARGS)),(new,b"invalid")):
            with patch.object(sup,"_process_runtime",return_value=(cwd,argv)):
                self.assertFalse(sup.observed_motor_runtime(command,new,raw))
        fields["MainPID"]="0"
        with patch.object(sup,"_process_runtime") as read:
            self.assertFalse(sup.observed_motor_runtime(command,new,raw));read.assert_not_called()
        fields["MainPID"]="1234";fields["ActiveState"]="failed"
        self.assertFalse(sup.observed_motor_runtime(command,new,raw))
        fields["ActiveState"]="active"
        with patch.object(sup,"_process_runtime",side_effect=FileNotFoundError):
            self.assertFalse(sup.observed_motor_runtime(command,new,raw))
        def rollover(*a):
            fields["MainPID"]="1235"
            return new,expected
        with patch.object(sup,"_process_runtime",side_effect=rollover):
            self.assertFalse(sup.observed_motor_runtime(command,new,raw))

    @unittest.skipUnless(os.name=="posix","Linux publication primitives")
    def test_preselection_rollback_uses_actual_identities_after_partial_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            home=Path(tmp)
            guard=home/"guard";backup=home/"old";guard.mkdir();backup.mkdir()
            manifest=home/"manifest";manifest.write_bytes(release.manifest(COMMIT,TREE))
            old_manifest=b"old manifest"
            backupfile=home/"old-manifest";backupfile.write_bytes(old_manifest)
            drop=home/"drop";drop.write_bytes(release.supervisor_drop())
            with patch.multiple(release,GUARD=guard,GUARD_BACKUP=backup,MANIFEST=manifest,
                                BACKUP=backupfile,S_DROP=drop), \
                 patch.object(release,"root_bytes",side_effect=lambda p,*a:p.read_bytes()), \
                 patch.object(release,"root_path",return_value=None), \
                 patch.object(release,"pin") as pin, \
                 patch.object(release,"exchange") as exchange, \
                 patch.object(release,"cmd",side_effect=[COMMIT.encode(),b""]):
                release.rollback_preselection(COMMIT,TREE,old_manifest)
                exchange.assert_called_once_with(guard,backup)
                self.assertEqual(pin.call_count,2)
                self.assertEqual(manifest.read_bytes(),old_manifest)
                self.assertFalse(drop.exists())
                self.assertFalse(backupfile.exists())


    def test_flat_gate_default_and_separate_held_approval(self):
        result={"ready_for_motor_selection":False,"ready_for_compatible_held_selection":True,
                "annual_terminal_eligible":True,"unfinished_open_intents":0,
                "open_positions":3,"positions":241,
                "compatible_held_evidence":{"eligible":True,"positions":241,"held_positions":3,
                    "matching_legacy_held_routes":3,"all_local_health_reconciled":True,
                    "legacy_route_scope_only":True,"native_stop_verified":False,
                    "continuous_coverage_verified":False}}
        self.assertFalse(release.selection_eligible(result))
        self.assertTrue(release.selection_eligible(result,compatible_held=True))
        for changed in ({"unfinished_open_intents":1},{"annual_terminal_eligible":False},
                        {"open_positions":2},{"compatible_held_evidence":None}):
            self.assertFalse(release.selection_eligible({**result,**changed},compatible_held=True))
        for changed in ({"matching_legacy_held_routes":2},{"all_local_health_reconciled":False},
                        {"native_stop_verified":True},{"continuous_coverage_verified":True}):
            self.assertFalse(release.selection_eligible({**result,"compatible_held_evidence":
                {**result["compatible_held_evidence"],**changed}},compatible_held=True))
        self.assertTrue(release.selection_eligible({"ready_for_motor_selection":True}))
        self.assertNotIn("compatible_held_selection_explicitly_approved",release.selection_receipt(COMMIT,TREE))
        self.assertTrue(release.selection_receipt(COMMIT,TREE,compatible_held=True)["compatible_held_selection_explicitly_approved"])
