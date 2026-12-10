"""D655 publication contract: no host mutations in tests."""
import importlib.util
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("d655",ROOT/"deploy/vps/publish_d655_completion_once.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


class CompletionPackage(TestCase):
    def test_only_forward_phases(self):
        self.assertEqual([m.phase(x) for x in ((False,False,False),(True,False,False),
            (True,True,False),(True,True,True))],[0,1,2,3])
        for flags in ((False,True,False),(False,False,True),(True,False,True),(False,True,True)):
            with self.assertRaises(m.Stop):m.phase(flags)

    def test_exact_delta_requires_reviewed_blob_and_no_addition(self):
        a={"x":("100644","a"*40),"y":("100644","b"*40)}
        b={**a,"x":("100644","c"*40)}
        self.assertEqual(m.exact_delta(a,b,{"x":"c"*40}),{"x"})
        for bad in ({**b,"z":("100644","d"*40)}, {**b,"x":("100644","d"*40)},
                    {**b,"y":("100755","b"*40)}):
            with self.assertRaises(m.Stop):m.exact_delta(a,bad,{"x":"c"*40})

    def test_replaces_only_work_directory(self):
        raw=("[Service]\nWorkingDirectory="+str(m.OLD_MOTOR)+"\nExecStart=/usr/bin/true\n").encode()
        self.assertEqual(m.replace_work(raw,m.OLD_MOTOR,m.MOTOR),
                         raw.replace(str(m.OLD_MOTOR).encode(),str(m.MOTOR).encode()))
        with self.assertRaises(m.Stop):m.replace_work(raw+raw,m.OLD_MOTOR,m.MOTOR)

    def test_gate_precedes_loader(self):
        with patch.object(m,"gate",side_effect=m.Stop("not_local")),patch.object(m,"load_helper") as load:
            self.assertEqual(m.main(["--confirm-completion-paper","srv1319424",m.PACKAGE,m.PACKAGE_TREE]),65)
            load.assert_not_called()


class DurableBackupProof(TestCase):
    def rows(self):
        import json
        uid=999
        common={"_BOOT_ID":"b"*32,"__REALTIME_TIMESTAMP":"100","__MONOTONIC_TIMESTAMP":"100"}
        manager={**common,"_UID":"0","_PID":"1","_SYSTEMD_UNIT":"init.scope","UNIT":m.SERVICE,
                 "INVOCATION_ID":"a"*32,"JOB_TYPE":"start"}
        start={**manager,"MESSAGE_ID":"7d4958e842da4a758f6c1cdc7b36dcc5"}
        report={"status":"d655_recovery_point_saved","snapshot":"recovery-20261210T041708Z-m9y3igi8",
                "manifest_sha256":"d"*64,"files":4,"bytes":1000,
                **{k:True for k in m.FLAGS_TRUE},**{k:False for k in m.FLAGS_FALSE},
                **{k:0 for k in m.COUNTS},"market_gets":0}
        observed={**common,"_UID":str(uid),"_SYSTEMD_UNIT":m.SERVICE,
                  "_SYSTEMD_INVOCATION_ID":"a"*32,"__MONOTONIC_TIMESTAMP":"200","MESSAGE":json.dumps(report)}
        finish={**manager,"MESSAGE_ID":"39f53479d3a045ac8e11786248231fbf",
                "JOB_RESULT":"done","__MONOTONIC_TIMESTAMP":"201"}
        return [start,observed,finish]

    def parse(self,rows,since=100):
        import json
        raw=b"\n".join(json.dumps(row).encode() for row in rows)
        return m.completed_recovery(raw,since_us=since,uid=999)

    def test_successful_oneshot_survives_unit_gc(self):
        proof,report=self.parse(self.rows())
        self.assertEqual(proof["exit_monotonic"],201)
        self.assertEqual(proof["manifest_sha256"],report["manifest_sha256"])
        self.assertEqual(proof["invocation_id"],"a"*32)

    def test_reject_untrusted_incomplete_or_stale_invocation(self):
        start,observed,finish=self.rows()
        for rows,since in (([start,observed],100),([start,observed,finish],101),
            ([start,{**observed,"_UID":"1000"},finish],100),
            ([start,observed,{**finish,"INVOCATION_ID":"f"*32}],100),
            ([start,observed,{**finish,"_PID":"22"}],100),
            ([start,observed,{**finish,"JOB_RESULT":"failed"}],100),
            ([start,observed,observed,finish],100)):
            self.assertIsNone(self.parse(rows,since))

    def test_verify_existing_snapshot_bytes_and_refuse_tampering(self):
        import os,json
        from hashlib import sha256
        from tempfile import TemporaryDirectory
        if os.name!="posix":self.skipTest("Linux owner file descriptors")
        with TemporaryDirectory() as tmp:
            dest=Path(tmp);dest.chmod(0o700)
            point=dest/"recovery-20261210T041708Z-m9y3igi8";point.mkdir(mode=0o700)
            (point/"paper").mkdir(mode=0o700)
            files={}
            for name in ("strategy.json","activation-evidence.json","paper/paper-orders.sqlite","paper/paper-positions.sqlite"):
                data=name.encode()
                p=point/name;p.write_bytes(data);p.chmod(0o600)
                files[name]={"bytes":len(data),"sha256":sha256(data).hexdigest()}
            manifest={"schema":"d655-paper-recovery-v1","motor_pin":m.OLD_MOTOR_PIN,
                      "panel_pin":m.OLD_PANEL_PIN,"files":files,
                      **{k:True for k in m.FLAGS_TRUE},**{k:False for k in m.FLAGS_FALSE},
                      **{k:0 for k in m.COUNTS}}
            raw=json.dumps(manifest,sort_keys=True,separators=(",",":")).encode()
            (point/"manifest.json").write_bytes(raw);(point/"manifest.json").chmod(0o600)
            proof={"boot_id":"b"*32,"invocation_id":"a"*32,"exit_monotonic":201,
                   "snapshot":point.name,"manifest_sha256":sha256(raw).hexdigest(),
                   "files":len(files),"bytes":len(raw)+sum(v["bytes"] for v in files.values())}
            profile=files["strategy.json"]["sha256"]
            self.assertEqual(m.verify_recovery_point(proof,profile,uid=os.geteuid(),destination=dest)["held"],0)
            (point/"paper/paper-orders.sqlite").write_bytes(b"modified")
            with self.assertRaises(m.Stop):m.verify_recovery_point(proof,profile,uid=os.geteuid(),destination=dest)
            (point/"paper/paper-orders.sqlite").unlink()
            (point/"paper/paper-orders.sqlite").symlink_to(point/"strategy.json")
            with self.assertRaises((OSError,m.Stop)):m.verify_recovery_point(proof,profile,uid=os.geteuid(),destination=dest)

    def test_transient_errors_are_narrow(self):
        self.assertTrue(m.contention(m.Stop("competing_service_active")))
        self.assertFalse(m.contention(m.Stop("first_recovery_not_verified")))
        self.assertFalse(m.contention(BlockingIOError()))
        self.assertEqual(m.error_reason(m.Stop("first_recovery_not_verified")),"first_recovery_not_verified")


    def test_first_backup_reuses_completed_proof_without_new_service_run(self):
        from types import SimpleNamespace
        from unittest.mock import Mock
        release=m.Release.__new__(m.Release)
        release.h=Mock()
        release.h.canonical.side_effect=lambda obj:repr(obj).encode()
        release.h.sha.return_value="e"*64
        release.read_intent=Mock(return_value={"profile_sha256":"a"*64})
        release.phase=Mock(return_value=0)
        proof={"snapshot":"verified"}
        release.backup_evidence=Mock(return_value=proof)
        with patch.object(m,"exists",return_value=False):
            release.first_backup()
        release.h.cmd.assert_not_called()
        release.h.j1_ready.assert_not_called()
        release.h.atomic_file.assert_called_once()
        release.backup_evidence.assert_called_once()

    def test_failed_or_missing_journal_never_creates_receipt(self):
        from unittest.mock import Mock
        release=m.Release.__new__(m.Release)
        release.h=Mock()
        release.read_intent=Mock(return_value={"profile_sha256":"a"*64})
        release.phase=Mock(return_value=0)
        release.backup_evidence=Mock(return_value=None)
        with patch.object(m,"exists",return_value=False):
            with self.assertRaisesRegex(m.Stop,"first_recovery_not_verified"):
                release.first_backup()
        release.h.cmd.assert_called_once_with(release.h.CTL,"start",m.SERVICE,timeout=135)
        release.h.atomic_file.assert_not_called()
