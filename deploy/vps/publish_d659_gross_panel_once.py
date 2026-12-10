#!/usr/bin/python3
"""D659 local visual/admin gate: publish isolated gross panel and backup compatibility.

The backup successor accepts the exact old and new panel, so it is selected
first. No restart of motor, backup run, timer reschedule, or ledger write.
"""
from __future__ import annotations

import argparse
from collections import Counter,defaultdict
from datetime import datetime,timezone
from decimal import Decimal,localcontext
from hashlib import sha1
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from types import SimpleNamespace

PREVIOUS="459620cf2667dc5b1457289d1987968f509598a7"
HELPER_BLOB="9f2372f837ff42f17bd1c14dd8be80154286f380"
PANEL_PIN="77c016ef0611bfc08decbf3eaf00abfe2510728f"
PANEL_TREE="60da3c83f0407d2ff7a19f60b12bf3350fa17012"
BACKUP_PIN="25b389e43b247ccc854a0a19a26535921ad96f23"
BACKUP_TREE="970904b866f2d951934066d72ac1e7d8d5f4f5c8"
PANEL_BLOBS={
    "web/app/profile-lab.html":"0de1f5e214063b69f7fc92be7817f37d1eead647",
    "web/app/profile-lab.js":"408ae56a0b51dd38d0ccfbc699995622fbe0ca2d",
    "crypto_intelligence_agent/paper_trade_dashboard_d649.py":"6ab25b2e612f4ede333c487912aced9aa05ddc38",
}
BACKUP_BLOBS={"scripts/create_paper_recovery_d655.py":"98bcdfc47915c9929c35634dfda39b290875e834"}
PANEL=Path("/opt/cia-paper-product/d659-panel-repo")
BACKUP=Path("/opt/cia-paper-recovery-d655/d659-repo")
BASE=Path("/opt/cia-paper-product")
INTENT=BASE/"d659-gross-selection-intent.json"
RECEIPT=BASE/"d659-gross-publication-receipt.json"
ANCHORS={
    Path("/opt/cia-collection-supervisor/d655-completion-intent.json"):"0b1bd1c891119bbe765839e6d85d86e752d47e27d89b03b0aaa51f6c6b1f9104",
    Path("/opt/cia-collection-supervisor/d655-first-recovery-receipt.json"):"891cfc10db4d5f638f1be732c955836919f4afbfbab3a41f6ba5dfbe03ef7550",
    Path("/opt/cia-collection-supervisor/d655-completion-receipt.json"):"5980d734362d9e461206ac45460ada54bf8e82dfe2952125b7ebe95fcce7a4ff",
}
ZERO=Decimal(0)

class Stop(RuntimeError):pass

def require(ok,reason):
    if not ok:raise Stop(reason)

def exists(path):return path.exists() or path.is_symlink()

def gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0 and
            sys.stdin.isatty() and sys.stdout.isatty() and socket.gethostname()=="srv1319424",
            "local_admin_visual_gate_required")

def load_previous():
    url=("https://raw.githubusercontent.com/leandrosilveiradepaula/crypto-intelligence-agent/"
         +PREVIOUS+"/deploy/vps/publish_d655_completion_once.py")
    raw=subprocess.run(("/usr/bin/curl","--fail","--silent","--show-error","--location",
        "--proto","=https","--proto-redir","=https","--max-time","90","--max-filesize","100000",url),
        capture_output=True,check=True,timeout=95).stdout
    require(0<len(raw)<=100000 and sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,
        "d655_helper_pin")
    ns={"__name__":"pinned_d655_release","__file__":"pinned_d655.py"}
    exec(compile(raw,"pinned_d655.py","exec"),ns)
    m=SimpleNamespace(**ns)
    d650=m.load_helper();d651,panel=d650.load_previous()
    return m,m.Release(d650,d651,panel)

def phase(panel_selected,backup_selected):
    require((panel_selected,backup_selected) in ((False,False),(False,True),(True,True)),
            "backup_must_precede_panel")
    return int(panel_selected)+int(backup_selected)

