"""D663: append-only post-entry-window continuation of an original Cross scenario.

No new positions after the original entry cutoff. A previously admitted 3X
cycle may receive its one causal same-side reinforcement. The original
summary and checkpoints are never rewritten. Local data only; missing bars
stop the whole account, without invented settlement.
"""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from contextlib import ExitStack
import argparse
import json
import os
import re
import subprocess
import time

from crypto_intelligence_agent.j3_cross_margin_d660 import CrossAccount,FIVE_MS,ORDERS,require
from crypto_intelligence_agent.j3_cross_benchmark_config_d660 import BenchmarkConfig
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue
from crypto_intelligence_agent.j3_long_history_d528 import load_plan,DAY
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_long_history_d528 import owner_lock
from scripts.run_j3_cross_benchmark_d660 import (
    ROOT,SEGMENT,Source,load_checkpoint,scenario_name,prepare_symbol,validate_stage,mkdir_private,load_btc,
)
from scripts.run_j3_annual_lifecycle_d658 import read,publish,digest

SCHEMA="d663-cross-followup-v1"
CHECKPOINT="d663-cross-followup-checkpoint-v1"
SUMMARY="d663-cross-followup-summary-v1"
OBSERVATIONS="d663-cross-followup-observations-v1"
NAME=re.compile(r"until-([0-9]{13})\Z")
SHA=re.compile(r"[a-f0-9]{64}\Z")

@dataclass(frozen=True)
class Parent:
    state:dict
    closed:tuple
    summary_sha:str
    checkpoint_sha:str
    identity:dict
    entry_end:int

def summary_projection(account):
    return {k:v for k,v in account.report().items() if k!="records"}

def base_parent(job,config,contract,contract_sha,manifest_sha,strategy,stop,order):
    root=_private_directory(job/"scenarios"/scenario_name(strategy,stop,order))
    start,end=contract["start_ms"],contract["end_ms"]
    a,seq,h,ident=load_checkpoint(root,config.terms,contract_sha=contract_sha,
        strategy=strategy,stop=stop,order=order,start=start,end=end,stage_sha=manifest_sha)
    s,sh=read(root/"summary.json")
    require(seq>0 and s["schema"]=="d660-cross-scenario-summary-v1" and s["identity"]==ident
            and s["checkpoint_sha256"]==h and s["entry_end_ms"]==end and s["followup_data_end_ms"]==end
            and digest(s["summary"])==digest(summary_projection(a)) and s["all_positions_closed"]== (not a.positions)
            and s["full_entry_window_processed"] is True and a.status=="data_end" and a.next_at==end
            and bool(a.positions),"original scenario is not an eligible completed entry window with open cycles")
    return root,Parent(a.state(),tuple(a.closed),sh,h,ident,end)

def source_identity(parent,*,end,source_plan_sha,code_sha):
    start=parent.state["next_at"]
    require(parent.state["status"]=="data_end" and parent.state["terminal_at"]==start
            and parent.state["positions"] and parent.entry_end<=start<end
            and start%FIVE_MS==end%FIVE_MS==0 and SHA.fullmatch(source_plan_sha)
            and re.fullmatch(r"[a-f0-9]{40}",code_sha),"followup identity")
    return {"schema":SCHEMA,"original_identity":parent.identity,"entry_end_ms":parent.entry_end,
            "start_ms":start,"end_ms":end,"parent_summary_sha256":parent.summary_sha,
            "parent_checkpoint_sha256":parent.checkpoint_sha,"source_plan_sha256":source_plan_sha,
            "code_sha":code_sha,"new_entries_allowed":False,"orders_sent":False}

