#!/usr/bin/python3
"""D641: one coordinated local PAPER-only release of D639/D640/D641.

First select the dual-version panel under its existing lock. Then select
guard, supervisor, motor and the reviewed rolling funding authorization
under the existing D539/profile locks. No forced motor restart, no new
service, market request, strategy edit, real order or reset of funding.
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

OLD="0fa31d7d55be70223a15ee0f4f49a18981e336cb"
OLD_TREE="634a1d3e10094da65e059e9d92b7c336e69c0e40"
PANEL_OLD="6dbfc33302cf3e39bb4cff818ccfab5305c3ea1c"
PANEL_TREE="691688e7895a80de51cf4430fd510c398035b91a"
PLAN="c75970add1977a13cee71c57b5968f8b3a71b6ab83011d578e2504277ed9fdcc"
SUPPLEMENT="410e4a81421f7079109f31d0b691b0ea0520c32cbb66a09cf67c42332bdfaec0"
PRIMARY_BATCH="0742faa9b6a1be498c799e8b8eb6883d8b7e204c0683aaa0085e635df6fa0388"
SUPPLEMENT_BATCH="9aef1f9faeb4354453e657c715ded6ef59efb93aca300333f01ebf2633835eed"
SUP=Path("/opt/cia-collection-supervisor")
PRODUCT=Path("/opt/cia-paper-product")
OLD_SUP=SUP/"d636-repo"
OLD_MOTOR=PRODUCT/"d636-motor-repo"
OLD_PANEL=PRODUCT/"d637-panel-repo"
NEW_SUP=SUP/"d641-repo"
NEW_MOTOR=PRODUCT/"d641-motor-repo"
NEW_PANEL=PRODUCT/"d641-panel-repo"
GUARD_STAGE=SUP/"d641-previous-guard-repo"
PANEL_DROP=Path("/etc/systemd/system/cia-paper-config-d498.service.d/99-cia-zz-d638-panel.conf")
PANEL_RECEIPT=PRODUCT/"d641-panel-publication-receipt.json"
BACKUP=SUP/"d641-before-release.json"
RECEIPT=SUP/"d641-publication-receipt.json"
LOCK=Path("/run/cia-paper-d519-cutover.lock")
PROFILE_LOCK=Path("/home/cia-probe/agent/d487-profile-20261123/.paper-profile.lock")
HELPER=SUP/"d627-repo/deploy/vps/publish_d627_financial_once.py"
HELPER_SHA="b7300ddce10d8b9a623093a7990bae603e07d84aa0a42feedb55eb3d3fb12b5e"
PANEL_HELPER_REL="deploy/vps/publish_d638_private_panel_once.py"
PANEL_HELPER_BLOB="1f06b4f00e4bb0a85e7bdeab277d5d602cd547f9"
REL="deploy/vps/publish_d641_rolling_paper_once.py"
MOTOR_CONFIG_SHA="db1b05c8eb426f650b33f8eff13f0437e2facb8c17899ea05a25914f9cc8b5bb"
PANEL_CONFIG_SHA="ff74092014ea93a3029a8a3e7d7d4302006ef8090f06f7f0df7ca19ab113185a"
SUP_CONFIG_SHA="9c2bdf907690942fa0f640b0c34f955e9935d9283bc18b0e1d77089bbd854078"
PRESERVED={
    SUP/"d636-publication-receipt.json":"028bdf28c1a62a9ad180c398938a8c0d7abb4371367c24add68b53cab85d655a",
    SUP/"d636-before-release.json":"0f81542888fdd29eacf5f734c0e8ddc5f82b9234150d4c52ee89f1b9a427683b",
    PRODUCT/"d638-panel-publication-receipt.json":"7fc7cf06465a8adfc717f1bae0701d2f4f908109ab98227ad5af1285dec0d6c4",
}
HEX40=re.compile(r"[a-f0-9]{40}\Z")
HEX64=re.compile(r"[a-f0-9]{64}\Z")
LIMIT_KEYS=("max_new_cohorts","max_positions_per_cohort","max_new_positions","max_public_gets")


class ReleaseStop(RuntimeError):
    pass


def require(ok, reason):
    if not ok:
        raise ReleaseStop(reason)


def local_gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0
            and sys.stdin.isatty() and socket.gethostname()=="srv1319424",
            "local_admin_terminal_required")


def load_helpers():
    for parent in reversed(HELPER.parents):
        s=parent.lstat()
        require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022,
                "unsafe_helper_parent")
    with os.fdopen(os.open(HELPER,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),"rb") as f:
        s=os.fstat(f.fileno());raw=f.read(100001);end=os.fstat(f.fileno())
        require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1
                and not s.st_mode&0o022 and 0<len(raw)==s.st_size<=100000
                and (s.st_mtime_ns,s.st_ctime_ns)==(end.st_mtime_ns,end.st_ctime_ns)
                and hashlib.sha256(raw).hexdigest()==HELPER_SHA,"helper_pin_changed")
    ns={"__name__":"cia_verified_d627_helpers","__file__":str(HELPER)}
    exec(compile(raw,str(HELPER),"exec"),ns)
    return SimpleNamespace(**ns)


def panel_helpers(h, repo):
    # Never import from an owner-writable checkout. Reuse the exact reviewed
    # D638 readback functions from the already verified root-owned tree.
    path=repo/PANEL_HELPER_REL
    raw=h.root_bytes(path,100000)
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    require(blob==PANEL_HELPER_BLOB,"panel_helper_blob_changed")
    ns={"__name__":"cia_verified_d638_readback","__file__":str(path)}
    exec(compile(raw,str(path),"exec"),ns)
    return SimpleNamespace(**ns)


def exists(path):
    return path.exists() or path.is_symlink()


class Release:
    def __init__(self,h,p,commit,tree,limits):
        require(type(commit) is str and HEX40.fullmatch(commit)
                and commit not in (OLD,PANEL_OLD) and type(tree) is str
                and HEX40.fullmatch(tree) and tree not in (OLD_TREE,PANEL_TREE),
                "reviewed_release_pin_required")
        require(type(limits) is dict and set(limits)==set(LIMIT_KEYS)
                and all(type(limits[k]) is int and 1<=limits[k]<=cap
                        for k,cap in zip(LIMIT_KEYS,(30,4096,4096,102400)))
                and limits["max_positions_per_cohort"]<=limits["max_new_positions"],
                "explicit_rolling_limits_required")
        self.h=h;self.p=p;self.commit=commit;self.tree=tree;self.limits=dict(limits)

    def manifest(self,repo,commit,tree):
        return self.h.canonical({"schema":"cia-collector-release-v1",
            "contract":"d558-local-history-supervisor-v1","checkout":repo.name,
            "commit":commit,"tree":tree})+b"\n"

    def old_marker(self):
        return {"schema":"d635-reviewed-funding-cohorts-v2","plan_sha256":PLAN,
                "motor_commit":OLD,"primary_batch_sha256":PRIMARY_BATCH,
                "supplemental_plan_sha256s":[SUPPLEMENT]}

    def marker(self):
        return {**self.old_marker(),"schema":"d640-reviewed-rolling-funding-v3",
                "motor_commit":self.commit,"rolling":{**self.limits,
                "base_supplemental_batch_sha256s":[SUPPLEMENT_BATCH]}}

    def authorization(self):
        marker=self.marker()
        del marker["motor_commit"]
        return self.h.sha(self.h.canonical(marker))

    def motor_drop(self,repo):
        raw=self.h.motor_drop()
        prior=str(PRODUCT/"d627-motor-repo").encode("ascii")
        require(raw.count(prior)==1,"motor_drop_template")
        return raw.replace(prior,str(repo).encode("ascii"))

    def panel_drop(self,repo):
        raw=self.p.drop_bytes()
        prior=str(OLD_PANEL).encode("ascii")
        require(raw.count(prior)==1,"panel_drop_template")
        return raw.replace(prior,str(repo).encode("ascii"))

    def files(self):
        h=self.h
        return ((h.MANIFEST,self.manifest(OLD_SUP,OLD,OLD_TREE),
                 self.manifest(NEW_SUP,self.commit,self.tree)),
                (h.ACTIVATION,h.canonical(self.old_marker()),h.canonical(self.marker())),
                (h.M_DROP,self.motor_drop(OLD_MOTOR),self.motor_drop(NEW_MOTOR)))

    def preserved(self):
        h=self.h
        for repo,commit,tree in ((OLD_SUP,OLD,OLD_TREE),(OLD_MOTOR,OLD,OLD_TREE),
                                 (OLD_PANEL,PANEL_OLD,PANEL_TREE)):
            h.pin(repo,commit,tree)
        require(h.sha(h.root_bytes(h.SELECTOR))==h.SELECTOR_SHA,"selector_changed")
        for path,digest in PRESERVED.items():
            require(h.sha(h.root_bytes(path))==digest,"previous_release_receipt_changed")
        require(h.root_bytes(h.S_DROP)==h.supervisor_drop()
                and h.sha(h.cmd(h.CTL,"cat",h.SUPERVISOR))==SUP_CONFIG_SHA
                and h.show(h.SUPERVISOR,"User")==h.OWNER
                and h.show(h.SUPERVISOR,"ProtectSystem")=="strict"
                and h.show(h.SUPERVISOR,"ProtectHome")=="read-only"
                and h.show(h.SUPERVISOR,"NeedDaemonReload")=="no",
                "supervisor_config_changed")
        for u in (h.REST,h.ROT):
            path=h.SYSTEM/(u+".d")/"93-cia-collection-supervisor.conf"
            require(h.sha(h.root_bytes(path))==h.GUARD_DROP_SHA
                    and h.show(u,"DropInPaths")==str(path),"j1_guard_changed")

    def motor_unit(self,repo):
        h=self.h
        require(h.show(h.MOTOR,"WorkingDirectory")==str(repo)
                and h.unit_args(h.show(h.MOTOR,"ExecStart"))==h.OLD_ARGS+h.FLAGS
                and h.show(h.MOTOR,"User")==h.OWNER and h.show(h.MOTOR,"Group")==h.OWNER
                and h.show(h.MOTOR,"Restart")=="always"
                and h.show(h.MOTOR,"MemoryMax")=="671088640"
                and h.show(h.MOTOR,"NoNewPrivileges")=="yes"
                and h.show(h.MOTOR,"NeedDaemonReload")=="no","motor_unit_changed")

    def panel_config(self,repo):
        h=self.h
        require(h.root_bytes(PANEL_DROP)==self.panel_drop(repo)
                and h.show(h.PANEL,"WorkingDirectory")==str(repo)
                and h.unit_args(h.show(h.PANEL,"ExecStart"))==self.p.NEW_ARGS
                and h.show(h.PANEL,"User")==h.OWNER and h.show(h.PANEL,"Group")==h.OWNER
                and h.show(h.PANEL,"NoNewPrivileges")=="yes"
                and h.show(h.PANEL,"ProtectSystem")=="strict"
                and h.show(h.PANEL,"MemoryMax")=="201326592"
                and h.show(h.PANEL,"NeedDaemonReload")=="no","panel_unit_changed")
        if repo==OLD_PANEL:
            require(h.sha(h.cmd(h.CTL,"cat",h.PANEL))==PANEL_CONFIG_SHA,
                    "old_panel_unit_changed")

    def panel_runtime(self,repo):
        h=self.h
        self.panel_config(repo)
        pid=h.show(h.PANEL,"MainPID")
        require(h.show(h.PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0,
                "panel_inactive")
        proc=Path("/proc")/pid
        require(proc.joinpath("cwd").resolve(strict=True)==repo
                and proc.joinpath("cmdline").read_bytes()==h.expected_argv(self.p.NEW_ARGS),
                "panel_runtime_changed")
        self.p.PanelRelease(h).listener()
        require(h.show(h.PANEL,"MainPID")==pid,"panel_runtime_transition")

    def wait_panel(self,repo):
        end=time.monotonic()+20
        while True:
            try:
                self.panel_runtime(repo)
                profile=self.p.readonly(self.p.data("/api/profile"))
                require(type(profile.get("revision")) is str and HEX64.fullmatch(profile["revision"]),
                        "panel_profile_unavailable")
                return
            except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=end:
                    raise ReleaseStop("panel_not_ready")
                time.sleep(.5)

    def panel_receipt(self):
        return self.h.canonical({"schema":"d641-dual-funding-panel-v1","commit":self.commit,
            "tree":self.tree,"predecessor":PANEL_OLD,"listener":"127.0.0.1:8766",
            "orders_sent":False,"profile_modified":False})

    def panel_selected(self):
        if not exists(PANEL_RECEIPT):
            return False
        require(self.h.root_bytes(PANEL_RECEIPT)==self.panel_receipt(),"panel_receipt_conflict")
        self.h.pin(NEW_PANEL,self.commit,self.tree)
        self.panel_runtime(NEW_PANEL)
        return True

    def finance_readback(self,*,rolling):
        f=self.p.readonly(self.p.data("/api/paper-finance?bankroll=200"))
        n=f.get("funding_outside_frozen_cohort_closed")
        require(f.get("funding_rolling_enabled") is rolling
                and type(n) is int and n>=0
                and f.get("funding_resolved_closed_positions",0)>=242
                and f.get("funding_settlement_verified") is False
                and f.get("account_balance_verified") is False
                and f.get("position_inventory_stable_on_readback") is True
                and f.get("public_gets")==0 and f.get("profile_modified") is False,
                "dual_funding_panel_readback")
        return f

    def rollback_panel(self):
        h=self.h
        old,new=self.panel_drop(OLD_PANEL),self.panel_drop(NEW_PANEL)
        actual=h.root_bytes(PANEL_DROP)
        require(actual in (old,new),"panel_rollback_conflict")
        if actual==new:
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            h.atomic_file(PANEL_DROP,old,replace=True)
        h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.panel_config(OLD_PANEL)
        h.cmd(h.CTL,"start",h.PANEL,timeout=30)
        self.wait_panel(OLD_PANEL)

    def install_panel(self):
        h=self.h
        if self.panel_selected():
            self.finance_readback(rolling=False)
            return
        with h.existing_owner_lock(PROFILE_LOCK):
            self.panel_runtime(OLD_PANEL)
            before=self.p.snapshot_panel(modern=True)
            others=self.p.PanelRelease(h).other_config()
            self.p.idle_research()
            try:
                h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
                h.atomic_file(PANEL_DROP,self.panel_drop(NEW_PANEL),replace=True)
                h.cmd(h.CTL,"daemon-reload",timeout=45)
                self.panel_config(NEW_PANEL)
                h.cmd(h.CTL,"start",h.PANEL,timeout=30)
                self.wait_panel(NEW_PANEL)
                after=self.p.snapshot_panel(modern=True)
                self.p.compatible(before,after)
                self.finance_readback(rolling=False)
                require(self.p.PanelRelease(h).other_config()==others,"nonpanel_units_changed")
                h.atomic_file(PANEL_RECEIPT,self.panel_receipt())
            except BaseException:
                if exists(PANEL_RECEIPT):
                    print("D641_PANEL_ROLLBACK=REVIEW_REQUIRED_RECEIPT_EXISTS",file=sys.stderr)
                    raise
                try:
                    self.rollback_panel()
                    print("D641_PANEL_ROLLBACK=RESTORED",file=sys.stderr)
                except BaseException:
                    print("D641_PANEL_ROLLBACK=REVIEW_REQUIRED",file=sys.stderr)
                    raise
                raise
        print("D641_DUAL_PANEL=PASS",flush=True)

    def baseline(self):
        h=self.h
        self.preserved()
        h.pin(h.GUARD,OLD,OLD_TREE)
        for path,old,_ in self.files():
            require(h.root_bytes(path)==old,"predecessor_selection_changed")
        require(h.sha(h.cmd(h.CTL,"cat",h.MOTOR))==MOTOR_CONFIG_SHA,"old_motor_unit_changed")
        self.motor_unit(OLD_MOTOR)
        h.absent(BACKUP);h.absent(RECEIPT)

    def readback(self,*,initialize=False):
        h=self.h
        args=tuple(x for k in LIMIT_KEYS for x in ("--"+k.replace("_","-"),str(self.limits[k])))
        mode=("--initialize-unapproved-state",) if initialize else ()
        report=json.loads(h.owner(h.VENV,"-B","-m","scripts.preflight_rolling_funding_d640",
            "--confirm-owner-rolling-rehearsal","--check-motor-compatible",
            "--predecessor-commit",OLD,"--target-commit",self.commit,*args,*mode,
            cwd=NEW_MOTOR,timeout=120))
        m=report.get("motor_compatibility")
        require(report.get("status")=="d640_owner_rolling_preflight"
                and report.get("marker")==self.marker()
                and report.get("authorization_sha256")==self.authorization()
                and report.get("legacy_positions")==242 and report.get("legacy_gets")==95
                and report.get("legacy_batches_unchanged") is True
                and report.get("activation_unchanged") is True
                and report.get("read_only") is (not initialize)
                and report.get("orders_sent") is False and report.get("public_gets")==0
                and type(m) is dict and m.get("read_only") is True
                and m.get("orders_sent") is False and m.get("public_gets")==0
                and type(m.get("profile_sha256")) is str and HEX64.fullmatch(m["profile_sha256"])
                and h.selection_eligible(m,compatible_held=True),
                "owner_rolling_preflight_failed")
        if initialize:
            require(report.get("initial_state_present") is True,"rolling_state_not_initialized")
        return report

    def receipt(self):
        return self.h.canonical({"schema":"d641-coordinated-rolling-paper-v1","commit":self.commit,
            "tree":self.tree,"predecessor":OLD,"panel_predecessor":PANEL_OLD,
            "authorization_sha256":self.authorization(),"marker":self.marker(),
            "motor_restart_requested":False,"funding_reset":False,"profile_modified":False,
            "orders_sent":False})

    def backup_bytes(self):
        return self.h.canonical({"schema":"d641-before-selection-v1","commit":self.commit,
            "tree":self.tree,"files":{str(path):old.decode("ascii") for path,old,_ in self.files()}})

    def verify_selector(self):
        h=self.h
        proof=json.loads(h.owner(h.VENV,"-I","-B",h.SELECTOR,"inspect",timeout=45))
        require(proof.get("status")=="release_pin_verified" and proof.get("commit")==self.commit
                and proof.get("tree")==self.tree and proof.get("orders_sent") is False,
                "selector_readback")

    def verify_selected(self):
        h=self.h
        self.preserved()
        require(self.panel_selected(),"dual_panel_not_selected")
        for path,_,new in self.files():
            require(h.root_bytes(path)==new,"selected_file_changed")
        for repo in (NEW_SUP,NEW_MOTOR,h.GUARD):
            h.pin(repo,self.commit,self.tree)
        h.pin(GUARD_STAGE,OLD,OLD_TREE)
        self.motor_unit(NEW_MOTOR)
        # This is a read-only validation of the authorized chain, including
        # already progressed state on an idempotent invocation.
        worker=("import json;from crypto_intelligence_agent import j4_rolling_funding_d640 as r;"
                "from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as s;"
                "a=s.read_activation();states=r.read_states(r.STATE_HOME,a);"
                "print(json.dumps({'authorization':r.authorization_digest(a),"
                "'chain_count':len(r.plan_chain(r.STATE_HOME,a,states=states)),"
                "'marker_stable':s.read_activation()==a}))")
        proof=json.loads(h.owner(h.VENV,"-B","-c",worker,cwd=NEW_MOTOR,timeout=60))
        require(proof.get("authorization")==self.authorization()
                and proof.get("marker_stable") is True and type(proof.get("chain_count")) is int
                and 2<=proof["chain_count"]<=2+self.limits["max_new_cohorts"],
                "selected_state_unavailable")
        self.verify_selector()
        self.finance_readback(rolling=True)

    def selected(self):
        if not exists(RECEIPT):
            return False
        require(self.h.root_bytes(RECEIPT)==self.receipt()
                and self.h.root_bytes(BACKUP)==self.backup_bytes(),"receipt_or_backup_conflict")
        self.verify_selected()
        return True

    def rollback_preselection(self):
        h=self.h
        require(h.root_bytes(h.M_DROP)==self.motor_drop(OLD_MOTOR)
                and h.root_bytes(BACKUP)==self.backup_bytes(),"motor_selection_boundary")
        files=self.files()[:2]
        for path,old,new in files:
            require(h.root_bytes(path) in (old,new),"rollback_file_conflict")
        current=h.cmd(h.GIT,"-C",h.GUARD,"rev-parse","HEAD").strip()
        if current==self.commit.encode("ascii"):
            h.pin(h.GUARD,self.commit,self.tree);h.pin(GUARD_STAGE,OLD,OLD_TREE)
            h.exchange(h.GUARD,GUARD_STAGE)
        else:
            h.pin(h.GUARD,OLD,OLD_TREE);h.pin(GUARD_STAGE,self.commit,self.tree)
        for path,old,_ in files:
            if h.root_bytes(path)!=old:
                h.atomic_file(path,old,replace=True)
        self.preserved();self.motor_unit(OLD_MOTOR)
        BACKUP.unlink();h.fsync_dir(BACKUP.parent)
        # The new panel is deliberately retained: it supports v2 and v3.

    def select_motor(self,first):
        h=self.h
        self.baseline()
        require(self.panel_selected(),"dual_panel_required_first")
        h.j1_ready()
        before=h.motor_identity()
        require(before[2]==OLD_MOTOR and before[3]==h.expected_argv(h.OLD_ARGS+h.FLAGS),
                "predecessor_runtime_changed")
        second=self.readback(initialize=True)
        require(first["motor_compatibility"]["profile_sha256"]==
                second["motor_compatibility"]["profile_sha256"],"profile_changed")
        h.atomic_file(BACKUP,self.backup_bytes())
        try:
            h.j1_ready()
            h.exchange(h.GUARD,GUARD_STAGE)
            h.atomic_file(h.MANIFEST,self.manifest(NEW_SUP,self.commit,self.tree),replace=True)
            self.verify_selector()
            last=self.readback()
            require(last["initial_state_present"] is True
                    and last["authorization_sha256"]==second["authorization_sha256"]
                    and last["motor_compatibility"]["profile_sha256"]==
                    second["motor_compatibility"]["profile_sha256"]
                    and h.motor_identity()==before,"state_profile_or_runtime_changed")
            h.j1_ready()
            h.atomic_file(h.ACTIVATION,h.canonical(self.marker()),replace=True)
            h.atomic_file(h.M_DROP,self.motor_drop(NEW_MOTOR),replace=True)
            h.cmd(h.CTL,"daemon-reload",timeout=45)
            self.verify_selected()
            h.atomic_file(RECEIPT,self.receipt())
        except BaseException:
            try:
                pre_boundary=h.root_bytes(h.M_DROP)==self.motor_drop(OLD_MOTOR)
            except (OSError,RuntimeError):
                pre_boundary=False
            if pre_boundary:
                try:
                    self.rollback_preselection()
                    print("D641_MOTOR_ROLLBACK=PRESELECTION_RESTORED",file=sys.stderr)
                except BaseException:
                    print("D641_MOTOR_ROLLBACK=REVIEW_REQUIRED",file=sys.stderr)
                    raise
            else:
                print("D641_MOTOR_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED",file=sys.stderr)
            raise

    def publish(self):
        h=self.h
        if self.selected():
            print("D641_ALREADY_SELECTED=YES")
            return
        self.baseline()
        for repo in (NEW_MOTOR,NEW_PANEL,GUARD_STAGE):
            h.stage(repo,self.commit,self.tree,NEW_SUP)
        first=self.readback()
        self.install_panel()
        with h.existing_owner_lock(h.HOME/"d539-history.lock"),h.existing_owner_lock(PROFILE_LOCK):
            self.select_motor(first)
        print("D641_COORDINATED_SELECTION=PASS")
        print("D641_DUAL_PANEL=PASS")
        print("D641_FUNDING_AUTHORIZATION=DEFER_UNTIL_VERIFIED_NEW_RUNTIME")
        print("D641_MOTOR_RESTARTED=NO")
        print("D641_PROFILE_MODIFIED=NO")
        print("D641_ORDERS_SENT=NO")


def publish(commit,tree,limits):
    local_gate()
    h=load_helpers()
    require(type(commit) is str and HEX40.fullmatch(commit) and commit not in (OLD,PANEL_OLD)
            and type(tree) is str and HEX40.fullmatch(tree) and tree not in (OLD_TREE,PANEL_TREE),
            "reviewed_release_pin_required")
    os.mkdir(LOCK,0o700)
    try:
        h.stage(NEW_SUP,commit,tree)
        require(Path(__file__).read_bytes()==h.root_bytes(NEW_SUP/REL),"installer_blob_mismatch")
        Release(h,panel_helpers(h,NEW_SUP),commit,tree,limits).publish()
    finally:
        os.rmdir(LOCK)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-coordinated-paper-rolling-funding",action="store_true",required=True)
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("commit")
    p.add_argument("tree")
    for key in LIMIT_KEYS:
        p.add_argument("--"+key.replace("_","-"),type=int,required=True)
    a=p.parse_args()
    os.umask(0o077)
    try:
        publish(a.commit,a.tree,{key:getattr(a,key) for key in LIMIT_KEYS})
    except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError) as exc:
        print("D641_STOP="+(str(exc) if type(exc) is ReleaseStop else type(exc).__name__),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
