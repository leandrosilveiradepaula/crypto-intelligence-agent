#!/usr/bin/python3
"""D662: coordinated Cross PAPER code selection and disabled offline benchmark.

No live orders, funding reset, ledger migration, market replay, forced motor
restart or new provider access. Root + local TTY + reviewed UI confirmation
required for selection. Backup compatible with both exact runtime pairs is
selected first. A separate explicit acceptance action enables the offline
worker and request endpoint, never an existing saved-only draft.
"""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
from hashlib import sha1
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import time
from types import SimpleNamespace

REPO="https://raw.githubusercontent.com/leandrosilveiradepaula/crypto-intelligence-agent/"
HELPER_COMMIT="c3726397192bdf6daf7e13fcc9e78db4f4a1bcb7"
HELPER_BLOB="4aede83c6b3d507393448a60a4c93d80762285f3"
MOTOR_PIN="2012424537a586dc45cf95ee3615574c7a7e4319"
MOTOR_TREE="f3822dbef6fa7186e07062a04b698965b87be046"
PANEL_PIN="557d5b06c3c5d57dc9e085ed35a0e31c07d0df2c"
PANEL_TREE="c5dc710e6e555693a01d327e4ccb596619cc5a2c"
BACKUP_PIN="ce0227af696193415ecb631d7f1f61a50f173518"
BACKUP_TREE="365ce4de87f6e9bad60186a3a78a3085c4c19394"
WORKER_PIN="c57c85c2689152dc01b864fd7910597079c5cc8e"
WORKER_TREE="3331e32009a8c5e25ce743432d0e67f1def6ab05"
BASE=Path("/opt/cia-paper-product")
MOTOR=BASE/"d661-motor-repo"
PANEL=BASE/"d661-panel-repo"
BACKUP=Path("/opt/cia-paper-recovery-d655/d662-repo")
WORKER=Path("/opt/cia-cross-benchmark")
INTENT=BASE/"d662-cross-selection-intent.json"
RECEIPT=BASE/"d662-cross-selection-receipt.json"
ACCEPT=WORKER/"activated"
FLAG="--enable-cross-benchmark-requests"
SERVICE="cia-cross-benchmark-d661.service"
TIMER="cia-cross-benchmark-d661.timer"
UNIT_DIR="deploy/vps/research/cross_benchmark"
PREFIX=("authorization_sha256","prefix_sha256","prefix_cohorts","prefix_positions","prefix_gets")
PINS=((MOTOR_PIN,MOTOR_TREE),(PANEL_PIN,PANEL_TREE),(BACKUP_PIN,BACKUP_TREE),(WORKER_PIN,WORKER_TREE))
MOTOR_BLOBS={"crypto_intelligence_agent/j4_portfolio_budget_d629.py":"01f9e5ecc1320b1fd39f93b49f859a1c61b6cf1e"}
PANEL_BLOBS={
 "crypto_intelligence_agent/j3_annual_lifecycle_d658.py":"ee3d24a89cff356bec973729c38ad052d83b31f0",
 "crypto_intelligence_agent/j3_combination_research_d520.py":"5be85dbe5b3d7cf196430089e5017e94da59deaa",
 "crypto_intelligence_agent/j3_cross_benchmark_config_d660.py":"afa1d20c8cca5e6a626b5df4b8b02d94d1f327fe",
 "crypto_intelligence_agent/j3_cross_benchmark_queue_d660.py":"a29eefb2d179e0e02e2c42c69c9219c3fb83f18d",
 "crypto_intelligence_agent/j3_cross_margin_d660.py":"e8dd70c393729b4a7f914467d44b55ebf9786df2",
 "crypto_intelligence_agent/j3_long_replay_d529.py":"d05935a20a5768700f5b22b3b9900b17a7c70390",
 "crypto_intelligence_agent/j3_observed_exit_scenarios_d517.py":"08a6ca59d5022c67a3dfd1b1aa8950caf72b260c",
 **MOTOR_BLOBS,
 "crypto_intelligence_agent/paper_trade_dashboard_d649.py":"6ab25b2e612f4ede333c487912aced9aa05ddc38",
 "scripts/run_j3_annual_lifecycle_d658.py":"b2feeb30ab2c47b0649b3061af94215c33d56f1a",
 "scripts/run_j3_cross_benchmark_d660.py":"90b53c511e39501357e3904f87cbb73816873323",
 "scripts/serve_paper_profile_lab_d487.py":"d071ca687e023f5c7880a1c68ec6282ff66a9241",
 "web/app/profile-lab.html":"0a7c1d6508a9e01204e681c7e01a1509ea639d48",
 "web/app/profile-lab.js":"fd3d5952b9c768e2842b34f1493995ec96d020e1"}
