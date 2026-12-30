"""D655 private, bounded recovery point for the running PAPER product.

Optimistic consistency check: independent SQLite snapshots and immutable
sidecars, verified against source before/after. Never holds a live writer
lock, stops the motor, restores production, or uses market/provider APIs.
Recovery markers are evidence, not authorization to reactivate old state.
"""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import subprocess
import tempfile
import time

from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import (
    _read_owner_bytes, inspect_observed_open_recovery,
)
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import (
    _owner_file, _private_directory, load_private_paper_routes,
)
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import (
    read_portfolio, read_traces,
)
from crypto_intelligence_agent import j4_recent_funding_supervision_d624 as sup
from crypto_intelligence_agent import j4_rolling_funding_d640 as roll
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import PLAN_MAX_BYTES, MAX_PAGE_BYTES
from crypto_intelligence_agent.j4_public_risk_tiers_d625 import (
    MAX_BYTES as RISK_MAX_BYTES, decode_snapshot,
)
from crypto_intelligence_agent.j4_public_funding_capture_d586 import read_observation_archive
from crypto_intelligence_agent.paper_entry_control_d645 import read_entry_control
from crypto_intelligence_agent.market_data import DataValidationError
from scripts.preflight_coordinated_paper_d627 import intent_inventory
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy

MOTOR_PIN = "b8af0c3a6b5adbd0f413bfce98223f956256c7ce"
PANEL_PIN = "63dd640e3227c8e1266fad50ab487cbac5713c09"
SUCCESSOR_MOTOR = "518eb791ecd3e2d7a9042f6e81a4f435f077bcc2"
SUCCESSOR_PANEL = "596a60528775829d0c9ce25a53b974d56a5bc976"
GROSS_PANEL = "77c016ef0611bfc08decbf3eaf00abfe2510728f"
GROSS_PANEL_NAME = "d659-panel-repo"
CROSS_MOTOR = "2012424537a586dc45cf95ee3615574c7a7e4319"
CROSS_PANEL = "557d5b06c3c5d57dc9e085ed35a0e31c07d0df2c"
CROSS_PANEL_NAME = "d661-panel-repo"
CONTINUITY_MOTOR = "d25541494c0102064bb119f3be7a71fb2043c454"
CONTINUITY_PANEL = "970f54d2cfe9e4b4449bba15b18ccf77f8d29e8e"
CONTINUITY_PANEL_NAME = "d663-panel-repo"
RETURN_PANEL = "50d6e0166aebc632c1487b68318b8e1e579c27d6"
RETURN_PANEL_NAME = "d667-panel-repo"
MARK_MOTOR = "e11c3df445357061b48ec99d96d42416d2ae4885"
MARK_MOTOR_NAME = "d674-paper-mark-repo"
REFRESH_MARK_MOTOR = "d8c6e01fcdee8351e4951b5a313730f2322fe793"
REFRESH_MARK_MOTOR_NAME = "d675-paper-mark-repo"
CANDIDATE_MARK_MOTOR = "29dc7d9f40f122bc4f9adba9e522a646d99e357b"
CANDIDATE_MARK_MOTOR_NAME = "paper-mark-candidate-repo"
HELD_MARK_MOTOR = "a48ff6e7812d33ef9512984a41804ec8f15d6c5d"
HELD_MARK_MOTOR_NAME = "paper-held-mark-repo"
BURST_MARK_MOTOR = "55f67b2e9aa826e65c72d0830fb249ed577cd08e"
BURST_MARK_MOTOR_NAME = "paper-burst-mark-repo"
COMPAT_MARK_MOTOR = "94bfea6dfed59e3cc0139d88b17e53e6b3e415d3"
COMPAT_MARK_MOTOR_NAME = "paper-compat-mark-repo"
FAST_MARK_MOTOR = "fb20bdcafc3976da14cdfc0ab90182e0df09aeb8"
FAST_MARK_MOTOR_NAME = "paper-fast-mark-repo"
RUNTIME_PAIRS = {
    MOTOR_PIN: (PANEL_PIN, "d650-motor-repo", "d649-panel-repo"),
    SUCCESSOR_MOTOR: (SUCCESSOR_PANEL, "d655-motor-repo", "d655-panel-repo"),
    CROSS_MOTOR: (CROSS_PANEL, "d661-motor-repo", CROSS_PANEL_NAME),
    CONTINUITY_MOTOR: (CONTINUITY_PANEL, "d663-motor-repo", CONTINUITY_PANEL_NAME),
    MARK_MOTOR: (RETURN_PANEL, MARK_MOTOR_NAME, RETURN_PANEL_NAME),
    REFRESH_MARK_MOTOR: (RETURN_PANEL, REFRESH_MARK_MOTOR_NAME, RETURN_PANEL_NAME),
    CANDIDATE_MARK_MOTOR: (RETURN_PANEL, CANDIDATE_MARK_MOTOR_NAME, RETURN_PANEL_NAME),
    HELD_MARK_MOTOR: (RETURN_PANEL, HELD_MARK_MOTOR_NAME, RETURN_PANEL_NAME),
    BURST_MARK_MOTOR: (RETURN_PANEL, BURST_MARK_MOTOR_NAME, RETURN_PANEL_NAME),
    COMPAT_MARK_MOTOR: (RETURN_PANEL, COMPAT_MARK_MOTOR_NAME, RETURN_PANEL_NAME),
    FAST_MARK_MOTOR: (RETURN_PANEL, FAST_MARK_MOTOR_NAME, RETURN_PANEL_NAME),
}
PROFILE_HOME = Path("/home/cia-probe/agent/d487-profile-20261123")
EVIDENCE_HOME = Path("/home/cia-probe/agent/d621-recent-paper-funding")
DESTINATION = Path("/var/lib/cia-paper-recovery-d655")
SCHEMA = "d655-paper-recovery-v1"
MAX_BYTES = 128*1024*1024
MAX_DB_BYTES = 64*1024*1024
MAX_FILES = 24576
MAX_POINTS = 32
MIN_FREE_BYTES = 2*1024**3
DURATION = 110
DIGEST = r"[a-f0-9]{64}"
PLANS = re.compile(r"paper-entry-plan-[a-f0-9]{32}[.]json")
ARCHIVES = re.compile(r"paper-closed-route-"+DIGEST+r"[.]json")
OBSERVATIONS = re.compile(r"d586-funding-lease-("+DIGEST+r")[.]json")
RUNNERS = re.compile(r"runner-[A-Za-z0-9_-]{1,48}[.]sqlite")
FUNDING = re.compile(r"d621-(?:plan-)?"+DIGEST+r"[.]json")
RISK = re.compile(r"d625-risk-[A-Z0-9]{1,28}USDT-[0-9]{13}-"+DIGEST+r"[.]json")
DATABASES = frozenset(("paper-orders.sqlite","paper-positions.sqlite"))
EPHEMERAL = frozenset((".d453-resident.lock",".paper-ws-operator.lock",
    "paper-last-public-lease-d459.json","paper-last-tier-reference-d625.json",
    "paper-last-warmup-handoff-d626.json","paper-operator-state-d453.json",
    "paper-cross-mark-book-d663.json"))
