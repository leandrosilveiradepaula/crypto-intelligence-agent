#!/usr/bin/python3
"""Select only the reviewed D645 owner PAPER panel on the installed D644 motor.

Explicit local administrator gate. Never call the entry-control POST, change
the journal/profile, start research, acquire market data or restart the motor.
The product is the exact reviewed D645 merge, not this installer commit.
"""
from __future__ import annotations

import argparse
from hashlib import sha1
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
from types import SimpleNamespace

PRODUCT_COMMIT="34a5c3a087ab37660ce96ad49186988a153ad36b"
PRODUCT_TREE="b59387bf594a4c959c44ea6a93e6bedd254eac31"
MOTOR_COMMIT="2bf861b73873e34b2d45eff2b2b66de896690e0c"
MOTOR_TREE="b6a98371d9402c7535f3bf4b89ec6e612a010a05"
PRODUCT=Path("/opt/cia-paper-product")
OLD_PANEL=PRODUCT/"d643-panel-repo"
NEW_PANEL=PRODUCT/"d645-panel-repo"
MOTOR=PRODUCT/"d644-motor-repo"
HELPER=MOTOR/"deploy/vps/publish_d644_local_warmup_once.py"
HELPER_BLOB="62888ff6dd55581e461ade41566b3ab14a646d71"
INTENT=PRODUCT/"d646-panel-selection-intent.json"
RECEIPT=PRODUCT/"d646-panel-publication-receipt.json"
FLAG="--enable-owner-paper-entry-control"
FEATURE="crypto_intelligence_agent/paper_entry_control_d645.py"
ALLOWED=frozenset((
    FEATURE,"scripts/serve_paper_profile_lab_d487.py",
    "web/app/profile-lab.html","web/app/profile-lab.js",
    "scripts/audit_j5_d637_configuration_browser.py",
    "tests/test_paper_entry_control_d645.py","tests/test_j4_automatic_entry_materializer_d448.py",
))


class Stop(RuntimeError):
    pass


def require(ok,reason):
    if not ok:raise Stop(reason)


def exists(path):
    return path.exists() or path.is_symlink()


def local_gate():
    import socket
    require(os.name=="posix" and os.getuid()==os.geteuid()==0
            and sys.stdin.isatty() and socket.gethostname()=="srv1319424",
            "local_admin_terminal_required")


def load_previous():
    # The already installed D644 root-owned helper pins D643, D641 and
    # D627 transitively. Do not import Python from an owner-writable tree.
    for parent in reversed(HELPER.parents):
        st=parent.lstat()
        require(stat.S_ISDIR(st.st_mode) and st.st_uid==0 and not st.st_mode&0o022,
                "unsafe_helper_parent")
    with os.fdopen(os.open(HELPER,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),"rb") as f:
        st=os.fstat(f.fileno());raw=f.read(100001);end=os.fstat(f.fileno())
    require(stat.S_ISREG(st.st_mode) and st.st_uid==0 and st.st_nlink==1
            and not st.st_mode&0o022 and 0<len(raw)==st.st_size<=100000
            and (st.st_mtime_ns,st.st_ctime_ns)==(end.st_mtime_ns,end.st_ctime_ns)
            and sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,
            "d644_helper_pin")
    ns={"__name__":"verified_d644_release","__file__":str(HELPER)}
    exec(compile(raw,str(HELPER),"exec"),ns)
    d644=SimpleNamespace(**ns)
    d643,d641,h,q=d644.load_previous()
    motor=d644.Release(d643,d641,h,q,MOTOR_COMMIT,MOTOR_TREE)
    return d644,d643,d641,h,q,motor


def panel_diff(before,after):
    changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    require(ALLOWED<=changed and not (set(before)-set(after))
            and all(k in ALLOWED or k.startswith("docs/") for k in changed),
            "non_panel_delta_or_missing_feature")
    return changed