def load_segment(root,terms,parent,contract,contract_sha,manifest_sha):
    ident={"extension_sha256":contract_sha,"stage_sha256":manifest_sha,
           "parent_summary_sha256":parent.summary_sha,"original_identity":parent.identity}
    require(contract["parent_summary_sha256"]==parent.summary_sha and
            contract["parent_checkpoint_sha256"]==parent.checkpoint_sha and
            contract["start_ms"]==parent.state["next_at"] and contract["entry_end_ms"]==parent.entry_end,
            "extension parent differs")
    strategy=parent.identity["strategy"];stop=parent.identity["stop_bps"];order=parent.identity["order"]
    previous=None;seq=0;last=None;closed=list(parent.closed)
    for p in sorted(root.glob("checkpoint-*.json")):
        seq+=1;d,h=read(p)
        require(p.name==f"checkpoint-{seq:06d}.json" and d["schema"]==CHECKPOINT
                and d["identity"]==ident and d["sequence"]==seq and d["previous_sha256"]==previous
                and d["state"]["start"]==parent.state["start"]
                and contract["start_ms"]<=d["state"]["next_at"]<=contract["end_ms"]
                and d["state"]["counts"].get("admitted",0)==parent.state["counts"].get("admitted",0)
                and (last is None or last["status"]=="running" and d["state"]["next_at"]>=last["next_at"]),
                "followup checkpoint chain")
        last=d["state"];closed.extend(d["closed_segment"]);previous=h
    state=last
    if state is None:
        state={**parent.state,"status":"running","terminal_at":None,"reason":None}
    a=CrossAccount.restore(terms,stop_bps=stop,order=order,state=state,closed=closed)
    require(a.counts["admitted"]==parent.state["counts"].get("admitted",0),"followup admitted new position")
    return a,seq,previous,ident

def terminal_summary(a,parent,contract,ident,h):
    return {"schema":SUMMARY,"identity":ident,"checkpoint_sha256":h,
            "entry_end_ms":parent.entry_end,"followup_start_ms":contract["start_ms"],
            "followup_data_end_ms":contract["end_ms"],"processed_until_ms":a.next_at,
            "all_positions_closed":not a.positions,
            "followup_end_reason":"account_stress_or_gap" if a.status!="data_end"
                else "all_original_cycles_closed" if not a.positions else "available_data_ended",
            "new_entries":0,"original_admitted":parent.state["counts"].get("admitted",0),
            "summary":summary_projection(a),"orders_sent":False}

def run_segment(root,source,terms,parent,contract,contract_sha,manifest_sha,*,deadline,clock=time.monotonic):
    """Exactly one bounded append-only segment, resumed from its last checkpoint."""
    a,seq,prior,ident=load_segment(root,terms,parent,contract,contract_sha,manifest_sha)
    saved=a.next_at;old_count=len(a.closed)
    def checkpoint():
        nonlocal seq,prior,saved,old_count
        seq+=1
        d={"schema":CHECKPOINT,"identity":ident,"sequence":seq,"previous_sha256":prior,
            "state":a.state(),"closed_segment":a.closed[old_count:]}
        prior=publish(root/f"checkpoint-{seq:06d}.json",d)
        saved=a.next_at;old_count=len(a.closed)
    if a.status=="running":
        signals=source.signals(parent.identity["strategy"]) if terms.recovery is not None else {}
        while a.status=="running" and a.positions and a.next_at<contract["end_ms"] and clock()<deadline:
            at=a.next_at
            held=set(a.positions)
            # Even a fresh signal for a symbol that is no longer held cannot
            # open a new cycle. CrossAccount may only reinforce an existing
            # negative 3X cycle, subject to its original frozen terms.
            ss=tuple(s for s in signals.get(at,()) if s[0] in held)
            a.advance(at,source.bars(at,held),ss)
            require(a.counts["admitted"]==parent.state["counts"].get("admitted",0),"new followup entry")
            if a.next_at-saved>=SEGMENT:checkpoint()
        if a.status=="running" and (not a.positions or a.next_at==contract["end_ms"]):
            a.finish(a.next_at)
        if saved!=a.next_at or a.status!="running":checkpoint()
    if a.status=="running":
        return {"status":"checkpoint","processed_until_ms":a.next_at,"checkpoint_sha256":prior,"orders_sent":False}
    final=terminal_summary(a,parent,contract,ident,prior)
    path=root/"summary.json"
    if path.exists():
        _,h=read(path);require(h==digest(final),"immutable followup summary differs")
    else:h=publish(path,final)
    return {"status":a.status,"summary_sha256":h,"processed_until_ms":a.next_at,
            "open":len(a.positions),"new_entries":0,"orders_sent":False}

