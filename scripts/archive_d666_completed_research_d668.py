"""D668/D671: verify and archive completed research without dispatching work.

The default D666 archive remains byte-compatible. Explicit --study d669
adds the completed no-reinforcement control and verifies its retained
snapshots against the original frozen ledgers. Import is a catalogue
registration, not execution consent or permission to publish a panel.
"""
from __future__ import annotations

import argparse
from decimal import Decimal, localcontext
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig, canonical
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue, SCHEMA, MAX_DRAFTS, owner_bytes
from crypto_intelligence_agent.j3_cross_margin_d660 import ORDERS, require
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory, _owner_file
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_annual_lifecycle_d658 import read, publish, digest, raw
from scripts.run_j3_cross_benchmark_d660 import load_checkpoint, scenario_name, validate_stage, PLAN
from scripts.run_j3_long_history_d528 import owner_lock

BASE = Path("/home/cia-probe/agent")
SOURCE = BASE / "d666-candidate-6iqc3pgs/research-d666"
PROFILE = BASE / "d487-profile-20261123/strategy.json"
RUNTIME = "8c3ad959e468cd1538c844aecb9c0a96f5059645"
PANEL = Path("/opt/cia-paper-product/d667-panel-repo")
PANEL_PIN = "50d6e0166aebc632c1487b68318b8e1e579c27d6"
POLICY = "e798661dff9db91df399772fc27aff8ffb2f8ce5f188351ada0b47e1765087cb"
CONTRACTS = {
    "gross": ("e08de2fd4c23e4d92ac4bc12eb18ab7529d759e9b88e2c16363bd56b72994928",
              "7b162c41f2c0a53bd37aeead3ca5f5c5696c33e44811512dd8b002e2b1ce20c0",
              "75f041dba3c41474d683a935a85f0b60e1132c2ce1c03c732bd64b1d713b7320"),
    "net": ("6ae6554047d5f69db509335691f81504c9ffd34196a4d873bac2a8ecc6b53943",
            "ab68bda71536508fa367490e873cca9fd55ecd0375c774fcb43709d94455da2d",
            "4871f9bbf062a88a7962488203ca271a64ae7835c30daf974e93a9cf7ea97c63"),
}
# Immutable evidence identities, not configurable strategy defaults.
D669_CONTRACTS = {
    "gross": ("30ccaec94f06e556c180a7ef99ad20b8c8b5660eec116f7c56121b1ab78fc26f",
              "2a3f518759a9bb2bcafa6e0c4013c30fdf141ae163a4a7eae1dafe46e545935e",
              "f645075acd9cd5c77aa019318a4c808400fe7ecf869f69c8ad40283693c72ca2"),
    "net": ("456634e1b3852d9077833c0e96bd21c36424fbc64f54c5be29552abee8016374",
            "79ab730dcd360d1b17a81d664e0bfbe534c30c9c55437f29b86422a363db1241",
            "c9d02a7a9bc4cddc4d888b36243d54941dce0368cda80f795e395174d3cd578f"),
}
D669_PAIRS = {
    "gross": ("d669-gross-paired-source-proof-v2", "f8251e51e293ddeff2e9ea1bfccc3f520b00019a4fb539a116ec667eaf568fb7"),
    "net": ("d669-exact-paired-source-proof-v1", "6e8ecbe34ebcef54c564eb760fbc2d76bfa659dac8661b8f6a4c8d559b661858"),
}
D669_SNAPSHOTS = {
    "gross": {
        "c23885810620dc65fce31c8803daa2608a98a41533dd88ce6414a39d53d14c6c": "c12bd9b6fa2d2dabe1c82c53981928b63b976a374c99edaa1ad1130e36d38a9e",
        "05ca5e97778d20a63465f70e49e1a0e7693f75bb93cbbade1ffa8d3289e22b04": "09b5160b7ef83b84b3d8e79b24c41fb821d15135202ae9224a8bfe376a48c48c",
        "c77176c2cadf24c09653d864ebceccdaff860d0ec31c602cce515ef334916a68": "3b10ac1f627d5f2d53f8767ce0f055807e54649537b6400daf56efcd2ad8c359",
        "86600f79906426d0773f9151ce3635c6dc9ba96f2329af5712aa501084d8ccc6": "474e16d0a419ae793590b187b08354723408d6843e4f3febd65008504dcf1bac",
        "a874ded3dee7fdffdffeb8cb7aaf63bc8ad3959088beb621e0b0e4b9411a0920": "7175ec9673d7a18203584f5ed42e716d30304efc676d8f841bd0be6c340cbc9f",
        "4c43c3dd8b08156f03d86ced383d68f0a93eb16c61dc4ba8e954de7c6afca570": "3995c88febda28286e6ec49bd9f162fba4663520b1a7c6bf95f7ef5548179e67",
    },
    "net": {
        "801e17c28640f1ac7420de1aa9c49924b3bbd8eccce561c061314c3b5913ff6d": "9ca24a7b93cdcd814a1205c20ff08740a5900fa460722f13be2d8b9e8d4457cd",
        "7ece2b1c0626392d11d09c891594ca072b5ad5aa7dd523f3013d31807b0fd55c": "931d874db7d44f4759bed0308aaeb1326545c54ead56860363314d424ea82ca2",
        "03d436cc088a9cad2c5ec70980f48fb3ad0060550b00915d66b061eb6b88cf34": "7e11b3f19cfb67b9dab1f6c3e2e90923800e35b6aae4397df0a63d4637567960",
        "59316f4825ee4ed4814931903e04f07bd29abd0efa85b2bb857947b5a2f1bb35": "8f5ea548022e932f81aed9ab52372404571e5a15fe3b5e1e8a730255599e22d9",
        "0101264a19047aa4fd19cd5e6fa3231fd06882b7372ec35d4f5044ecad4a5acb": "acbeeaad28516c71c044bdeda357acadf32471de73b73654bd748a3c8a119449",
        "2375e91215d0c8c6814c42f18e8b8d877979a58f4b4188f6d4ac5f013e291bd1": "c6091d5766d6193aab481d21e23a8d4af63f9223761e4fcc5b83a6a49935acc6",
    },
}
RECEIPT = "d668-completed-research-import.json"
LIMIT = 2 * 1024**3
RESERVE = 2 * 1024**3
CK = re.compile(r"checkpoint-[0-9]{6}[.]json\Z")


