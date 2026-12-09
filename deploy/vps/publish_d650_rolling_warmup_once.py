#!/usr/bin/python3
"""D650: select the exact isolated rolling-warmup motor after D651 panel.

Preserve the original guard/supervisor, panel and funding state. Local admin
gate, existing locks and natural rollover; no service restart or migration.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
from types import SimpleNamespace

OLD="2bf861b73873e34b2d45eff2b2b66de896690e0c"
OLD_TREE="b6a98371d9402c7535f3bf4b89ec6e612a010a05"
PRODUCT_COMMIT="b8af0c3a6b5adbd0f413bfce98223f956256c7ce"
PRODUCT_TREE="e79c16120f39ecf2544bb4db2bd7605c5a97dd9c"
SUP=Path("/opt/cia-collection-supervisor")
PRODUCT=Path("/opt/cia-paper-product")
OLD_MOTOR=PRODUCT/"d644-motor-repo"
NEW_MOTOR=PRODUCT/"d650-motor-repo"
BACKUP=SUP/"d650-before-release.json"
RECEIPT=SUP/"d650-publication-receipt.json"
HELPER_URL=("https://raw.githubusercontent.com/leandrosilveiradepaula/"
            "crypto-intelligence-agent/a36a6723aea8262ef38a6336855ad8333cd72083/"
            "deploy/vps/publish_d651_trade_results_once.py")
HELPER_BLOB="5585dfd6cc127aba16fb2ca3a5191a5500b93738"
OLD_CONFIG_SHA="f9c5b8c961c82b7ba4e379b2158be5014b7b2b6ca69ec4747c18b2fba1b21041"
OLD_RECEIPT_SHA="1cb3d702adf3d3be215f4a0d50f809062c438aea20b92d09c56ee8d591485142"
OLD_BACKUP_SHA="dc755a4ecda8a8a2f20c683d557e8a633abc84052dec12fa1f6f19cbf57b9e92"
D648_INTENT_SHA="ec27c491c9b03ebf1ddaea9e4f8b57cb2004920de5f85f346042ae8837e1590f"
D648_RECEIPT_SHA="206700a98139d1b28de2e363c81296bb85a1b61577fa2c74bb1d7a4c7cf95b36"
HEX40=re.compile(r"[a-f0-9]{40}\Z")
HEX64=re.compile(r"[a-f0-9]{64}\Z")
FLAG="--reuse-local-history"
PREFIX=("authorization_sha256","prefix_sha256","prefix_cohorts","prefix_positions","prefix_gets")
# The candidate tree was constructed directly on the installed motor.
# No UI, guard, funding, profile, transport or service code may differ.
ALLOWED=frozenset((
    "crypto_intelligence_agent/j2_j4_dual_public_supervisor_d450.py",
    "crypto_intelligence_agent/j2_j4_public_paper_cycle_d449.py",
    "crypto_intelligence_agent/j2_local_warmup_d644.py",
    "crypto_intelligence_agent/j2_observed_bybit_research.py",
    "crypto_intelligence_agent/j2_rest_ws_causal_warmup_d462.py",
    "crypto_intelligence_agent/j2_rolling_warmup_d649.py",
    "docs/J2_ROLLING_WARMUP_D649.md",
    "scripts/preflight_coordinated_paper_d627.py",
    "scripts/preflight_rolling_warmup_d650.py",
    "tests/test_rolling_warmup_d649.py",
    "tests/test_rolling_warmup_preflight_d650.py",
))


class Stop(RuntimeError):
    pass


def require(ok,reason):
    if not ok:raise Stop(reason)


def exists(p):
    return p.exists() or p.is_symlink()


def local_gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0 and sys.stdin.isatty()
            and socket.gethostname()=="srv1319424","local_admin_terminal_required")


def target_valid(commit,tree):
    require(commit==PRODUCT_COMMIT and tree==PRODUCT_TREE,"exact_reviewed_motor_pin_required")


def verified_helper(raw):
    require(0<len(raw)<=100000 and hashlib.sha1(
        b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,
        "d651_helper_pin")
    ns={"__name__":"verified_d651_release","__file__":"pinned_d651.py"}
    exec(compile(raw,"pinned_d651.py","exec"),ns)
    return SimpleNamespace(**ns)


def load_previous():
    raw=subprocess.run(("/usr/bin/curl","--fail","--silent","--show-error",
        "--location","--proto","=https","--proto-redir","=https",
        "--max-time","90","--max-filesize","100000",HELPER_URL),
        check=True,capture_output=True,timeout=95).stdout
    d651=verified_helper(raw)
    return d651,d651.Release(*d651.load_previous())

def tree_map(raw):
    result={}
    for row in raw.split(b"\0"):
        if not row:continue
        meta,path=row.split(b"\t",1)
        name=path.decode("utf-8");mode,kind,digest=meta.decode("ascii").split()
        require(kind=="blob" and mode in ("100644","100755") and HEX40.fullmatch(digest)
                and name not in result and not name.startswith("/")
                and all(p not in ("",".","..") for p in name.split("/")),"tree_entry_invalid")
        result[name]=(mode,digest)
    return result


def compatible_diff(before,after):
    changed={k for k in set(before)|set(after) if before.get(k)!=after.get(k)}
    require(changed==ALLOWED and not (set(before)-set(after))
            and all(after[k][0]=="100644" and (k not in before or before[k][0]=="100644")
                    for k in ALLOWED),"non_motor_change_or_missing_feature")
    return changed


class Release:
    def __init__(self,d651,panel,commit,tree):
        target_valid(commit,tree)
        self.d651=d651;self.panel=panel
        self.base=panel.base;self.h=panel.h
        self.d644=self.base.d644
        self.d643=self.base.d643;self.d641=self.base.d641;self.q=self.base.q
        self.old_motor=self.base.motor
        self.commit=commit;self.tree=tree
        self.previous=self.old_motor.marker()
        require(self.previous["motor_commit"]==OLD,"predecessor_pin")

    def marker(self):
        return {**self.previous,"motor_commit":self.commit}

    def old_drop(self):
        return self.old_motor.new_drop()

    def new_drop(self):
        raw=self.old_drop();old=("WorkingDirectory="+str(OLD_MOTOR)+"\n").encode()
        require(raw.count(old)==1 and raw.count(str(OLD_MOTOR).encode())==1
                and raw.count(FLAG.encode())==1,"motor_drop_template")
        return raw.replace(old,("WorkingDirectory="+str(NEW_MOTOR)+"\n").encode())

    def files(self):
        h=self.h
        return ((h.ACTIVATION,h.canonical(self.previous),h.canonical(self.marker())),
                (h.M_DROP,self.old_drop(),self.new_drop()))

    def prefix(self,report):
        return {k:report[k] for k in PREFIX}

    def backup(self,prefix,profile):
        return self.h.canonical({"schema":"d650-before-selection-v1","commit":self.commit,
            "tree":self.tree,"marker":self.marker(),"prefix":prefix,"profile_sha256":profile,
            "panel_anchor_sha256":self.panel_anchor(),
            "files":{str(path):old.decode("ascii") for path,old,_ in self.files()}})

    def backup_values(self):
        raw=self.h.root_bytes(BACKUP);obj=json.loads(raw)
        prefix=obj["prefix"];profile=obj["profile_sha256"]
        require(type(prefix) is dict and set(prefix)==set(PREFIX)
                and type(profile) is str and HEX64.fullmatch(profile)
                and raw==self.backup(prefix,profile),"backup_conflict")
        self.validate_prefix(prefix)
        return prefix,profile

    def receipt(self,prefix):
        return self.h.canonical({"schema":"d650-local-warmup-motor-v1","commit":self.commit,
            "tree":self.tree,"predecessor":OLD,"marker":self.marker(),"prefix":prefix,
            "state_migration":False,"funding_reset":False,"motor_restart_requested":False,
            "panel_anchor_sha256":self.panel_anchor(),
            "panel_changed":False,"supervisor_changed":False,"profile_modified":False,
            "orders_sent":False})

    def validate_prefix(self,p):
        require(all(type(p.get(k)) is str and HEX64.fullmatch(p[k]) for k in PREFIX[:2])
                and all(type(p.get(k)) is int for k in PREFIX[2:])
                and 9<=p["prefix_cohorts"]<=128 and 17<=p["prefix_positions"]<=128
                and 17<=p["prefix_gets"]<=500,"funding_prefix_contract")
        stable={k:v for k,v in self.previous.items() if k!="motor_commit"}
        require(p["authorization_sha256"]==self.h.sha(self.h.canonical(stable)),
                "authorization_changed")

    def panel_anchor(self):
        h=self.h;d=self.d644;old=self.old_motor
        prefix,_=old.backup_values()
        require(h.sha(h.root_bytes(d.BACKUP))==OLD_BACKUP_SHA
                and h.sha(h.root_bytes(d.RECEIPT))==OLD_RECEIPT_SHA
                and h.root_bytes(d.RECEIPT)==old.receipt(prefix),"d644_receipt_changed")
        require(h.sha(h.root_bytes(self.panel.d648.INTENT))==D648_INTENT_SHA
                and h.sha(h.root_bytes(self.panel.d648.RECEIPT))==D648_RECEIPT_SHA,
                "d648_receipt_changed")
        # Historical D651 intent is immutable; recompute its old shared
        # digest only while the original D644 selection is still active.
        raw=h.root_bytes(self.d651.INTENT)
        record=json.loads(raw)
        record=self.panel.read_intent(prefix,record["shared"])
        require(h.root_bytes(self.d651.RECEIPT)==self.panel.receipt(record),
                "d651_receipt_changed")
        return h.sha(h.canonical({"intent":h.sha(raw),
            "receipt":h.sha(h.root_bytes(self.d651.RECEIPT)),
            "unit":h.sha(h.cmd(h.CTL,"cat",h.PANEL))}))

    def preserved(self):
        h=self.h;q=self.q;s=self.d643;d=self.d644
        q.preserved()
        for repo in (d.OLD_SUP,d.OLD_MOTOR,d.OLD_PANEL,h.GUARD):
            h.pin(repo,d.OLD,d.OLD_TREE)
        h.pin(s.GUARD_STAGE,s.OLD,s.OLD_TREE)
        for path,pin in ((s.RECEIPT,d.OLD_RECEIPT_SHA),(s.BACKUP,d.OLD_BACKUP_SHA),
                         (s.PANEL_RECEIPT,d.OLD_PANEL_RECEIPT_SHA)):
            require(h.sha(h.root_bytes(path))==pin,"d643_receipt_changed")
        require(h.root_bytes(s.RECEIPT)==q.receipt(q.backup_prefix())
                and h.root_bytes(s.PANEL_RECEIPT)==q.panel_receipt()
                and h.root_bytes(h.MANIFEST)==q.manifest(d.OLD_SUP,d.OLD,d.OLD_TREE),
                "d643_shared_selection_changed")
        q.verify_selector()
        self.panel.verify_product()
        self.panel.runtime(True)
        self.panel_anchor()

    def verify_panel_preselection(self):
        prefix,profile,digest=self.panel.shared()
        record=self.panel.read_intent(prefix,digest)
        require(self.h.root_bytes(self.d651.RECEIPT)==self.panel.receipt(record),
                "d651_preselection_receipt_conflict")
        require(self.panel.snapshot(prefix,new=True)["profile"]==profile,
                "d651_profile_changed")

    def diff(self):
        h=self.h
        h.pin(OLD_MOTOR,OLD,OLD_TREE)
        h.pin(NEW_MOTOR,self.commit,self.tree)
        h.verify_tree_as_owner(NEW_MOTOR,self.commit,self.tree)
        return compatible_diff(tree_map(h.cmd(h.GIT,"-C",OLD_MOTOR,"ls-tree","-r","-z","HEAD")),
                               tree_map(h.cmd(h.GIT,"-C",NEW_MOTOR,"ls-tree","-r","-z","HEAD")))

    def unit(self,*,selected):
        h=self.h
        raw=h.cmd(h.CTL,"cat",h.MOTOR)
        if not selected:
            require(h.sha(raw)==OLD_CONFIG_SHA,"d644_motor_config_changed")
            self.old_motor.unit(selected=True)
            return
        new,old=self.new_drop(),self.old_drop()
        require(raw.count(new)==1 and h.sha(raw.replace(new,old))==OLD_CONFIG_SHA,
                "non_motor_unit_change")
        require(h.show(h.MOTOR,"WorkingDirectory")==str(NEW_MOTOR)
                and h.unit_args(h.show(h.MOTOR,"ExecStart"))==h.OLD_ARGS+h.FLAGS+(FLAG,)
                and h.show(h.MOTOR,"User")==h.OWNER and h.show(h.MOTOR,"Group")==h.OWNER
                and h.show(h.MOTOR,"Restart")=="always"
                and h.show(h.MOTOR,"MemoryMax")=="671088640"
                and h.show(h.MOTOR,"NoNewPrivileges")=="yes"
                and h.show(h.MOTOR,"NeedDaemonReload")=="no","new_motor_unit_mismatch")

    def verify_files(self,*,selected):
        self.preserved();self.diff()
        for path,old,new in self.files():
            require(self.h.root_bytes(path)==(new if selected else old),"selection_file_changed")

    def readback(self,*,prefix=None):
        h=self.h
        args=() if prefix is None else ("--verify","--prefix-cohorts",str(prefix["prefix_cohorts"]))
        out=json.loads(h.owner(h.VENV,"-B","-m","scripts.preflight_rolling_warmup_d650",
            "--target-commit",self.commit,*args,cwd=NEW_MOTOR,timeout=120))
        require(out.get("status")=="d650_motor_repin_preflight"
                and out.get("old_marker")==self.previous and out.get("marker")==self.marker()
                and out.get("state_file_unchanged") is True and out.get("read_only") is True
                and out.get("public_gets")==0 and out.get("orders_sent") is False
                and type(out.get("runtime_verified")) is bool
                and type(out.get("profile_sha256")) is str and HEX64.fullmatch(out["profile_sha256"]),
                "owner_repin_preflight")
        actual=self.prefix(out);self.validate_prefix(actual)
        if prefix is None:
            motor=out.get("motor_compatibility")
            require(out["runtime_verified"] is True and type(motor) is dict
                    and motor.get("profile_sha256")==out["profile_sha256"]
                    and motor.get("read_only") is True and motor.get("orders_sent") is False
                    and h.selection_eligible(motor,compatible_held=True),
                    "d644_runtime_or_motor_incompatible")
        else:
            require(actual==prefix,"funding_prefix_changed")
        return out

    def verify_selected(self,prefix):
        self.verify_files(selected=True);self.unit(selected=True)
        saved,_=self.backup_values()
        require(saved==prefix,"selected_prefix_changed")
        out=self.readback(prefix=prefix)
        panel=self.panel.snapshot(prefix,new=True)
        require(panel["profile"]==out["profile_sha256"],"panel_profile_changed")
        f=panel["finance"]
        for field,key in (("cohorts","prefix_cohorts"),
                          ("positions","prefix_positions"),("public_gets","prefix_gets")):
            require(type(f[field]) is int and f[field]>=prefix[key],"panel_prefix_regressed")
        return out

    def rollback(self,prefix,profile):
        h=self.h
        require(h.root_bytes(BACKUP)==self.backup(prefix,profile)
                and h.root_bytes(h.M_DROP)==self.old_drop(),"motor_selection_boundary")
        path,old,new=self.files()[0]
        current=h.root_bytes(path)
        require(current in (old,new),"rollback_marker_conflict")
        if current==new:h.atomic_file(path,old,replace=True)
        self.verify_files(selected=False);self.unit(selected=False)
        self.backup_values()
        BACKUP.unlink();h.fsync_dir(BACKUP.parent)

    def select(self):
        h=self.h
        self.verify_files(selected=False);self.unit(selected=False)
        h.absent(BACKUP);h.absent(RECEIPT);h.j1_ready()
        self.verify_panel_preselection()
        before=h.motor_identity()
        require(before[2]==OLD_MOTOR and before[3]==h.expected_argv(h.OLD_ARGS+h.FLAGS+(FLAG,)),
                "d644_natural_rollover_not_verified")
        first=self.readback()
        prefix=self.prefix(first);profile=first["profile_sha256"]
        require(h.motor_identity()==before,"runtime_transition")
        h.atomic_file(BACKUP,self.backup(prefix,profile))
        try:
            h.j1_ready()
            require(h.motor_identity()==before,"runtime_transition")
            for path,old,new in self.files():
                require(h.root_bytes(path)==old,"selection_file_changed")
                h.atomic_file(path,new,replace=True)
            h.cmd(h.CTL,"daemon-reload",timeout=45)
            result=self.verify_selected(prefix)
            require(result["profile_sha256"]==profile,"profile_changed_during_selection")
            h.atomic_file(RECEIPT,self.receipt(prefix))
        except BaseException:
            try:pre=h.root_bytes(h.M_DROP)==self.old_drop()
            except (OSError,RuntimeError):pre=False
            if pre:
                self.rollback(prefix,profile)
                print("D650_ROLLBACK=PRESELECTION_RESTORED",file=sys.stderr)
            else:
                print("D650_ROLLBACK=NO_REVERT_AFTER_SELECTION",file=sys.stderr)
            raise

    def recover(self):
        h=self.h;prefix,profile=self.backup_values()
        if exists(RECEIPT):
            require(h.root_bytes(RECEIPT)==self.receipt(prefix),"receipt_conflict")
            self.verify_selected(prefix)
            print("D650_ALREADY_SELECTED=YES")
            return
        # If the motor drop was never written, rollback the exact old
        # marker under both locks. No implicit reset or replay.
        if h.root_bytes(h.M_DROP)==self.old_drop():
            self.rollback(prefix,profile)
            print("D650_PRESELECTION_RECOVERED=YES")
            self.select()
            return
        self.verify_files(selected=True)
        h.j1_ready()
        if h.show(h.MOTOR,"NeedDaemonReload")=="yes":
            h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.verify_selected(prefix)
        h.atomic_file(RECEIPT,self.receipt(prefix))
        print("D650_SELECTED_RECEIPT_RECOVERED=YES")

    def publish(self):
        h=self.h
        with h.existing_owner_lock(h.HOME/"d539-history.lock"),h.existing_owner_lock(self.d641.PROFILE_LOCK):
            if exists(BACKUP) or exists(RECEIPT):self.recover()
            else:self.select()
        print("D650_ROLLING_WARMUP_SELECTION=PASS")
        print("D650_SHARED_SUPERVISOR_AND_PANEL_UNCHANGED=YES")
        print("D650_FUNDING_STATE_MIGRATED=NO")
        print("D650_FUNDING_AUTHORIZATION=DEFER_UNTIL_VERIFIED_NEW_RUNTIME")
        print("D650_MOTOR_RESTARTED=NO")
        print("D650_PROFILE_MODIFIED=NO")
        print("D650_ORDERS_SENT=NO")


def publish(commit,tree):
    local_gate();target_valid(commit,tree)
    d651,panel=load_previous();d651.local_gate()
    h=panel.h;lock=panel.base.d641.LOCK
    os.mkdir(lock,0o700)
    try:
        release=Release(d651,panel,commit,tree)
        release.preserved()
        h.stage(NEW_MOTOR,commit,tree)
        release.publish()
    finally:os.rmdir(lock)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-rolling-warmup-paper",action="store_true",required=True)
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("commit",choices=(PRODUCT_COMMIT,));p.add_argument("tree",choices=(PRODUCT_TREE,))
    a=p.parse_args();os.umask(0o077)
    try:publish(a.commit,a.tree)
    except (OSError,KeyError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
        print("D650_STOP="+(str(exc) if type(exc) is Stop else type(exc).__name__),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
