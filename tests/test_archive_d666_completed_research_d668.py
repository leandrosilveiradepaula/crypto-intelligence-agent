"""Synthetic archive fixtures: no services, real-market reads or dispatch."""
import json
import os
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase,skipUnless
from unittest.mock import Mock,patch

from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig,canonical
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue
from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from scripts import archive_d666_completed_research_d668 as archive
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_annual_lifecycle_d658 import publish,read,digest
from scripts.run_j3_cross_benchmark_d660 import run_scenario,write_observations,scenario_name
from scripts.run_j3_cross_benchmark_worker_d661 import run_next
from test_j3_cross_margin_d660 import T,A,bar,signal,FIVE_MS

ROOT=Path(__file__).resolve().parents[1]

class Guard(TestCase):
    def test_explicit_import_required_before_installation_check(self):
        with patch.object(archive.os,"name","posix"),patch.object(archive.os,"getuid",return_value=1001,create=True),patch.object(archive.os,"geteuid",return_value=1001,create=True),patch.object(archive,"_private_directory",side_effect=lambda p:p),patch.object(archive.os,"umask"),patch.object(archive,"installed_panel") as gate:
            with self.assertRaises(DataValidationError):archive.main(["import"])
            gate.assert_not_called()

class Source:
    def signals(self,strategy):return {T:[signal(A)]}
    def bars(self,at,symbols):
        return {A:bar(at,hi="111",cl="110") if at>T else bar(at)} if A in symbols else {}


