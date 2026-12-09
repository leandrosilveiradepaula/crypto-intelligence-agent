#!/usr/bin/python3
"""D642: increase only D641's rolling cohort count, without a product deploy.

Local root/TTY approval, existing D539 lease, exact D641 runtime/tree.
Preserve every completed batch and both cumulative budgets. Prepare the
new authorization's owner state exclusively, then select its root marker.
No process restart, timer, market GET, profile change, or order.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
from types import SimpleNamespace

COMMIT="9ae1204fba76148d143baf31a9e401bac855efce"
TREE="9e4467b70e8d126858ff23dfab1dd58b2cd2b553"
SUP=Path("/opt/cia-collection-supervisor")
PRODUCT=Path("/opt/cia-paper-product")
MOTOR=PRODUCT/"d641-motor-repo"
PANEL=PRODUCT/"d641-panel-repo"
RELEASE=SUP/"d641-repo"
HELPER=RELEASE/"deploy/vps/publish_d641_rolling_paper_once.py"
HELPER_BLOB="2910b3cd8aafa9aa023eff1bd041cee78a17f96b"
INTENT=SUP/"d642-funding-capacity-intent.json"
RECEIPT=SUP/"d642-funding-capacity-receipt.json"
LIMIT=30
OLD_LIMITS={"max_new_cohorts":8,"max_positions_per_cohort":16,
            "max_new_positions":128,"max_public_gets":500}

# This code executes as the existing private data owner in the verified
# installed D641 checkout. It never imports a candidate runtime or uses
# credentials, network, or writable root paths.
OWNER_CODE=r'''
import hashlib,json,os,sys,tempfile
from crypto_intelligence_agent import j4_rolling_funding_d640 as roll
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent.j3_long_history_d528 import canonical
from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import _read_owner_bytes
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import assess_recent_funding
from crypto_intelligence_agent.j4_funding_cohorts_d635 import read_cohorts
from scripts import preflight_coordinated_paper_d627 as original

def require(ok):
    if not ok:
        raise RuntimeError("D642 owner migration contract")

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def exclusive_copy(path,raw):
    fd,tmp=tempfile.mkstemp(prefix=".d642-capacity-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            os.fchmod(f.fileno(),0o600)
            f.write(raw);f.flush();os.fsync(f.fileno())
        os.link(tmp,path,follow_symlinks=False)
        dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(dfd)
        finally:os.close(dfd)
    finally:
        os.unlink(tmp)

def check(old,new,mode):
    require(os.name=="posix" and os.getuid()==os.geteuid()!=0)
    require(mode in ("inspect","prepare","verify"))
    require(sup.decode_activation(canonical(old))==old
            and sup.decode_activation(canonical(new))==new
            and old["schema"]==new["schema"]==sup.ROLLING_ACTIVATION_SCHEMA)
    require(new=={**old,"rolling":{**old["rolling"],"max_new_cohorts":30}}
            and old["rolling"]["max_new_cohorts"]==8)
    expected=new if mode=="verify" else old
    require(sup.read_activation()==expected)
    home=original.STATE
    bases=roll.base_states(home,old)
    states=roll.read_states(home,old)
    require(all(b.mode=="complete" for b in states))
    require(roll.base_states(home,new)==bases)
    before=roll.encode_states(old,bases,states)
    prepared=roll.encode_states(new,bases,states)
    path=home/roll.state_name(new)
    present=path.exists() or path.is_symlink()
    if mode=="verify":
        require(present)
        current=roll.read_states(home,new)
        require(current[:len(states)]==states)
    else:
        current=states
        if present:
            require(_read_owner_bytes(home,path.name,roll.MAX_STATE_BYTES)==prepared)
    traces,_=sup.read_traces(original.PAPER)
    chain=roll.plan_chain(home,new,states=current)
    cohorts=read_cohorts(traces,evidence_directory=original.EVIDENCE,plan_sha256s=chain)
    roll.validate_cohort_sizes(new,current,cohorts)
    legacy=len(bases)
    # Verify every historical completed cohort; a later pending cohort in
    # verify mode is legitimate and never treated as another migration.
    for rows,end,_,_ in cohorts[:legacy+len(states)]:
        report,pending=assess_recent_funding(rows,evidence_directory=original.EVIDENCE,
                                             closed_before_ms=end)
        require(report["all_filled_positions_conditionally_covered"] and not pending)
    require(roll.read_states(home,old)==states and sup.read_activation()==expected)
    if mode=="prepare" and not present:
        exclusive_copy(path,prepared)
        present=True
    if mode=="prepare":
        require(roll.read_states(home,new)==states)
    if mode=="verify":
        require(roll.read_states(home,new)==current)
    require(roll.base_states(home,new)==bases and sup.read_activation()==expected
            and roll.read_states(home,old)==states)
    return {"old_state_sha256":digest(before),"prepared_state_sha256":digest(prepared),
            "old_authorization_sha256":roll.authorization_digest(old),
            "new_authorization_sha256":roll.authorization_digest(new),
            "legacy_positions":sum(len(c[0]) for c in cohorts[:legacy]),
            "legacy_gets":sum(b.public_gets for b in bases),
            "preserved_cohorts":len(states),
            "preserved_positions":sum(len(c[0]) for c in cohorts[legacy:legacy+len(states)]),
            "preserved_gets":sum(b.public_gets for b in states),
            "new_state_present":present,"prefix_preserved":True,
            "public_gets":0,"orders_sent":False}

if __name__=="__main__":
    print(json.dumps(check(json.loads(sys.argv[1]),json.loads(sys.argv[2]),sys.argv[3]),
                     sort_keys=True,separators=(",",":")))
'''


class Stop(RuntimeError):
    pass


def require(ok,reason):
    if not ok:
        raise Stop(reason)


def verified_release():
    for parent in reversed(HELPER.parents):
        s=parent.lstat()
        require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022,
                "unsafe_release_parent")
    with os.fdopen(os.open(HELPER,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),"rb") as f:
        s=os.fstat(f.fileno());raw=f.read(100001);end=os.fstat(f.fileno())
        require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1
                and not s.st_mode&0o022 and 0<len(raw)==s.st_size<=100000
                and (s.st_mtime_ns,s.st_ctime_ns)==(end.st_mtime_ns,end.st_ctime_ns)
                and hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,
                "installed_release_helper_changed")
    ns={"__name__":"verified_d641","__file__":str(HELPER)}
    exec(compile(raw,str(HELPER),"exec"),ns)
    return SimpleNamespace(**ns)


def present(path):
    return path.exists() or path.is_symlink()


class Migration:
    def __init__(self,h,d641):
        self.h=h;self.d641=d641
        rec=json.loads(h.root_bytes(d641.RECEIPT))
        require(rec["commit"]==COMMIT and rec["tree"]==TREE and rec["orders_sent"] is False
                and rec["funding_reset"] is False,"installed_receipt_mismatch")
        self.old=rec["marker"]
        require(self.old["motor_commit"]==COMMIT
                and self.old["schema"]=="d640-reviewed-rolling-funding-v3"
                and {k:self.old["rolling"][k] for k in OLD_LIMITS}==OLD_LIMITS,
                "expected_d641_authorization")
        self.new={**self.old,"rolling":{**self.old["rolling"],"max_new_cohorts":LIMIT}}
        self.old_raw=h.canonical(self.old);self.new_raw=h.canonical(self.new)

    def pins(self):
        for repo in (RELEASE,MOTOR,PANEL,self.h.GUARD):
            self.h.pin(repo,COMMIT,TREE)
        require(self.h.show(self.h.MOTOR,"WorkingDirectory")==str(MOTOR)
                and self.h.show(self.h.PANEL,"WorkingDirectory")==str(PANEL)
                and self.h.show(self.h.MOTOR,"ActiveState")=="active"
                and self.h.show(self.h.PANEL,"ActiveState")=="active",
                "selected_d641_services_required")

    def owner(self,mode):
        proof=json.loads(self.h.owner(self.h.VENV,"-B","-c",OWNER_CODE,
            self.old_raw.decode("ascii"),self.new_raw.decode("ascii"),mode,
            cwd=MOTOR,timeout=120))
        require(proof["legacy_positions"]==242 and proof["legacy_gets"]==95
                and proof["prefix_preserved"] is True and proof["public_gets"]==0
                and proof["orders_sent"] is False
                and proof["old_authorization_sha256"]==
                    self.h.sha(self.h.canonical({k:v for k,v in self.old.items() if k!="motor_commit"}))
                and proof["new_authorization_sha256"]==
                    self.h.sha(self.h.canonical({k:v for k,v in self.new.items() if k!="motor_commit"})),
                "owner_migration_readback")
        if mode in ("prepare","verify"):
            require(proof["new_state_present"] is True,"new_state_missing")
        return proof

    def record(self,proof):
        return self.h.canonical({"schema":"d642-cohort-capacity-v1","commit":COMMIT,"tree":TREE,
            "old_marker":self.old,"new_marker":self.new,
            "proof":{k:v for k,v in proof.items() if k!="new_state_present"},
            "motor_restarted":False,"profile_modified":False,"orders_sent":False})

    def publish(self):
        h=self.h
        self.pins()
        actual=h.root_bytes(h.ACTIVATION)
        require(actual in (self.old_raw,self.new_raw),"unexpected_current_activation")
        if actual==self.new_raw:
            require(present(INTENT),"missing_migration_intent")
            result=self.record(self.owner("verify"))
            require(h.root_bytes(INTENT)==result,"migration_intent_conflict")
            if present(RECEIPT):
                require(h.root_bytes(RECEIPT)==result,"migration_receipt_conflict")
            else:
                h.atomic_file(RECEIPT,result)
            print("D642_ALREADY_SELECTED=YES")
            return
        require(not present(RECEIPT),"unexpected_prior_receipt")
        inspect=self.owner("inspect")
        prepared=self.owner("prepare")
        result=self.record(prepared)
        require(self.record(inspect)==result,"old_progress_changed")
        if present(INTENT):
            require(h.root_bytes(INTENT)==result,"migration_intent_conflict")
        else:
            h.atomic_file(INTENT,result)
        require(h.root_bytes(h.ACTIVATION)==self.old_raw,"activation_changed")
        # Once marker is replaced, never restore the old authorization:
        # an ensuing supervisor tick may have progressed the new state.
        h.atomic_file(h.ACTIVATION,self.new_raw,replace=True)
        require(h.root_bytes(h.ACTIVATION)==self.new_raw,"marker_readback")
        require(self.record(self.owner("verify"))==result,"migrated_progress_changed")
        h.atomic_file(RECEIPT,result)
        print("D642_CAPACITY_SELECTED=PASS")
        print("D642_COHORT_LIMIT=30")
        print("D642_POSITION_AND_GET_BUDGETS_UNCHANGED=YES")
        print("D642_HISTORICAL_PROGRESS_PRESERVED=YES")
        print("D642_SERVICES_RESTARTED=NO")
        print("D642_ORDERS_SENT=NO")


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-cohort-capacity-only",action="store_true",required=True)
    p.add_argument("commit",choices=(COMMIT,))
    p.add_argument("--max-new-cohorts",type=int,choices=(LIMIT,),required=True)
    p.parse_args()
    os.umask(0o077)
    try:
        # Same existing local administrator gate, not a remote bypass.
        require(os.name=="posix" and os.getuid()==os.geteuid()==0 and sys.stdin.isatty(),
                "local_admin_terminal_required")
        d641=verified_release();d641.local_gate()
        h=d641.load_helpers()
        os.mkdir(d641.LOCK,0o700)
        try:
            with h.existing_owner_lock(h.HOME/"d539-history.lock"):
                Migration(h,d641).publish()
        finally:
            os.rmdir(d641.LOCK)
    except (OSError,KeyError,ValueError,RuntimeError,subprocess.SubprocessError) as exc:
        print("D642_STOP="+(str(exc) if type(exc) is Stop else type(exc).__name__),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
