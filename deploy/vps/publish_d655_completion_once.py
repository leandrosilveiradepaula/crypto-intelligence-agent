#!/usr/bin/python3
"""D655 coordinated PAPER finish. Local admin and visual gate only.

Select isolated panel and motor trees, preserving funding state and natural
motor rollover. Install an independent verified recovery timer. Never restore
the production diary, touch the profile, pair Telegram or send orders.
"""
from __future__ import annotations

import argparse
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import re
import socket
import stat
import subprocess
import sys
import time
import traceback
from types import SimpleNamespace

PACKAGE="898d67f04fe8ac99b53421ec51673be490240fb7"
PACKAGE_TREE="85d7c1d5552e9eb13540bf33e4358fbcaa0572ca"
REMOTE="https://raw.githubusercontent.com/leandrosilveiradepaula/crypto-intelligence-agent/"
HELPER="deploy/vps/publish_d650_rolling_warmup_once.py"
HELPER_BLOB="93f686f4ec54565cb602c1a978a606067c402677"
BASE=Path("/opt/cia-paper-product")
SUP=Path("/opt/cia-collection-supervisor")
RECOVERY=Path("/opt/cia-paper-recovery-d655")
OLD_MOTOR=BASE/"d650-motor-repo"
OLD_PANEL=BASE/"d649-panel-repo"
MOTOR=BASE/"d655-motor-repo"
PANEL=BASE/"d655-panel-repo"
OLD_MOTOR_PIN="b8af0c3a6b5adbd0f413bfce98223f956256c7ce"
OLD_MOTOR_TREE="e79c16120f39ecf2544bb4db2bd7605c5a97dd9c"
OLD_PANEL_PIN="63dd640e3227c8e1266fad50ab487cbac5713c09"
OLD_PANEL_TREE="ff237f94b960c527eae0a10e2b1876b581de4c71"
MOTOR_PIN="518eb791ecd3e2d7a9042f6e81a4f435f077bcc2"
MOTOR_TREE="81f3cdcd5254deff57a16b36c2bc98be3c692b87"
PANEL_PIN="596a60528775829d0c9ce25a53b974d56a5bc976"
PANEL_TREE="bab5b26056f92b788a27a48fee413b7208c323c7"
OLD_MOTOR_CONFIG="c6ad7e0dd2b8674dcb5f1f7e90753974f97d309841c46bbf041fd22454b7b154"
OLD_PANEL_CONFIG="67a91833db62e2481ac0135a30956d93b88852e45e51e8e4054b2b1c11edddfd"
ANCHORS={
    SUP/"d650-publication-receipt.json":"73a5ec80cf7fbc115b889c42237abbe5d0934f368cb728fc1c1ddba38423e781",
    SUP/"d650-before-release.json":"a49e4004358759a317c1fb00e4e803f1ba210be8f5f8bb8019e095f9fbcca370",
    BASE/"d651-panel-publication-receipt.json":"7a2f670226b8b0e50e21a0f6e85c4a36be2fd1d6b1f81b760249765c0034434b",
    BASE/"d651-panel-selection-intent.json":"b1142430419582a0c8989cd1a1a7374d7738cbc8fbe0f05e856727afb657f5a9",
}
MOTOR_BLOBS={
    "crypto_intelligence_agent/bybit_ws_supervisor.py":"11d472609b3905a5748c4d333f03f7cc4cc87632",
    "crypto_intelligence_agent/j2_j4_dual_public_supervisor_d450.py":"5c9a726dab26c7a69c9347d704a7801e793463bf",
    "crypto_intelligence_agent/j2_j4_public_paper_cycle_d449.py":"2564f11ad6d80abd0de9b7002919b2617a4cc782",
    "crypto_intelligence_agent/j2_j4_resident_paper_operator_d453.py":"516b9ccf0e667e9c2c5ee2460195479c01720a51",
}
PANEL_BLOBS={"web/app/profile-lab.js":"081d5ca65c038deca91288a7033c3a38d3242312"}
INTENT=SUP/"d655-completion-intent.json"
RECEIPT=SUP/"d655-completion-receipt.json"
BACKUP_RECEIPT=SUP/"d655-first-recovery-receipt.json"
SERVICE="cia-paper-recovery-d655.service"
TIMER="cia-paper-recovery-d655.timer"
PREFIX=("authorization_sha256","prefix_sha256","prefix_cohorts","prefix_positions","prefix_gets")
HEX64=re.compile(r"[a-f0-9]{64}\Z")


class Stop(RuntimeError):
    pass


def require(ok,reason):
    if not ok:raise Stop(reason)