def check_gross(report):
    """Reconcile the optional gross view without trusting client arithmetic."""
    with localcontext() as ctx:
        ctx.prec=100
        rows=report["rows"];g=report["gross_view"]
        sums=Counter();tot=profit=loss=active=ZERO
        assets=defaultdict(lambda:[0,ZERO]);groups=defaultdict(lambda:ZERO)
        for row in rows:
            v=Decimal(row["gross_quote"]);require(v.is_finite(),"gross_nonfinite")
            if row["status"]=="CLOSED":
                outcome="winner" if v>0 else "loser" if v<0 else "flat"
                sums[outcome]+=1;tot+=v;profit+=max(v,ZERO);loss+=min(v,ZERO)
                assets[row["symbol"]][0]+=1;assets[row["symbol"]][1]+=v
                groups[row["closed_at_ms"]]+=v
            else:outcome="active";active+=v
            require(row["gross_outcome"]==outcome,"gross_row_outcome")
        require(all(g[k]==sums[k] for k in ("winner","loser","flat"))
                and sum(sums.values())==report["closed"] and len(rows)==report["positions"]
                and len(rows)-sum(sums.values())==report["open"],"gross_counts")
        for k,v in (("closed_result_quote",tot),("closed_profit_quote",profit),
                    ("closed_loss_quote",loss),("active_realized_quote",active)):
            require(Decimal(g[k])==v,"gross_amount_mismatch")
        require(tot+active==Decimal(report["gross_realized_quote"]),"gross_total_mismatch")
        require(len(g["assets"])==len(assets) and
            {a["symbol"]:[a["closed"],Decimal(a["gross_quote"])] for a in g["assets"]}==dict(assets),
            "gross_assets_mismatch")
        running=ZERO;curve=[]
        for at,v in sorted(groups.items()):
            running+=v;curve.append((at,running))
        require([(p["closed_at_ms"],Decimal(p["closed_gross_quote"])) for p in g["curve"]]==curve,
                "gross_curve_mismatch")
    return True

