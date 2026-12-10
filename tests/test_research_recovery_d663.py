"""D663 synthetic research recovery, never access real history."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import patch
from scripts import create_research_recovery_d663 as b
from crypto_intelligence_agent.market_data import DataValidationError

@skipUnless(os.name=="posix" and os.geteuid()!=0,"private owner fixture")
class ResearchRecovery(TestCase):
    def setUp(self):
        self.temp=TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home=Path(self.temp.name)
        self.home.chmod(0o700)
        self.source=self.home/"source";self.source.mkdir(mode=0o700)
        self.dest=self.home/"backup";self.dest.mkdir(mode=0o700)
        old=os.umask(0o077);self.addCleanup(os.umask,old)
        self.file=self.source/"config.json";self.file.write_text('{"synthetic":true}')
        self.roots={"cross-benchmarks":self.source}
        reserve=patch.object(b,"RESERVE",0);reserve.start();self.addCleanup(reserve.stop)
    def test_create_verify_restore_and_tampering(self):
        point=b.make_point(self.roots,self.dest,budget_seconds=60)
        p=self.dest/point["point"]
        self.assertEqual(point["status"],"created_verified")
        self.assertEqual(b.verify(p)["files"],1)
        restored=self.home/"restored"
        b.restore_to_new(p,restored)
        self.assertEqual((restored/"cross-benchmarks/config.json").read_bytes(),self.file.read_bytes())
        self.assertTrue(self.file.exists())
        with self.assertRaises(DataValidationError):b.restore_to_new(p,restored)
        (p/"data/cross-benchmarks/config.json").write_text("tampered")
        with self.assertRaises(DataValidationError):b.verify(p)
    def test_symlink_hardlink_and_sidecar_rejected(self):
        for name,kind in (("alias.json","symlink"),("linked.json","hardlink"),("cache.sqlite-wal","file")):
            p=self.source/name
            if kind=="symlink":p.symlink_to(self.file)
            elif kind=="hardlink":os.link(self.file,p)
            else:p.write_bytes(b"x")
            with self.assertRaises(DataValidationError):b.make_point(self.roots,self.dest,budget_seconds=60)
            p.unlink()
        self.assertFalse(any(b.POINT.fullmatch(p.name) for p in self.dest.iterdir()))
    def test_mutation_during_copy_leaves_no_published_point(self):
        orig=b.copy_checked
        def change(src,sig,dest,check):
            result=orig(src,sig,dest,check)
            src.write_text("changed")
            return result
        with patch.object(b,"copy_checked",side_effect=change):
            with self.assertRaises(DataValidationError):b.make_point(self.roots,self.dest,budget_seconds=60)
        self.assertFalse(any(b.POINT.fullmatch(p.name) or p.name.startswith(".d663-stage-") for p in self.dest.iterdir()))
    def test_capacity_no_deletion(self):
        with patch.object(b,"MAX_POINTS",1):
            first=b.make_point(self.roots,self.dest,budget_seconds=60)
            with self.assertRaises(DataValidationError):b.make_point(self.roots,self.dest,budget_seconds=60)
        self.assertEqual(b.verify(self.dest/first["point"])["files"],1)