def exists(path):
    return path.exists() or path.is_symlink()


def gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0 and sys.stdin.isatty()
            and sys.stdout.isatty() and socket.gethostname()=="srv1319424",
            "local_admin_visual_gate_required")


def load_helper():
    raw=subprocess.run(("/usr/bin/curl","--fail","--silent","--show-error","--location",
        "--proto","=https","--proto-redir","=https","--max-time","90","--max-filesize","100000",
        REMOTE+PACKAGE+"/"+HELPER),capture_output=True,check=True,timeout=95).stdout
    require(0<len(raw)<=100000 and sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
            ==HELPER_BLOB,"predecessor_helper_pin")
    ns={"__name__":"pinned_d650_release","__file__":"pinned_d650.py"}
    exec(compile(raw,"pinned_d650.py","exec"),ns)
    return SimpleNamespace(**ns)


def replace_work(raw,old,new):
    a=("WorkingDirectory="+str(old)+"\n").encode()
    require(raw.count(a)==1 and raw.count(str(old).encode())==1,"work_directory_template")
    return raw.replace(a,("WorkingDirectory="+str(new)+"\n").encode())


def exact_delta(before,after,expected):
    changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    require(changed==set(expected) and before.keys()==after.keys()
            and all(before[k][0]=="100644" and after[k]==("100644",v)
                    for k,v in expected.items()),"isolated_runtime_delta")
    return changed


def phase(flags):
    """Only monotonic phases emitted by this installer are recoverable."""
    require(flags in ((False,False,False),(True,False,False),(True,True,False),
                      (True,True,True)),"unknown_selection_phase")
    return sum(flags)



RECOVERY_STATE=Path("/var/lib/cia-paper-recovery-d655")
POINT=re.compile(r"recovery-[0-9]{8}T[0-9]{6}Z-[a-z0-9_]{8}\Z")
HEX32=re.compile(r"[a-f0-9]{32}\Z")
MAX_RECOVERY_BYTES=128*1024*1024
MAX_RECOVERY_FILES=24576
MAX_MANIFEST=8*1024*1024
FLAGS_TRUE=("reports_equal","held_routes_reloaded","control_equal",
            "source_consistency_rechecked","activation_evidence_only")
FLAGS_FALSE=("production_restore_tested","offsite_backup","orders_sent")
COUNTS=("position_count","closed","held","funding_resolved","funding_plan_count",
        "intent_count","unresolved_open_recovery")
PROOF_KEYS=("boot_id","invocation_id","exit_monotonic","snapshot","manifest_sha256","files","bytes")


def number(value,lower=0,upper=2**63-1):
    return type(value) is int and lower<=value<=upper


def validate_summary(report):
    require(type(report) is dict and report.get("status")=="d655_recovery_point_saved"
            and type(report.get("snapshot")) is str and POINT.fullmatch(report["snapshot"])
            and type(report.get("manifest_sha256")) is str and HEX64.fullmatch(report["manifest_sha256"])
            and number(report.get("files"),1,MAX_RECOVERY_FILES)
            and number(report.get("bytes"),1,MAX_RECOVERY_BYTES)
            and all(report.get(k) is True for k in FLAGS_TRUE)
            and all(report.get(k) is False for k in FLAGS_FALSE)
            and type(report.get("market_gets")) is int and report["market_gets"]==0
            and all(number(report.get(k)) for k in COUNTS)
            and report["position_count"]==report["closed"]+report["held"]
            and report["funding_resolved"]<=report["closed"]
            and report["unresolved_open_recovery"]==0,"backup_summary_invalid")


