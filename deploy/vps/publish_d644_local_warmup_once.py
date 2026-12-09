#!/usr/bin/python3
"""D644 code-only motor successor. Keep D643 supervisor, panel and funding state.

The fixed guard/supervisor/finance implementation is unchanged. Explicit
root/TTY selection, existing locks, reviewed tree and natural rollover only.
No state-file creation, migration, reset, new permissions or service restart.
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

OLD="84162a2cf8f8463861c2a5c7a16325b574e973f0"
OLD_TREE="9adeb700793c18dcc6eda1ece60da6bb416c0ede"
SUP=Path("/opt/cia-collection-supervisor")
PRODUCT=Path("/opt/cia-paper-product")
OLD_SUP=SUP/"d643-repo"
OLD_MOTOR=PRODUCT/"d643-motor-repo"
OLD_PANEL=PRODUCT/"d643-panel-repo"
NEW_MOTOR=PRODUCT/"d644-motor-repo"
HELPER=OLD_SUP/"deploy/vps/publish_d643_durable_funding_once.py"
HELPER_BLOB="765caea797e370f23dc4ebba7517f0f4147c7ab8"
BACKUP=SUP/"d644-before-release.json"
RECEIPT=SUP/"d644-publication-receipt.json"
REL="deploy/vps/publish_d644_local_warmup_once.py"
OLD_RECEIPT_SHA="db18e7a01c0616579e85afbb3d2c0d114ffd05d2b546f672e691ac64c5d83151"
OLD_CONFIG_SHA="691cebd21fa557e79e4ba8009fc0bd225060bc6128839bb63e41ed7097f0a348"
OLD_PANEL_CONFIG_SHA="d2cf24e444da221f95e9b1cc1a3fc727ba3350d3cb686c74e98507230fe55b28"
OLD_BACKUP_SHA="ee2b114fa461b3189e7ac2c9cb8fb1b815ef27e6e8d113369a1fd9f49adc5ce0"
OLD_PANEL_RECEIPT_SHA="21e29dfcfea46f8f95177985526d6cc6cf1d7eea6fdf9017142ebea608e7e848"
HEX40=re.compile(r"[a-f0-9]{40}\Z")
HEX64=re.compile(r"[a-f0-9]{64}\Z")
FLAG="--reuse-local-history"
PREFIX=("authorization_sha256","prefix_sha256","prefix_cohorts","prefix_positions","prefix_gets")
# Exhaustive non-document allowlist. A change in the shared REST guard,
# funding, panel or collector is NOT a code-only motor release.
ALLOWED=frozenset((
    "crypto_intelligence_agent/j2_local_warmup_d644.py",
    "crypto_intelligence_agent/j2_rest_ws_causal_warmup_d462.py",
    "crypto_intelligence_agent/j2_j4_public_paper_cycle_d449.py",
    "crypto_intelligence_agent/j2_j4_dual_public_supervisor_d450.py",
    "crypto_intelligence_agent/j2_j4_resident_paper_operator_d453.py",
    "scripts/run_j2_j4_public_paper_resident_d453.py",
    "scripts/preflight_coordinated_paper_d627.py",
    "scripts/preflight_local_warmup_d644.py",
    "tests/test_local_warmup_d644.py",
    "tests/test_local_warmup_release_d644.py",
    REL,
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
    require(type(commit) is str and HEX40.fullmatch(commit) and commit!=OLD
            and type(tree) is str and HEX40.fullmatch(tree) and tree!=OLD_TREE,
            "reviewed_release_pin_required")


def load_previous():
    for p in reversed(HELPER.parents):
        s=p.lstat()
        require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022,
                "unsafe_helper_parent")
    fd=os.open(HELPER,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    with os.fdopen(fd,"rb") as f:
        s=os.fstat(f.fileno());raw=f.read(100001);end=os.fstat(f.fileno())
        require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1
                and not s.st_mode&0o022 and 0<len(raw)==s.st_size<=100000
                and (s.st_mtime_ns,s.st_ctime_ns)==(end.st_mtime_ns,end.st_ctime_ns)
                and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,
                "d643_helper_pin")
    ns={"__name__":"verified_d643_release","__file__":str(HELPER)}
    exec(compile(raw,str(HELPER),"exec"),ns)
    d643=SimpleNamespace(**ns)
    d641=d643.verified_d641()
    h=d641.load_helpers()
    p=d641.panel_helpers(h,OLD_SUP)
    return d643,d641,h,d643.release_class(d641)(h,p,OLD,OLD_TREE)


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
    require(changed and all(k in ALLOWED or k.startswith("docs/") for k in changed)
            and not any(k not in after for k in changed)
            and "crypto_intelligence_agent/j2_local_warmup_d644.py" in changed
            and "scripts/run_j2_j4_public_paper_resident_d453.py" in changed
            and REL in changed,"non_motor_change_or_missing_feature")
    return changed


class Release:
    def __init__(self,d643,d641,h,q,commit,tree):
        target_valid(commit,tree)
        self.d643=d643;self.d641=d641;self.h=h;self.q=q
        self.commit=commit;self.tree=tree
        self.previous=q.marker()
        require(self.previous["motor_commit"]==OLD,"predecessor_pin")

    def marker(self):
        return {**self.previous,"motor_commit":self.commit}

    def old_drop(self):
        return self.q.motor_drop(OLD_MOTOR)

    def new_drop(self):
        raw=self.q.motor_drop(NEW_MOTOR)
        require(raw.endswith(b"\n") and FLAG.encode() not in raw,"motor_drop_template")
        return raw[:-1]+b" "+FLAG.encode()+b"\n"

    def files(self):
        h=self.h
        return ((h.ACTIVATION,h.canonical(self.previous),h.canonical(self.marker())),
                (h.M_DROP,self.old_drop(),self.new_drop()))

    def prefix(self,report):
        return {k:report[k] for k in PREFIX}

    def backup(self,prefix,profile):
        return self.h.canonical({"schema":"d644-before-selection-v1","commit":self.commit,
            "tree":self.tree,"marker":self.marker(),"prefix":prefix,"profile_sha256":profile,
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
        return self.h.canonical({"schema":"d644-local-warmup-motor-v1","commit":self.commit,
            "tree":self.tree,"predecessor":OLD,"marker":self.marker(),"prefix":prefix,
            "state_migration":False,"funding_reset":False,"motor_restart_requested":False,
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

    def preserved(self):
        h=self.h;q=self.q;s=self.d643
        q.preserved()
        for repo in (OLD_SUP,OLD_MOTOR,OLD_PANEL,h.GUARD):
            h.pin(repo,OLD,OLD_TREE)
        h.pin(s.GUARD_STAGE,s.OLD,s.OLD_TREE)
        for path,pin in ((s.RECEIPT,OLD_RECEIPT_SHA),(s.BACKUP,OLD_BACKUP_SHA),
                         (s.PANEL_RECEIPT,OLD_PANEL_RECEIPT_SHA)):
            require(h.sha(h.root_bytes(path))==pin,"d643_receipt_changed")
        require(h.root_bytes(s.RECEIPT)==q.receipt(q.backup_prefix()),
                "d643_receipt_contract")
        require(h.root_bytes(h.MANIFEST)==q.manifest(OLD_SUP,OLD,OLD_TREE)
                and q.panel_selected(),"d643_shared_selection_changed")
        q.verify_selector()
        require(h.sha(h.cmd(h.CTL,"cat",h.PANEL))==OLD_PANEL_CONFIG_SHA,
                "d643_panel_config_changed")

    def diff(self):
        h=self.h
        h.pin(NEW_MOTOR,self.commit,self.tree)
        return compatible_diff(tree_map(h.cmd(h.GIT,"-C",OLD_MOTOR,"ls-tree","-r","-z","HEAD")),
                               tree_map(h.cmd(h.GIT,"-C",NEW_MOTOR,"ls-tree","-r","-z","HEAD")))

    def unit(self,*,selected):
        h=self.h
        raw=h.cmd(h.CTL,"cat",h.MOTOR)
        if not selected:
            require(h.sha(raw)==OLD_CONFIG_SHA,"d643_motor_config_changed")
            self.q.motor_unit(OLD_MOTOR)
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
        out=json.loads(h.owner(h.VENV,"-B","-m","scripts.preflight_local_warmup_d644",
            "--target-commit",self.commit,*args,cwd=NEW_MOTOR,timeout=120))
        require(out.get("status")=="d644_motor_repin_preflight"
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
                    "d643_runtime_or_motor_incompatible")
        else:
            require(actual==prefix,"funding_prefix_changed")
        return out

    def verify_selected(self,prefix):
        self.verify_files(selected=True);self.unit(selected=True)
        out=self.readback(prefix=prefix)
        f=self.q.finance_readback(cohorts_limit=128)["funding_capacity"]
        for panel,key in (("cohorts_used","prefix_cohorts"),
                          ("positions_used","prefix_positions"),("public_gets_used","prefix_gets")):
            require(type(f[panel]) is int and f[panel]>=prefix[key],"panel_prefix_regressed")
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
        BACKUP.unlink();h.fsync_dir(BACKUP.parent)

    def select(self):
        h=self.h
        self.verify_files(selected=False);self.unit(selected=False)
        h.absent(BACKUP);h.absent(RECEIPT);h.j1_ready()
        before=h.motor_identity()
        require(before[2]==OLD_MOTOR and before[3]==h.expected_argv(h.OLD_ARGS+h.FLAGS),
                "d643_natural_rollover_not_verified")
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
                print("D644_ROLLBACK=PRESELECTION_RESTORED",file=sys.stderr)
            else:
                print("D644_ROLLBACK=NO_REVERT_AFTER_SELECTION",file=sys.stderr)
            raise

    def recover(self):
        h=self.h;prefix,profile=self.backup_values()
        if exists(RECEIPT):
            require(h.root_bytes(RECEIPT)==self.receipt(prefix),"receipt_conflict")
            self.verify_selected(prefix)
            print("D644_ALREADY_SELECTED=YES")
            return
        # If the motor drop was never written, rollback the exact old
        # marker under both locks. No implicit reset or replay.
        if h.root_bytes(h.M_DROP)==self.old_drop():
            self.rollback(prefix,profile)
            print("D644_PRESELECTION_RECOVERED=YES")
            self.select()
            return
        self.verify_files(selected=True)
        h.j1_ready()
        if h.show(h.MOTOR,"NeedDaemonReload")=="yes":
            h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.verify_selected(prefix)
        h.atomic_file(RECEIPT,self.receipt(prefix))
        print("D644_SELECTED_RECEIPT_RECOVERED=YES")

    def publish(self):
        h=self.h
        with h.existing_owner_lock(h.HOME/"d539-history.lock"),h.existing_owner_lock(self.d641.PROFILE_LOCK):
            if exists(BACKUP) or exists(RECEIPT):self.recover()
            else:self.select()
        print("D644_LOCAL_WARMUP_SELECTION=PASS")
        print("D644_SHARED_SUPERVISOR_AND_PANEL_UNCHANGED=YES")
        print("D644_FUNDING_STATE_MIGRATED=NO")
        print("D644_FUNDING_AUTHORIZATION=DEFER_UNTIL_VERIFIED_NEW_RUNTIME")
        print("D644_MOTOR_RESTARTED=NO")
        print("D644_PROFILE_MODIFIED=NO")
        print("D644_ORDERS_SENT=NO")


def publish(commit,tree):
    local_gate();target_valid(commit,tree)
    d643,d641,h,q=load_previous();d643.local_gate()
    os.mkdir(d641.LOCK,0o700)
    try:
        h.stage(NEW_MOTOR,commit,tree)
        require(Path(__file__).read_bytes()==h.root_bytes(NEW_MOTOR/REL),"installer_blob_mismatch")
        Release(d643,d641,h,q,commit,tree).publish()
    finally:os.rmdir(d641.LOCK)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-local-warmup-paper",action="store_true",required=True)
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("commit");p.add_argument("tree")
    a=p.parse_args();os.umask(0o077)
    try:publish(a.commit,a.tree)
    except (OSError,KeyError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
        print("D644_STOP="+(str(exc) if type(exc) is Stop else type(exc).__name__),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
