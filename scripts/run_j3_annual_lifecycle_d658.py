"""D658 resumable per-symbol annual gross-only lifecycle research."""
from __future__ import annotations
import argparse,hashlib,json,os,sys,tempfile,time,subprocess
from dataclasses import asdict
from decimal import Decimal as D, localcontext
from pathlib import Path
from crypto_intelligence_agent.j3_annual_lifecycle_d658 import Terms,load_btc,run_symbol,aggregate,CTX,mark_read_start,FIVE_MS,ORDERS
from crypto_intelligence_agent.j3_long_history_d528 import load_plan,DAY
from crypto_intelligence_agent.j3_long_replay_d529 import make_policies
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_long_history_d528 import owner_lock
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
from crypto_intelligence_agent.market_data import DataValidationError

ROOT=Path(__file__).resolve().parents[1]
PLAN="bb9a1bf5e8f69ad82f4d10f230245cdd9651d7c582ce9f6ea9a9b67256e84616"
COMPATIBLE_PREFIX_HEAD="63ebcfb73d03e36593c71504f37f62a0373963e1"
def raw(x):return json.dumps(x,default=str,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def digest(x):return hashlib.sha256(raw(x)).hexdigest()
def publish(path,d):
    envelope={"payload":d,"sha256":digest(d)}
    data=raw(envelope)
    if len(data)>64*1024*1024:raise DataValidationError("D658 report too large")
    fd,tmp=tempfile.mkstemp(prefix=".d658-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.link(tmp,path,follow_symlinks=False)
        fd2=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(fd2)
        finally:os.close(fd2)
    finally:os.unlink(tmp)
    return envelope["sha256"]
def read(path):
    if path.is_symlink() or not path.is_file() or path.stat().st_uid!=os.getuid() or path.stat().st_mode&0o077 or path.stat().st_size>64*1024*1024:
        raise DataValidationError("D658 unsafe report")
    d=json.loads(path.read_bytes())
    if digest(d["payload"])!=d["sha256"]:raise DataValidationError("D658 report digest mismatch")
    return d["payload"],d["sha256"]
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--policy-file",type=Path,required=True)
    p.add_argument("--report-directory",type=Path,required=True)
    p.add_argument("--expected-profile-revision",required=True)
    p.add_argument("--invested",type=D,required=True)
    p.add_argument("--leverage",type=int,required=True)
    p.add_argument("--targets-bps",type=D,nargs=4,required=True)
    p.add_argument("--portions-pct",type=D,nargs=4,required=True)
    p.add_argument("--maintenance-bps",type=D,required=True)
    p.add_argument("--stops",nargs="+",required=True)
    p.add_argument("--strategies",nargs="+",required=True)
    p.add_argument("--budget-seconds",type=int,default=600)
    p.add_argument("--summary-only",action="store_true")
    p.add_argument("--reuse-verified-prefix",type=Path,help="Explicit original D658 prefix, compatible mark boundaries only")
    a=p.parse_args(argv)
    if os.name!="posix" or os.getuid()==0 or os.getuid()!=os.geteuid() or not 60<=a.budget_seconds<=3600:
        raise DataValidationError("D658 non-root private bounded job")
    os.umask(0o077);os.nice(10)
    home=_private_directory(a.report_directory)
    if not home.name.startswith("d658-"):raise DataValidationError("D658 isolated report directory")
    terms=Terms(a.invested,a.leverage,tuple(a.targets_bps),tuple(a.portions_pct),a.maintenance_bps)
    stops=tuple(None if x=="none" else int(x) for x in a.stops)
    if len(stops)!=4 or len(set(stops))!=4 or None not in stops or any(x is not None and not 0<x<10000 for x in stops):
        raise DataValidationError("D658 four distinct scenarios")
    rev=snapshot(a.policy_file)["revision"]
    if rev!=a.expected_profile_revision:raise DataValidationError("D658 frozen profile changed")
    owner=read_owner_paper_policy(a.policy_file)
    matrix=(ROOT/"docs/examples/d601_entry_quality_research_matrix.json").read_bytes()
    entries=(ROOT/"docs/examples/d532_squeeze_optimization.json").read_bytes()
    settings,labels,warmup=make_policies(owner,matrix,entries)
    if not a.strategies or len(set(a.strategies))!=len(a.strategies) or any(x not in settings for x in a.strategies):
        raise DataValidationError("D658 explicit strategies")
    settings={k:settings[k] for k in a.strategies}
    began=time.monotonic()
    with owner_lock(a.directory),owner_lock(home):
        plan=load_plan(a.directory)
        if plan.digest!=PLAN or plan.source_mode!="public_rest_observed_unverified":
            raise DataValidationError("D658 frozen annual source")
        start,end=plan.cutoff_ms-365*DAY,plan.cutoff_ms
        members=[(s,l) for s,l in plan.members if s!="BTCUSDT"]
        contract={"schema":"d658-annual-lifecycle-gross-v1","plan":plan.digest,
            "start_ms":start,"entry_end_ms":end,"followup_data_end_ms":end,"profile_revision":rev,
            "code_sha":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
            "matrix_sha256":hashlib.sha256(matrix).hexdigest(),"entry_experiments_sha256":hashlib.sha256(entries).hexdigest(),
            "terms":asdict(terms),"stops":stops,"strategies":a.strategies,"members":[s for s,_ in members],
            "gross_only":True,"fees_bps":0,"slippage_bps":0,"funding_assumed_zero":True,
            "liquidation":"fixed_tier_isolated_proportional_capital_release_no_reinvestment_remaining_allocation_loss",
            "historical_tiers_verified":False,"holding_time_limit":None,"portfolio_budget_simulated":False,
            "previously_reserved_dates_included":True,"out_of_sample_validated":False,"orders_sent":False}
        cid=digest(contract);cp=home/"contract.json"
        if cp.exists() or cp.is_symlink():
            prior,sha=read(cp)
            if sha!=cid or digest(prior)!=cid:raise DataValidationError("D658 contract changed")
        elif a.summary_only:raise DataValidationError("D658 missing contract")
        else:publish(cp,contract)
        if a.reuse_verified_prefix is not None and not a.summary_only:
            source=_private_directory(a.reuse_verified_prefix)
            if source==home or source.resolve()==home.resolve() or not source.name.startswith("d658-"):
                raise DataValidationError("D658 separate compatible prefix")
            prior,prior_sha=read(source/"contract.json")
            expected_prior={**contract,"code_sha":COMPATIBLE_PREFIX_HEAD}
            if digest(expected_prior)!=prior_sha or digest(prior)!=prior_sha:
                raise DataValidationError("D658 incompatible source contract")
            for symbol,launch in members:
                old=source/(symbol+".json");new=home/(symbol+".json")
                if not old.exists() or new.exists() or new.is_symlink():continue
                if max(start,((launch+FIVE_MS-1)//FIVE_MS)*FIVE_MS)!=mark_read_start(start,launch):
                    continue
                report,old_sha=read(old)
                expected={(n,x,o) for n in a.strategies for x in stops for o in ORDERS}
                found={(c["strategy"],c["stop_bps"],c["order"]) for c in report["cells"]}
                if (report["contract_sha256"]!=prior_sha or report["symbol"]!=symbol
                        or len(report["cells"])!=len(expected) or found!=expected):
                    raise DataValidationError("D658 incompatible prefix shard")
                report.update(contract_sha256=cid,reused_from_contract_sha256=prior_sha,reused_from_report_sha256=old_sha)
                publish(new,report)
                print(json.dumps({"reused":symbol,"source_sha256":old_sha}),flush=True)
        done=[]
        pending=[]
        for s,l in members:
            path=home/(s+".json")
            if path.exists() or path.is_symlink():
                report,sha=read(path)
                if report["contract_sha256"]!=cid or report["symbol"]!=s:raise DataValidationError("D658 shard identity")
                done.append((s,sha))
            else:pending.append((s,l))
        if pending and not a.summary_only:
            market,btc_sha=load_btc(a.directory,plan,start,end,warmup)
            for s,l in pending:
                # Finish complete symbols, not trades at a clock horizon.
                # Supervisor protection is a job scheduling constraint only.
                if time.monotonic()-began>a.budget_seconds-100:break
                result=run_symbol(a.directory,plan,s,l,start=start,end=end,market=market,settings=settings,warmup=warmup,terms=terms,stops=stops)
                result.update(contract_sha256=cid,btc_sha256=btc_sha)
                sha=publish(home/(s+".json"),result)
                done.append((s,sha))
                print(json.dumps({"processed":len(done),"total":len(members),"symbol":s,"sha256":sha}),flush=True)
        if snapshot(a.policy_file)["revision"]!=rev or load_plan(a.directory).digest!=plan.digest:
            raise DataValidationError("D658 source changed")
        print(json.dumps({"status":"d658_annual_complete" if len(done)==len(members) else "d658_partial_checkpoint",
            "contract_sha256":cid,"processed":len(done),"total":len(members),"report_directory":home.name,
            "fees":0,"funding":0,"slippage":0,"holding_time_limit":None,"orders_sent":False}),flush=True)
        if len(done)==len(members) or a.summary_only:
            # Stream validated shards; never assume missing symbols have zero results.
            btc=set()
            def reports():
                for s,sha in done:
                    d,h=read(home/(s+".json"))
                    if h!=sha or d["contract_sha256"]!=cid:raise DataValidationError("D658 shard changed")
                    btc.add(d["btc_sha256"])
                    yield d
            with localcontext(CTX):rows=aggregate(reports())
            if len(btc)>1:raise DataValidationError("D658 BTC inputs changed")
            report={"contract":contract,"contract_sha256":cid,"processed":len(done),"total":len(members),
                "shards":dict(done),"complete":len(done)==len(members),"rows":rows}
            if report["complete"]:
                path=home/"annual-summary.json"
                if path.exists():
                    _,sha=read(path)
                    if sha!=digest(report):raise DataValidationError("D658 summary changed")
                else:sha=publish(path,report)
                print(json.dumps({"summary_sha256":sha,"complete":True}),flush=True)
            for row in rows:
                print(json.dumps({k:v for k,v in row.items() if k not in ("monthly","regimes")},default=str,separators=(",",":")),flush=True)
    return 0
if __name__=="__main__":raise SystemExit(main())