def control_report(value,*,enabled):
    keys={"schema_version","paused","sequence","changed_at_ms","last_action",
          "mutation_enabled","paper_only","orders_sent","live_trading_authorized"}
    require(type(value) is dict and set(value)==keys
            and value["schema_version"]=="d645-paper-entry-control-v1"
            and value["mutation_enabled"] is enabled and value["paper_only"] is True
            and value["orders_sent"] is False and value["live_trading_authorized"] is False,
            "control_schema_or_mode")
    n=value["sequence"];t=value["changed_at_ms"]
    require(type(n) is int and 0<=n<=1_000_000_000
            and type(t) is int and 0<=t<=253402300799999
            and type(value["paused"]) is bool and value["paused"]==(n%2==1)
            and value["last_action"]==("unset" if n==0 else "pause" if n%2 else "resume")
            and (t==0)==(n==0),"control_state_invalid")
    return {k:v for k,v in value.items() if k!="mutation_enabled"}


def finance_counts(f,prefix):
    c=f.get("funding_capacity")
    require(type(c) is dict and f.get("funding_rolling_enabled") is True
            and f.get("funding_settlement_verified") is False
            and f.get("account_balance_verified") is False
            and f.get("position_inventory_stable_on_readback") is True
            and f.get("public_gets")==0 and f.get("profile_modified") is False
            and f.get("orders_sent") is False
            and type(f.get("funding_resolved_closed_positions")) is int
            and f["funding_resolved_closed_positions"]>=255
            and "closed_conditional_net_after_funding_low_quote" in f
            and "closed_conditional_net_after_funding_high_quote" in f,
            "funding_panel_contract")
    result={"resolved":f["funding_resolved_closed_positions"]}
    for name,key,limit in (("cohorts","prefix_cohorts",128),
                           ("positions","prefix_positions",128),("public_gets","prefix_gets",500)):
        used=c.get(name+"_used")
        require(c.get(name+"_limit")==limit and type(used) is int
                and prefix[key]<=used<=limit,"funding_capacity_or_prefix_regressed")
        result[name]=used
    return result


