"""D663 coordinated installer contracts; no production calls in tests."""
import importlib.util
import os
import subprocess
from hashlib import sha1
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock,patch
from crypto_intelligence_agent.market_data import DataValidationError
from scripts import create_paper_recovery_d655 as backup
from scripts import run_j3_local_supervisor_d558 as supervisor

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("d663",ROOT/"deploy/vps/publish_d663_cross_continuity_once.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

# This is the integrated D663 release, not the evolving worktree.
D663_FIXTURE_COMMIT="dd47a192d37647afff124f4d6defed36ff6fed28"

def release_blob(path):
    # Offline test of immutable Git objects. The workflow fetches this exact
    # commit before tests; a shallow developer checkout must do the same.
    # No fallback to the current worktree, network, or the expected hash.
    raw=subprocess.check_output(["git","cat-file","blob",D663_FIXTURE_COMMIT+":"+path],
                                cwd=ROOT,timeout=10)
    return sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def fixture_blob(path):
    # GitHub Windows checkout has core.autocrlf=true. Hash the canonical
    # LF source content in this fixture test, not platform-translated bytes.
    # The actual root installer still verifies raw pinned blobs exactly.
    raw=path.read_bytes()
    if os.name=="nt":raw=raw.replace(b"\r\n",b"\n")
    return sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

class ReleaseTests(TestCase):
    def test_reviewed_predecessor_blob(self):
        self.assertEqual(fixture_blob(ROOT/"deploy/vps/publish_d662_cross_once.py"),m.HELPER_BLOB)
        self.assertEqual(m.D662_RECEIPT_SHA,"339ce2982878614c021de43ed11ff837b8b38616921172f712609c1363e68109")
    def test_all_four_deltas(self):
        for blobs in (m.MOTOR_BLOBS,m.PANEL_BLOBS,m.BACKUP_BLOBS,m.WORKER_BLOBS):
            for path,h in blobs.items():
                self.assertEqual(release_blob(path),h)
            before={"unchanged":("100644","a")}
            after={**before,**{p:("100644",v) for p,v in blobs.items()}}
            m.exact_delta(before,after,blobs)
            with self.assertRaises(m.Stop):m.exact_delta(before,{**after,"unchanged":("100644","b")},blobs)
    def test_local_gate_before_helper_load(self):
        with patch.object(m,"gate",side_effect=m.Stop("no_tty")),patch.object(m,"load_previous") as helper:
            self.assertEqual(m.main(["--confirm-reviewed-cross-paper","srv1319424",
                m.MOTOR_PIN,m.PANEL_PIN,m.BACKUP_PIN,m.WORKER_PIN]),65)
            helper.assert_not_called()
    def test_only_monotonic_selection_phases(self):
        for i in range(5):
            self.assertEqual(m.phase(tuple(j<i for j in range(4))),i)
        with self.assertRaises(m.Stop):m.phase((False,True,False,False))
    def test_worker_requires_inactive_disabled_state_and_intent(self):
        r=m.Release.__new__(m.Release);r.worker_old=b"old";r.worker_new=b"new";r.worker_timer=b"timer"
        h=Mock();r.h=h;h.SYSTEM=Path("/etc/systemd/system")
        h.root_bytes.side_effect=lambda p: r.worker_timer if p.name==m.TIMER else r.worker_old
        h.show.side_effect=lambda unit,prop: str(h.SYSTEM/unit) if prop=="FragmentPath" else "" if prop=="DropInPaths" else "active"
        r.queue_safe=Mock()
        with patch.object(m,"exists",return_value=False):
            with self.assertRaises(m.Stop):r.worker_units(allow_selection=True)
        h.atomic_file.assert_not_called()
        h.show.side_effect=lambda unit,prop: str(h.SYSTEM/unit) if prop=="FragmentPath" else {"DropInPaths":"","ActiveState":"inactive","UnitFileState":"disabled"}[prop]
        with patch.object(m,"exists",return_value=False):
            with self.assertRaises(m.Stop):r.worker_units(allow_selection=True)
        h.atomic_file.assert_not_called()
    def test_queue_rejects_existing_authorized_work(self):
        r=m.Release.__new__(m.Release);r.h=Mock()
        r.h.owner.return_value=b"False\n"
        with self.assertRaises(m.Stop):r.queue_safe()
        self.assertEqual(r.h.owner.call_args.kwargs["cwd"],m.WORKER_REPO)
    def test_runtime_pair_exact_continuity_and_transition(self):
        for motor,panel,md,pd,valid in (
            (backup.CROSS_MOTOR,backup.CROSS_PANEL,"d661-motor-repo","d661-panel-repo",True),
            (backup.CROSS_MOTOR,backup.CONTINUITY_PANEL,"d661-motor-repo","d663-panel-repo",True),
            (backup.CONTINUITY_MOTOR,backup.CONTINUITY_PANEL,"d663-motor-repo","d663-panel-repo",True),
            (backup.CONTINUITY_MOTOR,backup.CROSS_PANEL,"d663-motor-repo","d661-panel-repo",False)):
            def command(*args):
                return str(Path("/opt/cia-paper-product")/(pd if args[-1]=="cia-paper-config-d498.service" else md)) if args[-2]=="WorkingDirectory" else "argv"
            with patch.object(supervisor,"command",side_effect=command),patch.object(backup.sup,"verify_installed_interlock",return_value=True),patch.object(backup.subprocess,"run",return_value=SimpleNamespace(stdout=panel+"\n")),patch.object(backup.sup,"observed_motor_runtime",return_value=True):
                if valid:self.assertEqual(backup.runtime_pair({"motor_commit":motor}),(motor,panel))
                else:
                    with self.assertRaises(DataValidationError):backup.runtime_pair({"motor_commit":motor})