def study_contracts(study):
    require(study in ("d666", "d669"), "explicit supported study required")
    return CONTRACTS if study == "d666" else D669_CONTRACTS


def study_workspace(study):
    study_contracts(study)
    return SOURCE if study == "d666" else SOURCE.parent / "research-d669"


def load_verified_summary(path, cfg, contract, ch, mh, strategy, stop, order):
    a, seq, prior, identity = load_checkpoint(
        path, cfg.terms, contract_sha=ch, stage_sha=mh, strategy=strategy,
        stop=stop, order=order, start=contract["start_ms"], end=contract["end_ms"])
    data, sh = read(path/"summary.json")
    ledger = a.report()
    report = {k:v for k,v in ledger.items() if k!="records"}
    expected = {"schema":"d660-cross-scenario-summary-v1", "identity":identity,
                "checkpoint_sha256":prior, "start_ms":contract["start_ms"],
                "entry_end_ms":contract["end_ms"], "followup_data_end_ms":contract["end_ms"],
                "summary":report, "full_entry_window_processed":a.status=="data_end",
                "all_positions_closed":not a.positions}
    require(seq>0 and a.status=="data_end" and a.next_at==contract["end_ms"]
            and digest(expected)==sh and report["orders_sent"] is False
            and report["capital_mode"]=="nonbinding_research", "completed original ledger required")
    return sh, seq, data, ledger


def verify_summary(path, cfg, contract, ch, mh, strategy, stop, order):
    sh, seq, _, _ = load_verified_summary(path,cfg,contract,ch,mh,strategy,stop,order)
    return sh, seq


def verify_d669_snapshot(root, mode, c, ch, m, mh, sh, seq, data, ledger):
    """Read retained evidence; never recreate a missing or mismatching snapshot."""
    require(sh in D669_SNAPSHOTS[mode], "unknown completed D669 summary")
    folder = "verified-gross-result-snapshots" if mode == "gross" else "verified-result-snapshots"
    dest = _private_directory(root.parent / folder)
    saved, h = read(dest / (sh + ".json"))
    schema = "d669-gross-verified-result-snapshot-v1" if mode == "gross" else "d669-verified-result-snapshot-v1"
    require(h == D669_SNAPSHOTS[mode][sh] and saved["schema"] == schema
            and saved["summary_sha256"] == sh and digest(saved["summary"]) == digest(data) == sh
            and saved["contract_sha256"] == ch and digest(saved["contract"]) == digest(c) == ch
            and saved["manifest_sha256"] == mh and digest(saved["manifest"]) == digest(m) == mh
            and saved["checkpoint_count"] == seq
            and saved["checkpoint_sha256"] == data["checkpoint_sha256"]
            and saved["paired_source_sha256"] == D669_PAIRS[mode][1]
            and digest(saved["records"]) == digest(ledger["records"])
            and saved["orders_sent"] is False, "retained D669 evidence differs from originals")
    return h