def completed_recovery(raw,*,since_us,uid):
    """Match the owner report to PID1 start and successful completion of
    the SAME invocation, after this intent, not volatile unit properties.
    """
    require(len(raw)<=2*1024*1024,"recovery_journal_too_large")
    groups={}
    for line in raw.splitlines():
        row=json.loads(line)
        if not isinstance(row,dict):continue
        boot=row.get("_BOOT_ID","")
        realtime=row.get("__REALTIME_TIMESTAMP","")
        mono=row.get("__MONOTONIC_TIMESTAMP","")
        if not all(type(v) is str for v in (boot,realtime,mono)) or not HEX32.fullmatch(boot):
            continue
        if not realtime.isdecimal() or not mono.isdecimal() or int(realtime)<since_us:
            continue
        manager=(row.get("_PID")=="1" and row.get("_UID")=="0"
                 and row.get("_SYSTEMD_UNIT")=="init.scope" and row.get("UNIT")==SERVICE)
        owner=(row.get("_UID")==str(uid) and row.get("_SYSTEMD_UNIT")==SERVICE)
        if not (manager or owner):continue
        invocation=row.get("INVOCATION_ID" if manager else "_SYSTEMD_INVOCATION_ID","")
        if type(invocation) is not str or not HEX32.fullmatch(invocation):continue
        group=groups.setdefault((boot,invocation),{"start":[],"report":[],"finish":[]})
        timestamp=int(mono)
        if manager and row.get("JOB_TYPE")=="start":
            if row.get("MESSAGE_ID")=="7d4958e842da4a758f6c1cdc7b36dcc5":
                group["start"].append(timestamp)
            elif row.get("MESSAGE_ID")=="39f53479d3a045ac8e11786248231fbf" and row.get("JOB_RESULT")=="done":
                group["finish"].append(timestamp)
        if owner and type(row.get("MESSAGE")) is str:
            try:report=json.loads(row["MESSAGE"])
            except ValueError:continue
            if type(report) is dict and report.get("status")=="d655_recovery_point_saved":
                group["report"].append((timestamp,report))
    candidates=[]
    for (boot,invocation),group in groups.items():
        if not all(len(group[k])==1 for k in ("start","report","finish")):continue
        start=group["start"][0];finished=group["finish"][0]
        observed,report=group["report"][0]
        if not 0<start<=observed<=finished<=start+180_000_000:continue
        validate_summary(report)
        proof={"boot_id":boot,"invocation_id":invocation,"exit_monotonic":finished,
                **{k:report[k] for k in ("snapshot","manifest_sha256","files","bytes")}}
        candidates.append((finished,proof,report))
    if not candidates:return None
    _,proof,report=max(candidates,key=lambda x:x[0])
    return proof,report


def validate_proof(proof):
    require(type(proof) is dict and set(proof)==set(PROOF_KEYS)
            and all(type(proof.get(k)) is str and HEX32.fullmatch(proof[k])
                    for k in ("boot_id","invocation_id"))
            and number(proof.get("exit_monotonic"),1)
            and type(proof.get("snapshot")) is str and POINT.fullmatch(proof["snapshot"])
            and type(proof.get("manifest_sha256")) is str and HEX64.fullmatch(proof["manifest_sha256"])
            and number(proof.get("files"),1,MAX_RECOVERY_FILES)
            and number(proof.get("bytes"),1,MAX_RECOVERY_BYTES),"backup_proof_invalid")


