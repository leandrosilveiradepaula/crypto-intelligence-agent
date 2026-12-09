#!/usr/bin/python3
"""D648: publish only the exact browser-certified D647 panel.

The existing D646 entry-control API and all motor/financial code remain
identical. Explicit local admin/visual acceptance; no publication by merge.
"""
from __future__ import annotations

import argparse
from hashlib import sha1
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace

PRODUCT_COMMIT="6afa19b2cbf4ec42f3db46de0619da6c2ec14106"
PRODUCT_TREE="d3f258cba4efa855046e940a9d20b7e11c5c5fce"
PREVIOUS_COMMIT="34a5c3a087ab37660ce96ad49186988a153ad36b"
PREVIOUS_TREE="b59387bf594a4c959c44ea6a93e6bedd254eac31"
BASE=Path("/opt/cia-paper-product")
OLD_PANEL=BASE/"d645-panel-repo"
NEW_PANEL=BASE/"d647-panel-repo"
INTENT=BASE/"d648-panel-selection-intent.json"
RECEIPT=BASE/"d648-panel-publication-receipt.json"
HELPER_URL=("https://raw.githubusercontent.com/leandrosilveiradepaula/"
            "crypto-intelligence-agent/f215285483c031f4b89e693a72f22b008aec385d/"
            "deploy/vps/publish_d646_paper_control_once.py")
