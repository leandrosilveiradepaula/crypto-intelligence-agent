"""D660 durable local benchmark drafts and summaries; never launches a worker."""
from __future__ import annotations
from hashlib import sha256
from pathlib import Path
import json,os,re,shutil,tempfile
from .market_data import DataValidationError
from .j3_cross_benchmark_config_d660 import BenchmarkConfig,canonical,exact
from .j3_cross_margin_d660 import require,ORDERS
from .j4_private_paper_ws_operator_d425 import _private_directory,_owner_file
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_annual_lifecycle_d658 import publish,read,digest
from scripts.run_j3_cross_benchmark_d660 import scenario_name

SCHEMA="d660-benchmark-request-v1"
RUN_SCHEMA="d661-cross-run-request-v1"
NAME=re.compile(r"d660-[a-f0-9]{32}\Z")
SHA=re.compile(r"[a-f0-9]{64}\Z")
MAX_DRAFTS=32
DISPATCH_SCHEMA="d661-cross-dispatch-attempt-v1"
ATTEMPT=re.compile(r"attempt-([0-9]{6})[.]start[.]json\Z")
RESEARCH=("ema_period","atr_period","extrema_period","quote_volume_period",
          "compression_bars","baseline_bars","max_atr_ratio","min_quote_volume_ratio",
          "cooldown_bars","experimental_paper_relaxation")

def owner_bytes(path,limit):
    fd=_owner_file(path.parent,path.name)
    with os.fdopen(fd,"rb") as f:data=f.read(limit+1)
    require(0<len(data)<=limit,"bounded private file")
    return data

def write_new(path,data):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb") as f:
        f.write(data);f.flush();os.fsync(f.fileno())

def dispatch_state(path,request_sha):
    """Latest durable attempt; an unconfirmed or failed slice is never auto-retried."""
    directory=path/"dispatch"
    if not directory.exists() and not directory.is_symlink():
        return {"state":"not_started","sequence":0}
    _private_directory(directory)
    starts=sorted(p for p in directory.iterdir() if ATTEMPT.fullmatch(p.name))
    require(len(starts)<=10000,"bounded dispatch journal")
    if not starts:return {"state":"not_started","sequence":0}
    seq=len(starts)
    require(all(p.name==f"attempt-{i:06d}.start.json" for i,p in enumerate(starts,1)),"dispatch attempt sequence")
    start,h=read(starts[-1])
    require(start=={"schema":DISPATCH_SCHEMA,"id":path.name,"request_sha256":request_sha,
                    "sequence":seq,"orders_sent":False},"dispatch start identity")
    end=directory/f"attempt-{seq:06d}.result.json"
    if not end.exists() and not end.is_symlink():
        return {"state":"unconfirmed","sequence":seq}
    result,_=read(end)
    exact(result,("schema","start_sha256","state","orders_sent"))
    require(result["schema"]==DISPATCH_SCHEMA and result["start_sha256"]==h
            and result["state"] in ("progress","finished","failed","no_progress")
            and result["orders_sent"] is False,"dispatch result identity")
    return {"state":result["state"],"sequence":seq}


