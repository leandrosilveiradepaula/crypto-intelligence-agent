"""D667 release checks: offline fixtures only, never systemd writes."""
import importlib.util
from pathlib import Path, PurePosixPath
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock,patch

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("d667",ROOT/"deploy/vps/publish_d667_return_lab_once.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def finished():
    return [{"id":k,"completed":v,"expected":v,"requested":True,
             "status":"finished_scenarios","followup_pending":0}
            for k,v in m.HISTORICAL.items()]


class ReleaseTests(TestCase):
    def test_local_gate_precedes_helper(self):
        with patch.object(m,"gate",side_effect=m.Stop("no_tty")),patch.object(m,"load_previous") as helper:
            self.assertEqual(m.main(["--confirm-reviewed-return-lab","srv1319424",
                m.PANEL_PIN,m.WORKER_PIN,m.BACKUP_PIN]),65)
            helper.assert_not_called()

    def test_only_working_directory_changes(self):
        a=PurePosixPath("/old");b=PurePosixPath("/new")
        raw=b"[Service]\nWorkingDirectory=/old\nExecStart=/usr/bin/python3 -m app\n"
        self.assertEqual(m.replace_work(raw,a,b),raw.replace(b"/old\n",b"/new\n"))
        for invalid in (b"ExecStart=/old\n",raw+raw,raw+b"WorkingDirectory=/new\n"):
            with self.assertRaises(m.Stop):m.replace_work(invalid,a,b)

    def test_historical_and_saved_only_queue_allowed(self):
        rows=finished();self.assertEqual(sum(x["completed"] for x in rows),84)
        m.validate_queue(rows)
        m.validate_queue(rows+[{"id":"draft","completed":0,"expected":6,"requested":False,
                                  "status":"saved_not_executed","followup_pending":0}])
        for patchrow in ({"completed":5},{"status":"preparation_incomplete"},
                         {"followup_pending":1}):
            with self.assertRaises(m.Stop):m.validate_queue([{**rows[0],**patchrow}]+rows[1:])
        for requested,status in ((True,"saved_not_executed"),(False,"scenario_work_incomplete")):
            with self.assertRaises(m.Stop):
                m.validate_queue(rows+[{"id":"draft","completed":0,"expected":6,"requested":requested,
                                         "status":status,"followup_pending":0}])
        with self.assertRaises(m.Stop):m.validate_queue(rows[:-1])
        with self.assertRaises(m.Stop):m.validate_queue(rows+[rows[0]])

    def test_timer_pause_refuses_live_worker(self):
        r=m.Release.__new__(m.Release);r.h=Mock();h=r.h
        h.show.side_effect=lambda u,p:"enabled" if p=="UnitFileState" else ("active" if u==m.SERVICE else "inactive")
        with self.assertRaises(m.Stop):r.pause_timer()
        self.assertEqual(h.cmd.call_count,1)
        self.assertEqual(h.cmd.call_args.args[1:3],("stop",m.TIMER))
        self.assertNotIn(m.SERVICE,h.cmd.call_args.args)

    def test_unrecognized_units_block_rollback(self):
        r=m.Release.__new__(m.Release);r.h=Mock();r.old=Mock();r.old.m.SERVICE="backup"
        r.files=((Path("/unit"),b"old",b"new"),);r.old_accept=b"old-marker"
        r.marker=Mock(return_value=b"new-marker");r.h.root_bytes.return_value=b"unknown"
        with patch.object(m,"present",return_value=False):
            with self.assertRaises(m.Stop):r.restore({})
        r.h.cmd.assert_not_called();r.h.atomic_file.assert_not_called()

    def test_rollback_restores_only_known_units_and_marker(self):
        r=m.Release.__new__(m.Release);r.h=Mock();h=r.h
        r.old=Mock();r.old.m.SERVICE="backup";r.p=SimpleNamespace(PANEL_PIN="previous")
        r.files=tuple((Path("/"+k),k.encode(),(k+"-new").encode()) for k in ("backup","worker","panel"))
        r.old_accept=b"old-marker";r.marker=Mock(return_value=b"new-marker")
        store={p:b for p,_,b in r.files};store[m.ACCEPT]=b"new-marker"
        h.root_bytes.side_effect=store.__getitem__
        h.atomic_file.side_effect=lambda p,data,**kw:store.__setitem__(p,data)
        h.show.side_effect=lambda u,p:"enabled" if p=="UnitFileState" else "inactive"
        r.start_panel=Mock();r.start_timer=Mock();r.anchors=Mock()
        with patch.object(m,"present",return_value=False):r.restore({})
        self.assertEqual(store,{**{p:a for p,a,_ in r.files},m.ACCEPT:b"old-marker"})
        r.start_panel.assert_called_once_with(False)
        r.start_timer.assert_called_once()
        self.assertEqual([call.args[0] for call in h.atomic_file.call_args_list],
                         [r.files[2][0],r.files[1][0],r.files[0][0],m.ACCEPT])
        self.assertTrue(all(call.args[2]!=m.SERVICE for call in h.cmd.call_args_list if len(call.args)>2))

    def test_exact_backup_pair_support(self):
        from scripts import create_paper_recovery_d655 as backup
        self.assertEqual(backup.RETURN_PANEL,m.PANEL_PIN)
        self.assertEqual(backup.CONTINUITY_MOTOR,m.MOTOR_PIN)
        self.assertEqual(backup.RETURN_PANEL_NAME,m.PANEL.name)
