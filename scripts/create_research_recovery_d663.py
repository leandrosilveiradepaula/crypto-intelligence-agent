"""D663 private research recovery points. No network or live restore.

Copy an explicitly scoped owner archive, with verified content, bounded
capacity and immutable publication. A local copy is NOT off-host redundancy.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack, contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile
import time

from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory, _owner_file
from crypto_intelligence_agent.j3_cross_margin_d660 import require
from crypto_intelligence_agent.j3_long_history_d528 import load_plan

BASE=Path("/home/cia-probe/agent")
PROFILE="d487-profile-20261123"
HISTORY="d528-history-20261124"
DEST=BASE/"d663-research-recovery"
SCHEMA="d663-research-recovery-v1"
LIMIT=4*1024**3
RESERVE=2*1024**3
MAX_FILES=100000
MAX_POINTS=3
PART=re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,179}\Z")
POINT=re.compile(r"d663-research-[0-9]+-[a-f0-9]{16}\Z")
SHA=re.compile(r"[a-f0-9]{64}\Z")
LEGACY=re.compile(r"d(?:534-annual|535-annual|653-(?:full|pilot-eth)|657-annual-stops|658-(?:resume|run))-[A-Za-z0-9-]+\Z")
LOCK=".d528-collect.lock"
IGNORED=frozenset((LOCK,".paper-profile.lock",".d663-followup-dispatch.lock"))

def canonical(d):
    return json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")

def syncdir(p):
    fd=os.open(p,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)

def signature(st):
    return (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns,st.st_mode,st.st_uid,st.st_nlink)

def file_stat(path):
    st=path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_uid==os.geteuid()
            and stat.S_IMODE(st.st_mode)==0o600 and st.st_nlink==1,
            "unsafe research file")
    return st

def scope_roots(base,*,include_history):
    base=_private_directory(base)
    profile=_private_directory(base/PROFILE)
    roots={}
    def add(name,p,required=False):
        if p.exists() or p.is_symlink():
            roots[name]=_private_directory(p)
        else:require(not required,"required research scope missing")
    if include_history:
        add("annual-source",base/HISTORY,True)
        load_plan(roots["annual-source"])
        add("successor-sources",base/"d663-successor-sources")
    add("cross-benchmarks",profile/"cross-benchmarks-d660")
    add("lab-results",profile/"research-results-d572")
    add("legacy-lab-results",base/"paper-lab-archives")
    add("annual-results",base/"d541-research-results",True)
    # These are the known existing historical research families, not repo
    # checkouts or arbitrary files from the owner's home. Other archives
    # must be deliberately added to the scope in a reviewed revision.
    for p in sorted(base.iterdir()):
        if not LEGACY.fullmatch(p.name):continue
        _private_directory(p)
        if p.name.startswith(("d658-run-","d658-resume-")):
            add(p.name,p/"d658-reports")
        else:add(p.name,p)
    return roots

def inventory(roots,*,source=True):
    """No symlinks, hard links, WAL sidecars or executable repo contents."""
    out={};total=0
    def walk(scope,root,relative=()):
        nonlocal total
        _private_directory(root)
        for p in sorted(root.iterdir()):
            name=p.name
            if source and name in IGNORED:
                file_stat(p);continue
            if source and name=="repo" and LEGACY.fullmatch(scope) and not relative:
                _private_directory(p);continue
            require(PART.fullmatch(name) is not None,"unexpected research archive name")
            require(not name.endswith(("-wal","-shm","-journal")),"database sidecar requires quiet source")
            st=p.lstat()
            if stat.S_ISDIR(st.st_mode):
                walk(scope,p,relative+(name,))
            else:
                st=file_stat(p)
                claim=(scope=="annual-results" and not relative and
                       name in ("d601-annual-entry-quality-1h.json.claim","d601-annual-entry-quality-5m.json.claim"))
                require(claim or p.suffix in (".json",".sqlite",".db",".csv",".txt",".jsonl",".gz",".zip"),
                        "unrecognized research file type")
                key="/".join((scope,*relative,name))
                require(key not in out and len(out)<MAX_FILES,"research inventory capacity")
                total+=st.st_size
                require(total<=LIMIT,"research snapshot byte capacity")
                out[key]=(p,signature(st))
    for scope,root in sorted(roots.items()):
        require(PART.fullmatch(scope) is not None,"research scope name")
        walk(scope,root)
    return out,total

@contextmanager
def lock_existing(home):
    """Existing source locks only. Never mutate research sources for backup."""
    import fcntl
    if not (home/LOCK).exists() and not (home/LOCK).is_symlink():
        yield
        return
    fd=_owner_file(home,LOCK)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield
    finally:os.close(fd)

@contextmanager
def destination_lock(home):
    import fcntl
    name=".d663-backup.lock"
    try:os.close(os.open(home/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600))
    except FileExistsError:pass
    fd=_owner_file(home,name)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield
    finally:os.close(fd)

def copy_checked(source,signature_before,dest,check):
    check()
    fd=_owner_file(source.parent,source.name)
    h=sha256();n=0
    try:
        require(signature(os.fstat(fd))==signature_before,"source changed before copy")
        dest.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        out=os.open(dest,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        with os.fdopen(out,"wb") as writer,os.fdopen(fd,"rb",closefd=False) as reader:
            for chunk in iter(lambda:reader.read(1024*1024),b""):
                check()
                n+=len(chunk);require(n<=signature_before[2],"research file grew")
                writer.write(chunk);h.update(chunk)
            writer.flush();os.fsync(writer.fileno())
        require(n==signature_before[2] and signature(os.fstat(fd))==signature_before
                and signature(file_stat(source))==signature_before,"source changed during copy")
    finally:os.close(fd)
    return {"size":n,"sha256":h.hexdigest()}

def read_manifest(point):
    point=_private_directory(point)
    fd=_owner_file(point,"manifest.json")
    with os.fdopen(fd,"rb") as f:
        raw=f.read(32*1024**2+1)
    require(0<len(raw)<=32*1024**2,"bounded research manifest")
    def unique(pairs):
        d={}
        for k,v in pairs:
            require(k not in d,"duplicate manifest key");d[k]=v
        return d
    env=json.loads(raw,object_pairs_hook=unique)
    require(type(env) is dict and set(env)=={"payload","sha256"},"manifest envelope")
    d=env["payload"]
    require(env["sha256"]==sha256(canonical(d)).hexdigest(),"manifest digest")
    require(type(d) is dict and set(d)=={"schema","created_at_ns","scope","files","total_bytes",
            "source_plan_sha256","orders_sent","local_copy_only"} and d["schema"]==SCHEMA
            and d["orders_sent"] is False and d["local_copy_only"] is True
            and type(d["created_at_ns"]) is int and d["created_at_ns"]>0
            and type(d["scope"]) is list and d["scope"]==sorted(set(d["scope"]))
            and all(type(k) is str and PART.fullmatch(k) for k in d["scope"])
            and (d["source_plan_sha256"] is None or type(d["source_plan_sha256"]) is str
                 and SHA.fullmatch(d["source_plan_sha256"]))
            and type(d["files"]) is dict and len(d["files"])<=MAX_FILES,
            "research manifest schema")
    require(("annual-source" in d["scope"])==(d["source_plan_sha256"] is not None),"history scope")
    total=0
    for key,v in d["files"].items():
        parts=key.split("/")
        require(len(parts)>=2 and all(PART.fullmatch(p) for p in parts)
                and parts[0] in d["scope"] and type(v) is dict and set(v)=={"size","sha256"}
                and type(v["size"]) is int and 0<=v["size"]<=LIMIT
                and type(v["sha256"]) is str and SHA.fullmatch(v["sha256"]),
                "research manifest member")
        total+=v["size"]
    require(type(d["total_bytes"]) is int and total==d["total_bytes"]<=LIMIT,"manifest total")
    return d,env["sha256"]

def verify(point,*,check=lambda:None):
    d,h=read_manifest(point)
    require(set(p.name for p in point.iterdir())=={"manifest.json","data"},"unexpected point contents")
    data=_private_directory(point/"data")
    require(set(p.name for p in data.iterdir())==set(d["scope"]),"recovery scope inventory")
    roots={name:_private_directory(data/name) for name in d["scope"]}
    found,total=inventory(roots,source=False)
    require(set(found)==set(d["files"]) and total==d["total_bytes"],"recovery inventory mismatch")
    for name,(p,sig) in found.items():
        check()
        hash_=sha256()
        fd=_owner_file(p.parent,p.name)
        with os.fdopen(fd,"rb") as f:
            require(signature(os.fstat(f.fileno()))==sig,"recovery file changed")
            for block in iter(lambda:f.read(1024*1024),b""):
                check();hash_.update(block)
            require(signature(os.fstat(f.fileno()))==sig and signature(file_stat(p))==sig,
                    "recovery file changed")
        require({"size":sig[2],"sha256":hash_.hexdigest()}==d["files"][name],"recovery digest mismatch")
    require(inventory(roots,source=False)[0]==found,"recovery inventory changed")
    if "annual-source" in roots:
        require(load_plan(roots["annual-source"]).digest==d["source_plan_sha256"],"recovery annual plan mismatch")
    return {"status":"verified","manifest_sha256":h,"files":len(found),"bytes":total,
            "includes_annual_source":"annual-source" in roots,"orders_sent":False,"local_copy_only":True}

def make_point(roots,dest,*,budget_seconds=600,created_at_ns=None):
    require(os.name=="posix" and os.getuid()==os.geteuid()!=0,"nonroot research backup")
    require(type(budget_seconds) is int and 60<=budget_seconds<=1800,"bounded backup budget")
    dest=_private_directory(dest)
    require(all(dest!=p and not dest.is_relative_to(p) and not p.is_relative_to(dest) for p in roots.values()),
            "independent recovery destination")
    deadline=time.monotonic()+budget_seconds
    def check():
        require(time.monotonic()<deadline,"research backup deadline")
    with destination_lock(dest),ExitStack() as locks:
        require(sum(POINT.fullmatch(p.name) is not None for p in dest.iterdir())<MAX_POINTS,
                "recovery capacity reached; no deletion performed")
        for p in sorted(set(roots.values())):
            locks.enter_context(lock_existing(p))
        if "successor-sources" in roots:
            # The catalogue contains independent D528 source locks.
            from crypto_intelligence_agent.j3_cross_followup_requests_d663 import SOURCE
            for child in sorted(roots["successor-sources"].iterdir()):
                require(SOURCE.fullmatch(child.name) is not None,"successor archive directory")
                locks.enter_context(lock_existing(_private_directory(child)))
        before,total=inventory(roots)
        require(bool(before),"empty research backup")
        require(shutil.disk_usage(dest).free>=total+RESERVE,"insufficient local recovery capacity")
        plan=load_plan(roots["annual-source"]).digest if "annual-source" in roots else None
        stage=Path(tempfile.mkdtemp(prefix=".d663-stage-",dir=dest))
        try:
            data=stage/"data";data.mkdir(mode=0o700)
            for scope in roots:(data/scope).mkdir(mode=0o700)
            files={name:copy_checked(p,sig,data/name,check) for name,(p,sig) in before.items()}
            require(inventory(roots)[0]==before,"research source inventory changed")
            payload={"schema":SCHEMA,"created_at_ns":time.time_ns() if created_at_ns is None else created_at_ns,
                "scope":sorted(roots),"files":files,"total_bytes":total,"source_plan_sha256":plan,
                "orders_sent":False,"local_copy_only":True}
            h=sha256(canonical(payload)).hexdigest()
            with (stage/"manifest.json").open("xb") as f:
                f.write(canonical({"payload":payload,"sha256":h}));f.flush();os.fsync(f.fileno())
            for parent in sorted((p for p in stage.rglob("*") if p.is_dir()),key=lambda p:len(p.parts),reverse=True):
                syncdir(parent)
            syncdir(stage)
            result=verify(stage,check=check)
            require(inventory(roots)[0]==before,"source changed before recovery publication")
            name=f"d663-research-{payload['created_at_ns']}-{h[:16]}"
            final=dest/name
            require(POINT.fullmatch(name) is not None and not final.exists() and not final.is_symlink(),
                    "recovery point already exists")
            os.rename(stage,final);syncdir(dest)
            return {**result,"status":"created_verified","point":name}
        finally:
            if stage.exists():shutil.rmtree(stage)

def restore_to_new(point,destination):
    """Restore only to an explicitly new directory, never overlay a live tree."""
    require(os.name=="posix" and os.getuid()==os.geteuid()!=0,"nonroot research restore")
    point=_private_directory(point)
    parent=_private_directory(destination.parent)
    require(PART.fullmatch(destination.name) is not None and not destination.exists()
            and not destination.is_symlink() and not destination.is_relative_to(point)
            and not point.is_relative_to(destination),"new independent restore directory required")
    verified=verify(point)
    d,_=read_manifest(point)
    require(shutil.disk_usage(parent).free>=d["total_bytes"]+RESERVE,"insufficient restore capacity")
    # Reserve the destination with mkdir; no overwriting even an empty tree.
    destination.mkdir(mode=0o700)
    try:
        for scope in d["scope"]:(destination/scope).mkdir(mode=0o700)
        for name,expected in d["files"].items():
            src=point/"data"/name
            result=copy_checked(src,signature(file_stat(src)),destination/name,lambda:None)
            require(result==expected,"restore digest mismatch")
        for p in sorted((p for p in destination.rglob("*") if p.is_dir()),key=lambda p:len(p.parts),reverse=True):syncdir(p)
        syncdir(destination);syncdir(parent)
        return {**verified,"status":"restored_to_new_directory","live_restore":False}
    except BaseException:
        # Only remove the directory created by this operation.
        shutil.rmtree(destination);raise

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("create","verify","restore"))
    p.add_argument("--point")
    p.add_argument("--results-only",action="store_true")
    p.add_argument("--budget-seconds",type=int,default=600)
    p.add_argument("--restore-name")
    p.add_argument("--confirm-private-research-backup",action="store_true")
    a=p.parse_args(argv)
    require(a.confirm_private_research_backup and os.getuid()==os.geteuid()!=0,
            "explicit private research recovery authorization")
    os.umask(0o077)
    dest=_private_directory(DEST)
    if a.action=="create":
        require(a.point is None and a.restore_name is None,"create arguments")
        result=make_point(scope_roots(BASE,include_history=not a.results_only),dest,budget_seconds=a.budget_seconds)
    else:
        require(type(a.point) is str and POINT.fullmatch(a.point) is not None and not a.results_only,"point required")
        point=dest/a.point
        if a.action=="verify":
            require(a.restore_name is None,"verify arguments")
            result=verify(point)
        else:
            require(type(a.restore_name) is str and re.fullmatch(r"d663-restore-[A-Za-z0-9-]{1,60}",a.restore_name),
                    "explicit separate restore name")
            result=restore_to_new(point,BASE/a.restore_name)
    print(json.dumps(result,sort_keys=True))
    return 0

if __name__=="__main__":raise SystemExit(main())