def inspect(root, mode, *, full=False, on_verified=None, study="d666"):
    root = _private_directory(root)
    contracts = study_contracts(study)
    require(mode in contracts, "supported research cost mode")
    config_hash, contract_hash, manifest_hash = contracts[mode]
    raw = owner_bytes(root/"config.json",131072)
    policy = owner_bytes(root/"policy.json",8192)
    require(sha256(raw).hexdigest()==config_hash and sha256(policy).hexdigest()==POLICY,
            "frozen source configuration")
    cfg = BenchmarkConfig.parse(raw)
    c,ch = read(root/"contract.json");m,mh = read(root/"observations.json")
    frozen = snapshot(root/"policy.json")
    _,labels,_ = cfg.policies(read_owner_paper_policy(root/"policy.json"))
    require(ch==contract_hash and mh==manifest_hash and c["code_sha"]==RUNTIME
            and c["plan"]==PLAN and c["config"]==cfg.document and c["labels"]==labels
            and c["profile_revision"]==POLICY==frozen["revision"]
            and c["research_profile"]==frozen["research"] and c["orders_sent"] is False
            and m["contract_sha256"]==ch and set(m["symbols"])==set(c["members"])
            and len(m["symbols"])==49 and cfg.describe()["scenario_count"]==6
            and cfg.terms.capital_nonbinding and cfg.terms.costs.enabled==(mode=="net"),
            "frozen annual contract or observations changed")
    if study == "d669":
        require(cfg.document["recovery"] is None, "D669 is the no-reinforcement control")
    files = [Path(x) for x in ("config.json","policy.json","contract.json","observations.json")]
    summaries = {}
    retained = {}
    scenarios = _private_directory(root/"scenarios")
    allowed = {scenario_name(n,s,o) for n in cfg.strategies for s in cfg.stops for o in ORDERS}
    require({x.name for x in scenarios.iterdir()}<=allowed,"unexpected scenario")
    for n in cfg.strategies:
        for stop in cfg.stops:
            for order in ORDERS:
                name = scenario_name(n,stop,order);p=scenarios/name
                if not (p/"summary.json").is_file():continue
                _private_directory(p)
                sh,seq,data,ledger=load_verified_summary(p,cfg,c,ch,mh,n,stop,order)
                summaries[name]=sh
                expected={"summary.json",*(f"checkpoint-{i:06d}.json" for i in range(1,seq+1))}
                require({x.name for x in p.iterdir()}==expected,"unexpected completed scenario file")
                files.extend(Path("scenarios")/name/x for x in sorted(expected))
                if study == "d669":
                    retained[sh] = verify_d669_snapshot(root,mode,c,ch,m,mh,sh,seq,data,ledger)
                if on_verified is not None:
                    on_verified(c,ch,m,mh,sh,seq,data,ledger)
    if full:
        require(set(summaries)==allowed,"all six scenarios must be complete")
        pair,ph=read(root/"paired-source-proof.json")
        schema = "d666-paired-source-proof-v1" if study == "d666" else D669_PAIRS[mode][0]
        require(pair["schema"]==schema and pair["contract_sha256"]==ch
                and pair["manifest_sha256"]==mh and pair["code_sha"]==RUNTIME
                and pair["orders_sent"] is False,"paired source proof required")
        if study == "d669":
            require(ph == D669_PAIRS[mode][1] and retained == D669_SNAPSHOTS[mode],
                    "complete pinned D669 proof and snapshot set required")
        files.append(Path("paired-source-proof.json"))
        ob=_private_directory(root/"observations")
        require({x.name for x in ob.iterdir()}=={s+".sqlite" for s in c["members"]},
                "observation inventory")
        for sym,meta in m["symbols"].items():
            name=Path("observations")/(sym+".sqlite")
            require(validate_stage(root/name,ch,sym)==meta,"observation bytes differ")
            files.append(name)
    job="d660-"+digest({"config_sha256":config_hash,"policy_revision":POLICY})[:32]
    request={"schema":SCHEMA,"id":job,"config_sha256":config_hash,"policy_revision":POLICY,
             "research_profile":c["research_profile"],"labels":c["labels"],
             "orders_sent":False,"profile_modified":False}
    meta = {"mode":mode,"job":job,"contract_sha256":ch,"manifest_sha256":mh,
            "summaries":summaries,"expected":6}
    if study == "d669":
        meta.update(study=study,retained_snapshots=retained,paired_source_sha256=D669_PAIRS[mode][1])
    return meta, request, files


