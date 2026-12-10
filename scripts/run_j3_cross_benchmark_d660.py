"""D660 private annual cross benchmark pipeline.

Prepare observations by symbol (not PnL), replay every scenario on a single
chronological account, checkpoint by time. Explicit authorization is required
for market-data preparation/replay; validate-only reads no historical data.
No network, service, profile, order or live-account mutation.
"""
from __future__ import annotations
import argparse
from contextlib import ExitStack,closing
from decimal import Decimal as D
from hashlib import sha256
import json,os,sqlite3,subprocess,sys,tempfile,time
from pathlib import Path
from collections import defaultdict

from crypto_intelligence_agent.j3_cross_margin_d660 import CrossAccount,MarketBar,FIVE_MS,ORDERS,require
from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig
from crypto_intelligence_agent.j3_annual_lifecycle_d658 import load_btc,signal_lists,mark_read_start,bars_digest,refine_hourly_path
from crypto_intelligence_agent.j3_long_history_d528 import load_plan,DAY,HOUR_MS,read_window
from crypto_intelligence_agent.j3_derivatives_history_d536 import read_derivatives_window
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory,_owner_file
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_long_history_d528 import owner_lock
from scripts.run_j3_annual_lifecycle_d658 import publish,read,digest,raw

ROOT=Path(__file__).resolve().parents[1]
PLAN="bb9a1bf5e8f69ad82f4d10f230245cdd9651d7c582ce9f6ea9a9b67256e84616"
SCHEMA="d660-cross-annual-workspace-v1"
STAGE_SCHEMA="d660-observations-v1"
CHECKPOINT_SCHEMA="d660-cross-account-checkpoint-v1"
SEGMENT=7*DAY

def file_digest(path):
    fd=_owner_file(path.parent,path.name)
    with os.fdopen(fd,"rb") as f:
        return sha256_file(f)

def sha256_file(f):
    h=sha256()
    for chunk in iter(lambda:f.read(1048576),b""):
        h.update(chunk)
    return h.hexdigest()

def connect(path):
    os.close(_owner_file(path.parent,path.name))
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    db.execute("PRAGMA query_only=ON")
    db.execute("PRAGMA cache_size=-256")
    return db

def mkdir_private(path):
    if not path.exists():path.mkdir(mode=0o700)
    return _private_directory(path)

def validate_stage(path,contract_sha,symbol):
    with closing(connect(path)) as db:
        meta=json.loads(db.execute("SELECT payload FROM metadata").fetchone()[0])
        require(meta["schema"]==STAGE_SCHEMA and meta["contract_sha256"]==contract_sha and
            meta["symbol"]==symbol,"observation identity")
        require(db.execute("PRAGMA quick_check").fetchall()==[("ok",)],"observation integrity")
        require(meta["bars"]==db.execute("SELECT count(*) FROM bars").fetchone()[0] and
                meta["signals"]==db.execute("SELECT count(*) FROM signals").fetchone()[0],
                "observation counts")
    return {**meta,"sqlite_sha256":file_digest(path)}

def write_observations(path,meta,bars,signals):
    """Atomic exclusive stage, no PnL, no existing stage overwritten."""
    fd,tmp=tempfile.mkstemp(prefix=".d660-stage-",dir=path.parent)
    os.close(fd)
    try:
        with closing(sqlite3.connect(tmp)) as db:
            db.execute("PRAGMA journal_mode=DELETE")
            db.execute("PRAGMA synchronous=FULL")
            db.executescript("""
                CREATE TABLE bars(at INTEGER PRIMARY KEY,
                    o TEXT NOT NULL,h TEXT NOT NULL,l TEXT NOT NULL,c TEXT NOT NULL,
                    mo TEXT NOT NULL,mh TEXT NOT NULL,ml TEXT NOT NULL,mc TEXT NOT NULL,
                    rate TEXT,covered INTEGER NOT NULL);
                CREATE TABLE signals(strategy TEXT NOT NULL,at INTEGER NOT NULL,
                    side TEXT NOT NULL,regime TEXT NOT NULL,PRIMARY KEY(strategy,at));
                CREATE TABLE metadata(payload TEXT NOT NULL);
            """)
            count=0
            for b in bars:
                require(type(b) is MarketBar,"validated candle")
                db.execute("INSERT INTO bars VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                    (b.at,*(str(x) for x in (*b.trade,*b.mark)),
                     None if b.funding_rate is None else str(b.funding_rate),int(b.funding_covered)))
                count+=1
            n=0
            for name,at,side,regime in signals:
                db.execute("INSERT INTO signals VALUES(?,?,?,?)",(name,at,side,regime))
                n+=1
            obj={**meta,"schema":STAGE_SCHEMA,"bars":count,"signals":n}
            db.execute("INSERT INTO metadata VALUES(?)",(raw(obj).decode(),))
            db.commit()
            require(db.execute("PRAGMA quick_check").fetchall()==[("ok",)],"staging integrity")
        with open(tmp,"rb") as f:os.fsync(f.fileno())
        os.link(tmp,path,follow_symlinks=False)
        fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:os.unlink(tmp)
    return validate_stage(path,meta["contract_sha256"],meta["symbol"])

