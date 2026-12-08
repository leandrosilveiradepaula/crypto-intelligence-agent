#!/usr/bin/python3
"""D627: one explicit local administrator selection of financial PAPER code.

No live orders, profile edits, service restart, timer creation or market GET
by this installer. The existing D558 timer may acquire funding after the
new actual motor process proves the D624 interlock. Root script is pinned by
its own Git blob and the reviewed integrated product commit/tree.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import ctypes
try:
    import fcntl
    import pwd
except ImportError:  # Importable for offline Windows CI; publication is Linux only.
    fcntl=pwd=None
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time

GIT="/usr/bin/git"
CTL="/usr/bin/systemctl"
PY="/usr/bin/python3"
OWNER="cia-probe"
HOME=Path("/home/cia-probe/agent")
VENV=HOME/"ws-venv/bin/python"
SUP=Path("/opt/cia-collection-supervisor")
PRODUCT=Path("/opt/cia-paper-product")
SYSTEM=Path("/etc/systemd/system")
MOTOR="cia-paper-research-d498.service"
SUPERVISOR="cia-collection-supervisor.service"
PANEL="cia-paper-config-d498.service"
WS="cia-j1-n50-ws.service"
ROT="cia-j1-n50-ws-rotate.service"
REST="cia-j1-rest-hourly.service"
PLAN="c75970add1977a13cee71c57b5968f8b3a71b6ab83011d578e2504277ed9fdcc"
OLD_MOTOR=PRODUCT/"d616-motor-repo"
OLD_MOTOR_SHA="0b58a6295f2ab83a04385703c9abeb820b616065"
OLD_MOTOR_TREE="0a0ba7889df064386696db4c67c5fd41ffb24349"
OLD_GUARD_SHA="940b9f742463498406e7ebe2425814f1f711ddd8"
OLD_GUARD_TREE="bd543ebe39fc4be816d2c64f808a8aa37021e2ff"
OLD_MANIFEST_SHA="d8a587d62c6528daba3ece78054ecd3170e2e932fcfc8698ecc929117f56f2bd"
SELECTOR_SHA="80dc0a752e798e7febc2c78e2d05d5997bf33ab1cedea99b2a4428bd2640acfb"
MOTOR_CONFIG_SHA="c78f376491389a5221b750417be0566e9a5312740fd792ff2425593101c7f8d1"
SUP_CONFIG_SHA="7417f3f833f4253912edb7b7544ea077476e33a344c7ff921b091f7428521411"
GUARD_DROP_SHA="c2e57383801414ff08e1f176976e39ec1f1cc99e1657df3fbb12a668d9525c0c"
NEW_MOTOR=PRODUCT/"d627-motor-repo"
NEW_SUP=SUP/"d627-repo"
GUARD=SUP/"repo"
GUARD_BACKUP=SUP/"d627-previous-guard-repo"
MANIFEST=SUP/"collector-release-v1.json"
SELECTOR=SUP/"run_j3_stable_collector.py"
ACTIVATION=SUP/"d624-funding-activation.json"
M_DROP=SYSTEM/(MOTOR+".d")/"99-cia-zz-d627-financial.conf"
S_DROP=SYSTEM/(SUPERVISOR+".d")/"97-cia-d627-financial-evidence.conf"
BACKUP=SUP/"d627-before-release.json"
RECEIPT=SUP/"d627-publication-receipt.json"
REL="deploy/vps/publish_d627_financial_once.py"
REMOTE="https://github.com/leandrosilveiradepaula/crypto-intelligence-agent.git"
FLAGS=("--serialize-rest-with-history","--observe-public-risk-tiers","--observe-held-during-warmup")
OLD_ARGS=(str(VENV),"-m","scripts.run_j2_j4_public_paper_resident_d453",
          "--j2-directory",str(HOME/"d495-resident-20261123/j2"),
          "--paper-directory",str(HOME/"d487-profile-20261123/paper_live"),
          "--policy-file",str(HOME/"d487-profile-20261123/strategy.json"),
          "--lease-seconds","3590","--public-ws-sessions","3","--pause-seconds","1","--max-cycles","1",
          "--auto-capture-rest-warmup","--paper-demo-ignore-book-depth",
          "--allow-public-network","--allow-public-websocket","--confirm-personal-readonly-research",
          "--confirm-region-eligible","--confirm-public-data-rights","--enable-hypothetical-paper-cycle")
ENV={"PATH":"/usr/bin:/bin","LC_ALL":"C","GIT_CONFIG_NOSYSTEM":"1",
     "GIT_CONFIG_GLOBAL":"/dev/null","GIT_TERMINAL_PROMPT":"0","GIT_OPTIONAL_LOCKS":"0"}

class ReleaseStop(RuntimeError):
    pass

def require(ok,reason):
    if not ok:
        raise ReleaseStop(reason)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def cmd(*args,cwd=None,timeout=30,env=None):
    return subprocess.run(tuple(map(str,args)),cwd=cwd,env=ENV if env is None else env,
                          check=True,capture_output=True,timeout=timeout).stdout

def show(unit,key):
    return cmd(CTL,"show","-P",key,unit).decode("ascii").strip()

def unit_args(raw):
    prefix="{ path="+str(VENV)+" ; argv[]="
    end=" ; ignore_errors=no ; start_time="
    require(raw.startswith(prefix) and raw.endswith(" }") and "\n" not in raw
            and " } {" not in raw and raw.count(end)==1,"unexpected_execstart_shape")
    return tuple(raw[len(prefix):].split(end,1)[0].split())

def root_path(path,*,directory=False):
    s=path.lstat()
    require((stat.S_ISDIR(s.st_mode) if directory else stat.S_ISREG(s.st_mode))
            and s.st_uid==0 and not s.st_mode&0o022,"unsafe_root_path")
    return s

def root_bytes(path,cap=1_000_000):
    for parent in reversed(path.parents):
        root_path(parent,directory=True)
    before=root_path(path)
    require(before.st_nlink==1 and before.st_size<=cap,"unsafe_root_file")
    with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),"rb") as stream:
        current=os.fstat(stream.fileno());raw=stream.read(cap+1)
        require((before.st_dev,before.st_ino,before.st_size,before.st_mode)==
                (current.st_dev,current.st_ino,current.st_size,current.st_mode)
                and len(raw)==before.st_size,"root_file_changed")
    return raw

def absent(path):
    require(not path.exists() and not path.is_symlink(),"unexpected_existing_release_artifact")

def pin(repo,commit,tree):
    root_path(repo,directory=True)
    root_path(repo/".git",directory=True)
    require(cmd(GIT,"-C",repo,"rev-parse","HEAD").strip()==commit.encode()
            and cmd(GIT,"-C",repo,"rev-parse","HEAD^{tree}").strip()==tree.encode()
            and not cmd(GIT,"-C",repo,"status","--porcelain"),"checkout_pin")

def fsync_dir(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)

def atomic_file(path,raw,*,replace=False):
    root_path(path.parent,directory=True)
    fd,tmp=tempfile.mkstemp(prefix=".d627-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as out:
            os.fchmod(out.fileno(),0o644);out.write(raw);out.flush();os.fsync(out.fileno())
        if replace:
            root_path(path);os.replace(tmp,path)
        else:
            os.link(tmp,path,follow_symlinks=False)
        fsync_dir(path.parent)
    finally:
        if os.path.lexists(tmp):os.unlink(tmp)

def exchange(left,right):
    # Atomic Linux directory swap; no transient missing fixed guard path.
    root_path(left,directory=True);root_path(right,directory=True)
    libc=ctypes.CDLL(None,use_errno=True)
    fn=libc.renameat2
    fn.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]
    fn.restype=ctypes.c_int
    if fn(-100,os.fsencode(left),-100,os.fsencode(right),2)!=0:
        raise OSError(ctypes.get_errno(),"renameat2 exchange failed")
    fsync_dir(left.parent)

def manifest(commit,tree):
    return canonical({"schema":"cia-collector-release-v1","contract":"d558-local-history-supervisor-v1",
                      "checkout":NEW_SUP.name,"commit":commit,"tree":tree})+b"\n"

def activation(commit):
    return canonical({"schema":"d624-reviewed-recent-funding-v1","plan_sha256":PLAN,"motor_commit":commit})

def motor_drop():
    return ("[Service]\nWorkingDirectory="+str(NEW_MOTOR)+"\nExecStart=\nExecStart="
            +" ".join(OLD_ARGS+FLAGS)+"\n").encode("ascii")

def supervisor_drop():
    # Only the already-existing owner evidence directory is added.
    return ("[Service]\nReadWritePaths="+str(HOME/"d621-recent-paper-funding")+"\n").encode("ascii")

def owner(*args,cwd=None,timeout=60):
    return cmd("/usr/sbin/runuser","-u",OWNER,"--","/usr/bin/env","-i",
               "PATH=/usr/bin:/bin","LC_ALL=C","PYTHONDONTWRITEBYTECODE=1","PYTHONNOUSERSITE=1",
               "HOME=/home/cia-probe",*args,cwd=cwd,timeout=timeout)

def verify_tree_as_owner(repo,commit,tree):
    # Reuse the installed pinned selector's full blob/permissions verifier.
    code=("import runpy,sys; from pathlib import Path; "
          "v=runpy.run_path(sys.argv[1]); "
          "v['verify_checkout'](Path(sys.argv[2]),{'commit':sys.argv[3],'tree':sys.argv[4]},0)")
    owner(VENV,"-I","-B","-c",code,SELECTOR,repo,commit,tree,timeout=45)

def stage(repo,commit,tree,source=None):
    if repo.exists() or repo.is_symlink():
        pin(repo,commit,tree);verify_tree_as_owner(repo,commit,tree);return
    root_path(repo.parent,directory=True)
    tmp=Path(tempfile.mkdtemp(prefix=".d627-stage-",dir=repo.parent))
    try:
        if source is None:
            cmd(GIT,"-C",tmp,"-c","core.hooksPath=/dev/null","init","-q")
            cmd(GIT,"-C",tmp,"-c","core.hooksPath=/dev/null","fetch","--quiet","--depth","1","--no-tags",REMOTE,commit,timeout=120)
            cmd(GIT,"-C",tmp,"-c","core.hooksPath=/dev/null","checkout","--quiet","--detach","FETCH_HEAD")
        else:
            shutil.copytree(source,tmp,dirs_exist_ok=True,symlinks=True)
        for root,dirs,files in os.walk(tmp,followlinks=False):
            for name in dirs+files:
                path=Path(root)/name
                s=path.lstat()
                require(stat.S_ISDIR(s.st_mode) or stat.S_ISREG(s.st_mode),"nonregular_release_tree")
                require(s.st_uid==0,"nonroot_release_tree")
                os.chmod(path,0o755 if stat.S_ISDIR(s.st_mode) or s.st_mode&0o111 else 0o644)
        os.chmod(tmp,0o755)
        pin(tmp,commit,tree);verify_tree_as_owner(tmp,commit,tree)
        absent(repo);os.rename(tmp,repo);fsync_dir(repo.parent)
    finally:
        if tmp.exists():shutil.rmtree(tmp)

@contextmanager
def existing_owner_lock(path):
    uid=pwd.getpwnam(OWNER).pw_uid
    before=path.lstat()
    require(stat.S_ISREG(before.st_mode) and before.st_uid==uid
            and stat.S_IMODE(before.st_mode)==0o600 and before.st_nlink==1,"unexpected_owner_lock")
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        s=os.fstat(fd)
        require((s.st_dev,s.st_ino,s.st_uid,s.st_mode)==
                (before.st_dev,before.st_ino,before.st_uid,before.st_mode),"owner_lock_replaced")
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        yield
    finally:os.close(fd)

def baseline():
    for path in (SUP,PRODUCT,SYSTEM,M_DROP.parent,S_DROP.parent):
        root_path(path,directory=True)
    require(sha(root_bytes(SELECTOR))==SELECTOR_SHA,"selector_changed")
    require(sha(root_bytes(MANIFEST))==OLD_MANIFEST_SHA,"prior_supervisor_pin_changed")
    pin(OLD_MOTOR,OLD_MOTOR_SHA,OLD_MOTOR_TREE)
    pin(GUARD,OLD_GUARD_SHA,OLD_GUARD_TREE)
    require(sha(cmd(CTL,"cat",MOTOR))==MOTOR_CONFIG_SHA,"motor_unit_changed")
    require(sha(cmd(CTL,"cat",SUPERVISOR))==SUP_CONFIG_SHA,"supervisor_unit_changed")
    require(show(MOTOR,"WorkingDirectory")==str(OLD_MOTOR)
            and unit_args(show(MOTOR,"ExecStart"))==OLD_ARGS
            and show(MOTOR,"User")==OWNER and show(MOTOR,"Group")==OWNER
            and show(MOTOR,"Restart")=="always" and show(MOTOR,"MemoryMax")=="671088640"
            and show(MOTOR,"NoNewPrivileges")=="yes" and show(MOTOR,"NeedDaemonReload")=="no",
            "motor_baseline")
    require(show(SUPERVISOR,"User")==OWNER and show(SUPERVISOR,"NeedDaemonReload")=="no"
            and show(SUPERVISOR,"ProtectSystem")=="strict" and show(SUPERVISOR,"ProtectHome")=="read-only",
            "supervisor_baseline")
    for u in (REST,ROT):
        p=SYSTEM/(u+".d")/"93-cia-collection-supervisor.conf"
        require(sha(root_bytes(p))==GUARD_DROP_SHA and show(u,"DropInPaths")==str(p),"j1_guard_changed")
    for p in (M_DROP,S_DROP,ACTIVATION,BACKUP,RECEIPT):
        absent(p)

def motor_identity():
    pid=show(MOTOR,"MainPID")
    start=show(MOTOR,"ExecMainStartTimestampMonotonic")
    require(show(MOTOR,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0
            and start.isdecimal() and int(start)>0,"motor_not_active")
    proc=Path("/proc")/pid
    cwd=proc.joinpath("cwd").resolve(strict=True)
    argv=proc.joinpath("cmdline").read_bytes()
    require(show(MOTOR,"MainPID")==pid and show(MOTOR,"ExecMainStartTimestampMonotonic")==start,
            "natural_rollover_during_check")
    return pid,start,cwd,argv

def expected_argv(args):
    return b"\0".join(x.encode("ascii") for x in args)+b"\0"

def j1_ready():
    for u in ("cia-j1-n50-ws.timer","cia-j1-n50-ws-rotate.timer","cia-collection-supervisor.timer"):
        require(show(u,"ActiveState")=="active","timer_inactive")
    require(show("cia-j1-rest-hourly.timer","ActiveState")=="inactive","legacy_rest_timer_active")
    for u in (WS,ROT,REST,SUPERVISOR,"cia-post-collection.service"):
        require(show(u,"ActiveState")=="inactive","competing_service_active")
    require(not cmd(CTL,"list-units","--type=service","--state=active,activating,deactivating",
                    "--no-legend","--plain","cia-j3-research@*.service","cia-j3-history-*.service",
                    "cia-j1-n50-managed.service","agente-financeiro-admin-*.service").strip(),
            "competing_research_or_admin_active")
    require(show(WS,"Result")=="success" and show(WS,"ExecMainStatus")=="0","n50_not_healthy")
    now=int(time.time());hour=now//3600*3600
    raw=cmd("/usr/bin/journalctl","-u",WS,"--since","@"+str(hour-120),
            "--grep",'"status":"ws_owner_hour_50_observed_local_only"',"--no-pager","-n","1","-o","cat")
    d=json.loads(raw)
    require(d["status"]=="ws_owner_hour_50_observed_local_only" and d["utc_closed_hour_end_ms"]==hour*1000
            and d["confirmed_contracts"]==d["expected_contracts"]==50 and d["missing_contracts"]==0
            and d["orders_sent"] is False and re.fullmatch(r"[a-f0-9]{64}",d["hour_evidence_sha256"]),
            "latest_n50_close_not_verified")
    # No fixed daily waiting period: exclude only near the actual hourly
    # N50 close/rotation boundary while switching the guard tree.
    require(120<=now%3600<=3480,"hour_boundary_too_close")

def readback(repo,*,compatible_held=False):
    args=("--check-compatible-held",) if compatible_held else ()
    out=owner(VENV,"-B","-m","scripts.preflight_coordinated_paper_d627",
              "--confirm-owner-readonly",*args,cwd=repo,timeout=90)
    result=json.loads(out)
    require(result["status"]=="d627_owner_rehearsal_checked" and result["read_only"] is True
            and result["orders_sent"] is False and result["public_gets"]==0
            and result["funding_plan_sha256"]==PLAN,"owner_readback_invalid")
    return result

def selection_eligible(result,*,compatible_held=False):
    if result.get("ready_for_motor_selection") is True:
        return True
    if not compatible_held:
        return False
    evidence=result.get("compatible_held_evidence")
    return (type(evidence) is dict
            and result.get("ready_for_compatible_held_selection") is True
            and result.get("annual_terminal_eligible") is True
            and result.get("unfinished_open_intents")==0
            and type(result.get("open_positions")) is int and 1<=result["open_positions"]<=50
            and evidence.get("eligible") is True
            and evidence.get("positions")==result.get("positions")
            and evidence.get("held_positions")==result["open_positions"]
            and evidence.get("matching_legacy_held_routes")==result["open_positions"]
            and evidence.get("all_local_health_reconciled") is True
            and evidence.get("legacy_route_scope_only") is True
            and evidence.get("native_stop_verified") is False
            and evidence.get("continuous_coverage_verified") is False)

def selection_receipt(commit,tree,*,compatible_held=False):
    return {"schema":"d627-coordinated-selection-v1","commit":commit,"tree":tree,
            "plan_sha256":PLAN,"motor_restarted":False,"orders_sent":False,
            **({"compatible_held_selection_explicitly_approved":True} if compatible_held else {})}

def selected(commit,tree,*,compatible_held=False):
    if not RECEIPT.exists():
        return False
    raw=root_bytes(RECEIPT,8192);d=json.loads(raw)
    require(d==selection_receipt(commit,tree,compatible_held=compatible_held),"receipt_conflict")
    pin(NEW_MOTOR,commit,tree);pin(NEW_SUP,commit,tree);pin(GUARD,commit,tree)
    require(root_bytes(MANIFEST)==manifest(commit,tree) and root_bytes(ACTIVATION)==activation(commit)
            and root_bytes(M_DROP)==motor_drop() and root_bytes(S_DROP)==supervisor_drop()
            and show(MOTOR,"WorkingDirectory")==str(NEW_MOTOR)
            and unit_args(show(MOTOR,"ExecStart"))==OLD_ARGS+FLAGS
            and show(MOTOR,"NeedDaemonReload")=="no","selected_release_readback_changed")
    return True

def rollback_preselection(commit,tree,previous):
    # A link/rename can succeed and the following fsync can fail. Inspect
    # actual immutable identities rather than relying on in-memory flags.
    if S_DROP.exists() or S_DROP.is_symlink():
        require(root_bytes(S_DROP)==supervisor_drop(),"rollback_supervisor_drop_conflict")
        S_DROP.unlink();fsync_dir(S_DROP.parent)
    observed=root_bytes(MANIFEST)
    require(observed in (previous,manifest(commit,tree)),"rollback_manifest_conflict")
    if observed!=previous:
        atomic_file(MANIFEST,previous,replace=True)
    current=cmd(GIT,"-C",GUARD,"rev-parse","HEAD").strip()
    if current==commit.encode():
        pin(GUARD,commit,tree);pin(GUARD_BACKUP,OLD_GUARD_SHA,OLD_GUARD_TREE)
        exchange(GUARD,GUARD_BACKUP)
    else:
        pin(GUARD,OLD_GUARD_SHA,OLD_GUARD_TREE)
        pin(GUARD_BACKUP,commit,tree)
    require(root_bytes(BACKUP)==previous,"rollback_backup_conflict")
    BACKUP.unlink();fsync_dir(BACKUP.parent)
    cmd(CTL,"daemon-reload",timeout=45)

def publish(commit,tree,*,compatible_held=False):
    require(type(compatible_held) is bool,"explicit_scope_required")
    require(os.name=="posix" and fcntl is not None and pwd is not None
            and os.geteuid()==os.getuid()==0 and sys.stdin.isatty()
            and socket.gethostname()=="srv1319424","local_admin_terminal_required")
    require(re.fullmatch(r"[a-f0-9]{40}",commit) and re.fullmatch(r"[a-f0-9]{40}",tree),"reviewed_pin_required")
    lock=Path("/run/cia-paper-d519-cutover.lock")
    os.mkdir(lock,0o700)
    try:
        if selected(commit,tree,compatible_held=compatible_held):
            require(Path(__file__).read_bytes()==root_bytes(NEW_SUP/REL),"installer_blob_mismatch")
            print("D627_ALREADY_SELECTED=YES");return
        baseline()
        stage(NEW_SUP,commit,tree)
        # Match the invoked script to the reviewed, detached product itself.
        require(Path(__file__).read_bytes()==root_bytes(NEW_SUP/REL),"installer_blob_mismatch")
        stage(NEW_MOTOR,commit,tree,NEW_SUP)
        stage(GUARD_BACKUP,commit,tree,NEW_SUP)
        first=readback(NEW_MOTOR,compatible_held=compatible_held)
        print("D627_STAGED_OWNER_READBACK="+json.dumps(first,sort_keys=True),flush=True)
        require(selection_eligible(first,compatible_held=compatible_held),
                "owner_compatible_held_gate" if compatible_held else "owner_flat_terminal_gate")
        with existing_owner_lock(HOME/"d539-history.lock"), \
             existing_owner_lock(HOME/"d487-profile-20261123/.paper-profile.lock"):
            baseline();j1_ready()
            before=motor_identity()
            require(before[2]==OLD_MOTOR and before[3]==expected_argv(OLD_ARGS),"prior_runtime_changed")
            second=readback(NEW_MOTOR,compatible_held=compatible_held)
            require(selection_eligible(second,compatible_held=compatible_held)
                    and first["profile_sha256"]==second["profile_sha256"],"owner_selection_gate")
            # Preserve old selector pin and all code; no historical state reset.
            previous=root_bytes(MANIFEST)
            atomic_file(BACKUP,previous)
            motor_published=False
            try:
                j1_ready()
                exchange(GUARD,GUARD_BACKUP)
                atomic_file(MANIFEST,manifest(commit,tree),replace=True)
                atomic_file(S_DROP,supervisor_drop())
                # Stable selector inspect is explicitly network-free.
                verified=json.loads(owner(VENV,"-I","-B",SELECTOR,"inspect",timeout=45))
                require(verified["status"]=="release_pin_verified" and verified["commit"]==commit
                        and verified["tree"]==tree and verified["orders_sent"] is False,"selector_readback")
                # Recheck the explicitly approved gate and old runtime
                # immediately before selection. No forced exit or restart.
                last=readback(NEW_MOTOR,compatible_held=compatible_held)
                require(selection_eligible(last,compatible_held=compatible_held)
                        and last["profile_sha256"]==second["profile_sha256"]
                        and motor_identity()==before,"owner_or_motor_changed")
                atomic_file(M_DROP,motor_drop())
                motor_published=True
                cmd(CTL,"daemon-reload",timeout=45)
                require(show(MOTOR,"WorkingDirectory")==str(NEW_MOTOR)
                        and unit_args(show(MOTOR,"ExecStart"))==OLD_ARGS+FLAGS
                        and show(MOTOR,"Restart")=="always" and show(MOTOR,"MemoryMax")=="671088640"
                        and show(MOTOR,"NeedDaemonReload")=="no"
                        and show(SUPERVISOR,"NeedDaemonReload")=="no"
                        and str(HOME/"d621-recent-paper-funding") in show(SUPERVISOR,"ReadWritePaths").split(),
                        "new_service_configuration")
                pin(GUARD,commit,tree);pin(NEW_SUP,commit,tree);pin(NEW_MOTOR,commit,tree)
                # Root authorizes the reviewed plan, not an immediate GET.
                # D624 verifies the actual new active PID/cwd/argv on EACH
                # claim and GET; old/inactive/transitioning motor defers.
                atomic_file(ACTIVATION,activation(commit))
                receipt=selection_receipt(commit,tree,compatible_held=compatible_held)
                atomic_file(RECEIPT,canonical(receipt))
                if compatible_held:
                    print("D628_COMPATIBLE_HELD_SCOPE=EXPLICITLY_APPROVED")
                print("D627_COORDINATED_SELECTION=PASS")
                print("D627_FUNDING_AUTHORIZATION=DEFER_UNTIL_VERIFIED_NEW_RUNTIME")
                print("D627_MOTOR_RESTARTED=NO")
                print("D627_ORDERS_SENT=NO")
            except BaseException:
                # As in D615, a motor selection is a rollback boundary:
                # it can roll naturally between any two checks. Preserve
                # both code paths; no forced restart or automatic reversal.
                if motor_published or M_DROP.exists() or M_DROP.is_symlink():
                    print("D627_ROLLBACK=REVIEW_REQUIRED_MOTOR_MAY_HAVE_ROLLED",file=sys.stderr)
                else:
                    try:
                        rollback_preselection(commit,tree,previous)
                        print("D627_ROLLBACK=PRESELECTION_RESTORED",file=sys.stderr)
                    except BaseException:
                        print("D627_ROLLBACK=REVIEW_REQUIRED_PRESELECTION",file=sys.stderr)
                        raise
                raise
    finally:os.rmdir(lock)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    scope=p.add_mutually_exclusive_group(required=True)
    scope.add_argument("--confirm-coordinated-paper-code-only",action="store_true")
    scope.add_argument("--confirm-compatible-held-paper-code-only",action="store_true",
                       help="D628 separate local admin approval: preserve compatible legacy held PAPER positions")
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("commit")
    p.add_argument("tree")
    a=p.parse_args()
    os.umask(0o077)
    try:publish(a.commit,a.tree,compatible_held=a.confirm_compatible_held_paper_code_only)
    except (OSError,ValueError,KeyError,ReleaseStop,subprocess.SubprocessError) as exc:
        # No private journal or arbitrary subprocess output is printed.
        reason=str(exc) if isinstance(exc,ReleaseStop) else type(exc).__name__
        print("D627_STOP="+reason,file=sys.stderr)
        return 65
    return 0
if __name__=="__main__":
    raise SystemExit(main())