class Release:
    def __init__(self,m,old):
        self.m=m;self.old=old;self.h=old.h
        self.drop=old.panel.drop;self.old_drop=old.new_panel
        self.new_drop=m.replace_work(self.old_drop,m.PANEL,PANEL)
        self.service=self.h.SYSTEM/m.SERVICE
        self.timer=self.h.SYSTEM/m.TIMER
        self.old_service=self.h.root_bytes(m.RECOVERY/"repo/deploy/vps"/m.SERVICE)
        self.new_service=m.replace_work(self.old_service,m.RECOVERY/"repo",BACKUP)
        self.old_timer=self.h.root_bytes(m.RECOVERY/"repo/deploy/vps"/m.TIMER)

    def stage(self):
        h=self.h;h.stage(PANEL,PANEL_PIN,PANEL_TREE);h.stage(BACKUP,BACKUP_PIN,BACKUP_TREE)

    def static(self):
        m=self.m;h=self.h;self.old.static()
        for p,d in ANCHORS.items():require(h.sha(h.root_bytes(p))==d,"d655_anchor_changed")
        for p,_,expected in self.old.files[1:]:
            require(h.root_bytes(p)==expected,"motor_selection_changed")
        for old,new,pin,tree,blobs in ((m.PANEL,PANEL,PANEL_PIN,PANEL_TREE,PANEL_BLOBS),
                 (m.RECOVERY/"repo",BACKUP,BACKUP_PIN,BACKUP_TREE,BACKUP_BLOBS)):
            h.pin(new,pin,tree);h.verify_tree_as_owner(new,pin,tree)
            maps=[self.old.d650.tree_map(h.cmd(h.GIT,"-C",p,"ls-tree","-r","-z","HEAD"))
                  for p in (old,new)]
            m.exact_delta(*maps,blobs)
        self.old.unit(False,True)

    def phase(self):
        h=self.h;a=h.root_bytes(self.drop);b=h.root_bytes(self.service)
        require(a in (self.old_drop,self.new_drop) and b in (self.old_service,self.new_service)
                and h.root_bytes(self.timer)==self.old_timer,"unexpected_unit_bytes")
        return phase(a==self.new_drop,b==self.new_service)

    def idle(self):
        h=self.h;m=self.m
        h.j1_ready()
        require(h.show(m.SERVICE,"ActiveState")=="inactive","competing_service_active")
        stamp=h.show(m.TIMER,"NextElapseUSecRealtime")
        require(stamp.endswith(" UTC"),"backup_schedule_unrecognized")
        next_run=datetime.strptime(stamp,"%a %Y-%m-%d %H:%M:%S %Z").replace(tzinfo=timezone.utc).timestamp()
        require(next_run-time.time()>180,"hour_boundary_too_close")

    def backup_config(self,new,*,loaded=True):
        h=self.h;m=self.m;want=self.new_service if new else self.old_service
        require(h.root_bytes(self.service)==want and h.root_bytes(self.timer)==self.old_timer,
                "backup_config_changed")
        for unit,path in ((m.SERVICE,self.service),(m.TIMER,self.timer)):
            require(h.show(unit,"FragmentPath")==str(path) and not h.show(unit,"DropInPaths"),
                    "backup_unit_override")
        require(h.show(m.TIMER,"ActiveState")=="active" and h.show(m.TIMER,"UnitFileState")=="enabled",
                "backup_timer_not_active")
        if loaded:
            require(h.show(m.SERVICE,"WorkingDirectory")==str(BACKUP if new else m.RECOVERY/"repo")
                    and h.show(m.SERVICE,"NeedDaemonReload")=="no" and h.show(m.TIMER,"NeedDaemonReload")=="no"
                    and all(h.show(m.SERVICE,k)==v for k,v in (
                        ("User",h.OWNER),("Group",h.OWNER),("PrivateNetwork","yes"),
                        ("ProtectHome","read-only"),("ProtectSystem","strict"),("NoNewPrivileges","yes"),
                        ("StateDirectory","cia-paper-recovery-d655"))),"backup_loaded_contract")

    def ensure_backup(self,new):
        h=self.h;m=self.m;self.backup_config(new,loaded=False)
        if h.show(m.SERVICE,"NeedDaemonReload")=="yes" or h.show(m.TIMER,"NeedDaemonReload")=="yes":
            h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.backup_config(new)

    def panel_config(self,new,*,loaded=True):
        if not new:return self.old.unit(True,True,loaded=loaded)
        h=self.h;m=self.m;want=self.new_drop
        require(h.root_bytes(self.drop)==want,"panel_override_changed")
        raw=h.cmd(h.CTL,"cat",h.PANEL)
        require(raw.count(want)==1 and h.sha(raw.replace(want,self.old.old_panel))==m.OLD_PANEL_CONFIG,
                "panel_nonwork_config_changed")
        if loaded:
            require(h.show(h.PANEL,"WorkingDirectory")==str(PANEL)
                    and h.unit_args(h.show(h.PANEL,"ExecStart"))==self.old.panel.base.args(True)
                    and h.show(h.PANEL,"User")==h.OWNER and h.show(h.PANEL,"Group")==h.OWNER
                    and h.show(h.PANEL,"MemoryMax")=="201326592"
                    and h.show(h.PANEL,"NoNewPrivileges")=="yes" and h.show(h.PANEL,"NeedDaemonReload")=="no",
                    "panel_loaded_contract")

    def runtime(self,new):
        if not new:return self.old.panel_runtime(True)
        self.panel_config(True);h=self.h;pid=h.show(h.PANEL,"MainPID")
        require(h.show(h.PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0,"panel_inactive")
        proc=Path("/proc")/pid
        require(proc.joinpath("cwd").resolve(strict=True)==PANEL and
                proc.joinpath("cmdline").read_bytes()==h.expected_argv(self.old.panel.base.args(True)),
                "panel_runtime_changed")
        self.old.panel.p.PanelRelease(h).listener()
        require(h.show(h.PANEL,"MainPID")==pid,"panel_transition")

    def ensure_panel(self,new):
        h=self.h;self.panel_config(new,loaded=False)
        if h.show(h.PANEL,"NeedDaemonReload")=="yes":h.cmd(h.CTL,"daemon-reload",timeout=45)
        try:self.runtime(new);return
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):pass
        h.cmd(h.CTL,"stop",h.PANEL,timeout=30);h.cmd(h.CTL,"start",h.PANEL,timeout=30)
        end=time.monotonic()+25
        while True:
            try:self.runtime(new);return
            except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=end:raise Stop("panel_not_ready")
                time.sleep(.5)

    def snapshot(self,prefix,new):
        if not new:return self.old.snapshot(prefix,True)
        self.runtime(True)
        h=self.h;panel=self.old.panel;p=panel.p
        d=p.snapshot_panel(modern=True);control=panel.base.owner_control()
        require(panel.d646.control_report(p.readonly(p.data("/api/paper-entry-control")),enabled=True)==control,
                "control_readback")
        for route,name in (("/","profile-lab.html"),("/profile-lab.js","profile-lab.js"),("/annual-results.js","annual-results.js")):
            require(p.get(route)==h.root_bytes(PANEL/"web/app"/name),"panel_asset_mismatch")
        trades=p.readonly(p.data("/api/paper-trades"))
        self.old.d651.check_trades(trades,d["finance"],d["positions"]);check_gross(trades)
        session=p.readonly(p.data("/api/paper-session?limit=10"))
        require(trades["history_revision"]==session["history_revision"] and
                trades["positions"]==session["position_count"],"history_changed_during_readback")
        for route in ("/api/paper-trades","/api/paper-entry-control"):
            require(p.data(route,403,host="untrusted.invalid").get("status")=="loopback_only","host_validation")
        return {"profile":d["profile"],"archive":h.sha(h.canonical(d["archive"])),
                "annual":h.sha(h.canonical(d["annual"])),"positions":d["positions"],"intents":d["intents"],
                "finance":panel.d646.finance_counts(d["finance"],prefix),"control":control}

    def pair(self,new):
        h=self.h;m=self.m
        raw=h.owner(h.VENV,"-B","-c",
            "import json;from scripts import create_paper_recovery_d655 as r;"
            "print(json.dumps(r.runtime_pair(r.sup.decode_activation(r.sup._root_bytes(r.sup.ACTIVATION,4096)))))",
            cwd=BACKUP,timeout=35)
        require(json.loads(raw)==[m.MOTOR_PIN,PANEL_PIN if new else m.PANEL_PIN],"backup_runtime_pair_mismatch")

    def intent(self,before):
        h=self.h
        return {"schema":"d659-gross-panel-intent-v1","panel":PANEL_PIN,"panel_tree":PANEL_TREE,
                "backup":BACKUP_PIN,"backup_tree":BACKUP_TREE,"motor":self.m.MOTOR_PIN,
                "old_panel_drop":h.sha(self.old_drop),"new_panel_drop":h.sha(self.new_drop),
                "old_backup_unit":h.sha(self.old_service),"new_backup_unit":h.sha(self.new_service),
                "timer":h.sha(self.old_timer),"before":before,"orders_sent":False}

    def read_intent(self):
        h=self.h;raw=h.root_bytes(INTENT);d=json.loads(raw)
        require(raw==h.canonical(self.intent(d["before"])),"selection_intent_conflict")
        return d

    def receipt(self,record):
        h=self.h
        return h.canonical({"schema":"d659-gross-panel-receipt-v1","intent_sha256":h.sha(h.canonical(record)),
            "panel":PANEL_PIN,"panel_tree":PANEL_TREE,"backup":BACKUP_PIN,"backup_tree":BACKUP_TREE,
            "motor":self.m.MOTOR_PIN,"backup_timer_preserved":True,"backup_run_requested":False,
            "profile_modified":False,"funding_reset":False,"motor_restart_requested":False,"orders_sent":False})

    def rollback(self):
        h=self.h;n=self.phase()
        if n==2:
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            require(self.phase()==2,"rollback_boundary")
            h.atomic_file(self.drop,self.old_drop,replace=True)
            h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.ensure_panel(False)
        # Compatible successor backup remains safe with the restored D655 panel.
        self.ensure_backup(self.phase()==1)
        if self.phase()==1:self.pair(False)

    def publish(self):
        h=self.h;m=self.m;self.static()
        with h.existing_owner_lock(h.HOME/"d539-history.lock"),h.existing_owner_lock(self.old.prior.d641.PROFILE_LOCK):
            self.idle();n=self.phase()
            prefix=self.old.read_intent()["prefix"]
            proof,_=self.old.proof(prefix);require(proof["runtime_verified"] is True,"motor_runtime_not_verified")
            self.ensure_backup(n>=1)
            if exists(INTENT):record=self.read_intent()
            else:
                require(n==0 and not exists(RECEIPT),"selection_without_intent")
                self.ensure_panel(False);self.old.panel.p.idle_research()
                before=self.snapshot(prefix,False);require(before["profile"]==proof["profile_sha256"],"profile_changed")
                record=self.intent(before);h.atomic_file(INTENT,h.canonical(record))
            if exists(RECEIPT):
                require(n==2 and h.root_bytes(RECEIPT)==self.receipt(record),"publication_receipt_conflict")
                self.runtime(True);self.pair(True);self.snapshot(prefix,True)
                print("D659_ALREADY_SELECTED=YES");return
            try:
                if n==0:
                    self.idle();require(self.phase()==0,"backup_selection_conflict")
                    h.atomic_file(self.service,self.new_service,replace=True)
                    h.cmd("/usr/bin/systemd-analyze","verify",self.service,self.timer,timeout=45)
                    h.cmd(h.CTL,"daemon-reload",timeout=45)
                    self.ensure_backup(True);n=1
                if n==1:
                    self.ensure_panel(False);self.pair(False)
                    self.old.panel.compatible(record["before"],self.snapshot(prefix,False))
                    self.old.panel.p.idle_research();self.idle()
                    h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
                    require(self.phase()==1,"panel_selection_conflict")
                    h.atomic_file(self.drop,self.new_drop,replace=True)
                    h.cmd(h.CTL,"daemon-reload",timeout=45)
                require(self.phase()==2,"selection_incomplete")
                self.ensure_panel(True);self.ensure_backup(True);self.pair(True)
                after=self.snapshot(prefix,True);self.old.panel.compatible(record["before"],after)
                require(proof["profile_sha256"]==after["profile"] and
                        all(h.root_bytes(p)==expected for p,_,expected in self.old.files[1:]),
                        "nonpanel_state_changed")
                self.old.unit(False,True)
                h.atomic_file(RECEIPT,self.receipt(record))
            except BaseException:
                if not exists(RECEIPT):
                    self.rollback()
                    print("D659_PANEL_ROLLBACK=RESTORED",file=sys.stderr)
                raise
        print("D659_GROSS_PANEL=PASS")
        print("D659_BACKUP_TIMER=PRESERVED")
        print("D659_MOTOR_RESTARTED=NO")
        print("D659_PROFILE_MODIFIED=NO")
        print("D659_ORDERS_SENT=NO")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-gross-panel",action="store_true",required=True)
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("panel",choices=(PANEL_PIN,));p.add_argument("backup",choices=(BACKUP_PIN,))
    p.parse_args(argv)
    m=None
    try:
        gate();os.umask(0o022);m,old=load_previous()
        release=Release(m,old);lock=old.prior.d641.LOCK;deadline=time.monotonic()+900
        while True:
            try:
                os.mkdir(lock,0o700)
                try:release.stage();release.publish()
                finally:os.rmdir(lock)
                break
            except (OSError,ValueError,KeyError,TypeError,RuntimeError,ArithmeticError,subprocess.SubprocessError) as exc:
                if not m.contention(exc) or time.monotonic()>=deadline:raise
                print("D659_RESOURCE_BUSY="+m.error_reason(exc)+"; retrying",flush=True);time.sleep(10)
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,ArithmeticError,subprocess.SubprocessError) as exc:
        print("D659_STOP="+(m.error_reason(exc) if m else type(exc).__name__),file=sys.stderr);return 65
    return 0

if __name__=="__main__":raise SystemExit(main())