def verify_snapshot_runtime():
    """Keep ledger reconstruction bound to the original research engine."""
    repo = (SOURCE.parent / "repo").resolve(strict=True)
    require(Path(load_checkpoint.__code__.co_filename).resolve(strict=True) ==
            repo / "scripts/run_j3_cross_benchmark_d660.py", "frozen ledger loader required")
    require(subprocess.check_output(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],
                text=True,timeout=10).strip()==RUNTIME and
            not subprocess.check_output(["/usr/bin/git","-C",str(repo),"status","--porcelain"],
                text=True,timeout=10).strip(), "immutable D666 runtime required")


def direction_summary(ledger):
    """Decompose the *same* simulated ledger; never rerank by closed-only PnL."""
    records = ledger["records"]
    require(all(r["side"] in ("LONG","SHORT") and type(r["closed"]) is bool
                for r in records), "explicit record direction and closure")
    with localcontext() as ctx:
        ctx.prec = 50
        result = {}
        for side in ("LONG","SHORT"):
            rows = [r for r in records if r["side"]==side]
            realized = sum((Decimal(r["realized_net_quote"]) for r in rows),Decimal(0))
            unrealized = sum((Decimal(r["unrealized_gross_quote"]) for r in rows),Decimal(0))
            result[side] = {"closed":sum(r["closed"] for r in rows),
                            "open":sum(not r["closed"] for r in rows),
                            "marked":realized+unrealized}
        require(sum(x["closed"] for x in result.values())==ledger["closed"] and
                sum(x["open"] for x in result.values())==ledger["open"] and
                sum((x["marked"] for x in result.values()),Decimal(0))==
                Decimal(ledger["marked_net_pnl_quote"]), "direction/total conservation")
    return result


def retain_snapshot(dest, mode, c, ch, m, mh, sh, seq, data, ledger):
    """Reuse the exact v1 snapshots already stored by the project owner.

    Independent atomic write for each completed scenario, no overwrite, no
    catalogue request or consent. An existing snapshot must match byte-level
    content identity through the existing envelope reader and canonical digest.
    """
    require(digest(c)==ch and digest(m)==mh and digest(data)==sh and
            data["identity"]["contract_sha256"]==ch and
            data["identity"]["stage_sha256"]==mh and
            seq>0 and data["full_entry_window_processed"] is True and
            ledger["orders_sent"] is False, "verified terminal snapshot required")
    payload = {"schema":"d666-verified-result-snapshot-v1","summary_sha256":sh,
               "summary":data,"contract":c,"contract_sha256":ch,"manifest":m,
               "manifest_sha256":mh,"checkpoint_count":seq,
               "checkpoint_sha256":data["checkpoint_sha256"],
               "records":ledger["records"],"orders_sent":False}
    dest = _private_directory(dest)
    target = dest/(sh+".json")
    receipt = digest(payload)
    new = not (target.exists() or target.is_symlink())
    directions = direction_summary(ledger)
    if new:
        size = len(raw({"payload":payload,"sha256":receipt}))
        require(size<=64*1024**2 and shutil.disk_usage(dest).free>=size+RESERVE,
                "snapshot size or free space")
        require(publish(target,payload)==receipt,"snapshot publication mismatch")
    saved, reread = read(target)
    require(reread==receipt and digest(saved)==receipt,"existing snapshot differs")
    i = data["identity"]
    keys = ("closed","wins","losses","open","recovery_reinforced","closed_net_quote",
            "realized_net_pnl_quote","unrealized_quote","marked_net_pnl_quote",
            "fees_quote","slippage_quote","funding_quote","total_allocated_entry_margin_quote",
            "modeled_mark_drawdown_quote","max_gross_exposure_quote")
    return {"mode":mode,"strategy":i["strategy"],"order":i["order"],
            "summary_sha256":sh,"snapshot_sha256":receipt,"records":len(ledger["records"]),
            "bytes":target.stat().st_size,"new":new,"direction":directions,
            **{k:ledger[k] for k in keys}}