MARK_STAGE = re.compile(r"[.]d663-mark-[a-z0-9_]{8}")
POINT = re.compile(r"recovery-[0-9]{8}T[0-9]{6}Z-[a-z0-9_]{8}")
STAGING = re.compile(r"[.]d655-stage-[a-z0-9_]{8}")


def require(ok):
    if not ok:
        raise DataValidationError("D655 inconsistent or unsafe recovery snapshot")


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def file_digest(raw):
    return sha256(raw).hexdigest()


def syncdir(path):
    fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def names(home):
    _private_directory(home)
    result=set()
    for p in home.iterdir():
        require(len(result)<MAX_FILES)
        result.add(p.name)
    return result


def inventory(paper,evidence,state,activation):
    """Only known durable recovery facts; never copy transient status/locks."""
    items={}
    def add(rel,home,name,limit,db=False):
        require(rel not in items and len(items)<MAX_FILES)
        items[rel]=(home,name,limit,db)
    all_names=names(paper)
    dbs={x for x in all_names if x in DATABASES or RUNNERS.fullmatch(x)}
    require(DATABASES<=dbs)
    for name in sorted(all_names):
        if name in dbs:
            add("paper/"+name,paper,name,MAX_DB_BYTES,True)
        elif PLANS.fullmatch(name) or ARCHIVES.fullmatch(name):
            add("paper/"+name,paper,name,8192)
        elif OBSERVATIONS.fullmatch(name):
            add("paper/"+name,paper,name,MAX_PAGE_BYTES)
        elif name=="paper-routes.json":
            add("paper/"+name,paper,name,32768)
        elif name=="d625-risk-evidence":
            risk=paper/name
            for n in sorted(names(risk)):
                require(RISK.fullmatch(n))
                add("paper/d625-risk-evidence/"+n,risk,n,RISK_MAX_BYTES)
        elif name in EPHEMERAL or MARK_STAGE.fullmatch(name) or any(name==db+suffix for db in dbs
                                     for suffix in ("-wal","-shm","-journal")):
            continue
        else:
            # A newly introduced persistence format requires review, not a
            # silently incomplete backup or wholesale copying of unknown data.
            require(False)
    for name in sorted(names(evidence)):
        if name==".paper-ws-operator.lock":
            continue
        require(FUNDING.fullmatch(name))
        add("funding/"+name,evidence,name,PLAN_MAX_BYTES if name.startswith("d621-plan-") else MAX_PAGE_BYTES)
    for i,plan in enumerate(roll.base_plans(activation)):
        name=sup._batch_name(plan,supplemental=i!=0)
        add("funding-state/"+name,state,name,8192)
    name=roll.state_name(activation)
    add("funding-state/"+name,state,name,roll.MAX_STATE_BYTES)
    return items