class CrossBenchmarkQueue:
    """One private job directory per configuration/frozen research policy.

    Saving a draft never starts a benchmark. An authorized coordinator/worker
    may later use its config.json, policy.json and exact policy revision with
    the same D660 CLI. No arbitrary paths or command arguments from HTTP.
    """
    def __init__(self,policy_file:Path,*,execution_enabled=False):
        require(type(execution_enabled) is bool,"explicit execution switch")
        self.execution_enabled=execution_enabled
        self.policy=_private_directory(policy_file.parent)/policy_file.name
        self.root=self.policy.parent/"cross-benchmarks-d660"

    def _root(self,create=False):
        if not self.root.exists() and not self.root.is_symlink():
            if not create:return None
            self.root.mkdir(mode=0o700)
        return _private_directory(self.root)

    def _paths(self):
        root=self._root()
        if root is None:return []
        out=[]
        for p in root.iterdir():
            if NAME.fullmatch(p.name):
                _private_directory(p)
                out.append(p)
        require(len(out)<=MAX_DRAFTS,"benchmark archive capacity")
        return sorted(out)

    def _request(self,path):
        _private_directory(path)
        d,h=read(path/"request.json")
        require(d["schema"]==SCHEMA and d["id"]==path.name and
            d["id"]=="d660-"+digest({"config_sha256":d["config_sha256"],
                "policy_revision":d["policy_revision"]})[:32],
            "benchmark draft identity")
        cfg=owner_bytes(path/"config.json",131072)
        policy=owner_bytes(path/"policy.json",8192)
        require(sha256(cfg).hexdigest()==d["config_sha256"] and sha256(policy).hexdigest()==d["policy_revision"],
                "frozen configuration changed")
        return d,BenchmarkConfig.parse(cfg)

    def save(self,data):
        exact(data,("profile_revision","config","research"))
        require(type(data["profile_revision"]) is str and SHA.fullmatch(data["profile_revision"]) is not None,
                "profile revision")
        cfgraw=canonical(data["config"])
        cfg=BenchmarkConfig.parse(cfgraw)
        edits=data["research"];exact(edits,RESEARCH)
        original=owner_bytes(self.policy,8192)
        require(sha256(original).hexdigest()==data["profile_revision"],"profile changed; reload")
        doc=json.loads(original)
        # Research-only clone. No profile save, no active journal mutation.
        doc["research"]={**edits,"entry_mode":"breakout",
                         "ema_cross_periods":cfg.document["indicator_matrix"]["ema_reference_periods"]}
        frozen=canonical(doc)
        require(len(frozen)<=8192,"frozen policy size")
        ch=sha256(cfgraw).hexdigest();ph=sha256(frozen).hexdigest()
        job="d660-"+digest({"config_sha256":ch,"policy_revision":ph})[:32]
        root=self._root(create=True);dest=root/job
        if dest.exists() or dest.is_symlink():
            d,old=self._request(dest)
            require(d["config_sha256"]==ch and d["policy_revision"]==ph,"draft collision")
            return self.status(job)
        require(len(self._paths())<MAX_DRAFTS,"archive full; preserve existing drafts")
        temp=Path(tempfile.mkdtemp(prefix=".draft-",dir=root))
        try:
            write_new(temp/"config.json",cfgraw);write_new(temp/"policy.json",frozen)
            owner=read_owner_paper_policy(temp/"policy.json")
            _,labels,_=cfg.policies(owner)
            request={"schema":SCHEMA,"id":job,"config_sha256":ch,"policy_revision":ph,
                     "research_profile":doc["research"],"labels":labels,"orders_sent":False,
                     "profile_modified":False}
            publish(temp/"request.json",request)
            require(sha256(owner_bytes(self.policy,8192)).hexdigest()==data["profile_revision"],
                    "profile changed during draft creation")
            require(not dest.exists() and not dest.is_symlink(),"draft appeared")
            os.rename(temp,dest)
            fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
            try:os.fsync(fd)
            finally:os.close(fd)
        finally:
            # Only our own private temporary staging, never existing drafts.
            if temp.exists():shutil.rmtree(temp)
        return self.status(job)

    def list(self):
        rows=[]
        for p in self._paths():
            d,cfg=self._request(p)
            rows.append({"id":d["id"],"bankroll_quote":None if cfg.terms.capital_nonbinding else str(cfg.terms.bankroll),
                         "strategies":list(d["labels"].values()),"stops":cfg.document["stops_price_pct"],
                         "costs_enabled":cfg.terms.costs.enabled,"recovery":cfg.describe()["recovery"]})
        return {"schema":SCHEMA,"drafts":rows,"this_request_starts_market_work":False,"orders_sent":False}

    def _run_receipt(self,path,d):
        receipt=path/"run-request.json"
        if not receipt.exists() and not receipt.is_symlink():return None
        r,h=read(receipt)
        expected={"schema":RUN_SCHEMA,"id":d["id"],"config_sha256":d["config_sha256"],
                  "policy_revision":d["policy_revision"],"confirmed":True,
                  "orders_sent":False,"profile_modified":False}
        require(r==expected,"run request differs from frozen draft")
        return h

    def request_run(self,job,data):
        """Persist consent, never start a subprocess from the panel."""
        require(self.execution_enabled,"benchmark execution not enabled")
        exact(data,("config_sha256","profile_revision","confirmed"))
        require(data["confirmed"] is True,"explicit confirmation required")
        require(type(job) is str and NAME.fullmatch(job) is not None,"draft id")
        root=self._root()
        require(root is not None,"draft unavailable")
        path=root/job;d,_=self._request(path)
        require(data["config_sha256"]==d["config_sha256"] and
                data["profile_revision"]==d["policy_revision"],"run request revision changed")
        if self._run_receipt(path,d) is None:
            receipt={"schema":RUN_SCHEMA,"id":job,"config_sha256":d["config_sha256"],
                     "policy_revision":d["policy_revision"],"confirmed":True,
                     "orders_sent":False,"profile_modified":False}
            try:publish(path/"run-request.json",receipt)
            except FileExistsError:pass
        require(self._run_receipt(path,d) is not None,"run receipt unavailable")
        return self.status(job)

    def authorized_workspace(self,job):
        """Worker gets exactly a verified frozen draft and its authorization."""
        require(type(job) is str and NAME.fullmatch(job) is not None,"draft id")
        root=self._root()
        require(root is not None,"draft unavailable")
        path=root/job;d,_=self._request(path)
        require(self._run_receipt(path,d) is not None,"run request required")
        return path,d

    def request_followup(self,job,data):
        from .j3_cross_followup_requests_d663 import save_request
        return save_request(self,job,data)

    def status(self,job):
        require(type(job) is str and NAME.fullmatch(job) is not None,"draft id")
        root=self._root()
        require(root is not None,"draft unavailable")
        path=root/job;d,cfg=self._request(path)
        result={"schema":SCHEMA,"id":job,"profile_revision":d["policy_revision"],
            "config":cfg.describe(),"config_sha256":d["config_sha256"],
            "execution_enabled":self.execution_enabled,"run_request_sha256":self._run_receipt(path,d),
            "research_profile":d["research_profile"],"labels":d["labels"],
            "indicator_matrix":cfg.document["indicator_matrix"],"entry_experiments":cfg.document["entry_experiments"],
            "status":"saved_not_executed","prepared":0,"source_symbols":49,"completed":0,
            "expected":cfg.describe()["scenario_count"],"rows":[],"orders_sent":False,"profile_modified":False}
        result["dispatch"]=dispatch_state(path,result["run_request_sha256"])
        cp=path/"contract.json"
        if not cp.exists():
            if result["run_request_sha256"] is not None:result["status"]="execution_requested"
            return result
        c,cid=read(cp)
        require(c["config"]==cfg.document and c["profile_revision"]==d["policy_revision"]
                and c["research_profile"]==d["research_profile"] and c["labels"]==d["labels"] and len(c["members"])==49,
                "execution differs from draft")
        result.update(status="preparation_incomplete",entry_start_ms=c["start_ms"],entry_end_ms=c["end_ms"],
                      contract_sha256=cid)
        ob=path/"observations"
        if ob.exists():
            _private_directory(ob)
            result["prepared"]=sum((ob/(s+".sqlite")).is_file() and not (ob/(s+".sqlite")).is_symlink() for s in c["members"])
        mp=path/"observations.json"
        if not mp.exists():return result
        m,msha=read(mp)
        require(m["contract_sha256"]==cid and set(m["symbols"])==set(c["members"]),"observation manifest")
        result.update(status="prepared",prepared=len(m["symbols"]),observation_manifest_sha256=msha)
        for n in cfg.strategies:
            for stop in cfg.stops:
                for order in ORDERS:
                    scenario=path/"scenarios"/scenario_name(n,stop,order)
                    sp=scenario/"summary.json"
                    if not sp.exists():continue
                    _private_directory(scenario);row,h=read(sp)
                    ident={"contract_sha256":cid,"stage_sha256":msha,"strategy":n,"stop_bps":stop,"order":order}
                    require(row["identity"]==ident and row["summary"]["orders_sent"] is False and
                            row["summary"]["margin_mode"]=="cross" and row["summary"]["costs_enabled"]==cfg.terms.costs.enabled,
                            "scenario summary differs")
                    from .j3_cross_followup_projection_d663 import project_followup
                    followup=project_followup(scenario,row,h)
                    result["rows"].append({"strategy":n,"label":d["labels"][n],"stop_bps":stop,"order":order,
                        "summary_sha256":h,"full_entry_window_processed":row["full_entry_window_processed"],
                        **row["summary"],"followup":followup})
        from .j3_cross_followup_requests_d663 import registered_sources,available_for_row
        sources=[s for s in registered_sources(self.policy.parent.parent) if s["base_plan_sha256"]==c["plan"]] if any(r["followup"]["eligible"] for r in result["rows"]) else []
        for row in result["rows"]:
            row["followup_control"]=available_for_row(self.policy.parent.parent,path,row,sources)
        result["completed"]=len(result["rows"])
        if result["completed"]==result["expected"]:result["status"]="finished_scenarios"
        elif (path/"scenarios").exists():result["status"]="scenario_work_incomplete"
        return result