def read_segment_parent(root,terms,parent,contract,contract_sha,manifest_sha):
    a,seq,h,ident=load_segment(root,terms,parent,contract,contract_sha,manifest_sha)
    d,sha=read(root/"summary.json")
    require(seq>0 and a.status!="running" and sha==digest(terminal_summary(a,parent,contract,ident,h)),
            "followup summary not bound to checkpoint")
    return Parent(a.state(),tuple(a.closed),sha,h,parent.identity,parent.entry_end)

def validate_successor(base_plan,successor,*,start,expected):
    require(successor.digest==expected and successor.source_mode==base_plan.source_mode=="public_rest_observed_unverified"
            and successor.members==base_plan.members and base_plan.cutoff_ms<=start<successor.cutoff_ms
            and start%DAY==successor.cutoff_ms%DAY==0
            and successor.cutoff_ms-start<=365*DAY,"local successor must preserve frozen cohort and contiguous later window")

def segment_contract(root,parent,*,plan,code_sha):
    expected=source_identity(parent,end=plan.cutoff_ms,source_plan_sha=plan.digest,code_sha=code_sha)
    p=root/"contract.json"
    if p.exists():
        c,h=read(p);require(c==expected,"extension contract changed")
    else:c=expected;h=publish(p,c)
    return c,h