BACKUP_BLOBS={
 **MOTOR_BLOBS,
 "scripts/create_paper_recovery_d655.py":"732061f54d638cf3e188f6268e5d2754588f0206",
 "scripts/preflight_coordinated_paper_d627.py":"677e326636516a3f314f409efda1a89a7867d3c2",
 "scripts/preflight_cross_release_d662.py":"28d3eef263dbe1ab0f94f7d38d20fc1611910613"}

class Stop(RuntimeError):pass

def require(ok,reason):
    if not ok:raise Stop(reason)

def exists(p):return p.exists() or p.is_symlink()

def gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0
            and sys.stdin.isatty() and sys.stdout.isatty()
            and socket.gethostname()=="srv1319424","local_admin_visual_gate_required")

def load_previous():
    raw=subprocess.run(("/usr/bin/curl","--fail","--silent","--show-error","--location",
        "--proto","=https","--proto-redir","=https","--max-time","90","--max-filesize","100000",
        REPO+HELPER_COMMIT+"/deploy/vps/publish_d659_gross_panel_once.py"),
        check=True,capture_output=True,timeout=95).stdout
    require(0<len(raw)<=100000 and sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,
            "pinned_d659_helper")
    ns={"__name__":"pinned_d659","__file__":"pinned_d659.py"}
    exec(compile(raw,"pinned_d659.py","exec"),ns)
    g=SimpleNamespace(**ns)
    m,old=g.load_previous()
    return g,m,old

def phase(flags):
    require(flags in ((False,False,False,False),(True,False,False,False),
            (True,True,False,False),(True,True,True,False),(True,True,True,True)),
            "unknown_selection_phase")
    return sum(flags)

def exact_delta(before,after,expected):
    changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    require(changed==set(expected) and before.keys()<=after.keys()
            and all(after[k]==("100644",v) and (k not in before or before[k][0]=="100644")
                    for k,v in expected.items()),"isolated_runtime_delta")

def panel_variant(raw):
    require(raw.endswith(b"\n") and FLAG.encode() not in raw
            and raw.splitlines()[-1].startswith(b"ExecStart="),"panel_args_template")
    return raw[:-1]+b" "+FLAG.encode()+b"\n"

def utc_timestamp(raw):
    return datetime.strptime(raw,"%a %Y-%m-%d %H:%M:%S UTC").replace(tzinfo=timezone.utc).timestamp()