def prepare_symbol(path,home,plan,symbol,launch,*,start,end,settings,warmup,
                   market,btc_sha,contract_sha,costs):
    warm_start=max(plan.cutoff_ms-390*DAY,start-max(24,warmup)*HOUR_MS)
    hourly=read_window(home,plan,symbol,"1h",warm_start,end,allow_gaps=True)
    fine=read_window(home,plan,symbol,"5m",start,end,allow_gaps=True)
    trade={b.open_time_ms:b for b in fine}
    good={b.open_time_ms for b in hourly if b.open_time_ms>=start and
          refine_hourly_path((b,),{symbol:trade}) is not None}
    first=mark_read_start(start,launch)
    m=read_derivatives_window(home,plan,"mark-5m",symbol,first,end,review_preperiod_mark=True) if first<end else {"rows":(),"query_coverage_complete":False}
    if costs.enabled and first<end:
        f=read_derivatives_window(home,plan,"funding",symbol,first,end)
    else:f={"rows":(),"query_coverage_complete":False}
    rates={at:D(rate) for at,rate in f["rows"]}
    require(all(at%FIVE_MS==0 for at in rates),"funding event not aligned with 5m model")
    signals,eligible=signal_lists(hourly,market,plan,settings,warmup,start,end)
    def bars():
        for at,*mark in m["rows"]:
            b=trade.get(at)
            if b is None or at//HOUR_MS*HOUR_MS not in good:continue
            yield MarketBar(at,(b.open,b.high,b.low,b.close),tuple(D(v) for v in mark),
                            rates.get(at),f["query_coverage_complete"])
    meta={"symbol":symbol,"contract_sha256":contract_sha,"btc_sha256":btc_sha,
        "hourly_sha256":bars_digest(hourly),"trade_sha256":bars_digest(fine),
        "mark_sha256":digest(m["rows"]),"funding_sha256":digest(f["rows"]),
        "fine_bars":len(fine),"mark_bars":len(m["rows"]),"eligible_hours":eligible,
        "corroborated_hours":len(good),"mark_query_complete":m["query_coverage_complete"],
        "funding_query_complete":f["query_coverage_complete"]}
    return write_observations(path,meta,bars(),((n,at,side,regime) for n,ss in signals.items() for at,side,regime in ss))

class Source:
    """Immutable stage reader; data fetched only for held/candidate symbols."""
    def __init__(self,root,manifest,stack):
        self.db={}
        for symbol,meta in manifest["symbols"].items():
            path=root/(symbol+".sqlite")
            require(file_digest(path)==meta["sqlite_sha256"],"staged source hash mismatch")
            self.db[symbol]=stack.enter_context(closing(connect(path)))

    def signals(self,strategy):
        out=defaultdict(list)
        for s,db in sorted(self.db.items()):
            for at,side,regime in db.execute("SELECT at,side,regime FROM signals WHERE strategy=? ORDER BY at",(strategy,)):
                out[at].append((s,side,regime))
        return out

    def bars(self,at,symbols):
        out={}
        for s in sorted(symbols):
            row=self.db[s].execute("SELECT * FROM bars WHERE at=?",(at,)).fetchone()
            if row is not None:
                out[s]=MarketBar(row[0],tuple(map(D,row[1:5])),tuple(map(D,row[5:9])),
                    None if row[9] is None else D(row[9]),bool(row[10]))
        return out

def scenario_name(strategy,stop,order):
    return strategy+"__"+("none" if stop is None else str(stop))+"__"+order

def load_checkpoint(root,terms,*,contract_sha,strategy,stop,order,start,end,stage_sha):
    """Replay only immutable checkpoint metadata/closed segments, not prices."""
    prior=None;last=None;closed=[];seq=0
    ident={"contract_sha256":contract_sha,"stage_sha256":stage_sha,"strategy":strategy,
           "stop_bps":stop,"order":order}
    for p in sorted(root.glob("checkpoint-*.json")):
        seq+=1;require(p.name==f"checkpoint-{seq:06d}.json","checkpoint gap")
        d,h=read(p)
        require(d["schema"]==CHECKPOINT_SCHEMA and d["identity"]==ident and
                d["previous_sha256"]==prior and d["sequence"]==seq and
                d["state"]["start"]==start and start<=d["state"]["next_at"]<=end,
                "checkpoint chain")
        if last is not None:
            require(last["status"]=="running" and d["state"]["next_at"]>=last["next_at"],
                    "checkpoint after terminal or backward")
        closed.extend(d["closed_segment"]);last=d["state"];prior=h
    a=CrossAccount(terms,stop_bps=stop,order=order,start=start) if last is None else CrossAccount.restore(
        terms,stop_bps=stop,order=order,state=last,closed=closed)
    return a,seq,prior,ident