class Release:
    def __init__(self,d644,d643,d641,h,q,motor):
        self.d644=d644;self.d643=d643;self.d641=d641
        self.h=h;self.q=q;self.motor=motor;self.p=q.p
        self.drop=d643.PANEL_DROP

    def old_drop(self):
        return self.q.panel_drop(OLD_PANEL)

    def new_drop(self):
        raw=self.q.panel_drop(NEW_PANEL)
        require(raw.endswith(b"\n") and FLAG.encode() not in raw,"panel_drop_template")
        return raw[:-1]+b" "+FLAG.encode()+b"\n"

    def args(self,new):
        return self.p.NEW_ARGS+((FLAG,) if new else ())

    def verify_product(self):
        h=self.h
        h.pin(NEW_PANEL,PRODUCT_COMMIT,PRODUCT_TREE)
        h.verify_tree_as_owner(NEW_PANEL,PRODUCT_COMMIT,PRODUCT_TREE)
        h.pin(MOTOR,MOTOR_COMMIT,MOTOR_TREE)
        return panel_diff(
            self.d644.tree_map(h.cmd(h.GIT,"-C",MOTOR,"ls-tree","-r","-z","HEAD")),
            self.d644.tree_map(h.cmd(h.GIT,"-C",NEW_PANEL,"ls-tree","-r","-z","HEAD")))

    def shared(self):
        """D644 selection verification without coupling it to the old panel."""
        h=self.h;q=self.q;d=self.d644;s=self.d643;m=self.motor
        q.preserved()
        for repo in (d.OLD_SUP,d.OLD_MOTOR,d.OLD_PANEL,h.GUARD):
            h.pin(repo,d.OLD,d.OLD_TREE)
        h.pin(s.GUARD_STAGE,s.OLD,s.OLD_TREE)
        for path,digest in ((s.RECEIPT,d.OLD_RECEIPT_SHA),(s.BACKUP,d.OLD_BACKUP_SHA),
                            (s.PANEL_RECEIPT,d.OLD_PANEL_RECEIPT_SHA)):
            require(h.sha(h.root_bytes(path))==digest,"historical_receipt_changed")
        require(h.root_bytes(s.RECEIPT)==q.receipt(q.backup_prefix())
                and h.root_bytes(s.PANEL_RECEIPT)==q.panel_receipt()
                and h.root_bytes(h.MANIFEST)==q.manifest(d.OLD_SUP,d.OLD,d.OLD_TREE),
                "d643_shared_selection_changed")
        q.verify_selector()
        m.diff()
        prefix,_=m.backup_values()
        require(h.root_bytes(d.RECEIPT)==m.receipt(prefix),"d644_receipt_changed")
        for path,_,new in m.files():
            require(h.root_bytes(path)==new,"d644_selection_changed")
        m.unit(selected=True)
        proof=m.readback(prefix=prefix)
        require(proof["runtime_verified"] is True,"d644_runtime_not_verified")
        # Compare only administrative config/receipts; the running motor
        # and authorized funding counters may advance naturally.
        fixed=(h.MANIFEST,h.ACTIVATION,h.M_DROP,h.S_DROP,d.BACKUP,d.RECEIPT,
               s.BACKUP,s.RECEIPT,s.PANEL_RECEIPT,h.SELECTOR)
        digest=h.sha(h.canonical({
            "files":[h.sha(h.root_bytes(path)) for path in fixed],
            "other_units":self.p.PanelRelease(h).other_config()}))
        return prefix,proof["profile_sha256"],digest

    def config(self,new,*,loaded=True):
        h=self.h;old=self.old_drop();want=self.new_drop() if new else old
        require(h.root_bytes(self.drop)==want,"unexpected_panel_drop")
        raw=h.cmd(h.CTL,"cat",h.PANEL)
        require(raw.count(want)==1 and
                h.sha(raw.replace(want,old))==self.d644.OLD_PANEL_CONFIG_SHA,
                "non_panel_override_changed")
        if loaded:
            require(h.show(h.PANEL,"WorkingDirectory")==str(NEW_PANEL if new else OLD_PANEL)
                    and h.unit_args(h.show(h.PANEL,"ExecStart"))==self.args(new)
                    and h.show(h.PANEL,"User")==h.OWNER and h.show(h.PANEL,"Group")==h.OWNER
                    and h.show(h.PANEL,"NoNewPrivileges")=="yes"
                    and h.show(h.PANEL,"ProtectSystem")=="strict"
                    and h.show(h.PANEL,"MemoryMax")=="201326592"
                    and h.show(h.PANEL,"NeedDaemonReload")=="no","panel_unit_changed")

    def runtime(self,new):
        self.config(new);h=self.h
        pid=h.show(h.PANEL,"MainPID")
        require(h.show(h.PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0,
                "panel_inactive")
        proc=Path("/proc")/pid
        require(proc.joinpath("cwd").resolve(strict=True)==(NEW_PANEL if new else OLD_PANEL)
                and proc.joinpath("cmdline").read_bytes()==h.expected_argv(self.args(new)),
                "panel_runtime_changed")
        self.p.PanelRelease(h).listener()
        require(h.show(h.PANEL,"MainPID")==pid,"panel_runtime_transition")

    def wait(self,new):
        deadline=time.monotonic()+20
        while True:
            try:
                self.runtime(new)
                self.p.readonly(self.p.data("/api/profile"))
                return
            except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=deadline:raise Stop("panel_not_ready")
                time.sleep(.5)

    def owner_control(self):
        h=self.h
        code=("import json;from scripts.preflight_coordinated_paper_d627 import PAPER;"
              "from crypto_intelligence_agent.paper_entry_control_d645 import read_entry_control;"
              "print(json.dumps(read_entry_control(PAPER)))")
        return control_report(json.loads(h.owner(h.VENV,"-B","-c",code,cwd=NEW_PANEL,timeout=30)),
                              enabled=False)

    def snapshot(self,prefix,*,new):
        h=self.h;p=self.p
        d=p.snapshot_panel(modern=True)
        out={"profile":d["profile"],"archive":h.sha(h.canonical(d["archive"])),
             "annual":h.sha(h.canonical(d["annual"])),"positions":d["positions"],
             "intents":d["intents"],"finance":finance_counts(d["finance"],prefix),
             "control":self.owner_control()}
        if new:
            require(control_report(p.readonly(p.data("/api/paper-entry-control")),
                                   enabled=True)==out["control"],"entry_control_readback")
            require(p.data("/api/paper-entry-control",403,host="untrusted.invalid").get("status")
                    =="loopback_only","entry_control_host_validation")
            for route,name in (("/","profile-lab.html"),("/profile-lab.js","profile-lab.js"),
                               ("/annual-results.js","annual-results.js")):
                require(p.get(route)==h.root_bytes(NEW_PANEL/"web/app"/name),
                        "panel_asset_mismatch")
        return out

    def compatible(self,before,after):
        require(all(before[k]==after[k] for k in ("profile","archive","annual","control"))
                and after["positions"]>=before["positions"] and after["intents"]>=before["intents"]
                and all(after["finance"][k]>=before["finance"][k] for k in before["finance"]),
                "panel_preservation_changed")

    def intent(self,prefix,shared,before):
        return {"schema":"d646-panel-selection-intent-v1","product":PRODUCT_COMMIT,
                "tree":PRODUCT_TREE,"motor":MOTOR_COMMIT,"prefix":prefix,
                "shared":shared,"old_drop":self.h.sha(self.old_drop()),
                "new_drop":self.h.sha(self.new_drop()),"before":before,
                "entry_control_enabled":True,"orders_sent":False}

    def read_intent(self,prefix,shared):
        raw=self.h.root_bytes(INTENT);x=json.loads(raw)
        require(type(x) is dict and raw==self.h.canonical(self.intent(prefix,shared,x["before"]))
                and x==self.intent(prefix,shared,x["before"]),"panel_intent_conflict")
        b=x["before"]
        require(type(b) is dict and set(b)=={"profile","archive","annual","positions","intents","finance","control"}
                and all(type(b[k]) is str and self.d644.HEX64.fullmatch(b[k])
                        for k in ("profile","archive","annual"))
                and all(type(b[k]) is int and b[k]>=0 for k in ("positions","intents"))
                and type(b["finance"]) is dict and set(b["finance"])=={"resolved","cohorts","positions","public_gets"}
                and all(type(v) is int and v>=0 for v in b["finance"].values()),
                "panel_intent_baseline")
        control_report({**b["control"],"mutation_enabled":False},enabled=False)
        return x

    def receipt(self,record):
        return self.h.canonical({"schema":"d646-paper-control-panel-v1",
            "product":PRODUCT_COMMIT,"tree":PRODUCT_TREE,"motor":MOTOR_COMMIT,
            "intent_sha256":self.h.sha(self.h.canonical(record)),
            "listener":"127.0.0.1:8766","entry_control_enabled":True,
            "pause_changed":False,"profile_modified":False,"funding_reset":False,
            "motor_restart_requested":False,"orders_sent":False})

    def reconcile_panel(self,new):
        # Recovery after interruption can only use the exact known override.
        self.config(new,loaded=False);h=self.h
        if h.show(h.PANEL,"NeedDaemonReload")=="yes":
            h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.config(new)
        try:self.runtime(new)
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            h.cmd(h.CTL,"start",h.PANEL,timeout=30)
            self.wait(new)

    def rollback(self,record):
        h=self.h;actual=h.root_bytes(self.drop)
        require(actual in (self.old_drop(),self.new_drop()),"panel_rollback_conflict")
        # If an operator has acted since selection, never remove access to
        # the control or revert the journal. Report review instead.
        require(self.owner_control()==record["before"]["control"],"operator_state_changed_review")
        self.config(actual==self.new_drop(),loaded=False)
        if actual==self.new_drop():
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            # A request may have committed between the first read and stop.
            # Recheck after the HTTP writer is quiesced. If anything changed
            # or cannot be read, retain the known new override and restore
            # access; never strand a changed switch behind the old panel.
            try:
                require(self.owner_control()==record["before"]["control"],
                        "operator_state_changed_during_stop_review")
            except BaseException:
                self.reconcile_panel(True)
                raise
            h.atomic_file(self.drop,self.old_drop(),replace=True)
        h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.config(False)
        h.cmd(h.CTL,"start",h.PANEL,timeout=30)
        self.wait(False)

    def select(self):
        h=self.h
        self.verify_product()
        prefix,profile,shared=self.shared()
        if exists(RECEIPT):
            record=self.read_intent(prefix,shared)
            require(h.root_bytes(RECEIPT)==self.receipt(record),"panel_receipt_conflict")
            self.runtime(True)
            # A later legitimate pause/resume/profile change is NOT a
            # publication regression. Verify current readback, never replay.
            current=self.snapshot(prefix,new=True)
            require(current["profile"]==profile,"profile_snapshot_changed")
            print("D646_ALREADY_SELECTED=YES")
            return
        actual=h.root_bytes(self.drop)
        require(actual in (self.old_drop(),self.new_drop()),"unexpected_panel_override")
        new=actual==self.new_drop()
        if exists(INTENT):
            record=self.read_intent(prefix,shared)
            self.reconcile_panel(new)
            self.compatible(record["before"],self.snapshot(prefix,new=new))
        else:
            require(not new,"selected_panel_without_intent")
            self.runtime(False)
            before=self.snapshot(prefix,new=False)
            require(before["profile"]==profile,"profile_snapshot_changed")
            record=self.intent(prefix,shared,before)
            h.atomic_file(INTENT,h.canonical(record))
        try:
            if not new:
                self.runtime(False);self.p.idle_research()
                h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
                require(h.root_bytes(self.drop)==self.old_drop(),"panel_override_changed")
                h.atomic_file(self.drop,self.new_drop(),replace=True)
                h.cmd(h.CTL,"daemon-reload",timeout=45)
                self.config(True)
                h.cmd(h.CTL,"start",h.PANEL,timeout=30)
                self.wait(True)
            after=self.snapshot(prefix,new=True)
            self.compatible(record["before"],after)
            now,revision,digest=self.shared()
            require(now==prefix and revision==profile==after["profile"] and digest==shared,
                    "nonpanel_state_changed")
            self.runtime(True)
            h.atomic_file(RECEIPT,self.receipt(record))
        except BaseException:
            if exists(RECEIPT):
                print("D646_ROLLBACK=REVIEW_RECEIPT_EXISTS",file=sys.stderr)
            else:
                try:
                    self.rollback(record)
                    print("D646_ROLLBACK=PANEL_RESTORED",file=sys.stderr)
                except BaseException:
                    print("D646_ROLLBACK=REVIEW_REQUIRED",file=sys.stderr)
                    raise
            raise

    def publish(self):
        with self.h.existing_owner_lock(self.d641.PROFILE_LOCK):
            self.select()
        print("D646_PAPER_CONTROL_PANEL=PASS")
        print("D646_ENTRY_CONTROL_ENABLED=YES")
        print("D646_PAUSE_CHANGED=NO")
        print("D646_MOTOR_RESTARTED=NO")
        print("D646_PROFILE_MODIFIED=NO")
        print("D646_FUNDING_RESET=NO")
        print("D646_ORDERS_SENT=NO")


def publish():
    local_gate()
    args=load_previous()
    h=args[3];d641=args[2]
    os.mkdir(d641.LOCK,0o700)
    try:
        h.stage(NEW_PANEL,PRODUCT_COMMIT,PRODUCT_TREE)
        Release(*args).publish()
    finally:os.rmdir(d641.LOCK)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-paper-entry-control-panel",action="store_true",required=True,
                   help="Authorize only the private panel and its local PAPER control writer")
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("product",choices=(PRODUCT_COMMIT,))
    p.add_argument("tree",choices=(PRODUCT_TREE,))
    p.parse_args();os.umask(0o077)
    try:publish()
    except (OSError,KeyError,TypeError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
        print("D646_STOP="+(str(exc) if type(exc) is Stop else type(exc).__name__),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