class Release:
    def __init__(self,g,m,old):
        self.g=g;self.m=m;self.old=old;self.h=old.h
        h=self.h
        self.old_panel=old.new_panel
        self.new_panel=m.replace_work(self.old_panel,m.PANEL,PANEL)
        self.enabled_panel=panel_variant(self.new_panel)
        self.old_motor=old.new_motor
        self.new_motor=m.replace_work(self.old_motor,m.MOTOR,MOTOR)
        self.old_marker=old.new_marker
        self.new_marker={**self.old_marker,"motor_commit":MOTOR_PIN}
        self.service=h.SYSTEM/m.SERVICE;self.timer=h.SYSTEM/m.TIMER
        self.old_service=h.root_bytes(m.RECOVERY/"repo/deploy/vps"/m.SERVICE)
        self.new_service=m.replace_work(self.old_service,m.RECOVERY/"repo",BACKUP)
        self.old_timer=h.root_bytes(m.RECOVERY/"repo/deploy/vps"/m.TIMER)
        self.files=((self.service,self.old_service,self.new_service),
                    (old.panel.drop,self.old_panel,self.new_panel),
                    (h.ACTIVATION,h.canonical(self.old_marker),h.canonical(self.new_marker)),
                    (h.M_DROP,self.old_motor,self.new_motor))
    def stage(self):
        h=self.h
        if not exists(WORKER):
            WORKER.mkdir(mode=0o755);h.fsync_dir(WORKER.parent)
        h.root_path(WORKER,directory=True)
        for path,(pin,tree) in zip((MOTOR,PANEL,BACKUP,WORKER/"repo"),PINS):
            h.stage(path,pin,tree)
    def static(self):
        h=self.h;self.old.static()
        for p,d in self.g.ANCHORS.items():
            require(h.sha(h.root_bytes(p))==d,"d655_anchor_changed")
        for old,new,pin,tree,blobs in (
             (self.m.MOTOR,MOTOR,MOTOR_PIN,MOTOR_TREE,MOTOR_BLOBS),
             (self.m.PANEL,PANEL,PANEL_PIN,PANEL_TREE,PANEL_BLOBS),
             (self.m.RECOVERY/"repo",BACKUP,BACKUP_PIN,BACKUP_TREE,BACKUP_BLOBS)):
            h.pin(new,pin,tree);h.verify_tree_as_owner(new,pin,tree)
            maps=[self.old.d650.tree_map(h.cmd(h.GIT,"-C",p,"ls-tree","-r","-z","HEAD")) for p in (old,new)]
            exact_delta(*maps,blobs)
        h.pin(WORKER/"repo",WORKER_PIN,WORKER_TREE);h.verify_tree_as_owner(WORKER/"repo",WORKER_PIN,WORKER_TREE)
        require(h.root_bytes(self.timer)==self.old_timer,"backup_timer_changed")
    def phase(self):
        h=self.h;flags=[]
        for path,old,new in self.files:
            actual=h.root_bytes(path)
            if path==self.old.panel.drop and actual==self.enabled_panel:
                require(exists(ACCEPT),"panel_enabled_without_acceptance")
                actual=new
            require(actual in (old,new),"unexpected_selection_file")
            flags.append(actual==new)
        return phase(tuple(flags))
    def idle(self):
        h=self.h
        # Existing supervisor's stale N2 proof is reused. Never recover/modify
        # that canary or permit a new GET. Exact live motor proof is separate.
        for u in ("cia-j1-rest-hourly","cia-post-collection","cia-collection-supervisor","cia-paper-recovery-d655"):
            state=h.show(u+".service","ActiveState")
            if u=="cia-j1-rest-hourly" and state=="failed":
                require(h.show(u+".service","Result")=="exit-code" and
                    h.show(u+".service","ExecMainStatus")=="65" and
                    h.show(u+".service","MainPID")=="0","legacy_rest_failure_unverified")
                proof=h.owner(h.VENV,"-B","-c",
                    "import time;from scripts.run_j3_local_supervisor_d558 import stale_n2_local_no_get_proven as f;print(f(int(time.time())//3600*3600000))",
                    cwd=BACKUP,timeout=15)
                require(proof.strip()==b"True","legacy_rest_failure_unverified")
            else:require(state=="inactive","competing_service_active")
            require(h.show(u+".timer","ActiveState")=="active","required_timer_inactive")
            require(utc_timestamp(h.show(u+".timer","NextElapseUSecRealtime"))-time.time()>120,
                    "hour_boundary_too_close")
        require(not h.cmd(h.CTL,"list-units","--type=service","--state=active,activating,deactivating",
             "--no-legend","--plain","cia-j1-n50-ws*.service","cia-j3-research@*.service",
             "cia-j3-history-*.service","cia-j1-n50-managed.service","agente-financeiro-admin-*.service",
             SERVICE).strip(),"competing_research_or_admin_active")
    def backup_config(self,selected,*,loaded=True):
        h=self.h;m=self.m
        want=self.new_service if selected else self.old_service
        require(h.root_bytes(self.service)==want and h.root_bytes(self.timer)==self.old_timer,"backup_bytes")
        for unit,path in ((m.SERVICE,self.service),(m.TIMER,self.timer)):
            require(h.show(unit,"FragmentPath")==str(path) and not h.show(unit,"DropInPaths"),"backup_unit_override")
        require(h.show(m.TIMER,"ActiveState")=="active" and h.show(m.TIMER,"UnitFileState")=="enabled","backup_timer_inactive")
        if loaded:
            require(h.show(m.SERVICE,"WorkingDirectory")==str(BACKUP if selected else m.RECOVERY/"repo")
                    and h.show(m.SERVICE,"NeedDaemonReload")=="no" and h.show(m.TIMER,"NeedDaemonReload")=="no"
                    and all(h.show(m.SERVICE,k)==v for k,v in (("User",h.OWNER),("Group",h.OWNER),
                    ("PrivateNetwork","yes"),("ProtectHome","read-only"),("ProtectSystem","strict"),
                    ("NoNewPrivileges","yes"),("StateDirectory","cia-paper-recovery-d655"))),"backup_loaded_contract")
    def panel_args(self,enabled=False):
        return self.old.panel.base.args(True)+((FLAG,) if enabled else ())
    def panel_config(self,selected,*,loaded=True):
        if not selected:return self.old.unit(True,True,loaded=loaded)
        h=self.h;m=self.m;want=h.root_bytes(self.old.panel.drop)
        require(want in (self.new_panel,self.enabled_panel),"panel_override_changed")
        enabled=want==self.enabled_panel
        require(not enabled or exists(ACCEPT),"panel_enabled_without_acceptance")
        raw=h.cmd(h.CTL,"cat",h.PANEL)
        require(raw.count(want)==1 and h.sha(raw.replace(want,self.old.old_panel))==m.OLD_PANEL_CONFIG,
                "panel_nonwork_config_changed")
        if loaded:
            require(h.show(h.PANEL,"WorkingDirectory")==str(PANEL)
                    and h.unit_args(h.show(h.PANEL,"ExecStart"))==self.panel_args(enabled)
                    and h.show(h.PANEL,"User")==h.OWNER and h.show(h.PANEL,"Group")==h.OWNER
                    and h.show(h.PANEL,"MemoryMax")=="201326592"
                    and h.show(h.PANEL,"NoNewPrivileges")=="yes" and h.show(h.PANEL,"NeedDaemonReload")=="no",
                    "panel_loaded_contract")
        return enabled
    def motor_config(self,selected,*,loaded=True):
        if not selected:return self.old.unit(False,True,loaded=loaded)
        h=self.h;m=self.m;want=self.new_motor
        require(h.root_bytes(h.M_DROP)==want,"motor_override_changed")
        raw=h.cmd(h.CTL,"cat",h.MOTOR)
        require(raw.count(want)==1 and h.sha(raw.replace(want,self.old.old_motor))==m.OLD_MOTOR_CONFIG,
                "motor_nonwork_config_changed")
        if loaded:
            require(h.show(h.MOTOR,"WorkingDirectory")==str(MOTOR)
                    and h.unit_args(h.show(h.MOTOR,"ExecStart"))==h.OLD_ARGS+h.FLAGS+(self.old.d650.FLAG,)
                    and h.show(h.MOTOR,"User")==h.OWNER and h.show(h.MOTOR,"Group")==h.OWNER
                    and h.show(h.MOTOR,"MemoryMax")=="671088640"
                    and h.show(h.MOTOR,"NoNewPrivileges")=="yes" and h.show(h.MOTOR,"NeedDaemonReload")=="no",
                    "motor_loaded_contract")
    def panel_runtime(self,selected):
        if not selected:return self.old.panel_runtime(True)
        h=self.h;enabled=self.panel_config(True)
        pid=h.show(h.PANEL,"MainPID")
        require(h.show(h.PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0,"panel_inactive")
        proc=Path("/proc")/pid
        require(proc.joinpath("cwd").resolve(strict=True)==PANEL and
                proc.joinpath("cmdline").read_bytes()==h.expected_argv(self.panel_args(enabled)),"panel_runtime")
        self.old.panel.p.PanelRelease(h).listener()
        require(h.show(h.PANEL,"MainPID")==pid,"panel_transition")
    def ensure_panel(self,selected):
        h=self.h;self.panel_config(selected,loaded=False)
        if h.show(h.PANEL,"NeedDaemonReload")=="yes":h.cmd(h.CTL,"daemon-reload",timeout=45)
        try:self.panel_runtime(selected);return
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):pass
        h.cmd(h.CTL,"stop",h.PANEL,timeout=30);h.cmd(h.CTL,"start",h.PANEL,timeout=30)
        end=time.monotonic()+25
        while True:
            try:self.panel_runtime(selected);return
            except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=end:raise Stop("panel_not_ready")
                time.sleep(.5)
    def proof(self,selected=False,prefix=None):
        h=self.h;args=("--selected","--prefix-cohorts",str(prefix["prefix_cohorts"])) if selected else ()
        d=json.loads(h.owner(h.VENV,"-B","-m","scripts.preflight_cross_release_d662",*args,cwd=BACKUP,timeout=100))
        require(d["status"]=="d662_cross_repin_preflight" and d["old_marker"]==self.old_marker
                and d["marker"]==self.new_marker and d["read_only"] is True and d["state_file_unchanged"] is True
                and d["public_gets"]==0 and d["orders_sent"] is False and type(d["runtime_verified"]) is bool,
                "cross_preflight_invalid")
        actual={k:d[k] for k in PREFIX}
        self.old.prior.validate_prefix(actual)
        if selected:require(actual==prefix,"funding_prefix_changed")
        else:require(d["runtime_verified"] is True and h.selection_eligible(d["motor_compatibility"],compatible_held=True),
                     "motor_not_eligible")
        return d,actual
    def pair(self,motor,panel):
        h=self.h
        raw=h.owner(h.VENV,"-B","-c",
            "import json;from scripts import create_paper_recovery_d655 as r;print(json.dumps(r.runtime_pair(r.sup.read_activation())))",
            cwd=BACKUP,timeout=35)
        require(json.loads(raw)==[motor,panel],"backup_runtime_pair_mismatch")
    def snapshot(self,prefix,selected):
        if not selected:return self.old.snapshot(prefix,True)
        self.panel_runtime(True);h=self.h;panel=self.old.panel;p=panel.p
        d=p.snapshot_panel(modern=True);control=panel.base.owner_control()
        require(panel.d646.control_report(p.readonly(p.data("/api/paper-entry-control")),enabled=True)==control,"control_readback")
        for route,name in (("/","profile-lab.html"),("/profile-lab.js","profile-lab.js"),("/annual-results.js","annual-results.js")):
            require(p.get(route)==h.root_bytes(PANEL/"web/app"/name),"panel_asset_mismatch")
        trades=p.readonly(p.data("/api/paper-trades"))
        self.old.d651.check_trades(trades,d["finance"],d["positions"]);self.g.check_gross(trades)
        session=p.readonly(p.data("/api/paper-session?limit=10"))
        require(trades["history_revision"]==session["history_revision"] and trades["positions"]==session["position_count"],"history_transition")
        queue=p.readonly(p.data("/api/cross-benchmarks"))
        require(queue["schema"]=="d660-benchmark-request-v1" and type(queue["drafts"]) is list
                and queue["this_request_starts_market_work"] is False,"cross_queue_readback")
        for route in ("/api/paper-trades","/api/paper-entry-control","/api/cross-benchmarks"):
            require(p.data(route,403,host="untrusted.invalid").get("status")=="loopback_only","host_validation")
        return {"profile":d["profile"],"archive":h.sha(h.canonical(d["archive"])),
                "annual":h.sha(h.canonical(d["annual"])),"positions":d["positions"],
                "intents":d["intents"],"finance":panel.d646.finance_counts(d["finance"],prefix),"control":control}
    def record(self,prefix,before):
        h=self.h
        return {"schema":"d662-cross-selection-v1","pins":[list(x) for x in PINS],
            "prefix":prefix,"before":before,"files":[[str(p),h.sha(a),h.sha(b)] for p,a,b in self.files],
            "orders_sent":False,"motor_restart_requested":False,"market_work_requested":False}
    def read_record(self):
        h=self.h;raw=h.root_bytes(INTENT);d=json.loads(raw)
        require(raw==h.canonical(self.record(d["prefix"],d["before"])),"intent_conflict")
        self.old.prior.validate_prefix(d["prefix"])
        return d
    def receipt(self,record):
        return self.h.canonical({"schema":"d662-cross-selection-receipt-v1",
          "intent_sha256":self.h.sha(self.h.canonical(record)),"pins":[list(x) for x in PINS],
          "backup_timer_preserved":True,"profile_modified":False,"funding_reset":False,
          "motor_restart_requested":False,"orders_sent":False,"market_work_requested":False})
    def worker_units(self):
        h=self.h;src=WORKER/"repo"/UNIT_DIR
        for name in (SERVICE,TIMER):
            target=h.SYSTEM/name;raw=h.root_bytes(src/name)
            if exists(target):require(h.root_bytes(target)==raw,"worker_unit_conflict")
            else:h.atomic_file(target,raw)
        h.cmd("/usr/bin/systemd-analyze","verify",h.SYSTEM/SERVICE,h.SYSTEM/TIMER,timeout=45)
        h.cmd(h.CTL,"daemon-reload",timeout=45)
        require(h.show(SERVICE,"WorkingDirectory")==str(WORKER/"repo") and
                all(h.show(SERVICE,k)==v for k,v in (("User",h.OWNER),("Group",h.OWNER),
                ("PrivateNetwork","yes"),("ProtectHome","read-only"),("ProtectSystem","strict"),
                ("MemoryMax","1073741824"),("NoNewPrivileges","yes"))),"worker_sandbox_contract")
        for name in (SERVICE,TIMER):
            require(h.show(name,"FragmentPath")==str(h.SYSTEM/name) and not h.show(name,"DropInPaths"),"worker_unit_override")
        if not exists(ACCEPT):
            require(h.show(TIMER,"ActiveState")=="inactive" and h.show(TIMER,"UnitFileState")=="disabled"
                    and h.show(SERVICE,"ActiveState")=="inactive","worker_not_disabled")
    def rollback_pre_motor(self):
        h=self.h;n=self.phase()
        require(n<=3 and not exists(RECEIPT) and not exists(ACCEPT),"rollback_boundary")
        if n==3:
            require(h.motor_identity()[2]==self.m.MOTOR,"marker_recovery_runtime")
            h.atomic_file(h.ACTIVATION,h.canonical(self.old_marker),replace=True);n=2
        if n==2:
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            require(self.phase()==2,"panel_rollback_boundary")
            h.atomic_file(self.old.panel.drop,self.old_panel,replace=True)
            h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.ensure_panel(False)
        # Keep the already selected compatible backup; no backup timer change.
        self.backup_config(self.phase()==1)
        if self.phase()==1:self.pair(self.m.MOTOR_PIN,self.m.PANEL_PIN)
    def publish(self):
        h=self.h;self.static()
        with h.existing_owner_lock(h.HOME/"d539-history.lock"),h.existing_owner_lock(self.old.prior.d641.PROFILE_LOCK):
            self.idle();n=self.phase()
            require(not exists(ACCEPT),"already_accepted_use_status")
            if exists(INTENT):record=self.read_record()
            else:
                require(n==0 and not exists(RECEIPT),"selection_without_intent")
                self.old.panel.p.idle_research();self.ensure_panel(False);self.motor_config(False)
                proof,prefix=self.proof();before=self.snapshot(prefix,False)
                require(before["profile"]==proof["profile_sha256"],"profile_changed")
                record=self.record(prefix,before);h.atomic_file(INTENT,h.canonical(record))
            prefix=record["prefix"]
            self.worker_units()
            if exists(RECEIPT):
                require(n==4 and h.root_bytes(RECEIPT)==self.receipt(record),"receipt_conflict")
            else:
                try:
                    if n==3:
                        require(h.motor_identity()[2]==self.m.MOTOR,"marker_recovery_runtime")
                        h.atomic_file(h.ACTIVATION,h.canonical(self.old_marker),replace=True);n=2
                    if n==0:
                        self.backup_config(False);self.idle()
                        h.atomic_file(self.service,self.new_service,replace=True)
                        h.cmd("/usr/bin/systemd-analyze","verify",self.service,self.timer,timeout=45)
                        h.cmd(h.CTL,"daemon-reload",timeout=45);n=1
                    if n==1:
                        self.backup_config(True);self.ensure_panel(False)
                        self.pair(self.m.MOTOR_PIN,self.m.PANEL_PIN)
                        self.old.panel.compatible(record["before"],self.snapshot(prefix,False))
                        self.old.panel.p.idle_research();self.idle()
                        h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
                        require(self.phase()==1,"panel_selection_conflict")
                        h.atomic_file(self.old.panel.drop,self.new_panel,replace=True)
                        h.cmd(h.CTL,"daemon-reload",timeout=45);n=2
                    if n==2:
                        self.ensure_panel(True);self.pair(self.m.MOTOR_PIN,PANEL_PIN)
                        self.old.panel.compatible(record["before"],self.snapshot(prefix,True))
                        self.motor_config(False);self.idle();identity=h.motor_identity()
                        fresh,current=self.proof()
                        require(fresh["profile_sha256"]==record["before"]["profile"] and
                                current["authorization_sha256"]==prefix["authorization_sha256"] and
                                all(current[k]>=prefix[k] for k in PREFIX[2:]),"preselection_changed")
                        require(h.motor_identity()==identity and identity[2]==self.m.MOTOR,"natural_rollover")
                        h.atomic_file(h.ACTIVATION,h.canonical(self.new_marker),replace=True)
                        require(self.phase()==3,"marker_selection_conflict")
                        h.atomic_file(h.M_DROP,self.new_motor,replace=True)
                        h.cmd(h.CTL,"daemon-reload",timeout=45)
                    require(self.phase()==4,"selection_incomplete")
                    if h.show(h.MOTOR,"NeedDaemonReload")=="yes":h.cmd(h.CTL,"daemon-reload",timeout=45)
                    self.motor_config(True);self.backup_config(True);self.ensure_panel(True)
                    verified,_=self.proof(True,prefix);after=self.snapshot(prefix,True)
                    self.old.panel.compatible(record["before"],after)
                    require(verified["profile_sha256"]==after["profile"]==record["before"]["profile"],"profile_changed")
                    if verified["runtime_verified"]:self.pair(MOTOR_PIN,PANEL_PIN)
                    h.atomic_file(RECEIPT,self.receipt(record))
                except BaseException:
                    if self.phase()<4:self.rollback_pre_motor()
                    raise
            verified,_=self.proof(True,prefix)
            print("D662_SELECTION=PASS")
            print("D662_MOTOR_RUNTIME="+("VERIFIED" if verified["runtime_verified"] else "PENDING_NATURAL_ROLLOVER"))
            print("D662_BACKUP_TIMER=PRESERVED")
            print("D662_WORKER=DISABLED_UNTIL_ACCEPTANCE")
            print("D662_ORDERS_SENT=NO")
    def acceptance(self):
        h=self.h;self.static()
        with h.existing_owner_lock(h.HOME/"d539-history.lock"),h.existing_owner_lock(self.old.prior.d641.PROFILE_LOCK):
            self.idle();record=self.read_record()
            require(self.phase()==4 and h.root_bytes(RECEIPT)==self.receipt(record),"publication_incomplete")
            verified,_=self.proof(True,record["prefix"])
            require(verified["runtime_verified"] is True,"motor_runtime_not_verified")
            self.pair(MOTOR_PIN,PANEL_PIN);self.backup_config(True);self.ensure_panel(True)
            self.worker_units()
            marker=h.canonical({"schema":"d662-explicit-functional-acceptance-v1","publication_sha256":h.sha(h.root_bytes(RECEIPT)),
                     "worker":WORKER_PIN,"orders_sent":False,"market_work_requested":False})
            if exists(ACCEPT):require(h.root_bytes(ACCEPT)==marker,"acceptance_conflict")
            else:h.atomic_file(ACCEPT,marker)
            try:
                if h.root_bytes(self.old.panel.drop)==self.new_panel:
                    h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
                    h.atomic_file(self.old.panel.drop,self.enabled_panel,replace=True)
                    h.cmd(h.CTL,"daemon-reload",timeout=45)
                self.ensure_panel(True)
                h.cmd(h.CTL,"enable","--now",TIMER,timeout=45)
                require(h.show(TIMER,"ActiveState")=="active" and h.show(TIMER,"UnitFileState")=="enabled",
                        "worker_timer_not_enabled")
            except BaseException:
                # Prevent new requests and scheduled starts; retain receipt for
                # safe explicit retry. Never erase requests or replay results.
                h.cmd(h.CTL,"disable","--now",TIMER,timeout=45)
                if h.root_bytes(self.old.panel.drop)==self.enabled_panel:
                    h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
                    h.atomic_file(self.old.panel.drop,self.new_panel,replace=True)
                    h.cmd(h.CTL,"daemon-reload",timeout=45);self.ensure_panel(True)
                raise
            print("D662_OFFLINE_REQUESTS=ENABLED")
            print("D662_MARKET_WORK_REQUESTED=NO")
            print("D662_ORDERS_SENT=NO")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--confirm-reviewed-cross-paper",action="store_true")
    mode.add_argument("--confirm-functional-acceptance",action="store_true")
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("motor",choices=(MOTOR_PIN,));p.add_argument("panel",choices=(PANEL_PIN,))
    p.add_argument("backup",choices=(BACKUP_PIN,));p.add_argument("worker",choices=(WORKER_PIN,))
    a=p.parse_args(argv)
    try:
        gate();os.umask(0o022);g,m,old=load_previous();r=Release(g,m,old);h=r.h
        lock=old.prior.d641.LOCK
        os.mkdir(lock,0o700)
        try:
            r.stage()
            if a.confirm_functional_acceptance:r.acceptance()
            else:r.publish()
        finally:os.rmdir(lock)
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,ArithmeticError,subprocess.SubprocessError) as e:
        print("D662_STOP="+(m.error_reason(e) if "m" in locals() else type(e).__name__),file=sys.stderr)
        return 65
    return 0

if __name__=="__main__":raise SystemExit(main())