def retain_results(work, dest, mode):
    """Snapshot only fully reconciled results, even if the matrix is unfinished."""
    work = _private_directory(work)
    dest = _private_directory(dest)
    rows = []
    with owner_lock(work), owner_lock(dest):
        src = _private_directory(work/("d660-d666-"+mode))
        with owner_lock(src):
            meta,_,_ = inspect(src,mode,on_verified=lambda *args:
                              rows.append(retain_snapshot(dest,mode,*args)))
    require(len(rows)==len(meta["summaries"]),"snapshot count mismatch")
    return rows


def fingerprint(path):
    fd=_owner_file(_private_directory(path.parent),path.name)
    with os.fdopen(fd,"rb") as f:
        h=sha256()
        for block in iter(lambda:f.read(1048576),b""):h.update(block)
        return {"bytes":f.tell(),"sha256":h.hexdigest()}


def copy_verified(src,dst,expected):
    fd=_owner_file(_private_directory(src.parent),src.name)
    dst.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    _private_directory(dst.parent)
    with os.fdopen(fd,"rb") as incoming, os.fdopen(os.open(dst,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),"wb") as out:
        shutil.copyfileobj(incoming,out,length=1048576)
        out.flush();os.fsync(out.fileno())
    require(fingerprint(dst)==expected and fingerprint(src)==expected,"archive copy differs")


def no_execution_request(dest):
    require(not any((dest/name).exists() or (dest/name).is_symlink()
                    for name in ("run-request.json", "dispatch")),
            "archive cannot adopt execution consent or dispatch")


def publish_archive(q,src,meta,request,files):
    root=q._root()
    require(root is not None,"existing benchmark catalogue required")
    dest=root/meta["job"]
    inventory={p.as_posix():fingerprint(src/p) for p in files}
    total=sum(x["bytes"] for x in inventory.values())
    require(0<total<=LIMIT,"bounded archive size")
    receipt={"schema":"d668-completed-research-import-v1","original_code_sha":RUNTIME,
             "source_workspace":str(src),"contract_sha256":meta["contract_sha256"],
             "manifest_sha256":meta["manifest_sha256"],"summaries":meta["summaries"],
             "inventory":inventory,"request_sha256":digest(request),
             "execution_requested":False,"orders_sent":False,"profile_modified":False}
    if meta.get("study") == "d669":
        receipt.update(study="d669",retained_snapshots=meta["retained_snapshots"],
                       paired_source_sha256=meta["paired_source_sha256"])
    if dest.exists() or dest.is_symlink():
        _private_directory(dest)
        no_execution_request(dest)
        r,h=read(dest/RECEIPT)
        require(r==receipt and read(dest/"request.json")[0]==request
                and all(fingerprint(dest/p)==x for p,x in inventory.items())
                and q.status(meta["job"])["completed"]==6
                and q.status(meta["job"])["run_request_sha256"] is None,"existing archive differs")
        return h
    require(len(q._paths())<MAX_DRAFTS and shutil.disk_usage(root).free>=total+RESERVE,
            "archive capacity or free space")
    stage=Path(tempfile.mkdtemp(prefix=".d668-import-",dir=root))
    try:
        for p,x in inventory.items():copy_verified(src/Path(p),stage/Path(p),x)
        publish(stage/"request.json",request)
        h=publish(stage/RECEIPT,receipt)
        shadow=stage.parent/(".d668-view-"+stage.name.removeprefix(".d668-import-"))
        shadow.mkdir(mode=0o700)
        try:
            viewroot=shadow/"cross-benchmarks-d660";viewroot.mkdir(mode=0o700)
            view=viewroot/meta["job"];os.rename(stage,view)
            try:
                viewq=CrossBenchmarkQueue(shadow/"strategy.json")
                result=viewq.status(meta["job"])
                require(result["status"]=="finished_scenarios" and result["completed"]==6
                        and result["run_request_sha256"] is None
                        and {scenario_name(row["strategy"],row["stop_bps"],row["order"]):row["summary_sha256"]
                             for row in result["rows"]}==meta["summaries"],"catalogue projection mismatch")
                no_execution_request(view)
            finally:os.rename(view,stage)
        finally:shutil.rmtree(shadow)
        require(not dest.exists() and not dest.is_symlink(),"archive collision")
        os.rename(stage,dest)
        fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(fd)
        finally:os.close(fd)
        return h
    finally:
        if stage.exists():shutil.rmtree(stage)