def logical_digest(conn,check_time):
    h=sha256()
    size=0
    for row in conn.iterdump():
        check_time()
        raw=row.encode("utf-8")+b"\n"
        size+=len(raw)
        require(size<=4*MAX_DB_BYTES)
        h.update(raw)
    return h.hexdigest()


def database_copy(home,name,limit,check_time,destination=None):
    fd=_owner_file(home,name)
    try:
        before=os.fstat(fd)
        require(0<before.st_size<=limit)
        path=home/name
        def identity():
            s=path.lstat()
            require(stat.S_ISREG(s.st_mode) and (s.st_dev,s.st_ino)==(before.st_dev,before.st_ino)
                    and s.st_uid==os.geteuid() and stat.S_IMODE(s.st_mode)==0o600
                    and s.st_nlink==1 and s.st_size<=limit)
        identity()
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True,timeout=1)) as source:
            source.execute("PRAGMA query_only=ON")
            source.execute("BEGIN")
            digest=logical_digest(source,check_time)
            if destination is not None:
                require(not destination.exists() and not destination.is_symlink())
                with closing(sqlite3.connect(destination,timeout=1)) as target:
                    source.backup(target,pages=128,progress=lambda *_:check_time(),sleep=.02)
                    require(target.execute("PRAGMA integrity_check").fetchall()==[("ok",)])
                    require(target.execute("PRAGMA journal_mode=DELETE").fetchone()[0]=="delete")
                    require(logical_digest(target,check_time)==digest)
                destination.chmod(0o600)
                require(0<destination.stat().st_size<=limit)
                with destination.open("rb") as f:
                    os.fsync(f.fileno())
            source.rollback()
        identity()
        return digest
    finally:
        os.close(fd)


