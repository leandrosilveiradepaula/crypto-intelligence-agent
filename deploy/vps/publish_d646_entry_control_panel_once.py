#!/usr/bin/python3
"""D646: publish the reviewed D645 panel only, with optional explicit PAPER control.

Use the existing owner/loopback/SSH arrangement. The root terminal gate is
mandatory. No motor, collector, supervisor, activation, funding state, profile,
ledger entry, credential, port or firewall mutation. Never POST during release.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import stat
import subprocess
import sys
import time
from types import SimpleNamespace

PRODUCT_SHA="34a5c3a087ab37660ce96ad49186988a153ad36b"
PRODUCT_TREE="b59387bf594a4c959c44ea6a93e6bedd254eac31"
MOTOR_SHA="2bf861b73873e34b2d45eff2b2b66de896690e0c"
MOTOR_TREE="b6a98371d9402c7535f3bf4b89ec6e612a010a05"
OLD_SHA="84162a2cf8f8463861c2a5c7a16325b574e973f0"
OLD_TREE="9adeb700793c18dcc6eda1ece60da6bb416c0ede"
ROOT=Path("/opt/cia-paper-product")
SUP=Path("/opt/cia-collection-supervisor")
OLD=ROOT/"d643-panel-repo"
NEW=ROOT/"d645-panel-repo"
MOTOR=ROOT/"d644-motor-repo"
HELPER=MOTOR/"deploy/vps/publish_d644_local_warmup_once.py"
HELPER_BLOB="62888ff6dd55581e461ade41566b3ab14a646d71"
MOTOR_RECEIPT=SUP/"d644-publication-receipt.json"
MOTOR_RECEIPT_SHA="1cb3d702adf3d3be215f4a0d50f809062c438aea20b92d09c56ee8d591485142"
OLD_PANEL_RECEIPT=ROOT/"d643-panel-publication-receipt.json"
OLD_PANEL_RECEIPT_SHA="21e29dfcfea46f8f95177985526d6cc6cf1d7eea6fdf9017142ebea608e7e848"
OLD_CONFIG_SHA="d2cf24e444da221f95e9b1cc1a3fc727ba3350d3cb686c74e98507230fe55b28"
DROP=Path("/etc/systemd/system/cia-paper-config-d498.service.d/99-cia-zz-d638-panel.conf")
INTENT=ROOT/"d646-panel-selection-intent.json"
RECEIPT=ROOT/"d646-panel-publication-receipt.json"
FLAG="--enable-owner-paper-entry-control"
HEX64=re.compile(r"[a-f0-9]{64}\Z")


class Stop(RuntimeError):
    pass


def require(ok,reason):
    if not ok:raise Stop(reason)


def exists(path):
    return path.exists() or path.is_symlink()


def local_gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0
            and sys.stdin.isatty() and socket.gethostname()=="srv1319424",
            "local_admin_terminal_required")


def load_previous():
    # Pin the installed D644 helper before executing it as root. Its own
    # loader verifies the D643/D641/D627/D638 chain.
    for parent in reversed(HELPER.parents):
        s=parent.lstat()
        require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022,
                "unsafe_helper_parent")
    with os.fdopen(os.open(HELPER,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),"rb") as f:
        s=os.fstat(f.fileno());raw=f.read(100001);end=os.fstat(f.fileno())
        require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1
                and not s.st_mode&0o022 and 0<len(raw)==s.st_size<=100000
                and (s.st_dev,s.st_ino,s.st_mtime_ns,s.st_ctime_ns)==
                    (end.st_dev,end.st_ino,end.st_mtime_ns,end.st_ctime_ns)
                and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,
                "d644_helper_pin")
    ns={"__name__":"verified_d644_release","__file__":str(HELPER)}
    exec(compile(raw,str(HELPER),"exec"),ns)
    d644=SimpleNamespace(**ns)
    d643,d641,h,q=d644.load_previous()
    motor=d644.Release(d643,d641,h,q,MOTOR_SHA,MOTOR_TREE)
    return d641,h,q,motor


def checked_control(report,*,enabled):
    keys={"schema_version","paused","sequence","changed_at_ms","last_action",
          "mutation_enabled","paper_only","orders_sent","live_trading_authorized"}
    require(type(report) is dict and set(report)==keys
            and report["schema_version"]=="d645-paper-entry-control-v1"
            and report["mutation_enabled"] is enabled
            and report["paper_only"] is True and report["orders_sent"] is False
            and report["live_trading_authorized"] is False
            and type(report["paused"]) is bool and type(report["sequence"]) is int
            and 0<=report["sequence"]<=1_000_000_000
            and report["paused"] is (report["sequence"]%2==1)
            and type(report["changed_at_ms"]) is int
            and 0<=report["changed_at_ms"]<=253402300799999,
            "entry_control_readback")
    n=report["sequence"]
    require((n==0 and report["last_action"]=="unset" and report["changed_at_ms"]==0)
            or (n>0 and report["changed_at_ms"]>0
                and report["last_action"]==("pause" if report["paused"] else "resume")),
            "entry_control_state")
    return {k:report[k] for k in ("paused","sequence","changed_at_ms","last_action")}


def capacity(snapshot):
    f=snapshot["finance"];c=f["funding_capacity"]
    require(f["funding_rolling_enabled"] is True and f["public_gets"]==0
            and f["profile_modified"] is False and f["orders_sent"] is False
            and f["funding_settlement_verified"] is False
            and f["account_balance_verified"] is False
            and f["position_inventory_stable_on_readback"] is True
            and type(f["funding_resolved_closed_positions"]) is int
            and f["funding_resolved_closed_positions"]>=259
            and c["cohorts_limit"]==128 and c["positions_limit"]==128
            and c["public_gets_limit"]==500,"funding_readback")
    for key,lo,hi in (("cohorts_used",9,128),("positions_used",17,128),("public_gets_used",17,500)):
        require(type(c[key]) is int and lo<=c[key]<=hi,"funding_prefix")
    return (c["cohorts_used"],c["positions_used"],c["public_gets_used"],
            f["funding_resolved_closed_positions"])


class Release:
    def __init__(self,d641,h,q,motor,enabled):
        require(type(enabled) is bool,"explicit_entry_control_mode")
        self.d641=d641;self.h=h;self.q=q;self.motor=motor;self.p=q.p;self.enabled=enabled

    def args(self,modern):
        return self.p.NEW_ARGS+((FLAG,) if modern and self.enabled else ())

    def drop(self,modern):
        raw=self.q.panel_drop(NEW if modern else OLD)
        require(raw.endswith(b"\n") and FLAG.encode() not in raw,"panel_drop_template")
        return raw[:-1]+b" "+FLAG.encode()+b"\n" if modern and self.enabled else raw

    def config(self,modern):
        h=self.h
        current=self.drop(modern)
        raw=h.cmd(h.CTL,"cat",h.PANEL)
        require(raw.count(current)==1 and h.sha(raw.replace(current,self.drop(False)))==OLD_CONFIG_SHA
                and h.root_bytes(DROP)==current
                and h.show(h.PANEL,"WorkingDirectory")==str(NEW if modern else OLD)
                and h.unit_args(h.show(h.PANEL,"ExecStart"))==self.args(modern)
                and h.show(h.PANEL,"User")==h.OWNER and h.show(h.PANEL,"Group")==h.OWNER
                and h.show(h.PANEL,"ProtectSystem")=="strict"
                and h.show(h.PANEL,"NoNewPrivileges")=="yes"
                and h.show(h.PANEL,"MemoryMax")=="201326592"
                and h.show(h.PANEL,"ReadWritePaths")==str(self.p.POLICY.parent)
                and h.show(h.PANEL,"NeedDaemonReload")=="no","panel_unit_changed")

    def runtime(self,modern):
        h=self.h;self.config(modern)
        pid=h.show(h.PANEL,"MainPID")
        require(h.show(h.PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0,
                "panel_inactive")
        proc=Path("/proc")/pid
        require(proc.joinpath("cwd").resolve(strict=True)==(NEW if modern else OLD)
                and proc.joinpath("cmdline").read_bytes()==h.expected_argv(self.args(modern)),
                "panel_runtime_changed")
        self.p.PanelRelease(h).listener()
        require(h.show(h.PANEL,"MainPID")==pid,"panel_runtime_transition")

    def wait(self,modern):
        deadline=time.monotonic()+25
        while True:
            try:
                self.runtime(modern)
                p=self.p.readonly(self.p.data("/api/profile"))
                require(type(p.get("revision")) is str and HEX64.fullmatch(p["revision"]),
                        "profile_unavailable")
                return
            except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=deadline:raise Stop("panel_not_ready")
                time.sleep(.5)

    def static(self):
        """Read exact selected D644 and shared artifacts, not changing counters."""
        h=self.h;m=self.motor
        h.pin(OLD,OLD_SHA,OLD_TREE);h.pin(MOTOR,MOTOR_SHA,MOTOR_TREE)
        require(h.sha(h.root_bytes(MOTOR_RECEIPT))==MOTOR_RECEIPT_SHA
                and h.sha(h.root_bytes(OLD_PANEL_RECEIPT))==OLD_PANEL_RECEIPT_SHA,
                "predecessor_receipt_changed")
        prefix,_=m.backup_values()
        require(h.root_bytes(MOTOR_RECEIPT)==m.receipt(prefix),"motor_receipt_contract")
        m.unit(selected=True);m.diff()
        for path,_,new in m.files():
            require(h.root_bytes(path)==new,"motor_selection_changed")
        # D643's historical receipt is evidence, never overwritten. Do not
        # call its old live-panel selection checker after this successor.
        self.q.preserved()
        require(h.root_bytes(h.MANIFEST)==self.q.manifest(SUP/"d643-repo",OLD_SHA,OLD_TREE),
                "supervisor_selection_changed")
        return h.sha(h.canonical({"other_units":self.p.PanelRelease(h).other_config(),
                "marker":h.sha(h.root_bytes(h.ACTIVATION)),
                "manifest":h.sha(h.root_bytes(h.MANIFEST)),
                "motor_drop":h.sha(h.root_bytes(h.M_DROP)),
                "motor_receipt":MOTOR_RECEIPT_SHA,"panel_receipt":OLD_PANEL_RECEIPT_SHA}))

    def owner_control(self):
        code=("from crypto_intelligence_agent.paper_entry_control_d645 import read_entry_control;"
              "from pathlib import Path;import json,sys;"
              "print(json.dumps(read_entry_control(Path(sys.argv[1]))))")
        raw=self.h.owner(self.h.VENV,"-B","-c",code,self.p.POLICY.parent/"paper_live",
                         cwd=NEW,timeout=25)
        return checked_control(json.loads(raw),enabled=False)

    def http_control(self):
        report=self.p.readonly(self.p.data("/api/paper-entry-control"))
        state=checked_control(report,enabled=self.enabled)
        require(self.p.data("/api/paper-entry-control",403,host="untrusted.invalid")["status"]=="loopback_only",
                "entry_control_host_validation")
        for route,name in (("/","profile-lab.html"),("/profile-lab.js","profile-lab.js"),
                           ("/annual-results.js","annual-results.js")):
            require(self.p.get(route)==self.h.root_bytes(NEW/"web/app"/name),"served_asset_changed")
        return state

    def receipt(self):
        return self.h.canonical({"schema":"d646-private-entry-control-panel-v1",
            "product":PRODUCT_SHA,"tree":PRODUCT_TREE,"predecessor":OLD_SHA,
            "motor":MOTOR_SHA,"listener":"127.0.0.1:8766",
            "entry_control_enabled":self.enabled,"entry_control_mutated_by_release":False,
            "profile_modified":False,"motor_restart_requested":False,"orders_sent":False})

    def baseline(self):
        self.runtime(False)
        before=self.p.snapshot_panel(modern=True)
        require(type(before["profile"]) is str and HEX64.fullmatch(before["profile"]),
                "profile_revision")
        return {"schema":"d646-panel-intent-v1","product":PRODUCT_SHA,"tree":PRODUCT_TREE,
                "enabled":self.enabled,"static":self.static(),"profile":before["profile"],
                "positions":before["positions"],"intents":before["intents"],
                "archive":self.h.sha(self.h.canonical(before["archive"])),
                "annual":self.h.sha(self.h.canonical(before["annual"])),
                "funding":list(capacity(before)),"switch":self.owner_control()}

    def load_intent(self):
        raw=self.h.root_bytes(INTENT);v=json.loads(raw)
        require(type(v) is dict and set(v)=={"schema","product","tree","enabled","static","profile",
                  "positions","intents","archive","annual","funding","switch"}
                and self.h.canonical(v)==raw and v["schema"]=="d646-panel-intent-v1"
                and v["product"]==PRODUCT_SHA and v["tree"]==PRODUCT_TREE
                and v["enabled"] is self.enabled,"selection_intent_conflict")
        for key in ("static","profile","archive","annual"):
            require(type(v[key]) is str and HEX64.fullmatch(v[key]),"selection_intent_digest")
        require(all(type(v[k]) is int and v[k]>=0 for k in ("positions","intents"))
                and type(v["funding"]) is list and len(v["funding"])==4
                and all(type(n) is int and n>=0 for n in v["funding"])
                and type(v["switch"]) is dict,"selection_intent_counts")
        return v

    def check_baseline(self,before,modern):
        self.runtime(modern)
        after=self.p.snapshot_panel(modern=True)
        require(after["profile"]==before["profile"]
                and after["positions"]>=before["positions"] and after["intents"]>=before["intents"]
                and self.h.sha(self.h.canonical(after["archive"]))==before["archive"]
                and self.h.sha(self.h.canonical(after["annual"]))==before["annual"]
                and all(a>=b for a,b in zip(capacity(after),before["funding"]))
                and self.static()==before["static"],"preserved_readback_changed")
        require(self.owner_control()==before["switch"],"entry_control_changed_during_release")
        if modern:
            require(self.http_control()==before["switch"],"entry_control_projection_changed")
        self.p.idle_research()

    def rollback(self):
        h=self.h;raw=h.root_bytes(DROP)
        require(raw in (self.drop(False),self.drop(True)),"panel_rollback_conflict")
        if raw==self.drop(True):
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            h.atomic_file(DROP,self.drop(False),replace=True)
        h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.config(False)
        h.cmd(h.CTL,"start",h.PANEL,timeout=30)
        self.wait(False)
        # Only our transaction's intent is removed; no product data is deleted.
        self.load_intent();INTENT.unlink();h.fsync_dir(INTENT.parent)

    def select(self):
        h=self.h
        h.pin(NEW,PRODUCT_SHA,PRODUCT_TREE);self.static()
        with h.existing_owner_lock(self.d641.PROFILE_LOCK):
            if exists(RECEIPT):
                require(h.root_bytes(RECEIPT)==self.receipt(),"panel_receipt_conflict")
                self.runtime(True);capacity(self.p.snapshot_panel(modern=True))
                require(self.http_control()==self.owner_control(),"entry_control_projection_changed")
                print("D646_ALREADY_SELECTED=YES")
                return
            recovering=exists(INTENT)
            if recovering:
                before=self.load_intent()
                require(self.static()==before["static"],"pending_intent_static_changed")
            else:
                h.absent(RECEIPT)
                before=self.baseline()
                h.atomic_file(INTENT,h.canonical(before))
            raw=h.root_bytes(DROP)
            require(raw in (self.drop(False),self.drop(True)),"panel_selection_conflict")
            old_selected=raw==self.drop(False)
            if old_selected:
                # A crash after stop but before override can only restore
                # the exact predecessor, then revalidate the durable intent.
                if recovering:
                    if h.show(h.PANEL,"ActiveState")!="active":
                        self.config(False)
                        h.cmd(h.CTL,"start",h.PANEL,timeout=30)
                        self.wait(False)
                    self.check_baseline(before,False)
                else:
                    # Fresh full readback already ran under the profile lock.
                    # No second heavy annual/finance scan before the swap.
                    self.runtime(False)
                    require(self.static()==before["static"]
                            and self.owner_control()==before["switch"]
                            and self.p.readonly(self.p.data("/api/profile"))["revision"]==before["profile"],
                            "preselection_changed")
                self.p.idle_research()
            # Refusals above this boundary never restart a healthy panel.
            try:
                if old_selected:
                    h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
                    h.atomic_file(DROP,self.drop(True),replace=True)
                # A crash after the exact override write is recoverable.
                # Reload and start ONLY this panel, never the motor.
                if old_selected or h.show(h.PANEL,"NeedDaemonReload")=="yes":
                    h.cmd(h.CTL,"daemon-reload",timeout=45)
                self.config(True)
                h.cmd(h.CTL,"start",h.PANEL,timeout=30)
                self.wait(True)
                self.check_baseline(before,True)
                h.atomic_file(RECEIPT,self.receipt())
            except BaseException:
                if exists(RECEIPT):
                    print("D646_ROLLBACK=REVIEW_REQUIRED_RECEIPT_EXISTS",file=sys.stderr)
                    raise
                try:
                    self.rollback()
                    print("D646_ROLLBACK=PANEL_RESTORED",file=sys.stderr)
                except BaseException:
                    print("D646_ROLLBACK=REVIEW_REQUIRED",file=sys.stderr)
                    raise
                raise
        print("D646_PANEL_ONLY_RELEASE=PASS",flush=True)
        print("D646_ENTRY_CONTROL_ENABLED="+("YES" if self.enabled else "NO"))
        print("D646_ENTRY_CONTROL_STATE_MODIFIED=NO")
        print("D646_MOTOR_RESTARTED=NO")
        print("D646_PROFILE_MODIFIED=NO")
        print("D646_ORDERS_SENT=NO")


def publish(enabled):
    local_gate()
    d641,h,q,m=load_previous()
    os.mkdir(d641.LOCK,0o700)
    try:
        release=Release(d641,h,q,m,enabled)
        release.static()
        h.stage(NEW,PRODUCT_SHA,PRODUCT_TREE)
        release.select()
    finally:os.rmdir(d641.LOCK)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-private-paper-panel",action="store_true",required=True)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--read-only",action="store_true")
    mode.add_argument("--confirm-enable-paper-entry-control",action="store_true")
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("product",choices=(PRODUCT_SHA,))
    p.add_argument("tree",choices=(PRODUCT_TREE,))
    a=p.parse_args();os.umask(0o077)
    try:publish(a.confirm_enable_paper_entry_control)
    except (OSError,KeyError,ValueError,TypeError,RuntimeError,subprocess.SubprocessError) as exc:
        print("D646_STOP="+(str(exc) if type(exc) is Stop else type(exc).__name__),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":raise SystemExit(main())