def installed_panel():
    def show(field):
        return subprocess.check_output(["/usr/bin/systemctl","show","-p",field,"--value",
                         "cia-paper-config-d498.service"],text=True,timeout=5).strip()
    require(show("WorkingDirectory")==str(PANEL) and show("ActiveState")=="active"
            and show("NeedDaemonReload")=="no","D667 panel must be selected and active")
    code=subprocess.check_output(["/usr/bin/git","-c","safe.directory="+str(PANEL),
                        "-C",str(PANEL),"rev-parse","HEAD"],text=True,timeout=10).strip()
    require(code==PANEL_PIN,"unreviewed panel runtime")
    require(Path("/proc") .joinpath(show("MainPID"),"cwd").resolve(strict=True)==PANEL,
            "panel runtime differs from selected pin")


def import_completed(q, work, *, study="d666"):
    """Preflight both batteries before copying. Each archive remains atomic.

    Only the CLI supplies production consent/runtime/panel gates. Tests may
    call this helper with synthetic private sources and a temporary catalogue.
    """
    contracts = study_contracts(study)
    work = _private_directory(work)
    root=q._root();require(root is not None,"existing catalogue")
    before=sha256(owner_bytes(q.policy,8192)).hexdigest()
    with ExitStack() as stack:
        if study == "d669":
            stack.enter_context(owner_lock(_private_directory(SOURCE)))
        stack.enter_context(owner_lock(work))
        stack.enter_context(owner_lock(root))
        reports=[]
        for mode in contracts:
            src=_private_directory(work/("d660-"+study+"-"+mode))
            stack.enter_context(owner_lock(src))
            reports.append((src,*inspect(src,mode,full=True,study=study)))
        results=[]
        for src,meta,request,files in reports:
            require(sha256(owner_bytes(q.policy,8192)).hexdigest()==before,"profile changed")
            receipt=publish_archive(q,src,meta,request,files)
            results.append({**meta,"import_receipt_sha256":receipt,
                            "execution_requested":False,"orders_sent":False})
        require(sha256(owner_bytes(q.policy,8192)).hexdigest()==before,"profile changed")
    return results


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("verify","import","snapshot"))
    p.add_argument("--study",choices=("d666","d669"),default="d666")
    p.add_argument("--mode",choices=("net","gross"))
    p.add_argument("--confirm-incremental-result-snapshot",action="store_true")
    p.add_argument("--confirm-completed-research-archive",action="store_true")
    a=p.parse_args(argv)
    require(os.name=="posix" and os.getuid()==os.geteuid()!=0,"owner only")
    require(a.action=="snapshot" or (a.mode is None and not a.confirm_incremental_result_snapshot),
            "snapshot options only for snapshot")
    require(a.study=="d666" or a.action!="snapshot", "D669 snapshots are retained evidence, not recreated here")
    if a.action=="import":
        require(a.confirm_completed_research_archive,"explicit archival confirmation")
        installed_panel()
        verify_snapshot_runtime()
    elif a.study=="d669":
        verify_snapshot_runtime()
    os.umask(0o077)
    work=_private_directory(study_workspace(a.study))
    if a.action=="snapshot":
        require(a.confirm_incremental_result_snapshot and a.mode is not None,
                "explicit incremental retention and mode required")
        verify_snapshot_runtime()
        dest=work.parent/"d666-verified-result-snapshots"
        dest.mkdir(mode=0o700,exist_ok=True)
        rows=retain_results(work,dest,a.mode)
        for row in rows:
            print(json.dumps(row,default=str,sort_keys=True),flush=True)
        print("D666_VERIFIED_RESULT_SNAPSHOTS_OK",a.mode,len(rows),"/6",flush=True)
        return 0
    if a.action=="verify":
        with ExitStack() as stack:
            if a.study=="d669":
                stack.enter_context(owner_lock(_private_directory(SOURCE)))
                stack.enter_context(owner_lock(work))
            for mode in study_contracts(a.study):
                src=work/("d660-"+a.study+"-"+mode)
                if a.study=="d669":stack.enter_context(owner_lock(_private_directory(src)))
                result,_,_=inspect(src,mode,full=a.study=="d669",study=a.study)
                print(json.dumps(result,sort_keys=True),flush=True)
        return 0
    for result in import_completed(CrossBenchmarkQueue(PROFILE),work,study=a.study):
        print(json.dumps(result,sort_keys=True),flush=True)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
