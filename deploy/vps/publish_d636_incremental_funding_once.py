#!/usr/bin/python3
"""D636: coordinated D634/D635 successor of the installed D633 PAPER code.

Preserve the complete primary batch and immutable plans. Initialize only the
unapproved, separately named supplemental progress file under existing locks.
Publish the reviewed v2 activation and code as one local selection; no restart,
new timer, market GET, PAPER journal edit, profile change or order.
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

OLD="678f3283f16d9d7c6305a22ad7550fead0bd0f9a"
OLD_TREE="638089a105ee794dddc7f4a4de61c194e753722e"
PLAN="c75970add1977a13cee71c57b5968f8b3a71b6ab83011d578e2504277ed9fdcc"
PROFILE="7736cb69a3ffb2d81433a464117a4ab630b10173ad9865d19bf7f1532df5ce7e"
SUPPLEMENT="410e4a81421f7079109f31d0b691b0ea0520c32cbb66a09cf67c42332bdfaec0"
PRIMARY_BATCH="0742faa9b6a1be498c799e8b8eb6883d8b7e204c0683aaa0085e635df6fa0388"
OLD_RECEIPT_SHA="1d0db2dd770957b80a25a5bea686b332f72615e23deb719eff9454b47d73385f"
OLD_BACKUP_SHA="9fca355b3bfc330380df9e5dc8a484a7f1a2b12c20379e9c630580b215a85592"
SUP=Path("/opt/cia-collection-supervisor")
PRODUCT=Path("/opt/cia-paper-product")
OLD_SUP=SUP/"d633-repo"
OLD_MOTOR=PRODUCT/"d633-motor-repo"
NEW_SUP=SUP/"d636-repo"
NEW_MOTOR=PRODUCT/"d636-motor-repo"
GUARD_STAGE=SUP/"d636-previous-guard-repo"
BACKUP=SUP/"d636-before-release.json"
RECEIPT=SUP/"d636-publication-receipt.json"
HELPER=SUP/"d627-repo/deploy/vps/publish_d627_financial_once.py"
HELPER_SHA="b7300ddce10d8b9a623093a7990bae603e07d84aa0a42feedb55eb3d3fb12b5e"
REL="deploy/vps/publish_d636_incremental_funding_once.py"
LOCK=Path("/run/cia-paper-d519-cutover.lock")
MOTOR_CONFIG_SHA="90964adcd677391684e6a5ba2e0bd36381965d78c618ed7e9207d72781ebe3d5"
SUP_CONFIG_SHA="9c2bdf907690942fa0f640b0c34f955e9935d9283bc18b0e1d77089bbd854078"
PANEL_CONFIG_SHA="51d4216dcdfad02e75631ed2c2f03fdd888b24150c136a9d27472b978c2997df"
HEX40=re.compile(r"[a-f0-9]{40}\Z")
HEX64=re.compile(r"[a-f0-9]{64}\Z")


class SuccessorStop(RuntimeError):
    pass


def require(ok, reason):
    if not ok:
        raise SuccessorStop(reason)


def local_gate():
    require(os.name=="posix" and os.geteuid()==os.getuid()==0
            and sys.stdin.isatty() and socket.gethostname()=="srv1319424",
            "local_admin_terminal_required")


def verified_helper_bytes(path=HELPER):
    # No import of executable code until its complete pinned bytes pass.
    for parent in reversed(path.parents):
        s=parent.lstat()
        require(stat.S_ISDIR(s.st_mode) and s.st_uid==0
                and not s.st_mode&0o022,"unsafe_helper_parent")
    with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),"rb") as f:
        s=os.fstat(f.fileno())
        require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1
                and not s.st_mode&0o022 and 0<s.st_size<=100_000,"unsafe_helper")
        raw=f.read(100_001)
        end=os.fstat(f.fileno())
        require(len(raw)==s.st_size and end.st_mtime_ns==s.st_mtime_ns
                and end.st_ctime_ns==s.st_ctime_ns
                and hashlib.sha256(raw).hexdigest()==HELPER_SHA,"helper_pin_changed")
    return raw


def load_helpers():
    raw=verified_helper_bytes()
    ns={"__name__":"cia_verified_d627_helpers","__file__":str(HELPER)}
    exec(compile(raw,str(HELPER),"exec"),ns)
    return SimpleNamespace(**ns)


class Successor:
    """Explicitly separate preselection rollback from the motor boundary."""

    def __init__(self,h,commit,tree):
        require(type(commit) is str and HEX40.fullmatch(commit)
                and commit!=OLD and type(tree) is str and HEX40.fullmatch(tree)
                and tree!=OLD_TREE,"reviewed_successor_pin_required")
        self.h=h
        self.commit=commit
        self.tree=tree

    def manifest(self,repo,commit,tree):
        return self.h.canonical({"schema":"cia-collector-release-v1",
            "contract":"d558-local-history-supervisor-v1","checkout":repo.name,
            "commit":commit,"tree":tree})+b"\n"

    def old_drop(self):
        raw=self.h.motor_drop()
        prior=str(PRODUCT/"d627-motor-repo").encode("ascii")
        require(raw.count(prior)==1,"unexpected_predecessor_drop")
        return raw.replace(prior,str(OLD_MOTOR).encode("ascii"))

    def new_drop(self):
        return self.old_drop().replace(str(OLD_MOTOR).encode("ascii"),
                                       str(NEW_MOTOR).encode("ascii"))

    def new_activation(self):
        return self.h.canonical({"schema":"d635-reviewed-funding-cohorts-v2",
            "plan_sha256":PLAN,"motor_commit":self.commit,
            "primary_batch_sha256":PRIMARY_BATCH,
            "supplemental_plan_sha256s":[SUPPLEMENT]})

    def old_files(self):
        h=self.h
        return ((h.MANIFEST,self.manifest(OLD_SUP,OLD,OLD_TREE),
                 self.manifest(NEW_SUP,self.commit,self.tree)),
                (h.ACTIVATION,h.activation(OLD),self.new_activation()),
                (h.M_DROP,self.old_drop(),self.new_drop()))

    def preserved(self):
        h=self.h
        for repo in (OLD_SUP,OLD_MOTOR):
            h.pin(repo,OLD,OLD_TREE)
        require(h.sha(h.root_bytes(h.SELECTOR))==h.SELECTOR_SHA,"selector_changed")
        require(h.sha(h.root_bytes(SUP/"d633-publication-receipt.json"))==OLD_RECEIPT_SHA
                and h.sha(h.root_bytes(SUP/"d633-before-release.json"))==OLD_BACKUP_SHA,
                "predecessor_receipt_or_backup_changed")
        require(h.root_bytes(h.S_DROP)==h.supervisor_drop()
                and h.sha(h.cmd(h.CTL,"cat",h.SUPERVISOR))==SUP_CONFIG_SHA
                and h.sha(h.cmd(h.CTL,"cat",h.PANEL))==PANEL_CONFIG_SHA,
                "preserved_units_changed")
        require(h.show(h.PANEL,"ActiveState")=="active"
                and h.show(h.SUPERVISOR,"User")==h.OWNER
                and h.show(h.SUPERVISOR,"ProtectSystem")=="strict"
                and h.show(h.SUPERVISOR,"ProtectHome")=="read-only"
                and h.show(h.SUPERVISOR,"NeedDaemonReload")=="no",
                "preserved_unit_health")
        for u in (h.REST,h.ROT):
            p=h.SYSTEM/(u+".d")/"93-cia-collection-supervisor.conf"
            require(h.sha(h.root_bytes(p))==h.GUARD_DROP_SHA
                    and h.show(u,"DropInPaths")==str(p),"j1_guard_changed")

    def motor_unit(self,repo):
        h=self.h
        require(h.show(h.MOTOR,"WorkingDirectory")==str(repo)
                and h.unit_args(h.show(h.MOTOR,"ExecStart"))==h.OLD_ARGS+h.FLAGS
                and h.show(h.MOTOR,"User")==h.OWNER and h.show(h.MOTOR,"Group")==h.OWNER
                and h.show(h.MOTOR,"Restart")=="always"
                and h.show(h.MOTOR,"MemoryMax")=="671088640"
                and h.show(h.MOTOR,"NoNewPrivileges")=="yes"
                and h.show(h.MOTOR,"NeedDaemonReload")=="no","motor_unit_mismatch")

    def baseline(self):
        h=self.h
        self.preserved()
        h.pin(h.GUARD,OLD,OLD_TREE)
        for path,old,_ in self.old_files():
            require(h.root_bytes(path)==old,"predecessor_selection_changed")
        require(h.sha(h.cmd(h.CTL,"cat",h.MOTOR))==MOTOR_CONFIG_SHA,
                "predecessor_motor_config_changed")
        self.motor_unit(OLD_MOTOR)
        for p in (BACKUP,RECEIPT):
            h.absent(p)

    def readback(self,*,initialize=False):
        h=self.h
        args=("--initialize-unapproved-supplement",) if initialize else ()
        try:
            result=json.loads(h.owner(h.VENV,"-B","-m","scripts.preflight_funding_successor_d636",
                "--confirm-owner-cohort-rehearsal",*args,cwd=NEW_MOTOR,timeout=90))
        except subprocess.CalledProcessError as exc:
            raise SuccessorStop("owner_cohort_preflight_failed") from exc
        require(result.get("status")=="d636_owner_cohort_checked"
                and result.get("orders_sent") is False and result.get("public_gets")==0
                and result.get("profile_sha256")==PROFILE
                and result.get("primary_plan")==PLAN
                and result.get("primary_batch_sha256")==PRIMARY_BATCH
                and result.get("primary_positions")==219
                and result.get("primary_resolved")==219
                and result.get("supplement_plan")==SUPPLEMENT
                and result.get("supplement_positions")==23
                and result.get("supplement_pending")==17
                and result.get("supplement_initial_or_absent") is True
                and result.get("activation_unchanged") is True
                and result.get("funding_reset") is False
                and result.get("ready_for_compatible_held_selection") is True
                and h.selection_eligible(result,compatible_held=True),
                "successor_owner_cohort_gate")
        if initialize:
            require(result.get("supplement_state_initialized") is True,
                    "supplement_state_not_initialized")
        return result

    def receipt(self,evidence=None):
        return {"schema":"d636-incremental-funding-selection-v1",
                "predecessor":OLD,"commit":self.commit,"tree":self.tree,
                "plan_sha256":PLAN,"primary_batch_sha256":PRIMARY_BATCH,
                "supplemental_plan_sha256s":[SUPPLEMENT],
                "profile_sha256_at_selection":PROFILE,
                "compatible_held_selection_explicitly_approved":True,
                "supplement_initialization_explicitly_approved":True,
                "funding_reset":False,"motor_restarted":False,"orders_sent":False}

    def backup_bytes(self):
        return self.h.canonical({"schema":"d636-before-selection-v1",
            "predecessor":OLD,"commit":self.commit,"tree":self.tree,
            "files":{str(p):old.decode("ascii") for p,old,_ in self.old_files()}})

    def selected(self):
        h=self.h
        if not RECEIPT.exists() and not RECEIPT.is_symlink():
            return False
        raw=h.root_bytes(RECEIPT,8192)
        require(raw==h.canonical(self.receipt()),"receipt_conflict")
        require(h.root_bytes(BACKUP)==self.backup_bytes(),"backup_changed")
        self.verify_selected()
        return True

    def verify_selected(self):
        h=self.h
        self.preserved()
        for path,_,new in self.old_files():
            require(h.root_bytes(path)==new,"selected_file_changed")
        for path in (NEW_SUP,NEW_MOTOR,h.GUARD):
            h.pin(path,self.commit,self.tree)
        h.pin(GUARD_STAGE,OLD,OLD_TREE)
        self.motor_unit(NEW_MOTOR)
        # No attempt to recreate missing approved progress. A completed or
        # advanced supplement is valid on an idempotent recheck.
        result=json.loads(h.owner(h.VENV,"-B","-m","scripts.preflight_funding_successor_d636",
            "--confirm-owner-cohort-rehearsal","--verify-selected",cwd=NEW_MOTOR,timeout=60))
        require(result.get("status")=="d636_selected_cohorts_verified"
                and result.get("primary_batch_sha256")==PRIMARY_BATCH
                and result.get("supplement_plan")==SUPPLEMENT
                and result.get("motor_commit")==self.commit
                and result.get("public_gets")==0 and result.get("orders_sent") is False,
                "selected_cohort_state_changed")

    def verify_selector(self):
        h=self.h
        proof=json.loads(h.owner(h.VENV,"-I","-B",h.SELECTOR,"inspect",timeout=45))
        require(proof["status"]=="release_pin_verified" and proof["commit"]==self.commit
                and proof["tree"]==self.tree and proof["orders_sent"] is False,
                "selector_readback")

    def rollback_preselection(self):
        h=self.h
        require(h.root_bytes(h.M_DROP)==self.old_drop(),"motor_selection_boundary")
        require(h.root_bytes(BACKUP)==self.backup_bytes(),"backup_conflict")
        # Validate every identity before changing any of them.
        files=self.old_files()[:2]
        for path,old,new in files:
            require(h.root_bytes(path) in (old,new),"rollback_file_conflict")
        current=h.cmd(h.GIT,"-C",h.GUARD,"rev-parse","HEAD").strip()
        if current==self.commit.encode("ascii"):
            h.pin(h.GUARD,self.commit,self.tree)
            h.pin(GUARD_STAGE,OLD,OLD_TREE)
            h.exchange(h.GUARD,GUARD_STAGE)
        else:
            h.pin(h.GUARD,OLD,OLD_TREE)
            h.pin(GUARD_STAGE,self.commit,self.tree)
        for path,old,_ in files:
            if h.root_bytes(path)!=old:
                h.atomic_file(path,old,replace=True)
        # No daemon-reload happened before the boundary.
        self.preserved()
        self.motor_unit(OLD_MOTOR)
        BACKUP.unlink()
        h.fsync_dir(BACKUP.parent)

    def select_under_locks(self,first):
        h=self.h
        self.baseline()
        h.j1_ready()
        before=h.motor_identity()
        require(before[2]==OLD_MOTOR and before[3]==h.expected_argv(h.OLD_ARGS+h.FLAGS),
                "predecessor_runtime_changed")
        second=self.readback(initialize=True)
        require(first["profile_sha256"]==second["profile_sha256"],"profile_changed")
        # Initialization is private, exclusive and precedes authorization.
        # A rollback may retain only this unapproved pristine file; resume
        # verifies its exact bytes rather than overwriting it.
        h.atomic_file(BACKUP,self.backup_bytes())
        try:
            h.j1_ready()
            h.exchange(h.GUARD,GUARD_STAGE)
            h.atomic_file(h.MANIFEST,self.manifest(NEW_SUP,self.commit,self.tree),replace=True)
            self.verify_selector()
            last=self.readback()
            # The shared history lock is held throughout: no funding claim
            # or GET can occur between these two snapshots.
            require(last["primary_batch_sha256"]==second["primary_batch_sha256"]
                    and last["supplement_state_initialized"] is True
                    and last["supplement_state_sha256"]==second["supplement_state_sha256"]
                    and last["profile_sha256"]==second["profile_sha256"]
                    and h.motor_identity()==before,"funding_or_runtime_changed")
            h.j1_ready()
            # Make the future interlock consistent before the motor boundary;
            # an old active process can never authorize the new activation.
            h.atomic_file(h.ACTIVATION,self.new_activation(),replace=True)
            h.atomic_file(h.M_DROP,self.new_drop(),replace=True)
            h.cmd(h.CTL,"daemon-reload",timeout=45)
            self.verify_selected()
            self.verify_selector()
            h.atomic_file(RECEIPT,h.canonical(self.receipt()))
        except BaseException:
            # Inspect actual bytes: replace may have succeeded before fsync
            # raised. Never reverse a possibly loaded/newly running motor.
            try:
                before_boundary=h.root_bytes(h.M_DROP)==self.old_drop()
            except (OSError,RuntimeError):
                before_boundary=False
            if before_boundary:
                try:
                    self.rollback_preselection()
                    print("D636_ROLLBACK=PRESELECTION_RESTORED",file=sys.stderr)
                except BaseException:
                    print("D636_ROLLBACK=REVIEW_REQUIRED_PRESELECTION",file=sys.stderr)
                    raise
            else:
                print("D636_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED",file=sys.stderr)
            raise

    def publish(self):
        h=self.h
        if self.selected():
            require(Path(__file__).read_bytes()==h.root_bytes(NEW_SUP/REL),
                    "installer_blob_mismatch")
            print("D636_ALREADY_SELECTED=YES")
            return
        self.baseline()
        h.stage(NEW_SUP,self.commit,self.tree)
        require(Path(__file__).read_bytes()==h.root_bytes(NEW_SUP/REL),
                "installer_blob_mismatch")
        h.stage(NEW_MOTOR,self.commit,self.tree,NEW_SUP)
        h.stage(GUARD_STAGE,self.commit,self.tree,NEW_SUP)
        first=self.readback()
        print("D636_STAGED_OWNER_READBACK="+json.dumps(first,sort_keys=True),flush=True)
        with h.existing_owner_lock(h.HOME/"d539-history.lock"), \
             h.existing_owner_lock(h.HOME/"d487-profile-20261123/.paper-profile.lock"):
            self.select_under_locks(first)
        print("D636_COORDINATED_SUCCESSOR=PASS")
        print("D636_PRIMARY_PLAN_AND_STATE_PRESERVED=YES")
        print("D636_FUNDING_AUTHORIZATION=DEFER_UNTIL_VERIFIED_NEW_RUNTIME")
        print("D636_MOTOR_RESTARTED=NO")
        print("D636_ORDERS_SENT=NO")


def publish(commit,tree):
    local_gate()
    require(type(commit) is str and HEX40.fullmatch(commit)
            and type(tree) is str and HEX40.fullmatch(tree),"reviewed_pin_required")
    os.mkdir(LOCK,0o700)
    try:
        Successor(load_helpers(),commit,tree).publish()
    finally:
        os.rmdir(LOCK)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-compatible-held-incremental-funding",action="store_true",required=True)
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("commit")
    p.add_argument("tree")
    a=p.parse_args()
    os.umask(0o077)
    try:
        publish(a.commit,a.tree)
    except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError) as exc:
        print("D636_STOP="+(str(exc) if type(exc) is SuccessorStop else type(exc).__name__),
              file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