def validate_manifest(path,contract,contract_sha):
    m,h=read(path)
    require(m["schema"]==OBSERVATIONS and m["contract_sha256"]==contract_sha
            and m["source_plan_sha256"]==contract["source_plan_sha256"],
            "followup observations differ")
    return m,h

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("prepare","replay"))
    p.add_argument("--policy-file",type=Path,required=True)
    p.add_argument("--job-id",required=True)
    p.add_argument("--base-history",type=Path,required=True)
    p.add_argument("--successor-history",type=Path,required=True)
    p.add_argument("--successor-plan-sha256",required=True)
    p.add_argument("--request-sha256",required=True)
    p.add_argument("--strategy",required=True)
    p.add_argument("--stop",required=True,help="none or distance in integer price bps")
    p.add_argument("--order",choices=ORDERS,required=True)
    p.add_argument("--budget-seconds",type=int,default=600)
    p.add_argument("--confirm-post-window-followup",action="store_true")
    a=p.parse_args(argv)
    require(a.confirm_post_window_followup and os.name=="posix" and os.getuid()==os.geteuid()!=0
            and 180<=a.budget_seconds<=900,"explicit bounded offline followup")
    os.umask(0o077);os.nice(10)
    stop=None if a.stop=="none" else int(a.stop)
    q=CrossBenchmarkQueue(a.policy_file)
    root=q._root()
    require(root is not None,"no benchmark archive")
    from scripts.run_j3_cross_benchmark_worker_d661 import collection_budget
    budget=collection_budget(a.budget_seconds)
    require(budget>=180,"no safe collection window")
    deadline=time.monotonic()+budget-30
    with owner_lock(root):
        job,d=q.authorized_workspace(a.job_id)
        with owner_lock(job):
            contract,cid=read(job/"contract.json")
            config=BenchmarkConfig.parse((job/"config.json").read_bytes())
            require(a.strategy in config.strategies and stop in config.stops
                    and contract["config"]==config.document and contract["profile_revision"]==d["policy_revision"],
                    "original scenario selection")
            base_manifest,msha=read(job/"observations.json")
            require(base_manifest["contract_sha256"]==cid,"original observation manifest")
            scenario,parent=base_parent(job,config,contract,cid,msha,a.strategy,stop,a.order)
            base_home=_private_directory(a.base_history)
            home=_private_directory(a.successor_history)
            require(base_home!=home and not base_home.is_relative_to(home) and not home.is_relative_to(base_home)
                    and not home.is_relative_to(root) and not root.is_relative_to(home)
                    and not base_home.is_relative_to(root) and not root.is_relative_to(base_home),
                    "independent successor source")
            with owner_lock(base_home),owner_lock(home):
                base=load_plan(base_home);plan=load_plan(home)
                require(base.digest==contract["plan"] and base.cutoff_ms==contract["end_ms"],"original annual plan")
                extensions=mkdir_private(scenario/"followups")
                target_name=f"until-{plan.cutoff_ms:013d}"
                children=sorted(extensions.iterdir())
                require(len(children)<32 or any(p.name==target_name for p in children),
                        "followup archive capacity; no deletion")
                require(len(children)<=32,"bounded followup archive")
                for path in children:
                    match=NAME.fullmatch(path.name)
                    require(match is not None,"unexpected followup directory")
                    if path.name==target_name:break
                    require(path.name<target_name,"cannot insert an earlier successor")
                    _private_directory(path)
                    prev,psha=read(path/"contract.json")
                    pm,pms=validate_manifest(path/"observations.json",prev,psha)
                    parent=read_segment_parent(path,config.terms,parent,prev,psha,pms)
                require(parent.state["status"]=="data_end" and parent.state["positions"]
                        and parent.state["next_at"]>=parent.entry_end,"parent has no resumable open cycles")
                validate_successor(base,plan,start=parent.state["next_at"],expected=a.successor_plan_sha256)
                require(plan.cohort_sha256==base.cohort_sha256,"successor cohort digest changed")
                from crypto_intelligence_agent.j3_cross_followup_requests_d663 import source_path,request_entries
                registered,registration=source_path(q.policy.parent.parent,plan.digest)
                require(registered==home and registration["base_plan_sha256"]==base.digest,"registered source changed")
                original,original_sha=read(scenario/"summary.json")
                requests=[d for path,d,sha in request_entries(scenario,original,original_sha)
                          if path.name==target_name and sha==a.request_sha256]
                require(len(requests)==1,"explicit continuation receipt required")
                request=requests[0]
                require(request["parent_summary_sha256"]==parent.summary_sha and
                        request["start_ms"]==parent.state["next_at"] and
                        request["end_ms"]==plan.cutoff_ms and request["source_plan_sha256"]==plan.digest,
                        "continuation receipt does not bind current parent")
                rev=snapshot(job/"policy.json")["revision"]
                require(rev==d["policy_revision"],"frozen policy changed")
                owner=read_owner_paper_policy(job/"policy.json")
                settings,labels,warmup=config.policies(owner)
                require(labels==contract["labels"],"frozen strategy labels changed")
                code=subprocess.check_output(["/usr/bin/git","-c","safe.directory="+str(ROOT),"rev-parse","HEAD"],
                            cwd=ROOT,text=True,timeout=10).strip()
                target=mkdir_private(extensions/target_name)
                c,h=segment_contract(target,parent,plan=plan,code_sha=code)
                stage=mkdir_private(target/"observations")
                members={v["symbol"] for v in parent.state["positions"]}
                require(members<=set(contract["members"]),"followup held member identity")
                manifest=target/"observations.json"
                if a.action=="prepare":
                    market,btc_sha=load_btc(home,plan,c["start_ms"],c["end_ms"],warmup)
                    staged={}
                    for symbol in sorted(members):
                        path=stage/(symbol+".sqlite")
                        if path.exists():meta=validate_stage(path,h,symbol)
                        elif time.monotonic()>=deadline-90:break
                        else:meta=prepare_symbol(path,home,plan,symbol,dict(plan.members)[symbol],
                            start=c["start_ms"],end=c["end_ms"],settings=settings,warmup=warmup,
                            market=market,btc_sha=btc_sha,contract_sha=h,costs=config.terms.costs)
                        require(meta["btc_sha256"]==btc_sha,"successor BTC source changed")
                        staged[symbol]=meta
                    if set(staged)==members:
                        m={"schema":OBSERVATIONS,"contract_sha256":h,"source_plan_sha256":plan.digest,"symbols":staged}
                        if manifest.exists():
                            _,mh=validate_manifest(manifest,c,h);require(mh==digest(m),"followup manifest differs")
                        else:publish(manifest,m)
                    result={"status":"prepared" if set(staged)==members else "preparation_checkpoint",
                            "prepared":len(staged),"expected":len(members),"new_entries":0,"orders_sent":False}
                else:
                    m,mh=validate_manifest(manifest,c,h)
                    require(set(m["symbols"])==members,"followup stage incomplete")
                    with ExitStack() as stack:
                        source=Source(stage,m,stack)
                        result=run_segment(target,source,config.terms,parent,c,h,mh,deadline=deadline)
                require(load_plan(home).digest==plan.digest and snapshot(job/"policy.json")["revision"]==rev,
                        "frozen followup source changed")
    print(json.dumps(result,sort_keys=True));return 0

if __name__=="__main__":raise SystemExit(main())