def run_scenario(root,source,terms,*,contract_sha,stage_sha,strategy,stop,order,start,end,deadline,clock=time.monotonic):
    a,seq,prior,ident=load_checkpoint(root,terms,contract_sha=contract_sha,strategy=strategy,
        stop=stop,order=order,start=start,end=end,stage_sha=stage_sha)
    old_count=len(a.closed);saved_at=a.next_at
    def checkpoint():
        nonlocal seq,prior,old_count,saved_at
        seq+=1
        d={"schema":CHECKPOINT_SCHEMA,"identity":ident,"sequence":seq,"previous_sha256":prior,
            "state":a.state(),"closed_segment":a.closed[old_count:]}
        prior=publish(root/f"checkpoint-{seq:06d}.json",d)
        old_count=len(a.closed);saved_at=a.next_at
    if a.status=="running":
        ss=source.signals(strategy)
        while a.status=="running" and a.next_at<end and clock()<deadline:
            at=a.next_at;signals=ss.get(at,())
            required=set(a.positions)|{s for s,_,_ in signals}
            a.advance(at,source.bars(at,required),signals)
            if a.next_at-saved_at>=SEGMENT:checkpoint()
        if a.status=="running" and a.next_at==end:a.finish(end)
        if a.next_at!=saved_at or a.status!="running":checkpoint()
    result=a.report()
    if a.status!="running":
        path=root/"summary.json"
        final={"schema":"d660-cross-scenario-summary-v1","identity":ident,"checkpoint_sha256":prior,
            "start_ms":start,"entry_end_ms":end,"followup_data_end_ms":end,
            "summary":{k:v for k,v in result.items() if k!="records"},
            "full_entry_window_processed":a.status=="data_end",
            "all_positions_closed":not a.positions}
        if path.exists():
            existing,sha=read(path);require(sha==digest(final),"summary differs")
        else:sha=publish(path,final)
        return {"status":a.status,"summary_sha256":sha,"processed_until_ms":a.next_at}
    return {"status":"checkpoint","processed_until_ms":a.next_at,"checkpoint_sha256":prior}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("validate","prepare","replay","report"))
    p.add_argument("--config",type=Path,required=True)
    p.add_argument("--directory",type=Path)
    p.add_argument("--policy-file",type=Path)
    p.add_argument("--workspace",type=Path)
    p.add_argument("--expected-profile-revision")
    p.add_argument("--budget-seconds",type=int,default=600)
    p.add_argument("--confirm-market-benchmark",action="store_true")
    a=p.parse_args(argv)
    with a.config.open("rb") as f:config=BenchmarkConfig.parse(f.read(131073))
    if a.action=="validate":
        print(json.dumps(config.describe(),ensure_ascii=False,indent=2))
        return 0
    require(a.action=="report" or a.confirm_market_benchmark,
            "market benchmark is paused until explicit authorization")
    require(os.name=="posix" and os.getuid()==os.geteuid()!=0 and a.workspace is not None,
            "non-root private workspace")
    os.umask(0o077);os.nice(10)
    root=_private_directory(a.workspace)
    require(root.name.startswith("d660-"),"separate benchmark workspace")
    with owner_lock(root):
        if a.action=="report":
            contract,cid=read(root/"contract.json")
            require(contract["config"]==config.document,"report config mismatch")
            rows=[]
            for n in config.strategies:
                for stop in config.stops:
                    for order in ORDERS:
                        path=root/"scenarios"/scenario_name(n,stop,order)/"summary.json"
                        if path.exists():
                            d,h=read(path);require(d["identity"]["contract_sha256"]==cid and
                                (d["identity"]["strategy"],d["identity"]["stop_bps"],d["identity"]["order"])==(n,stop,order),
                                "report contract")
                            rows.append({"strategy":n,"label":contract["labels"][n],"stop_bps":stop,"order":order,
                                "summary_sha256":h,**d["summary"]})
            print(json.dumps({"contract_sha256":cid,"config":config.describe(),
                "strategy_parameters":contract["config"]["indicator_matrix"],
                "entry_experiments":contract["config"]["entry_experiments"],
                "base_research":contract["research_profile"],"completed":len(rows),
                "expected":len(config.strategies)*len(config.stops)*len(ORDERS),"rows":rows},
                default=str,ensure_ascii=False))
            return 0
        require(a.directory is not None and a.policy_file is not None and
            a.expected_profile_revision is not None and 120<=a.budget_seconds<=3600,"bounded source work")
        home=_private_directory(a.directory)
        require(home!=root and not home.is_relative_to(root) and not root.is_relative_to(home),
            "independent source and benchmark workspace")
        with owner_lock(home):
            profile=snapshot(a.policy_file)
            require(profile["revision"]==a.expected_profile_revision,"profile revision changed")
            owner=read_owner_paper_policy(a.policy_file)
            settings,labels,warmup=config.policies(owner)
            plan=load_plan(home)
            require(plan.digest==PLAN and plan.source_mode=="public_rest_observed_unverified","frozen annual source")
            start,end=plan.cutoff_ms-365*DAY,plan.cutoff_ms
            members=[(s,l) for s,l in plan.members if s!="BTCUSDT"]
            require(len(members)==49,"expected non-BTC source cohort")
            contract={"schema":SCHEMA,"config":config.document,"labels":labels,
                "research_profile":profile["research"],"profile_revision":profile["revision"],
                "plan":plan.digest,"code_sha":subprocess.check_output(["/usr/bin/git","-c","safe.directory="+str(ROOT),"rev-parse","HEAD"],cwd=ROOT,text=True,timeout=10).strip(),
                "start_ms":start,"end_ms":end,"members":[s for s,_ in members],
                "source_mode":plan.source_mode,"orders_sent":False}
            cid=digest(contract);cp=root/"contract.json"
            if cp.exists():
                _,h=read(cp);require(h==cid,"benchmark contract changed")
            else:
                require(a.action=="prepare","prepare first")
                publish(cp,contract)
            stage=mkdir_private(root/"observations")
            manifest_path=root/"observations.json"
            deadline=time.monotonic()+a.budget_seconds-30
            if a.action=="prepare":
                market,btc_sha=load_btc(home,plan,start,end,warmup)
                staged={}
                for s,l in members:
                    path=stage/(s+".sqlite")
                    if path.exists():meta=validate_stage(path,cid,s)
                    elif time.monotonic()>=deadline-90:break
                    else:meta=prepare_symbol(path,home,plan,s,l,start=start,end=end,settings=settings,warmup=warmup,
                        market=market,btc_sha=btc_sha,contract_sha=cid,costs=config.terms.costs)
                    require(meta["btc_sha256"]==btc_sha,"BTC context changed")
                    staged[s]=meta
                    print(json.dumps({"prepared":len(staged),"total":49,"symbol":s}),flush=True)
                if len(staged)==49:
                    manifest={"schema":"d660-observation-manifest-v1","contract_sha256":cid,"symbols":staged}
                    if manifest_path.exists():
                        _,h=read(manifest_path);require(h==digest(manifest),"manifest changed")
                    else:h=publish(manifest_path,manifest)
                    print(json.dumps({"status":"prepared","manifest_sha256":h,"symbols":49}),flush=True)
                else:print(json.dumps({"status":"preparation_checkpoint","prepared":len(staged),"total":49}),flush=True)
            else:
                manifest,msha=read(manifest_path)
                require(manifest["contract_sha256"]==cid and set(manifest["symbols"])==set(contract["members"]),
                    "complete source manifest required")
                scenarios=mkdir_private(root/"scenarios")
                with ExitStack() as stack:
                    source=Source(stage,manifest,stack)
                    for n in config.strategies:
                        for stop in config.stops:
                            for order in ORDERS:
                                if time.monotonic()>=deadline:
                                    require(snapshot(a.policy_file)["revision"]==profile["revision"] and load_plan(home).digest==plan.digest,"frozen source changed")
                                    return 0
                                path=mkdir_private(scenarios/scenario_name(n,stop,order))
                                result=run_scenario(path,source,config.terms,contract_sha=cid,stage_sha=msha,
                                    strategy=n,stop=stop,order=order,start=start,end=end,deadline=deadline)
                                print(json.dumps({"strategy":n,"stop_bps":stop,"order":order,**result}),flush=True)
                                if result["status"]=="checkpoint":
                                    require(snapshot(a.policy_file)["revision"]==profile["revision"] and load_plan(home).digest==plan.digest,"frozen source changed")
                                    return 0
            require(snapshot(a.policy_file)["revision"]==profile["revision"] and load_plan(home).digest==plan.digest,
                    "frozen source changed")
    return 0

if __name__=="__main__":raise SystemExit(main())