def verify_recovery_point(proof,profile,*,uid,destination=RECOVERY_STATE,report=None):
    """Independently hash the existing private snapshot, without restoring
    anything or following owner-controlled symlinks as root.
    """
    validate_proof(proof)
    def directory(parent,name):
        fd=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW|os.O_CLOEXEC,dir_fd=parent)
        try:
            s=os.fstat(fd)
            require(stat.S_ISDIR(s.st_mode) and s.st_uid==uid
                    and stat.S_IMODE(s.st_mode)==0o700,"backup_directory_unsafe")
            return fd
        except BaseException:
            os.close(fd);raise
    def read_file(parent,name,cap,*,size=None):
        fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC,dir_fd=parent)
        with os.fdopen(fd,"rb") as stream:
            s=os.fstat(stream.fileno())
            require(stat.S_ISREG(s.st_mode) and s.st_uid==uid
                    and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1
                    and 0<=s.st_size<=cap and (size is None or s.st_size==size),
                    "backup_file_unsafe")
            raw=stream.read(s.st_size+1);after=os.fstat(stream.fileno())
            require(len(raw)==s.st_size and
                    (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==
                    (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),
                    "backup_file_changed")
            return raw
    root=directory(None,destination)
    try:
        point=directory(root,proof["snapshot"])
        try:
            raw=read_file(point,"manifest.json",MAX_MANIFEST)
            require(sha256(raw).hexdigest()==proof["manifest_sha256"],"backup_manifest_digest")
            m=json.loads(raw)
            canonical=lambda v:json.dumps(v,sort_keys=True,separators=(",",":"),
                ensure_ascii=True,allow_nan=False).encode("ascii")
            require(type(m) is dict and canonical(m)==raw and m.get("schema")=="d655-paper-recovery-v1"
                    and m.get("motor_pin")==OLD_MOTOR_PIN and m.get("panel_pin")==OLD_PANEL_PIN
                    and all(m.get(k) is True for k in FLAGS_TRUE)
                    and all(m.get(k) is False for k in FLAGS_FALSE)
                    and all(number(m.get(k)) for k in COUNTS)
                    and m["position_count"]==m["closed"]+m["held"]
                    and m["funding_resolved"]<=m["closed"] and m["unresolved_open_recovery"]==0,
                    "backup_manifest_contract")
            files=m.get("files")
            require(type(files) is dict and len(files)==proof["files"]
                    and {"paper/paper-orders.sqlite","paper/paper-positions.sqlite",
                         "activation-evidence.json","strategy.json"}<=set(files),"backup_inventory_contract")
            if report is not None:
                validate_summary(report)
                require(all(report.get(k)==m[k] for k in (*COUNTS,*FLAGS_TRUE,*FLAGS_FALSE)),
                        "backup_report_manifest_mismatch")
            expected_dirs=set()
            total=len(raw)
            for name,meta in files.items():
                parts=name.split("/")
                require(all(p not in ("",".","..") for p in parts)
                        and len(parts)<=3 and (name in ("strategy.json","activation-evidence.json")
                        or len(parts)>=2 and parts[0] in ("paper","funding","funding-state"))
                        and type(meta) is dict and set(meta)=={"bytes","sha256"}
                        and number(meta["bytes"],0,MAX_RECOVERY_BYTES)
                        and type(meta["sha256"]) is str and HEX64.fullmatch(meta["sha256"]),
                        "backup_file_manifest_invalid")
                expected_dirs.update("/".join(parts[:i]) for i in range(1,len(parts)))
                total+=meta["bytes"]
                require(total<=MAX_RECOVERY_BYTES,"backup_size_limit")
            require(total==proof["bytes"] and files["strategy.json"]["sha256"]==profile,
                    "backup_size_or_profile_mismatch")
            actual=set();directories=set()
            def walk(fd,prefix=""):
                with os.scandir(fd) as entries:
                    for entry in entries:
                        rel=prefix+entry.name
                        if rel=="manifest.json":continue
                        if rel in expected_dirs:
                            child=directory(fd,entry.name)
                            try:
                                directories.add(rel);walk(child,rel+"/")
                            finally:os.close(child)
                        else:
                            require(rel in files,"backup_unexpected_file")
                            meta=files[rel]
                            data=read_file(fd,entry.name,meta["bytes"],size=meta["bytes"])
                            require(sha256(data).hexdigest()==meta["sha256"],"backup_file_digest")
                            actual.add(rel)
            walk(point)
            require(actual==set(files) and directories==expected_dirs
                    and read_file(point,"manifest.json",MAX_MANIFEST)==raw,"backup_inventory_changed")
            return {k:m[k] for k in COUNTS}
        finally:os.close(point)
    finally:os.close(root)


def contention(exc):
    reason=str(exc)
    if type(exc).__name__ in ("Stop","ReleaseStop") and reason in (
            "competing_service_active","competing_research_or_admin_active","hour_boundary_too_close"):
        return True
    return isinstance(exc,BlockingIOError) and any(
        frame.name=="existing_owner_lock" for frame in traceback.extract_tb(exc.__traceback__))


def error_reason(exc):
    reason=str(exc)
    return reason if type(exc).__name__ in ("Stop","ReleaseStop") and re.fullmatch(r"[a-z0-9_]{1,120}",reason) else type(exc).__name__


class Release:
    def __init__(self,d650,d651,panel):
        self.d650=d650;self.d651=d651;self.panel=panel;self.h=panel.h
        self.prior=d650.Release(d651,panel,OLD_MOTOR_PIN,OLD_MOTOR_TREE)
        self.old_marker=self.prior.marker()
        self.new_marker={**self.old_marker,"motor_commit":MOTOR_PIN}
        self.old_panel=panel.new_drop()
        self.new_panel=replace_work(self.old_panel,OLD_PANEL,PANEL)
        self.old_motor=self.prior.new_drop()
        self.new_motor=replace_work(self.old_motor,OLD_MOTOR,MOTOR)
        h=self.h
        self.files=((panel.drop,self.old_panel,self.new_panel),
                    (h.ACTIVATION,h.canonical(self.old_marker),h.canonical(self.new_marker)),
                    (h.M_DROP,self.old_motor,self.new_motor))

    def stage(self):
        h=self.h
        for path,sha,tree in ((MOTOR,MOTOR_PIN,MOTOR_TREE),(PANEL,PANEL_PIN,PANEL_TREE)):
            h.stage(path,sha,tree)
        if not exists(RECOVERY):
            RECOVERY.mkdir(mode=0o755);h.fsync_dir(RECOVERY.parent)
        h.root_path(RECOVERY,directory=True)
        h.stage(RECOVERY/"repo",PACKAGE,PACKAGE_TREE)

    def static(self):
        h=self.h;pr=self.prior;q=pr.q;d=pr.d644;s=pr.d643
        q.preserved()
        for repo in (d.OLD_SUP,d.OLD_MOTOR,d.OLD_PANEL,h.GUARD):
            h.pin(repo,d.OLD,d.OLD_TREE)
        h.pin(s.GUARD_STAGE,s.OLD,s.OLD_TREE)
        for path,pin in ((s.RECEIPT,d.OLD_RECEIPT_SHA),(s.BACKUP,d.OLD_BACKUP_SHA),
                         (s.PANEL_RECEIPT,d.OLD_PANEL_RECEIPT_SHA),*ANCHORS.items()):
            require(h.sha(h.root_bytes(path))==pin,"historical_receipt_changed")
        require(h.root_bytes(s.RECEIPT)==q.receipt(q.backup_prefix())
                and h.root_bytes(s.PANEL_RECEIPT)==q.panel_receipt()
                and h.root_bytes(h.MANIFEST)==q.manifest(d.OLD_SUP,d.OLD,d.OLD_TREE),
                "shared_selection_changed")
        q.verify_selector()
        for old,oldsha,oldtree,new,sha,tree,blobs in (
            (OLD_MOTOR,OLD_MOTOR_PIN,OLD_MOTOR_TREE,MOTOR,MOTOR_PIN,MOTOR_TREE,MOTOR_BLOBS),
            (OLD_PANEL,OLD_PANEL_PIN,OLD_PANEL_TREE,PANEL,PANEL_PIN,PANEL_TREE,PANEL_BLOBS)):
            h.pin(old,oldsha,oldtree);h.pin(new,sha,tree);h.verify_tree_as_owner(new,sha,tree)
            exact_delta(*[self.d650.tree_map(h.cmd(h.GIT,"-C",p,"ls-tree","-r","-z","HEAD"))
                         for p in (old,new)],blobs)
        h.pin(RECOVERY/"repo",PACKAGE,PACKAGE_TREE)
        h.verify_tree_as_owner(RECOVERY/"repo",PACKAGE,PACKAGE_TREE)

    def phase(self):
        flags=[]
        for path,old,new in self.files:
            actual=self.h.root_bytes(path)
            require(actual in (old,new),"unexpected_selection_file")
            flags.append(actual==new)
        return phase(tuple(flags))

    def unit(self,panel,selected,*,loaded=True):
        h=self.h
        if panel:
            u=h.PANEL;old,new=self.old_panel,self.new_panel
            pin=OLD_PANEL_CONFIG;work=PANEL if selected else OLD_PANEL
            args=self.panel.base.args(True)
            memory="201326592"
        else:
            u=h.MOTOR;old,new=self.old_motor,self.new_motor
            pin=OLD_MOTOR_CONFIG;work=MOTOR if selected else OLD_MOTOR
            args=h.OLD_ARGS+h.FLAGS+(self.d650.FLAG,)
            memory="671088640"
        want=new if selected else old
        raw=h.cmd(h.CTL,"cat",u)
        require(raw.count(want)==1 and h.sha(raw.replace(want,old))==pin,
                "unit_configuration_changed")
        if loaded:
            require(h.show(u,"WorkingDirectory")==str(work)
                    and h.unit_args(h.show(u,"ExecStart"))==args
                    and h.show(u,"User")==h.OWNER and h.show(u,"Group")==h.OWNER
                    and h.show(u,"MemoryMax")==memory and h.show(u,"NoNewPrivileges")=="yes"
                    and h.show(u,"NeedDaemonReload")=="no","loaded_unit_changed")
        return work,args

    def panel_runtime(self,selected):
        h=self.h;work,args=self.unit(True,selected)
        pid=h.show(h.PANEL,"MainPID")
        require(h.show(h.PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0,
                "panel_inactive")
        p=Path("/proc")/pid
        require(p.joinpath("cwd").resolve(strict=True)==work
                and p.joinpath("cmdline").read_bytes()==h.expected_argv(args),"panel_runtime_changed")
        self.panel.p.PanelRelease(h).listener()
        require(h.show(h.PANEL,"MainPID")==pid,"panel_transition")

    def wait_panel(self,selected):
        deadline=time.monotonic()+25
        while True:
            try:self.panel_runtime(selected);return
            except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=deadline:raise Stop("panel_not_ready")
                time.sleep(.5)

    def ensure_panel(self,selected):
        h=self.h;self.unit(True,selected,loaded=False)
        if h.show(h.PANEL,"NeedDaemonReload")=="yes":h.cmd(h.CTL,"daemon-reload",timeout=45)
        try:self.panel_runtime(selected)
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            h.cmd(h.CTL,"start",h.PANEL,timeout=30);self.wait_panel(selected)

    def snapshot(self,prefix,selected):
        self.panel_runtime(selected)
        h=self.h;p=self.panel.p;d=p.snapshot_panel(modern=True)
        control=self.panel.base.owner_control()
        require(self.panel.d646.control_report(p.readonly(p.data("/api/paper-entry-control")),
                enabled=True)==control,"entry_control_readback")
        require(p.data("/api/paper-entry-control",403,host="untrusted.invalid").get("status")
                =="loopback_only","control_host_validation")
        work=PANEL if selected else OLD_PANEL
        for route,name in (("/","profile-lab.html"),("/profile-lab.js","profile-lab.js"),
                           ("/annual-results.js","annual-results.js")):
            require(p.get(route)==h.root_bytes(work/"web/app"/name),"panel_asset_mismatch")
        trades=p.readonly(p.data("/api/paper-trades"))
        self.d651.check_trades(trades,d["finance"],d["positions"])
        session=p.readonly(p.data("/api/paper-session?limit=10"))
        require(trades["history_revision"]==session["history_revision"]
                and trades["positions"]==session["position_count"],"history_changed_during_readback")
        require(p.data("/api/paper-trades",403,host="untrusted.invalid").get("status")
                =="loopback_only","trade_host_validation")
        return {"profile":d["profile"],"archive":h.sha(h.canonical(d["archive"])),
                "annual":h.sha(h.canonical(d["annual"])),"positions":d["positions"],
                "intents":d["intents"],"finance":self.panel.d646.finance_counts(d["finance"],prefix),
                "control":control}

    def proof(self,prefix=None):
        h=self.h
        args=() if prefix is None else ("--verify","--prefix-cohorts",str(prefix["prefix_cohorts"]))
        d=json.loads(h.owner(h.VENV,"-B","-m","scripts.preflight_completion_d655",
                        "--target-commit",MOTOR_PIN,*args,cwd=RECOVERY/"repo",timeout=100))
        require(d["status"]=="d655_motor_repin_preflight" and d["old_marker"]==self.old_marker
                and d["marker"]==self.new_marker and d["read_only"] is True
                and d["state_file_unchanged"] is True and d["public_gets"]==0
                and d["orders_sent"] is False and type(d["runtime_verified"]) is bool
                and HEX64.fullmatch(d["profile_sha256"]),"owner_preflight_invalid")
        actual={k:d[k] for k in PREFIX}
        self.prior.validate_prefix(actual)
        if prefix is None:
            require(d["runtime_verified"] is True
                    and h.selection_eligible(d["motor_compatibility"],compatible_held=True),
                    "motor_not_eligible")
        else:require(actual==prefix,"funding_prefix_changed")
        return d,actual

    def record(self,prefix,profile,before):
        h=self.h
        return {"schema":"d655-completion-intent-v1","package":PACKAGE,"package_tree":PACKAGE_TREE,
            "motor":MOTOR_PIN,"motor_tree":MOTOR_TREE,"panel":PANEL_PIN,"panel_tree":PANEL_TREE,
            "prefix":prefix,"profile_sha256":profile,"before":before,
            "files":[[str(p),h.sha(a),h.sha(b)] for p,a,b in self.files],
            "orders_sent":False,"motor_restart_requested":False}

    def read_intent(self):
        h=self.h;raw=h.root_bytes(INTENT);d=json.loads(raw)
        require(type(d) is dict and raw==h.canonical(self.record(d["prefix"],d["profile_sha256"],d["before"])),
                "intent_conflict")
        self.prior.validate_prefix(d["prefix"])
        require(HEX64.fullmatch(d["profile_sha256"]) and d["before"]["profile"]==d["profile_sha256"],
                "intent_profile")
        return d

    def units(self):
        h=self.h
        for name in (SERVICE,TIMER):
            dst=h.SYSTEM/name;raw=h.root_bytes(RECOVERY/"repo/deploy/vps"/name)
            if exists(dst):require(h.root_bytes(dst)==raw,"recovery_unit_conflict")
            else:h.atomic_file(dst,raw)
        h.cmd("/usr/bin/systemd-analyze","verify",h.SYSTEM/SERVICE,h.SYSTEM/TIMER,timeout=45)
        h.cmd(h.CTL,"daemon-reload",timeout=45)
        require(h.show(SERVICE,"User")==h.OWNER and h.show(SERVICE,"PrivateNetwork")=="yes"
                and h.show(SERVICE,"ProtectHome")=="read-only"
                and h.show(SERVICE,"ProtectSystem")=="strict"
                and h.show(SERVICE,"WorkingDirectory")==str(RECOVERY/"repo"),"backup_sandbox_contract")

    def verify_backup(self,proof,record,report=None):
        import pwd
        counts=verify_recovery_point(proof,record["profile_sha256"],
                    uid=pwd.getpwnam(self.h.OWNER).pw_uid,report=report)
        before=record["before"]
        require(counts["position_count"]>=before["positions"]
                and counts["intent_count"]>=before["intents"]
                and counts["funding_resolved"]>=before["finance"]["resolved"],
                "backup_inventory_before_intent")
        return counts

    def backup_evidence(self):
        import pwd
        h=self.h
        record=self.read_intent()
        since=INTENT.lstat().st_mtime_ns//1000
        raw=h.cmd("/usr/bin/journalctl","-b","-u",SERVICE,"--since","@"+str(since//1000000),
                  "--no-pager","-n","512","-o","json",timeout=25)
        found=completed_recovery(raw,since_us=since,uid=pwd.getpwnam(h.OWNER).pw_uid)
        if found is None:return None
        proof,report=found
        self.verify_backup(proof,record,report)
        return proof

    def first_backup(self):
        h=self.h;record=self.read_intent()
        intent_digest=h.sha(h.canonical(record))
        if exists(BACKUP_RECEIPT):
            raw=h.root_bytes(BACKUP_RECEIPT);d=json.loads(raw)
            require(raw==h.canonical(d) and d=={"schema":"d655-first-recovery-v2",
                    "package":PACKAGE,"result":"success","intent_sha256":intent_digest,
                    "proof":d["proof"]},"backup_receipt_conflict")
            self.verify_backup(d["proof"],record)
            return
        require(self.phase()==0,"backup_missing_before_selection")
        proof=self.backup_evidence()
        if proof is None:
            h.j1_ready()
            h.cmd(h.CTL,"start",SERVICE,timeout=135)
            proof=self.backup_evidence()
            require(proof is not None,"first_recovery_not_verified")
        h.atomic_file(BACKUP_RECEIPT,h.canonical({"schema":"d655-first-recovery-v2",
                    "package":PACKAGE,"result":"success","intent_sha256":intent_digest,
                    "proof":proof}))
        print("D655_FIRST_RECOVERY=VERIFIED",flush=True)

    def select_panel(self,record):
        h=self.h;prefix=record["prefix"]
        self.ensure_panel(False);self.panel.p.idle_research()
        self.panel.compatible(record["before"],self.snapshot(prefix,False))
        h.j1_ready()
        try:
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            require(self.phase()==0,"panel_selection_conflict")
            h.atomic_file(self.panel.drop,self.new_panel,replace=True)
            h.cmd(h.CTL,"daemon-reload",timeout=45)
            self.ensure_panel(True)
            self.panel.compatible(record["before"],self.snapshot(prefix,True))
        except BaseException:
            # No motor boundary yet. Restore only exact known panel override.
            require(self.phase() in (0,1),"panel_rollback_boundary")
            if self.phase()==1:
                h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
                h.atomic_file(self.panel.drop,self.old_panel,replace=True)
            h.cmd(h.CTL,"daemon-reload",timeout=45);self.ensure_panel(False)
            raise

    def select_motor(self,record):
        h=self.h;prefix=record["prefix"]
        self.unit(False,False);self.ensure_panel(True)
        if self.phase()==2:
            # Interrupted after marker, before motor drop. Exact old loaded
            # unit and old live process are required before reverting marker.
            before=h.motor_identity()
            require(before[2]==OLD_MOTOR,"ambiguous_marker_recovery")
            h.atomic_file(h.ACTIVATION,h.canonical(self.old_marker),replace=True)
        require(self.phase()==1,"motor_selection_conflict")
        h.j1_ready();before=h.motor_identity()
        require(before[2]==OLD_MOTOR and before[3]==h.expected_argv(
                h.OLD_ARGS+h.FLAGS+(self.d650.FLAG,)),"predecessor_runtime")
        fresh,current=self.proof()
        # Existing prefix may have grown since intent; preserve original
        # prefix via a fresh check after repin, never replace the intent.
        require(fresh["profile_sha256"]==record["profile_sha256"]
                and all(current[k]>=prefix[k] for k in PREFIX[2:])
                and current["authorization_sha256"]==prefix["authorization_sha256"],
                "preselection_prefix_or_profile_changed")
        self.panel.compatible(record["before"],self.snapshot(prefix,True))
        h.j1_ready();require(h.motor_identity()==before,"natural_rollover")
        h.atomic_file(h.ACTIVATION,h.canonical(self.new_marker),replace=True)
        try:
            require(self.phase()==2,"motor_marker_conflict")
            h.atomic_file(h.M_DROP,self.new_motor,replace=True)
        except BaseException:
            if self.phase()==2 and h.motor_identity()==before:
                h.atomic_file(h.ACTIVATION,h.canonical(self.old_marker),replace=True)
            raise
        # Never roll back after the motor drop. Funding remains fenced until
        # the exact new process is observed by the existing interlock.
        h.cmd(h.CTL,"daemon-reload",timeout=45)

    def finish(self,record):
        h=self.h;require(self.phase()==3,"not_selected")
        if h.show(h.MOTOR,"NeedDaemonReload")=="yes":h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.unit(False,True);self.ensure_panel(True)
        out,_=self.proof(record["prefix"])
        after=self.snapshot(record["prefix"],True)
        self.panel.compatible(record["before"],after)
        require(out["profile_sha256"]==after["profile"]==record["profile_sha256"],
                "profile_changed")
        require(exists(BACKUP_RECEIPT),"backup_receipt_missing")
        self.units()
        h.cmd(h.CTL,"enable","--now",TIMER,timeout=45)
        require(h.show(TIMER,"ActiveState")=="active" and h.show(TIMER,"UnitFileState")=="enabled",
                "backup_timer_not_enabled")
        receipt=h.canonical({"schema":"d655-completion-v1","intent_sha256":h.sha(h.canonical(record)),
             "first_recovery_sha256":h.sha(h.root_bytes(BACKUP_RECEIPT)),
             "motor":MOTOR_PIN,"panel":PANEL_PIN,"package":PACKAGE,
             "timer_enabled":True,"motor_restart_requested":False,"funding_reset":False,
             "profile_modified":False,"orders_sent":False})
        if exists(RECEIPT):require(h.root_bytes(RECEIPT)==receipt,"receipt_conflict")
        else:h.atomic_file(RECEIPT,receipt)
        print("D655_SELECTION=PASS")
        print("D655_MOTOR_RUNTIME_VERIFIED="+("YES" if out["runtime_verified"] else "PENDING_NATURAL_ROLLOVER"))
        print("D655_BACKUP_TIMER=ACTIVE")
        print("D655_ORDERS_SENT=NO")

    def publish(self):
        h=self.h
        self.static()
        with h.existing_owner_lock(h.HOME/"d539-history.lock"),h.existing_owner_lock(self.prior.d641.PROFILE_LOCK):
            n=self.phase()
            self.unit(True,n>=1,loaded=False);self.unit(False,n==3,loaded=False)
            if exists(INTENT):record=self.read_intent()
            else:
                require(n==0 and not exists(RECEIPT) and not exists(BACKUP_RECEIPT),
                        "selection_without_intent")
                h.j1_ready();self.panel_runtime(False);self.unit(False,False)
                d,prefix=self.proof()
                before=self.snapshot(prefix,False)
                require(before["profile"]==d["profile_sha256"],"profile_changed")
                record=self.record(prefix,d["profile_sha256"],before)
                h.atomic_file(INTENT,h.canonical(record))
            self.units();self.first_backup()
            if self.phase()==0:self.select_panel(record)
            if self.phase() in (1,2):self.select_motor(record)
            self.finish(record)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-completion-paper",action="store_true",required=True)
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("package",choices=(PACKAGE,))
    p.add_argument("tree",choices=(PACKAGE_TREE,))
    p.parse_args(argv)
    try:
        gate();os.umask(0o022)
        d650=load_helper();d651,panel=d650.load_previous()
        release=Release(d650,d651,panel);h=release.h
        lock=release.prior.d641.LOCK
        deadline=time.monotonic()+900
        while True:
            try:
                os.mkdir(lock,0o700)
                try:release.stage();release.publish()
                finally:os.rmdir(lock)
                break
            except (OSError,ValueError,KeyError,TypeError,RuntimeError,ArithmeticError,subprocess.SubprocessError) as exc:
                if not contention(exc) or time.monotonic()>=deadline:raise
                print("D655_RESOURCE_BUSY="+error_reason(exc)+"; retrying",flush=True)
                time.sleep(10)
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,ArithmeticError,subprocess.SubprocessError) as e:
        print("D655_STOP="+error_reason(e),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