def validate_copy(stage,activation,chain,check_time):
    paper=stage/"paper"
    state=stage/"funding-state"
    traces,revision=read_traces(paper)
    active={t.position_id for t in traces if t.remaining>0}
    recovery=inspect_observed_open_recovery(paper)
    unresolved=sum(status is None for _,status in recovery)
    route_status={status for _,status in recovery}
    require(route_status<={None,"paper_closed_position_already_archived",
                          "paper_position_routed_for_continuous_held_monitor"})
    route=paper/"paper-routes.json"
    router=load_private_paper_routes(paper,enable_hypothetical_exit_fills=True) if route.exists() else None
    routed=set(router.monitored_position_ids if router else ())
    active_symbols={t.symbol for t in traces if t.remaining>0}
    require(active<=routed<={t.position_id for t in traces}
            and set(router.monitored_symbols if router else ())==active_symbols
            and len(active_symbols)==len(active))
    # D425 creates its lock in the new staging copy. It is NOT recovery data.
    lock=paper/".paper-ws-operator.lock"
    if lock.exists():
        fd=_owner_file(paper,lock.name)
        try:
            require(os.fstat(fd).st_size==0)
        finally:
            os.close(fd)
        lock.unlink()
    require(roll.plan_chain(state,activation)==chain)
    for p in paper.glob("d586-funding-lease-*.json"):
        check_time()
        read_observation_archive(paper,OBSERVATIONS.fullmatch(p.name)[1])
    risk=paper/"d625-risk-evidence"
    if risk.exists():
        for name in sorted(names(risk)):
            check_time()
            require(decode_snapshot(_read_owner_bytes(risk,name,RISK_MAX_BYTES)).name==name)
    # Every closed archive referenced by an observed entry is checked in
    # inspect_observed_open_recovery, including immutable plan equality.
    return {"traces":traces,"revision":revision,"held":len(active),
            "unresolved":unresolved,"intents":intent_inventory(paper),
            "control":read_entry_control(paper),
            "profile":read_owner_paper_policy(stage/"strategy.json")}


def report(paper,evidence,chain):
    return read_portfolio(paper_directory=paper,bankroll=Decimal(1),
        recent_funding_directory=evidence,recent_funding_plan_sha256=chain[0],
        recent_funding_supplemental_plan_sha256s=chain[1:],include_trade_dashboard=True)


def runtime_pair(activation):
    """Accept only reviewed pairs, and only a live matching runtime."""
    from scripts import run_j3_local_supervisor_d558 as supervisor
    motor=activation["motor_commit"]
    require(motor in RUNTIME_PAIRS)
    panel,motor_name,panel_name=RUNTIME_PAIRS[motor]
    base=Path("/opt/cia-paper-product")
    require(sup.verify_installed_interlock(activation,supervisor.command,
        supervisor.EXPECTED_ROTATION_GUARD,current_repo=Path("/opt/cia-collection-supervisor/d643-repo")) is True)
    unit="cia-paper-config-d498.service"
    def show(prop):
        return supervisor.command("show","-P",prop,unit)
    if motor==SUCCESSOR_MOTOR and show("WorkingDirectory")==str(base/GROSS_PANEL_NAME):
        panel,panel_name=GROSS_PANEL,GROSS_PANEL_NAME
    if motor==SUCCESSOR_MOTOR and show("WorkingDirectory")==str(base/CROSS_PANEL_NAME):
        panel,panel_name=CROSS_PANEL,CROSS_PANEL_NAME
    if motor==CROSS_MOTOR and show("WorkingDirectory")==str(base/CONTINUITY_PANEL_NAME):
        panel,panel_name=CONTINUITY_PANEL,CONTINUITY_PANEL_NAME
    # D667 changes only the reviewed laboratory panel; D663 motor stays pinned.
    if motor==CONTINUITY_MOTOR and show("WorkingDirectory")==str(base/RETURN_PANEL_NAME):
        panel,panel_name=RETURN_PANEL,RETURN_PANEL_NAME
    work=base/panel_name
    require(show("WorkingDirectory")==str(work)
            and supervisor.command("show","-P","WorkingDirectory",sup.PAPER_SERVICE)==str(base/motor_name))
    git=subprocess.run(("/usr/bin/git","-c","safe.directory="+str(work),
        "-C",str(work),"rev-parse","--verify","HEAD"),check=True,capture_output=True,text=True,timeout=10)
    require(git.stdout.strip()==panel and sup.observed_motor_runtime(
        lambda *args: supervisor.command(*args[:-1],unit),work,show("ExecStart")))
    return motor,panel