@skipUnless(os.name=="posix" and hasattr(os,"geteuid") and os.geteuid()!=0,"private owner fixture")
class Archive(TestCase):
    def fixture(self,base):
        source=base/"source";source.mkdir(mode=0o700)
        policy=base/"strategy.json"
        policy.write_bytes((ROOT/"docs/examples/d453_public_paper_policy.example.json").read_bytes())
        policy.chmod(0o600)
        (source/"policy.json").write_bytes(policy.read_bytes());(source/"policy.json").chmod(0o600)
        doc=json.loads((ROOT/"docs/examples/d660_cross_benchmark.json").read_bytes())
        doc.update(bankroll_quote=None,stops_price_pct=[None],
                   recovery={"multiplier":"3","post_stop_price_pct":None,"exit_mode":"normal_partials"},
                   strategies=["breakout","minha_combinacao","other"])
        row=doc["indicator_matrix"]["profiles"][0]
        doc["indicator_matrix"]["profiles"].append({**row,"name":"other","label":"Other","sma":[10,30]})
        raw=canonical(doc);(source/"config.json").write_bytes(raw);(source/"config.json").chmod(0o600)
        cfg=BenchmarkConfig.parse(raw)
        _,labels,_=cfg.policies(read_owner_paper_policy(source/"policy.json"))
        rev=snapshot(source/"policy.json")
        members=[A]+[f"T{i}USDT" for i in range(48)]
        c={"config":doc,"code_sha":archive.RUNTIME,"plan":archive.PLAN,"labels":labels,
           "profile_revision":rev["revision"],"research_profile":rev["research"],"orders_sent":False,
           "start_ms":T,"end_ms":T+2*FIVE_MS,"members":members}
        ch=publish(source/"contract.json",c)
        ob=source/"observations";ob.mkdir(mode=0o700)
        m={s:write_observations(ob/(s+".sqlite"),{"contract_sha256":ch,"symbol":s},
                              [bar(T),bar(T+FIVE_MS)],[]) for s in members}
        mh=publish(source/"observations.json",{"contract_sha256":ch,"symbols":m})
        publish(source/"paired-source-proof.json",{"schema":"d666-paired-source-proof-v1",
                "contract_sha256":ch,"manifest_sha256":mh,"code_sha":archive.RUNTIME,"orders_sent":False})
        paths=source/"scenarios";paths.mkdir(mode=0o700)
        for n in cfg.strategies:
            for o in archive.ORDERS:
                p=paths/scenario_name(n,None,o);p.mkdir(mode=0o700)
                run_scenario(p,Source(),cfg.terms,contract_sha=ch,stage_sha=mh,
                    strategy=n,stop=None,order=o,start=T,end=T+2*FIVE_MS,deadline=10,clock=lambda:0)
        q=CrossBenchmarkQueue(policy);q._root(create=True)
        return source,q,(sha256(raw).hexdigest(),ch,mh),rev["revision"]

    def test_verify_copy_projection_and_idempotence_without_run_consent(self):
        old=os.umask(0o077)
        try:
            with TemporaryDirectory() as tmp:
                source,q,pins,rev=self.fixture(Path(tmp))
                before=q.policy.read_bytes()
                with patch.dict(archive.CONTRACTS,{"gross":pins}),patch.object(archive,"POLICY",rev),patch.object(archive,"RESERVE",0):
                    meta,request,files=archive.inspect(source,"gross",full=True)
                    self.assertEqual(len(meta["summaries"]),6)
                    h=archive.publish_archive(q,source,meta,request,files)
                    self.assertEqual(archive.publish_archive(q,source,meta,request,files),h)
                    result=q.status(meta["job"])
                    self.assertEqual(result["status"],"finished_scenarios")
                    self.assertEqual(result["completed"],6)
                    self.assertIsNone(result["run_request_sha256"])
                    self.assertFalse((q.root/meta["job"]/"run-request.json").exists())
                    runner=Mock();self.assertEqual(run_next(q,source,180,runner=runner)["status"],"no_requested_work")
                    runner.assert_not_called()
                    self.assertEqual(before,q.policy.read_bytes())
                    self.assertEqual(len(q.list()["drafts"]),1)
                    self.assertTrue(source.exists())
                    # A mismatched existing destination must never be overwritten.
                    target=q.root/meta["job"]/"config.json"
                    target.write_bytes(b"tampered")
                    with self.assertRaises(DataValidationError):archive.publish_archive(q,source,meta,request,files)
                    self.assertEqual(target.read_bytes(),b"tampered")
        finally:os.umask(old)

    def test_incomplete_or_tampered_source_cannot_be_imported(self):
        old=os.umask(0o077)
        try:
            with TemporaryDirectory() as tmp:
                source,q,pins,rev=self.fixture(Path(tmp))
                with patch.dict(archive.CONTRACTS,{"gross":pins}),patch.object(archive,"POLICY",rev):
                    summary=source/"scenarios"/scenario_name("breakout",None,"adverse_first")/"summary.json"
                    data,h=read(summary);summary.unlink()
                    self.assertEqual(len(archive.inspect(source,"gross")[0]["summaries"]),5)
                    with self.assertRaises(DataValidationError):archive.inspect(source,"gross",full=True)
                    self.assertEqual(q.list()["drafts"],[])
                    data["summary"]["closed_net_quote"]="9999"
                    publish(summary,data)
                    with self.assertRaises(DataValidationError):archive.inspect(source,"gross")
                    self.assertEqual(q.list()["drafts"],[])
        finally:os.umask(old)


    def test_incremental_snapshots_before_matrix_completion_and_no_overwrite(self):
        old=os.umask(0o077)
        try:
            with TemporaryDirectory() as tmp:
                base=Path(tmp);source,q,pins,rev=self.fixture(base)
                work=base/"research-d666";work.mkdir(mode=0o700)
                root=work/"d660-d666-gross";source.rename(root)
                dest=base/"snapshots";dest.mkdir(mode=0o700)
                missing=root/"scenarios"/scenario_name("breakout",None,"adverse_first")/"summary.json"
                missing.unlink()
                with patch.dict(archive.CONTRACTS,{"gross":pins}),patch.object(archive,"POLICY",rev),patch.object(archive,"RESERVE",0):
                    rows=archive.retain_results(work,dest,"gross")
                    self.assertEqual(len(rows),5)
                    self.assertTrue(all(r["new"] for r in rows))
                    self.assertEqual(q.list()["drafts"],[])
                    self.assertFalse(missing.exists())
                    first=rows[0]
                    path=dest/(first["summary_sha256"]+".json")
                    body,h=read(path)
                    self.assertEqual(h,first["snapshot_sha256"])
                    self.assertEqual(body["schema"],"d666-verified-result-snapshot-v1")
                    self.assertEqual(body["summary_sha256"],digest(body["summary"]))
                    self.assertEqual(len(body["records"]),first["records"])
                    self.assertEqual(first["direction"]["LONG"]["closed"],first["closed"])
                    self.assertEqual(first["direction"]["SHORT"]["closed"],0)
                    before=path.read_bytes()
                    again=archive.retain_results(work,dest,"gross")
                    self.assertTrue(all(not r["new"] for r in again))
                    self.assertEqual([r["snapshot_sha256"] for r in rows],
                                     [r["snapshot_sha256"] for r in again])
                    self.assertEqual(before,path.read_bytes())
                    path.write_bytes(b"tampered")
                    with self.assertRaises((DataValidationError,ValueError)):
                        archive.retain_results(work,dest,"gross")
                    self.assertEqual(path.read_bytes(),b"tampered")
                    self.assertEqual(q.list()["drafts"],[])
        finally:os.umask(old)
