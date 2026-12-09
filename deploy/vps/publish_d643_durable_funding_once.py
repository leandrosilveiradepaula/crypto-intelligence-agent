#!/usr/bin/python3
"""D643: coordinated successor of the installed D641 + D642 capacity.

Reuse the exact D641 low-level release checks, not its predecessor-specific
transaction. No restart of the motor, quota reset, strategy change or GET.
The administrative terminal and existing locks remain mandatory.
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
from types import SimpleNamespace

OLD="9ae1204fba76148d143baf31a9e401bac855efce"
OLD_TREE="9e4467b70e8d126858ff23dfab1dd58b2cd2b553"
SUP=Path("/opt/cia-collection-supervisor")
PRODUCT=Path("/opt/cia-paper-product")
OLD_SUP=SUP/"d641-repo"
OLD_MOTOR=PRODUCT/"d641-motor-repo"
OLD_PANEL=PRODUCT/"d641-panel-repo"
NEW_SUP=SUP/"d643-repo"
NEW_MOTOR=PRODUCT/"d643-motor-repo"
NEW_PANEL=PRODUCT/"d643-panel-repo"
GUARD_STAGE=SUP/"d643-previous-guard-repo"
D641_HELPER=OLD_SUP/"deploy/vps/publish_d641_rolling_paper_once.py"
D641_BLOB="2910b3cd8aafa9aa023eff1bd041cee78a17f96b"
D642_RECEIPT=SUP/"d642-funding-capacity-receipt.json"
D641_RECEIPT=SUP/"d641-publication-receipt.json"
PANEL_DROP=Path("/etc/systemd/system/cia-paper-config-d498.service.d/99-cia-zz-d638-panel.conf")
PANEL_RECEIPT=PRODUCT/"d643-panel-publication-receipt.json"
BACKUP=SUP/"d643-before-release.json"
RECEIPT=SUP/"d643-publication-receipt.json"
REL="deploy/vps/publish_d643_durable_funding_once.py"
LIMITS={"max_new_cohorts":128,"max_positions_per_cohort":16,
        "max_new_positions":128,"max_public_gets":500}
PRESERVED={
    D641_RECEIPT:"894ee7a9621c403357f45f51a96554ee55ddc4e4f759ef7993007287cde966c3",
    SUP/"d641-before-release.json":"e07d9db771b3e98557ef8b70a82e50e0b6ed0b3c52df567f3ed6cc8b1d5f3717",
    PRODUCT/"d641-panel-publication-receipt.json":"1e0e824382744a592008639ce27ba6cfc84308b7d8f7229e63582464524fe724",
    SUP/"d642-funding-capacity-intent.json":"81d70840c373c3c8c16125c17a0affd7c4e633682b907ada389486a710404e29",
    D642_RECEIPT:"81d70840c373c3c8c16125c17a0affd7c4e633682b907ada389486a710404e29",
}
MOTOR_CONFIG_SHA="b196b3ca5153fac52c4270ee8323a6b0a778331468bbc09f56404fa02b07428c"
PANEL_CONFIG_SHA="1d8c65994041bfb4f60f196f9c01475acf04059458abba98e7be22ae58dc9778"
HEX40=re.compile(r"[a-f0-9]{40}\Z")
HEX64=re.compile(r"[a-f0-9]{64}\Z")
PREFIX=("old_state_sha256","prepared_state_sha256","preserved_cohorts",
        "preserved_positions","preserved_gets")


class Stop(RuntimeError):
    pass


def require(ok,reason):
    if not ok:
        raise Stop(reason)


def exists(path):
    return path.exists() or path.is_symlink()


def local_gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0 and sys.stdin.isatty()
            and socket.gethostname()=="srv1319424","local_admin_terminal_required")


def verified_d641():
    for parent in reversed(D641_HELPER.parents):
        s=parent.lstat()
        require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022,
                "unsafe_d641_helper_parent")
    with os.fdopen(os.open(D641_HELPER,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),"rb") as f:
        s=os.fstat(f.fileno());raw=f.read(100001);end=os.fstat(f.fileno())
        require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1
                and not s.st_mode&0o022 and 0<len(raw)==s.st_size<=100000
                and (s.st_mtime_ns,s.st_ctime_ns)==(end.st_mtime_ns,end.st_ctime_ns)
                and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==D641_BLOB,
                "d641_helper_pin")
    ns={"__name__":"verified_d641_release","__file__":str(D641_HELPER)}
    exec(compile(raw,str(D641_HELPER),"exec"),ns)
    return SimpleNamespace(**ns)


def target_valid(commit,tree):
    require(type(commit) is str and HEX40.fullmatch(commit) and commit!=OLD
            and type(tree) is str and HEX40.fullmatch(tree) and tree!=OLD_TREE,
            "reviewed_release_pin_required")


def predecessor(h):
    raw=h.root_bytes(D642_RECEIPT)
    require(h.sha(raw)==PRESERVED[D642_RECEIPT],"d642_receipt_changed")
    rec=json.loads(raw)
    require(h.canonical(rec)==raw and rec["commit"]==OLD and rec["tree"]==OLD_TREE
            and rec["orders_sent"] is False and rec["profile_modified"] is False
            and rec["schema"]=="d642-cohort-capacity-v1","d642_receipt_contract")
    prior=rec["old_marker"];active=rec["new_marker"]
    require(active=={**prior,"rolling":{**prior["rolling"],"max_new_cohorts":30}}
            and prior["motor_commit"]==OLD and prior["schema"]=="d640-reviewed-rolling-funding-v3"
            and {k:active["rolling"][k] for k in LIMITS}=={**LIMITS,"max_new_cohorts":30}
            and prior["rolling"]["max_new_cohorts"]==8,"d642_marker_contract")
    first=h.root_bytes(D641_RECEIPT)
    require(h.sha(first)==PRESERVED[D641_RECEIPT] and json.loads(first)["marker"]==prior,
            "d641_receipt_changed")
    return active


def release_class(d641):
    # Inherit only reusable template/unit/selector checks. All transaction
    # boundaries and predecessor-specific paths are explicit in this class.
    class Release(d641.Release):
        def __init__(self,h,p,commit,tree):
            target_valid(commit,tree)
            self.h=h;self.p=p;self.commit=commit;self.tree=tree
            self.limits=dict(LIMITS)
            self.previous=predecessor(h)

        def old_marker(self):
            return self.previous

        def marker(self):
            return {**self.previous,"motor_commit":self.commit,
                    "rolling":{**self.previous["rolling"],**LIMITS}}

        def files(self):
            h=self.h
            return ((h.MANIFEST,self.manifest(OLD_SUP,OLD,OLD_TREE),
                     self.manifest(NEW_SUP,self.commit,self.tree)),
                    (h.ACTIVATION,h.canonical(self.previous),h.canonical(self.marker())),
                    (h.M_DROP,self.motor_drop(OLD_MOTOR),self.motor_drop(NEW_MOTOR)))

        def preserved(self):
            super().preserved()
            h=self.h
            for repo in (OLD_SUP,OLD_MOTOR,OLD_PANEL):
                h.pin(repo,OLD,OLD_TREE)
            require(predecessor(h)==self.previous,"predecessor_receipt_changed")
            for path,digest in PRESERVED.items():
                require(h.sha(h.root_bytes(path))==digest,"historical_receipt_changed")

        def panel_config(self,repo):
            super().panel_config(repo)
            if repo==OLD_PANEL:
                require(self.h.sha(self.h.cmd(self.h.CTL,"cat",self.h.PANEL))==PANEL_CONFIG_SHA,
                        "d641_panel_config_changed")

        def panel_receipt(self):
            return self.h.canonical({"schema":"d643-capacity-panel-v1","commit":self.commit,
                "tree":self.tree,"predecessor":OLD,"listener":"127.0.0.1:8766",
                "orders_sent":False,"profile_modified":False})

        def panel_selected(self):
            if not exists(PANEL_RECEIPT):
                return False
            require(self.h.root_bytes(PANEL_RECEIPT)==self.panel_receipt(),"panel_receipt_conflict")
            self.h.pin(NEW_PANEL,self.commit,self.tree)
            self.panel_runtime(NEW_PANEL)
            return True

        def finance_readback(self,*,cohorts_limit):
            f=super().finance_readback(rolling=True)
            c=f.get("funding_capacity")
            require(type(c) is dict and c.get("cohorts_limit")==cohorts_limit
                    and c.get("positions_limit")==128 and c.get("public_gets_limit")==500
                    and type(c.get("cohorts_used")) is int and 8<=c["cohorts_used"]<=cohorts_limit
                    and type(c.get("positions_used")) is int and 13<=c["positions_used"]<=128
                    and type(c.get("public_gets_used")) is int and 13<=c["public_gets_used"]<=500
                    and f.get("funding_resolved_closed_positions",0)>=255
                    and "closed_conditional_net_after_funding_low_quote" in f
                    and "closed_conditional_net_after_funding_high_quote" in f,
                    "capacity_panel_readback")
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
                self.finance_readback(cohorts_limit=30)
                return
            with h.existing_owner_lock(d641.PROFILE_LOCK):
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
                    self.p.compatible(before,self.p.snapshot_panel(modern=True))
                    self.finance_readback(cohorts_limit=30)
                    require(self.p.PanelRelease(h).other_config()==others,"nonpanel_units_changed")
                    h.atomic_file(PANEL_RECEIPT,self.panel_receipt())
                except BaseException:
                    if not exists(PANEL_RECEIPT):
                        try:
                            self.rollback_panel()
                            print("D643_PANEL_ROLLBACK=RESTORED",file=sys.stderr)
                        except BaseException:
                            print("D643_PANEL_ROLLBACK=REVIEW_REQUIRED",file=sys.stderr)
                            raise
                    else:
                        print("D643_PANEL_ROLLBACK=REVIEW_REQUIRED_RECEIPT_EXISTS",file=sys.stderr)
                    raise
            print("D643_CAPACITY_PANEL=PASS",flush=True)

        def baseline(self):
            h=self.h
            self.preserved();h.pin(h.GUARD,OLD,OLD_TREE)
            for path,old,_ in self.files():
                require(h.root_bytes(path)==old,"predecessor_selection_changed")
            require(h.sha(h.cmd(h.CTL,"cat",h.MOTOR))==MOTOR_CONFIG_SHA,"d641_motor_config_changed")
            self.motor_unit(OLD_MOTOR)
            h.absent(BACKUP);h.absent(RECEIPT)

        def readback(self,mode="inspect"):
            h=self.h
            require(mode in ("inspect","prepare","verify"),"worker_mode")
            motor=("--check-motor-compatible",) if mode!="verify" else ()
            q=json.loads(h.owner(h.VENV,"-B","-m","scripts.preflight_funding_capacity_d643",
                "--confirm-owner-capacity-rehearsal","--target-commit",self.commit,
                "--mode",mode,*motor,cwd=NEW_MOTOR,timeout=120))
            require(q.get("status")=="d643_owner_capacity_preflight"
                    and q.get("old_marker")==self.previous and q.get("marker")==self.marker()
                    and q.get("legacy_positions")==242 and q.get("legacy_gets")==95
                    and q.get("prefix_preserved") is True and q.get("public_gets")==0
                    and q.get("orders_sent") is False and q.get("read_only") is (mode!="prepare")
                    and all(type(q.get(k)) is str and HEX64.fullmatch(q[k]) for k in PREFIX[:2])
                    and all(type(q.get(k)) is int for k in PREFIX[2:])
                    and 8<=q["preserved_cohorts"]<=30 and 13<=q["preserved_positions"]<=128
                    and 13<=q["preserved_gets"]<=500,"owner_capacity_preflight")
            if mode!="inspect":
                require(q.get("initial_state_present") is True,"prepared_state_missing")
            if mode!="verify":
                m=q.get("motor_compatibility")
                require(type(m) is dict and m.get("read_only") is True
                        and m.get("orders_sent") is False and m.get("public_gets")==0
                        and type(m.get("profile_sha256")) is str and HEX64.fullmatch(m["profile_sha256"])
                        and h.selection_eligible(m,compatible_held=True),"motor_incompatible")
            return q

        def prefix(self,proof):
            return {k:proof[k] for k in PREFIX}

        def backup_bytes(self,prefix):
            return self.h.canonical({"schema":"d643-before-selection-v1","commit":self.commit,
                "tree":self.tree,"marker":self.marker(),"prefix":prefix,
                "files":{str(path):old.decode("ascii") for path,old,_ in self.files()}})

        def backup_prefix(self):
            raw=self.h.root_bytes(BACKUP)
            prefix=json.loads(raw)["prefix"]
            require(type(prefix) is dict and set(prefix)==set(PREFIX)
                    and raw==self.backup_bytes(prefix),"backup_conflict")
            return prefix

        def receipt(self,prefix):
            return self.h.canonical({"schema":"d643-coordinated-capacity-paper-v1",
                "commit":self.commit,"tree":self.tree,"predecessor":OLD,
                "marker":self.marker(),"prefix":prefix,"motor_restart_requested":False,
                "funding_reset":False,"profile_modified":False,"orders_sent":False})

        def verify_selected_files(self):
            self.preserved()
            require(self.panel_selected(),"capacity_panel_required")
            for path,_,new in self.files():
                require(self.h.root_bytes(path)==new,"selected_file_changed")
            for repo in (NEW_SUP,NEW_MOTOR,self.h.GUARD):
                self.h.pin(repo,self.commit,self.tree)
            self.h.pin(GUARD_STAGE,OLD,OLD_TREE)

        def verify_selected(self,prefix):
            self.verify_selected_files()
            self.motor_unit(NEW_MOTOR)
            self.verify_selector()
            require(self.prefix(self.readback("verify"))==prefix,"migration_prefix_changed")
            f=self.finance_readback(cohorts_limit=128)
            c=f["funding_capacity"]
            require(c["cohorts_used"]>=prefix["preserved_cohorts"]
                    and c["positions_used"]>=prefix["preserved_positions"]
                    and c["public_gets_used"]>=prefix["preserved_gets"],"panel_prefix_regressed")

        def selected(self):
            if not exists(RECEIPT):
                return False
            prefix=self.backup_prefix()
            require(self.h.root_bytes(RECEIPT)==self.receipt(prefix),"receipt_conflict")
            self.verify_selected(prefix)
            return True

        def rollback_preselection(self,prefix):
            h=self.h
            require(h.root_bytes(h.M_DROP)==self.motor_drop(OLD_MOTOR)
                    and h.root_bytes(BACKUP)==self.backup_bytes(prefix),"motor_selection_boundary")
            for path,old,new in self.files()[:2]:
                require(h.root_bytes(path) in (old,new),"rollback_file_conflict")
            current=h.cmd(h.GIT,"-C",h.GUARD,"rev-parse","HEAD").strip()
            if current==self.commit.encode("ascii"):
                h.pin(h.GUARD,self.commit,self.tree);h.pin(GUARD_STAGE,OLD,OLD_TREE)
                h.exchange(h.GUARD,GUARD_STAGE)
            else:
                h.pin(h.GUARD,OLD,OLD_TREE);h.pin(GUARD_STAGE,self.commit,self.tree)
            for path,old,_ in self.files()[:2]:
                if h.root_bytes(path)!=old:
                    h.atomic_file(path,old,replace=True)
            self.preserved();self.motor_unit(OLD_MOTOR)
            BACKUP.unlink();h.fsync_dir(BACKUP.parent)

        def select_motor(self,first):
            h=self.h
            self.baseline()
            require(self.panel_selected(),"capacity_panel_required_first")
            h.j1_ready()
            before=h.motor_identity()
            require(before[2]==OLD_MOTOR and before[3]==h.expected_argv(h.OLD_ARGS+h.FLAGS),
                    "predecessor_runtime_changed")
            second=self.readback("prepare")
            profile=second["motor_compatibility"]["profile_sha256"]
            require(first["motor_compatibility"]["profile_sha256"]==profile,"profile_changed")
            prefix=self.prefix(second)
            h.atomic_file(BACKUP,self.backup_bytes(prefix))
            try:
                h.j1_ready()
                h.exchange(h.GUARD,GUARD_STAGE)
                h.atomic_file(h.MANIFEST,self.manifest(NEW_SUP,self.commit,self.tree),replace=True)
                self.verify_selector()
                last=self.readback()
                require(last["initial_state_present"] is True and self.prefix(last)==prefix
                        and last["motor_compatibility"]["profile_sha256"]==profile
                        and h.motor_identity()==before,"state_profile_or_runtime_changed")
                h.j1_ready()
                h.atomic_file(h.ACTIVATION,h.canonical(self.marker()),replace=True)
                h.atomic_file(h.M_DROP,self.motor_drop(NEW_MOTOR),replace=True)
                h.cmd(h.CTL,"daemon-reload",timeout=45)
                self.verify_selected(prefix)
                h.atomic_file(RECEIPT,self.receipt(prefix))
            except BaseException:
                try:
                    pre=h.root_bytes(h.M_DROP)==self.motor_drop(OLD_MOTOR)
                except (OSError,RuntimeError):
                    pre=False
                if pre:
                    try:
                        self.rollback_preselection(prefix)
                        print("D643_MOTOR_ROLLBACK=PRESELECTION_RESTORED",file=sys.stderr)
                    except BaseException:
                        print("D643_MOTOR_ROLLBACK=REVIEW_REQUIRED",file=sys.stderr)
                        raise
                else:
                    print("D643_MOTOR_ROLLBACK=NO_REVERT_AFTER_SELECTION",file=sys.stderr)
                raise

        def finish_selected(self):
            # Resume only a fully written selection, never guess a partial
            # marker/guard combination or revert a possibly running motor.
            h=self.h
            prefix=self.backup_prefix()
            self.verify_selected_files()
            h.j1_ready()
            if h.show(h.MOTOR,"NeedDaemonReload")=="yes":
                h.cmd(h.CTL,"daemon-reload",timeout=45)
            self.verify_selected(prefix)
            h.atomic_file(RECEIPT,self.receipt(prefix))
            print("D643_SELECTED_RECEIPT_RECOVERED=YES")

        def publish(self):
            h=self.h
            if self.selected():
                print("D643_ALREADY_SELECTED=YES")
                return
            if exists(BACKUP):
                with h.existing_owner_lock(h.HOME/"d539-history.lock"),h.existing_owner_lock(d641.PROFILE_LOCK):
                    self.finish_selected()
            else:
                self.baseline()
                for repo in (NEW_MOTOR,NEW_PANEL,GUARD_STAGE):
                    h.stage(repo,self.commit,self.tree,NEW_SUP)
                first=self.readback()
                self.install_panel()
                with h.existing_owner_lock(h.HOME/"d539-history.lock"),h.existing_owner_lock(d641.PROFILE_LOCK):
                    self.select_motor(first)
            print("D643_COORDINATED_SELECTION=PASS")
            print("D643_COHORT_CAPACITY=128")
            print("D643_POSITION_AND_GET_BUDGETS_UNCHANGED=YES")
            print("D643_FUNDING_AUTHORIZATION=DEFER_UNTIL_VERIFIED_NEW_RUNTIME")
            print("D643_MOTOR_RESTARTED=NO")
            print("D643_PROFILE_MODIFIED=NO")
            print("D643_ORDERS_SENT=NO")
    return Release


def publish(commit,tree):
    local_gate();target_valid(commit,tree)
    d641=verified_d641();d641.local_gate();h=d641.load_helpers()
    os.mkdir(d641.LOCK,0o700)
    try:
        h.stage(NEW_SUP,commit,tree)
        require(Path(__file__).read_bytes()==h.root_bytes(NEW_SUP/REL),"installer_blob_mismatch")
        release_class(d641)(h,d641.panel_helpers(h,NEW_SUP),commit,tree).publish()
    finally:
        os.rmdir(d641.LOCK)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-durable-paper-funding",action="store_true",required=True)
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("commit");p.add_argument("tree")
    p.add_argument("--max-new-cohorts",type=int,choices=(128,),required=True)
    a=p.parse_args();os.umask(0o077)
    try:
        publish(a.commit,a.tree)
    except (OSError,KeyError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
        print("D643_STOP="+(str(exc) if type(exc) is Stop else type(exc).__name__),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
