"""D655: durable file selection and actual SQLite recovery without live writes."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import patch
from types import SimpleNamespace
import os
import sqlite3

from scripts import create_paper_recovery_d655 as recovery
from crypto_intelligence_agent.market_data import DataValidationError


@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,
            "owner-only Linux recovery")
class RecoveryTests(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home=Path(tmp.name)
        self.home.chmod(0o700)
        self.old_umask=os.umask(0o077)
        self.addCleanup(os.umask,self.old_umask)

    def directory(self,name):
        p=self.home/name;p.mkdir(mode=0o700);return p

    def test_database_copy_matches_committed_wal_and_never_changes_original(self):
        source=self.directory("source")
        path=source/"paper-orders.sqlite"
        target=self.home/"copy.sqlite"
        with closing(sqlite3.connect(path)) as live:
            live.execute("PRAGMA journal_mode=WAL")
            live.execute("CREATE TABLE facts(n INTEGER PRIMARY KEY,v TEXT)")
            live.execute("INSERT INTO facts VALUES(1,'retained')")
            live.commit()
            d=recovery.database_copy(source,path.name,1000000,lambda:None,target)
            self.assertEqual(d,recovery.database_copy(source,path.name,1000000,lambda:None))
            with closing(sqlite3.connect(target.as_uri()+"?mode=ro",uri=True)) as restored:
                self.assertEqual(restored.execute("SELECT * FROM facts").fetchall(),[(1,"retained")])
            live.execute("INSERT INTO facts VALUES(2,'new')");live.commit()
            self.assertNotEqual(d,recovery.database_copy(source,path.name,1000000,lambda:None))
            self.assertEqual(live.execute("SELECT count(*) FROM facts").fetchone()[0],2)
        with self.assertRaises(DataValidationError):
            recovery.database_copy(source,path.name,1000000,lambda:None,target)

    def test_inventory_retains_routes_runner_and_closed_archive_not_status_or_wal(self):
        paper=self.directory("paper");evidence=self.directory("funding");state=self.directory("state")
        names=("paper-orders.sqlite","paper-positions.sqlite","paper-routes.json",
               "runner-d566-test.sqlite","runner-d566-test.sqlite-wal",
               "paper-closed-route-"+"b"*64+".json","paper-entry-plan-"+"a"*32+".json",
               "d586-funding-lease-"+"c"*64+".json","paper-operator-state-d453.json")
        for n in names:(paper/n).write_bytes(b"{}")
        (evidence/("d621-plan-"+"d"*64+".json")).write_bytes(b"{}")
        (evidence/".paper-ws-operator.lock").touch()
        with patch.object(recovery.roll,"base_plans",return_value=("d"*64,)),patch.object(recovery.roll,"state_name",return_value="d640-rolling-"+ "e"*64+".json"):
            items=recovery.inventory(paper,evidence,state,{})
            self.assertIn("paper/paper-routes.json",items)
            self.assertTrue(items["paper/runner-d566-test.sqlite"][3])
            self.assertIn("paper/paper-closed-route-"+"b"*64+".json",items)
            self.assertNotIn("paper/runner-d566-test.sqlite-wal",items)
            self.assertNotIn("paper/paper-operator-state-d453.json",items)
            self.assertNotIn("funding/.paper-ws-operator.lock",items)
            (paper/"unknown-ledger.sqlite").write_bytes(b"{}")
            with self.assertRaises(DataValidationError):
                recovery.inventory(paper,evidence,state,{})

    def test_refuses_links_and_insufficient_capacity(self):
        p=self.directory("data")
        (p/"db.sqlite").symlink_to(self.home/"missing.sqlite")
        with self.assertRaises((OSError,DataValidationError)):
            recovery.database_copy(p,"db.sqlite",100000,lambda:None)
        dst=self.directory("backups")
        profile=self.directory("profile")
        (profile/"paper_live").mkdir(mode=0o700)
        evidence=self.directory("evidence")
        state=self.directory("state")
        for i in range(recovery.MAX_POINTS):
            (dst/("recovery-20261210T000000Z-"+f"{i:08d}")).mkdir()
        with self.assertRaises(DataValidationError):
            recovery.create_snapshot(profile_home=profile,evidence_home=evidence,state_home=state,
                                     destination=dst)
        self.assertEqual(len(list(dst.iterdir())),recovery.MAX_POINTS)

    def test_closed_manifest_rows_do_not_count_as_held(self):
        from types import SimpleNamespace
        from decimal import Decimal
        stage=self.directory("stage")
        paper=stage/"paper";paper.mkdir(mode=0o700)
        (paper/"paper-routes.json").write_bytes(b"{}")
        traces=(SimpleNamespace(position_id="closed",symbol="BTCUSDT",remaining=Decimal(0)),
                SimpleNamespace(position_id="held",symbol="ETHUSDT",remaining=Decimal(1)))
        router=SimpleNamespace(monitored_position_ids=("closed","held"),
                               monitored_symbols=frozenset({"ETHUSDT"}))
        with patch.object(recovery,"read_traces",return_value=(traces,"revision")),patch.object(recovery,"inspect_observed_open_recovery",return_value=((None,"paper_position_routed_for_continuous_held_monitor"),)),patch.object(recovery,"load_private_paper_routes",return_value=router),patch.object(recovery.roll,"plan_chain",return_value=("plan",)),patch.object(recovery,"intent_inventory",return_value=(2,0,"digest")),patch.object(recovery,"read_entry_control",return_value={}),patch.object(recovery,"read_owner_paper_policy",return_value={}):
            result=recovery.validate_copy(stage,{},("plan",),lambda:None)
            self.assertEqual(result["held"],1)
            router.monitored_symbols=frozenset({"BTCUSDT","ETHUSDT"})
            with self.assertRaises(DataValidationError):
                recovery.validate_copy(stage,{},("plan",),lambda:None)

    def test_interrupted_private_stage_does_not_block_next_attempt(self):
        dst=self.directory("backups")
        stage=dst/".d655-stage-abcdefgh";stage.mkdir(mode=0o700)
        (stage/"partial").write_bytes(b"retained")
        profile=self.directory("profile");(profile/"paper_live").mkdir(mode=0o700)
        evidence=self.directory("funding");state=self.directory("state")
        with patch.object(recovery.shutil,"disk_usage",return_value=type("Usage",(),{"free":recovery.MIN_FREE_BYTES+recovery.MAX_BYTES})()),patch.object(recovery.sup,"_root_bytes",side_effect=RuntimeError("activation reached")):
            with self.assertRaisesRegex(RuntimeError,"activation reached"):
                recovery.create_snapshot(profile_home=profile,evidence_home=evidence,state_home=state,destination=dst)
        self.assertEqual((stage/"partial").read_bytes(),b"retained")
        stage.chmod(0o755)
        with self.assertRaises((DataValidationError,OSError)):
            recovery.create_snapshot(profile_home=profile,evidence_home=evidence,state_home=state,destination=dst)

    def test_only_reviewed_runtime_pairs_can_be_backed_up(self):
        self.assertEqual(recovery.RUNTIME_PAIRS[recovery.MOTOR_PIN][0],recovery.PANEL_PIN)
        self.assertEqual(recovery.RUNTIME_PAIRS[recovery.SUCCESSOR_MOTOR][0],recovery.SUCCESSOR_PANEL)
        with self.assertRaises(DataValidationError):
            recovery.runtime_pair({"motor_commit":"f"*40})

    def test_mark_successor_requires_exact_motor_panel_and_live_interlock(self):
        from scripts import run_j3_local_supervisor_d558 as supervisor
        base=Path('/opt/cia-paper-product')
        def command(*args):
            prop,unit=args[-2:]
            if prop=='WorkingDirectory':
                return str(base/(recovery.RETURN_PANEL_NAME
                    if unit=='cia-paper-config-d498.service' else recovery.MARK_MOTOR_NAME))
            if prop=='ExecStart': return 'fixture'
            raise AssertionError((prop,unit))
        with patch.object(supervisor,'command',side_effect=command), \
             patch.object(recovery.sup,'verify_installed_interlock',return_value=True), \
             patch.object(recovery.sup,'observed_motor_runtime',return_value=True), \
             patch.object(recovery.subprocess,'run',return_value=SimpleNamespace(stdout=recovery.RETURN_PANEL+'\n')):
            self.assertEqual(recovery.runtime_pair({'motor_commit':recovery.MARK_MOTOR}),
                             (recovery.MARK_MOTOR,recovery.RETURN_PANEL))
            with patch.object(recovery.sup,'verify_installed_interlock',return_value=False):
                with self.assertRaises(DataValidationError):
                    recovery.runtime_pair({'motor_commit':recovery.MARK_MOTOR})
            with patch.object(recovery.subprocess,'run',return_value=SimpleNamespace(stdout='0'*40+'\n')):
                with self.assertRaises(DataValidationError):
                    recovery.runtime_pair({'motor_commit':recovery.MARK_MOTOR})
            def wrong_motor(*args):
                return str(base/'d663-motor-repo') if args[-1]==recovery.sup.PAPER_SERVICE else command(*args)
            with patch.object(supervisor,'command',side_effect=wrong_motor):
                with self.assertRaises(DataValidationError):
                    recovery.runtime_pair({'motor_commit':recovery.MARK_MOTOR})