HELPER_BLOB="fbb9a88933bbf5acce9048c2d9b089933085ccb4"
ASSETS=frozenset(("web/app/profile-lab.html","web/app/profile-lab.js"))
NON_RUNTIME=frozenset((
    ".github/workflows/paper-mobile-browser-qa.yml","AGENTS.md",
    "deploy/vps/publish_d646_paper_control_once.py",
    "scripts/audit_j5_annual_results_browser.py",
    "scripts/audit_j5_clinia_workspace_browser.py",
    "scripts/audit_j5_d565_lab_browser.py",
    "scripts/audit_j5_d637_configuration_browser.py",
    "tests/test_paper_control_release_d646.py",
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
            "local_admin_and_visual_acceptance_required")


def verified_helper(raw):
    require(0<len(raw)<=100000 and sha1(
        b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,
        "d646_helper_pin")
    namespace={"__name__":"verified_d646_release","__file__":"pinned_d646.py"}
    exec(compile(raw,"pinned_d646.py","exec"),namespace)
    return SimpleNamespace(**namespace)


def load_previous():
    raw=subprocess.run(("/usr/bin/curl","--fail","--silent","--show-error",
        "--location","--proto","=https","--proto-redir","=https",
        "--max-time","90","--max-filesize","100000",HELPER_URL),
        check=True,capture_output=True,timeout=95).stdout
    d646=verified_helper(raw)
    return d646,d646.Release(*d646.load_previous())


def panel_delta(before,after):
    changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    require(ASSETS<=changed and not (set(before)-set(after))
            and all(k in ASSETS or k in NON_RUNTIME or k.startswith("docs/") for k in changed)
            and all(k in before and k in after and before[k][0]==after[k][0]=="100644"
                    for k in ASSETS),"unexpected_runtime_delta")
    return changed


class Release:
    def __init__(self,d646,previous):
        self.d646=d646;self.previous=previous
        self.h=previous.h;self.p=previous.p;self.drop=previous.drop

    def old_drop(self):
        return self.previous.new_drop()

    def new_drop(self):
        old=self.old_drop()
        marker=("WorkingDirectory="+str(OLD_PANEL)+"\n").encode()
        require(old.count(marker)==1 and old.count(str(OLD_PANEL).encode())==1,
                "unexpected_predecessor_drop")
        return old.replace(marker,("WorkingDirectory="+str(NEW_PANEL)+"\n").encode())

    def verify_product(self):
        h=self.h
        self.previous.verify_product()
        h.pin(OLD_PANEL,PREVIOUS_COMMIT,PREVIOUS_TREE)
        h.pin(NEW_PANEL,PRODUCT_COMMIT,PRODUCT_TREE)
        h.verify_tree_as_owner(NEW_PANEL,PRODUCT_COMMIT,PRODUCT_TREE)
        maps=[self.previous.d644.tree_map(h.cmd(h.GIT,"-C",repo,"ls-tree","-r","-z","HEAD"))
              for repo in (OLD_PANEL,NEW_PANEL)]
        return panel_delta(*maps)

    def shared(self):
        p,profile,digest=self.previous.shared()
        record=self.previous.read_intent(p,digest)
        h=self.h;d=self.d646
        require(h.root_bytes(d.RECEIPT)==self.previous.receipt(record),
                "d646_predecessor_receipt_conflict")
        fixed=h.sha(h.canonical({"shared":digest,
            "previous_intent":h.sha(h.root_bytes(d.INTENT)),
            "previous_receipt":h.sha(h.root_bytes(d.RECEIPT))}))
        return p,profile,fixed

    def config(self,new,*,loaded=True):
        if not new:
            self.previous.config(True,loaded=loaded)
            return
        h=self.h;want=self.new_drop()
        require(h.root_bytes(self.drop)==want,"unexpected_panel_override")
        raw=h.cmd(h.CTL,"cat",h.PANEL)
        require(raw.count(want)==1 and h.sha(raw.replace(want,self.previous.old_drop()))
                ==self.previous.d644.OLD_PANEL_CONFIG_SHA,"nonpanel_unit_changed")
        if loaded:
            require(h.show(h.PANEL,"WorkingDirectory")==str(NEW_PANEL)
                    and h.unit_args(h.show(h.PANEL,"ExecStart"))==self.previous.args(True)
                    and h.show(h.PANEL,"User")==h.OWNER and h.show(h.PANEL,"Group")==h.OWNER
                    and h.show(h.PANEL,"NoNewPrivileges")=="yes"
                    and h.show(h.PANEL,"ProtectSystem")=="strict"
                    and h.show(h.PANEL,"MemoryMax")=="201326592"
                    and h.show(h.PANEL,"NeedDaemonReload")=="no","new_panel_unit_changed")

    def runtime(self,new):
        if not new:
            self.previous.runtime(True)
            return
        self.config(True);h=self.h
        pid=h.show(h.PANEL,"MainPID")
        require(h.show(h.PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0,
                "panel_inactive")
        proc=Path("/proc")/pid
        require(proc.joinpath("cwd").resolve(strict=True)==NEW_PANEL
                and proc.joinpath("cmdline").read_bytes()==h.expected_argv(self.previous.args(True)),
                "new_panel_runtime_changed")
        self.p.PanelRelease(h).listener()
        require(h.show(h.PANEL,"MainPID")==pid,"panel_runtime_transition")

    def wait(self,new):
        deadline=time.monotonic()+20
        while True:
            try:
                self.runtime(new);self.p.readonly(self.p.data("/api/profile"));return
            except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=deadline:raise Stop("panel_not_ready")
                time.sleep(.5)

    def snapshot(self,prefix,*,new):
        if not new:return self.previous.snapshot(prefix,new=True)
        h=self.h;p=self.p;d=p.snapshot_panel(modern=True)
        control=self.previous.owner_control()
        require(self.d646.control_report(p.readonly(p.data("/api/paper-entry-control")),
                                        enabled=True)==control,"entry_control_readback")
        require(p.data("/api/paper-entry-control",403,host="untrusted.invalid").get("status")
                =="loopback_only","entry_control_host_validation")
        for route,name in (("/","profile-lab.html"),("/profile-lab.js","profile-lab.js"),
                           ("/annual-results.js","annual-results.js")):
            require(p.get(route)==h.root_bytes(NEW_PANEL/"web/app"/name),"panel_asset_mismatch")
        return {"profile":d["profile"],"archive":h.sha(h.canonical(d["archive"])),
                "annual":h.sha(h.canonical(d["annual"])),"positions":d["positions"],
                "intents":d["intents"],"finance":self.d646.finance_counts(d["finance"],prefix),
                "control":control}

    def compatible(self,before,after):
        # Both UI generations support the same persistent control. A legitimate
        # operator action during cutover must never be reverted or hidden.
        a,b=before["control"],after["control"]
        require(b["sequence"]>=a["sequence"] and (b["sequence"]!=a["sequence"] or a==b),
                "entry_control_regression")
        self.previous.compatible({**before,"control":b},after)

    def intent(self,prefix,shared,before):
        return {"schema":"d648-clinia-panel-intent-v1","product":PRODUCT_COMMIT,
                "tree":PRODUCT_TREE,"previous":PREVIOUS_COMMIT,
                "motor":self.d646.MOTOR_COMMIT,"prefix":prefix,"shared":shared,
                "old_drop":self.h.sha(self.old_drop()),"new_drop":self.h.sha(self.new_drop()),
                "before":before,"entry_control_enabled":True,"orders_sent":False}

    def read_intent(self,prefix,shared):
        raw=self.h.root_bytes(INTENT);v=json.loads(raw)
        require(type(v) is dict and raw==self.h.canonical(self.intent(prefix,shared,v["before"])),
                "publication_intent_conflict")
        b=v["before"];hex64=self.previous.d644.HEX64
        require(type(b) is dict and set(b)=={"profile","archive","annual","positions","intents","finance","control"}
                and all(type(b[k]) is str and hex64.fullmatch(b[k]) for k in ("profile","archive","annual"))
                and all(type(b[k]) is int and b[k]>=0 for k in ("positions","intents"))
                and type(b["finance"]) is dict and set(b["finance"])=={"resolved","cohorts","positions","public_gets"}
                and all(type(x) is int and x>=0 for x in b["finance"].values()),"intent_baseline_invalid")
        self.d646.control_report({**b["control"],"mutation_enabled":False},enabled=False)
        return v

    def receipt(self,record):
        return self.h.canonical({"schema":"d648-clinia-panel-v1","product":PRODUCT_COMMIT,
            "tree":PRODUCT_TREE,"previous":PREVIOUS_COMMIT,"motor":self.d646.MOTOR_COMMIT,
            "intent_sha256":self.h.sha(self.h.canonical(record)),"listener":"127.0.0.1:8766",
            "entry_control_enabled":True,"switch_written_by_installer":False,
            "profile_modified":False,"funding_reset":False,"motor_restart_requested":False,
            "orders_sent":False})

    def reconcile(self,new):
        self.config(new,loaded=False);h=self.h
        if h.show(h.PANEL,"NeedDaemonReload")=="yes":h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.config(new)
        try:self.runtime(new)
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            h.cmd(h.CTL,"start",h.PANEL,timeout=30)
            self.wait(new)

    def rollback(self):
        h=self.h;actual=h.root_bytes(self.drop)
        require(actual in (self.old_drop(),self.new_drop()),"rollback_override_conflict")
        self.config(actual==self.new_drop(),loaded=False)
        if actual==self.new_drop():
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            h.atomic_file(self.drop,self.old_drop(),replace=True)
        h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.config(False)
        h.cmd(h.CTL,"start",h.PANEL,timeout=30)
        self.wait(False)

    def preflight(self):
        self.previous.verify_product()
        prefix,profile,_=self.shared()
        self.runtime(False)
        current=self.snapshot(prefix,new=False)
        require(current["profile"]==profile,"profile_snapshot_changed")
        self.p.idle_research()
        require(not exists(INTENT) and not exists(RECEIPT),"successor_already_staged_for_selection")
        return current

    def select(self):
        h=self.h
        self.verify_product()
        prefix,profile,shared=self.shared()
        if exists(RECEIPT):
            record=self.read_intent(prefix,shared)
            require(h.root_bytes(RECEIPT)==self.receipt(record),"publication_receipt_conflict")
            self.runtime(True)
            require(self.snapshot(prefix,new=True)["profile"]==profile,"profile_snapshot_changed")
            print("D648_ALREADY_SELECTED=YES")
            return
        actual=h.root_bytes(self.drop)
        require(actual in (self.old_drop(),self.new_drop()),"unexpected_panel_override")
        new=actual==self.new_drop()
        if exists(INTENT):
            record=self.read_intent(prefix,shared)
            self.reconcile(new)
            self.compatible(record["before"],self.snapshot(prefix,new=new))
        else:
            require(not new,"new_panel_without_intent")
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
            p,v,d=self.shared()
            require(p==prefix and v==profile==after["profile"] and d==shared,
                    "nonpanel_state_changed")
            self.runtime(True)
            h.atomic_file(RECEIPT,self.receipt(record))
            print("D648_OPERATOR_SEQUENCE_CHANGED="+(
                "YES" if after["control"]["sequence"]!=record["before"]["control"]["sequence"] else "NO"))
        except BaseException:
            if exists(RECEIPT):
                print("D648_ROLLBACK=REVIEW_RECEIPT_EXISTS",file=sys.stderr)
            else:
                try:
                    self.rollback()
                    print("D648_ROLLBACK=PANEL_RESTORED",file=sys.stderr)
                except BaseException:
                    print("D648_ROLLBACK=REVIEW_REQUIRED",file=sys.stderr)
                    raise
            raise

    def publish(self):
        with self.h.existing_owner_lock(self.previous.d641.PROFILE_LOCK):
            self.select()
        print("D648_CLINIA_PANEL=PASS")
        print("D648_ENTRY_CONTROL_ENABLED=YES")
        print("D648_SWITCH_WRITTEN_BY_INSTALLER=NO")
        print("D648_MOTOR_RESTARTED=NO")
        print("D648_PROFILE_MODIFIED=NO")
        print("D648_FUNDING_RESET=NO")
        print("D648_ORDERS_SENT=NO")


def publish():
    local_gate()
    d646,previous=load_previous()
    h=previous.h;lock=previous.d641.LOCK
    os.mkdir(lock,0o700)
    try:
        h.stage(NEW_PANEL,PRODUCT_COMMIT,PRODUCT_TREE)
        Release(d646,previous).publish()
    finally:os.rmdir(lock)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-clinia-visual-panel",required=True,action="store_true",
                        help="Confirm reviewed visual candidate and local panel-only selection")
    parser.add_argument("host",choices=("srv1319424",))
    parser.add_argument("product",choices=(PRODUCT_COMMIT,))
    parser.add_argument("tree",choices=(PRODUCT_TREE,))
    parser.parse_args();os.umask(0o077)
    try:publish()
    except (OSError,KeyError,TypeError,ValueError,RuntimeError,subprocess.SubprocessError) as e:
        print("D648_STOP="+(str(e) if type(e) is Stop else type(e).__name__),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
