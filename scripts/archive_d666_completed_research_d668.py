"""D668: verify and archive completed D666 research, without dispatching work.

This owner-only command preserves original contracts, checkpoints, SQLite
observations and summary identities. Import is a catalogue registration,
not execution consent. It is intentionally disabled until both batteries
are complete and the compatible D667 panel is actually installed.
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
RECEIPT = "d668-completed-research-import.json"
LIMIT = 2 * 1024**3
RESERVE = 2 * 1024**3
CK = re.compile(r"checkpoint-[0-9]{6}[.]json\Z")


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


def inspect(root, mode, *, full=False, on_verified=None):
    root = _private_directory(root)
    config_hash, contract_hash, manifest_hash = CONTRACTS[mode]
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
    files = [Path(x) for x in ("config.json","policy.json","contract.json","observations.json")]
    summaries = {}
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
                if on_verified is not None:
                    on_verified(c,ch,m,mh,sh,seq,data,ledger)
    if full:
        require(set(summaries)==allowed,"all six scenarios must be complete")
        pair,ph=read(root/"paired-source-proof.json")
        require(pair["schema"]=="d666-paired-source-proof-v1" and pair["contract_sha256"]==ch
                and pair["manifest_sha256"]==mh and pair["code_sha"]==RUNTIME
                and pair["orders_sent"] is False,"paired source proof required")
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
    return {"mode":mode,"job":job,"contract_sha256":ch,"manifest_sha256":mh,
            "summaries":summaries,"expected":6}, request, files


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
    if dest.exists() or dest.is_symlink():
        _private_directory(dest)
        r,h=read(dest/RECEIPT)
        require(r==receipt and read(dest/"request.json")[0]==request
                and all(fingerprint(dest/p)==x for p,x in inventory.items())
                and q.status(meta["job"])["completed"]==6,"existing archive differs")
        return h
    require(len(q._paths())<MAX_DRAFTS and shutil.disk_usage(root).free>=total+RESERVE,
            "archive capacity or free space")
    stage=Path(tempfile.mkdtemp(prefix=".d668-import-",dir=root))
    try:
        for p,x in inventory.items():copy_verified(src/Path(p),stage/Path(p),x)
        publish(stage/"request.json",request)
        h=publish(stage/RECEIPT,receipt)
        # Verify through the same catalogue implementation before exposing it.
        # Stage has a private, temporary parent containing the exact job name.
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


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("verify","import","snapshot"))
    p.add_argument("--mode",choices=("net","gross"))
    p.add_argument("--confirm-incremental-result-snapshot",action="store_true")
    p.add_argument("--confirm-completed-research-archive",action="store_true")
    a=p.parse_args(argv)
    require(os.name=="posix" and os.getuid()==os.geteuid()!=0,"owner only")
    os.umask(0o077)
    work=_private_directory(SOURCE)
    require(a.action=="snapshot" or (a.mode is None and not a.confirm_incremental_result_snapshot),
            "snapshot options only for snapshot")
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
        for mode in CONTRACTS:
            result,_,_=inspect(work/("d660-d666-"+mode),mode)
            print(json.dumps(result,sort_keys=True),flush=True)
        return 0
    require(a.confirm_completed_research_archive,"explicit archival confirmation")
    installed_panel()
    q=CrossBenchmarkQueue(PROFILE)
    root=q._root();require(root is not None,"existing catalogue")
    before=sha256(owner_bytes(PROFILE,8192)).hexdigest()
    with ExitStack() as stack:
        stack.enter_context(owner_lock(work))
        stack.enter_context(owner_lock(root))
        # Verify both contracts before writing any new catalogue entry.
        reports=[]
        for mode in CONTRACTS:
            src=_private_directory(work/("d660-d666-"+mode))
            stack.enter_context(owner_lock(src))
            reports.append((src,*inspect(src,mode,full=True)))
        for src,meta,request,files in reports:
            require(sha256(owner_bytes(PROFILE,8192)).hexdigest()==before,"profile changed")
            receipt=publish_archive(q,src,meta,request,files)
            print(json.dumps({**meta,"import_receipt_sha256":receipt,
                     "execution_requested":False,"orders_sent":False},sort_keys=True),flush=True)
        require(sha256(owner_bytes(PROFILE,8192)).hexdigest()==before,"profile changed")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