def create_snapshot(*,profile_home=PROFILE_HOME,evidence_home=EVIDENCE_HOME,
                    state_home=roll.STATE_HOME,destination=DESTINATION,activation_path=sup.ACTIVATION):
    require(os.name=="posix" and os.getuid()==os.geteuid()!=0)
    os.umask(0o077)
    profile_home=_private_directory(profile_home)
    paper=_private_directory(profile_home/"paper_live")
    evidence_home=_private_directory(evidence_home)
    state_home=_private_directory(state_home)
    destination=_private_directory(destination)
    require(destination.resolve()==destination and not any(
        destination==p or destination.is_relative_to(p) or p.is_relative_to(destination)
        for p in (paper,evidence_home,state_home,profile_home)))
    existing=names(destination)
    # A killed writer may leave a private staging directory. Preserve it,
    # never count it as a recovery point or automatically delete its data.
    # The main entrypoint holds the exclusive lock; a new run is isolated.
    require(all(POINT.fullmatch(x) or STAGING.fullmatch(x) or x=="run.lock"
                for x in existing)
            and sum(POINT.fullmatch(x) is not None for x in existing)<MAX_POINTS
            and sum(STAGING.fullmatch(x) is not None for x in existing)<MAX_POINTS)
    for name in existing:
        if POINT.fullmatch(name) or STAGING.fullmatch(name):
            _private_directory(destination/name)
    require(shutil.disk_usage(destination).free>=MIN_FREE_BYTES+MAX_BYTES)
    start=time.monotonic()
    def check_time():
        require(time.monotonic()-start<DURATION)
    activation_raw=sup._root_bytes(activation_path,4096)
    activation=sup.decode_activation(activation_raw)
    require(activation["schema"]==sup.ROLLING_ACTIVATION_SCHEMA)
    motor_pin,panel_pin=runtime_pair(activation)
    bases=roll.base_states(state_home,activation)
    states=roll.read_states(state_home,activation)
    require(all(x.mode!="inflight" for x in (*bases,*states)))
    chain=roll.plan_chain(state_home,activation,states=states)
    source_items=inventory(paper,evidence_home,state_home,activation)
    raw_policy=_read_owner_bytes(profile_home,"strategy.json",1024*1024)
    before_traces,before_revision=read_traces(paper)
    before_intents=intent_inventory(paper)
    before_control=read_entry_control(paper)
    before_report=report(paper,evidence_home,chain)
    copied={}
    size=0
    with tempfile.TemporaryDirectory(prefix=".d655-stage-",dir=destination) as tmp:
        # Place the completed point inside staging; publish only after all
        # checks. Automatic cleanup never touches previous recovery points.
        stage=Path(tmp)/"point"
        stage.mkdir(mode=0o700)
        def write(rel,raw):
            nonlocal size
            check_time()
            size+=len(raw);require(size<=MAX_BYTES)
            p=stage/rel;p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
            with p.open("xb") as f:
                f.write(raw);f.flush();os.fsync(f.fileno())
            copied[rel]={"bytes":len(raw),"sha256":file_digest(raw)}
        db_digests={}
        for rel,(home,name,limit,db) in sorted(source_items.items()):
            check_time()
            p=stage/rel;p.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
            if db:
                db_digests[rel]=database_copy(home,name,limit,check_time,p)
                raw=_read_owner_bytes(p.parent,p.name,limit)
                size+=len(raw);require(size<=MAX_BYTES)
                copied[rel]={"bytes":len(raw),"sha256":file_digest(raw)}
            else:
                write(rel,_read_owner_bytes(home,name,limit))
        write("activation-evidence.json",activation_raw)
        write("strategy.json",raw_policy)
        restored=validate_copy(stage,activation,chain,check_time)
        require(restored["traces"]==before_traces and restored["revision"]==before_revision
                and restored["intents"]==before_intents and restored["control"]==before_control
                and restored["profile"]==read_owner_paper_policy(profile_home/"strategy.json"))
        require(roll.base_states(stage/"funding-state",activation)==bases
                and roll.read_states(stage/"funding-state",activation)==states)
        restored_report=report(stage/"paper",stage/"funding",chain)
        require(restored_report==before_report and restored_report["orders_sent"] is False)
        # Re-read all inputs. A moving journal/plan or in-flight funding
        # claim invalidates the optimistic snapshot; defer, never freeze writers.
        require(inventory(paper,evidence_home,state_home,activation)==source_items)
        for rel,(home,name,limit,db) in sorted(source_items.items()):
            check_time()
            if db:
                require(database_copy(home,name,limit,check_time)==db_digests[rel])
            else:
                require(file_digest(_read_owner_bytes(home,name,limit))==copied[rel]["sha256"])
        require(runtime_pair(activation)==(motor_pin,panel_pin)
                and sup._root_bytes(activation_path,4096)==activation_raw
                and _read_owner_bytes(profile_home,"strategy.json",1024*1024)==raw_policy
                and roll.base_states(state_home,activation)==bases
                and roll.read_states(state_home,activation)==states
                and roll.plan_chain(state_home,activation)==chain
                and read_traces(paper)==(before_traces,before_revision)
                and intent_inventory(paper)==before_intents
                and read_entry_control(paper)==before_control
                and report(paper,evidence_home,chain)==before_report)
        # Final copied bytes must still match the manifest after readers ran.
        actual=set()
        for p in stage.rglob("*"):
            check_time()
            st=p.lstat()
            require(st.st_uid==os.geteuid())
            if stat.S_ISDIR(st.st_mode):
                require(stat.S_IMODE(st.st_mode)==0o700)
                continue
            rel=p.relative_to(stage).as_posix()
            require(rel in copied and stat.S_ISREG(st.st_mode)
                    and stat.S_IMODE(st.st_mode)==0o600 and st.st_nlink==1)
            meta=copied[rel]
            require(st.st_size==meta["bytes"]
                    and file_digest(_read_owner_bytes(p.parent,p.name,meta["bytes"]))==meta["sha256"])
            actual.add(rel)
        require(actual==set(copied))
        trade=restored_report["trade_dashboard"]
        require(trade["open"]==restored["held"])
        manifest={"schema":SCHEMA,"created_at_utc":datetime.now(timezone.utc).isoformat(),
            "motor_pin":motor_pin,"panel_pin":panel_pin,"files":copied,
            "position_count":trade["positions"],"closed":trade["closed"],"held":restored["held"],
            "funding_resolved":trade["funding_resolved_closed"],"funding_plan_count":len(chain),
            "intent_count":before_intents[0],"unresolved_open_recovery":restored["unresolved"],
            "reports_equal":True,"held_routes_reloaded":True,"control_equal":True,
            "source_consistency_rechecked":True,"activation_evidence_only":True,
            "production_restore_tested":False,"offsite_backup":False,"orders_sent":False}
        raw=canonical(manifest)
        require(size+len(raw)<=MAX_BYTES)
        with (stage/"manifest.json").open("xb") as f:
            f.write(raw);f.flush();os.fsync(f.fileno())
        for p in sorted((p for p in stage.rglob("*") if p.is_dir()),
                        key=lambda p:len(p.parts),reverse=True):
            syncdir(p)
        syncdir(stage)
        check_time()
        name="recovery-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+Path(tmp).name[-8:]
        require(POINT.fullmatch(name))
        final=destination/name
        require(not final.exists() and not final.is_symlink())
        os.rename(stage,final)
        syncdir(destination)
        return {"status":"d655_recovery_point_saved","manifest_sha256":file_digest(raw),
            "snapshot":name,"files":len(copied),"bytes":size+len(raw),
            **{k:v for k,v in manifest.items() if k not in ("files","schema","created_at_utc","motor_pin","panel_pin")},
            "market_gets":0}


def main(argv=None):
    import fcntl
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--destination",type=Path,default=DESTINATION)
    a=p.parse_args(argv)
    lock=None
    try:
        os.umask(0o077)
        dest=_private_directory(a.destination)
        lock=os.open(dest/"run.lock",os.O_CREAT|os.O_NOFOLLOW|os.O_RDWR|os.O_NONBLOCK,0o600)
        s=os.fstat(lock)
        require(stat.S_ISREG(s.st_mode) and s.st_uid==os.geteuid() and
                stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1)
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        print(json.dumps(create_snapshot(destination=dest),sort_keys=True),flush=True)
        return 0
    except (DataValidationError,OSError,sqlite3.Error,ValueError,KeyError,TypeError,ArithmeticError):
        print(json.dumps({"status":"d655_recovery_deferred","previous_points_preserved":True,
                          "orders_sent":False,"market_gets":0}),flush=True)
        return 75
    finally:
        if lock is not None:
            os.close(lock)


if __name__=="__main__":
    raise SystemExit(main())
