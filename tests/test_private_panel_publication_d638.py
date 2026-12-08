"""D638 panel-only selection: scoped service operations and fail-closed rollback."""
from contextlib import nullcontext
import importlib.util
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock,patch

PATH=Path(__file__).resolve().parents[1]/"deploy/vps/publish_d638_private_panel_once.py"
spec=importlib.util.spec_from_file_location("d638_panel",PATH)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class PanelReleaseTests(TestCase):
    def setUp(self):
        # Transaction fixtures never use a host listener.
        patcher=patch.object(m,"idle_research")
        self.idle=patcher.start()
        self.addCleanup(patcher.stop)
    def fixture(self,home):
        h=Mock()
        h.CTL="/usr/bin/systemctl";h.OWNER="cia-probe";h.VENV="/fixture/python"
        h.SELECTOR=home/"selector"
        h.sha.return_value=m.SELECTOR_SHA
        h.canonical.side_effect=lambda d:json.dumps(d,sort_keys=True,separators=(",",":")).encode("ascii")
        h.root_bytes.side_effect=lambda p:p.read_bytes() if p.exists() else b"fixture"
        h.owner.return_value=json.dumps({"revision":"a"*64,"positions":245,"resolved":242,
                                         "orders_sent":False,"public_gets":0}).encode()
        h.existing_owner_lock.return_value=nullcontext()
        h.atomic_file.side_effect=lambda p,v:p.write_bytes(v)
        r=m.PanelRelease(h)
        r.runtime=Mock(return_value="123");r.config=Mock();r.wait_ready=Mock()
        r.other_config=Mock(return_value="same")
        before={"profile":"a"*64,"archive":{"stored_count":2},"annual":[1,2,3],
                "positions":245,"held":1,"intents":251,"finance":None}
        return h,r,before
    def test_panel_only_with_positions_open_and_natural_progress(self):
        with TemporaryDirectory() as d:
            home=Path(d);h,r,before=self.fixture(home)
            after={**before,"positions":246,"held":2,"intents":252}
            with patch.multiple(m,DROP=home/"drop",RECEIPT=home/"receipt"), \
                 patch.object(m,"snapshot_panel",side_effect=[before,after,after]):
                r.select()
                self.assertEqual(m.DROP.read_bytes(),m.drop_bytes())
                self.assertEqual(m.RECEIPT.read_bytes(),r.receipt())
                self.assertEqual([c.args[:3] for c in h.cmd.call_args_list],
                    [(h.CTL,"stop",m.PANEL),(h.CTL,"daemon-reload"),(h.CTL,"start",m.PANEL)])
                h.cmd.reset_mock()
                r.select()
                h.cmd.assert_not_called()
    def test_readback_failure_rolls_back_only_owned_panel_drop(self):
        with TemporaryDirectory() as d:
            home=Path(d);h,r,before=self.fixture(home)
            with patch.multiple(m,DROP=home/"drop",RECEIPT=home/"receipt"), \
                 patch.object(m,"snapshot_panel",side_effect=[before,m.ReleaseStop("bad")]):
                with self.assertRaises(m.ReleaseStop):r.select()
                self.assertFalse(m.DROP.exists());self.assertFalse(m.RECEIPT.exists())
                actions=[c.args for c in h.cmd.call_args_list]
                self.assertEqual([a[1:] for a in actions if a[1] in ("start","stop")],
                                 [("stop",m.PANEL),("start",m.PANEL),("stop",m.PANEL),("start",m.PANEL)])
    def test_unknown_drop_never_removed(self):
        with TemporaryDirectory() as d:
            home=Path(d);h,r,before=self.fixture(home)
            with patch.multiple(m,DROP=home/"drop",RECEIPT=home/"receipt"):
                m.DROP.write_bytes(b"external override")
                with self.assertRaises(m.ReleaseStop):r.rollback()
                self.assertEqual(m.DROP.read_bytes(),b"external override")
                h.cmd.assert_not_called()
    def test_idle_rehearsal_must_precede_stop(self):
        with TemporaryDirectory() as d:
            home=Path(d);h,r,before=self.fixture(home)
            with patch.multiple(m,DROP=home/"drop",RECEIPT=home/"receipt"), \
                 patch.object(m,"snapshot_panel",side_effect=m.ReleaseStop("research_job_not_idle")):
                with self.assertRaises(m.ReleaseStop):r.select()
                h.cmd.assert_not_called()
                self.assertFalse(m.RECEIPT.exists())
    def test_recheck_research_immediately_before_stop(self):
        with TemporaryDirectory() as d:
            home=Path(d);h,r,before=self.fixture(home)
            self.idle.side_effect=m.ReleaseStop("research_job_not_idle")
            with patch.multiple(m,DROP=home/"drop",RECEIPT=home/"receipt"), \
                 patch.object(m,"snapshot_panel",return_value=before):
                with self.assertRaises(m.ReleaseStop):r.select()
                h.cmd.assert_not_called()
    def test_preserve_profile_archives_and_inventory(self):
        with TemporaryDirectory() as d:
            _,_,before=self.fixture(Path(d))
            m.compatible(before,{**before,"positions":246,"intents":252})
            for key,v in (("profile","b"*64),("archive",{}),("annual",[]),("positions",244),("intents",250)):
                with self.assertRaises(m.ReleaseStop):m.compatible(before,{**before,key:v})
    def test_only_existing_args_plus_readonly_funding_directory(self):
        self.assertEqual(m.NEW_ARGS[:-2],m.ARGS)
        self.assertEqual(m.NEW_ARGS[-2:],("--funding-evidence-directory",str(m.EVIDENCE)))
        self.assertNotIn("Listen",m.drop_bytes().decode())
        self.assertNotIn("ReadWritePaths",m.drop_bytes().decode())
