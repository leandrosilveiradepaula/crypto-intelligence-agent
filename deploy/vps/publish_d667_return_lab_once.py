#!/usr/bin/python3
"""D667: select only the return-research panel, worker and compatible backup.

The live PAPER motor, activation, profile and ledgers are never written.
Selection requires the same local root/TTY visual gate as D663. Existing
authorized work must be complete; no research request is created here.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
from types import SimpleNamespace

HELPER_COMMIT="dd47a192d37647afff124f4d6defed36ff6fed28"
HELPER_BLOB="b9b456afaeeaa9d560bab0e68de786f9edaf9536"
MOTOR_PIN="d25541494c0102064bb119f3be7a71fb2043c454"
PANEL_PIN="50d6e0166aebc632c1487b68318b8e1e579c27d6"
PANEL_TREE="f828d2793711f1c9cd7f688ad5760e5d1d23dd97"
WORKER_PIN="79b7aa90770fa54523db95d93a7fdd84a10cf3e8"
WORKER_TREE="1df33cfe2b0a48e4fb2f407604c1a952bbadfc05"
BACKUP_PIN="4f62c4da3176b3d90defcfd8f3b14bedf30e06aa"
BACKUP_TREE="4175ebe492daf0a47fb7aaf5d83d9c8f4b0d6e27"
BASE=Path("/opt/cia-paper-product")
PANEL=BASE/"d667-panel-repo"
WORKER=Path("/opt/cia-cross-benchmark/d667-repo")
BACKUP=Path("/opt/cia-paper-recovery-d655/d667-repo")
INTENT=BASE/"d667-lab-selection-intent.json"
RECEIPT=BASE/"d667-lab-selection-receipt.json"
PROFILE=Path("/home/cia-probe/agent/d487-profile-20261123/strategy.json")
QUEUE=PROFILE.parent/"cross-benchmarks-d660"
ACCEPT=Path("/opt/cia-cross-benchmark/activated")
SERVICE="cia-cross-benchmark-d661.service"
TIMER="cia-cross-benchmark-d661.timer"
CORE={
 "crypto_intelligence_agent/j3_cross_margin_d660.py":"63b023997f0e4540105ae302ee8a11f3ddcd0b48",
 "crypto_intelligence_agent/j3_cross_benchmark_config_d660.py":"175598897148328d984c37c7e6e9a6a9cc65e329",
 "crypto_intelligence_agent/j3_cross_benchmark_queue_d660.py":"4bb049631fd85a549645062fea6f68ad4e64ee20",
 "crypto_intelligence_agent/j3_cross_followup_projection_d663.py":"9846ae281c167c90cfc917557e73539acf4a0638"}
PANEL_BLOBS={**CORE,"web/app/profile-lab.html":"51c8c05f0294bffc5b1e4f306a77443beb7f89d0",
 "web/app/profile-lab.js":"24708de81baa280f28141f90011c4e824dbd0048"}
BACKUP_BLOBS={"scripts/create_paper_recovery_d655.py":"e5c8587d7a9c4159731128d2f9a480145d587210"}
PINS=((PANEL,PANEL_PIN,PANEL_TREE),(WORKER,WORKER_PIN,WORKER_TREE),(BACKUP,BACKUP_PIN,BACKUP_TREE))
D663_INTENT_SHA="e2bd1f6cb5c2a6eaf77a83282330112dd7ea9e28740dd7b6ba329073d4c4f723"
D663_RECEIPT_SHA="801bfa0bfcdb3137adb5ec8d29460e55675351342e8f47440a2a806a8b6f85ce"
D663_ACCEPT_SHA="7db55e9d721b8abda12d611408021e9f06d3267711bc1affae343d94a4c9f5ca"
OLD_UNIT_SHA={
 "panel":"a99d925ab68693ee6c42ab10691c2495844efa3a18357df355e3ebe42fc4729a",
 "worker":"bdbf69961fb5bde7d58017b8fddb355c68e095841110dc5e925a3fd1d99a711e",
 "backup":"59535519a1b4246de8be9b9a4071a278fb81e45f23d1d7a092dd2bea3995ca0b"}
HISTORICAL={"d660-70cbfa7a8482746c61bdd754b4c3e80f":24,
 "d660-54cbdaacbc0879a65bf3d533545215cc":6,"d660-d21a0d59c3f33144c1898cdec0357113":6,
 "d660-8f132040f39d736f2c9eb1ab1ef7592a":6,"d660-dc48c911bdb7ba71a96dc7ff7bc40fe0":24,
 "d660-62b3226cc2a0b51068212209f02c6efa":6,"d660-41e545999186cb5cfab686a734bea41c":6,
 "d660-e168b0929d5490a8b10405eb6bbfb48b":6}

class Stop(RuntimeError):pass

def require(ok,reason):
    if not ok:raise Stop(reason)

def present(p):return p.exists() or p.is_symlink()

def sha(raw):return sha256(raw).hexdigest()

def gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0
        and sys.stdin.isatty() and sys.stdout.isatty()
        and socket.gethostname()=="srv1319424","local_admin_visual_gate_required")

def load_previous():
    url="https://raw.githubusercontent.com/leandrosilveiradepaula/crypto-intelligence-agent/"+HELPER_COMMIT+"/deploy/vps/publish_d663_cross_continuity_once.py"
    raw=subprocess.run(("/usr/bin/curl","--fail","--silent","--show-error","--location",
        "--proto","=https","--proto-redir","=https","--max-time","90","--max-filesize","100000",url),
        capture_output=True,check=True,timeout=95).stdout
    require(0<len(raw)<=100000 and sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,"pinned_d663_helper")
    ns={"__name__":"pinned_d663","__file__":"pinned_d663.py"}
    exec(compile(raw,"pinned_d663.py","exec"),ns)
    p=SimpleNamespace(**ns)
    return p,p.Release(*p.load_previous())

def replace_work(raw,old,new):
    a=b"WorkingDirectory="+str(old).encode()+b"\n"
    b=b"WorkingDirectory="+str(new).encode()+b"\n"
    require(raw.count(a)==1 and b not in raw,"working_directory_anchor")
    return raw.replace(a,b)

def validate_queue(rows):
    require(type(rows) is list and len({r["id"] for r in rows})==len(rows),"queue_identity")
    by={r["id"]:r for r in rows}
    require(all(k in by and by[k]["completed"]==by[k]["expected"]==n
                and by[k]["status"]=="finished_scenarios" for k,n in HISTORICAL.items()),"historical_results_missing")
    require(all(not r["followup_pending"] and (r["status"]=="finished_scenarios"
                or (not r["requested"] and r["status"]=="saved_not_executed"))
                for r in rows),"unfinished_authorized_research")

class Release:
    def __init__(self,p,old):
        self.p=p;self.old=old;self.h=old.h;h=self.h
        self.drop=old.old.panel.drop
        self.worker=h.SYSTEM/SERVICE
        self.backup=old.service
        old_accept=h.canonical({"schema":"d663-explicit-functional-acceptance-v1",
            "publication_sha256":D663_RECEIPT_SHA,"worker":p.WORKER_PIN,
            "orders_sent":False,"market_work_requested":False})
        require(sha(old_accept)==D663_ACCEPT_SHA,"predecessor_acceptance_bytes")
        self.old_accept=old_accept
        before=(old.enabled_panel,old.worker_new,old.new_service)
        require([sha(x) for x in before]==[OLD_UNIT_SHA[k] for k in ("panel","worker","backup")],
                "predecessor_unit_anchors")
        self.files=(
            (self.backup,before[2],replace_work(before[2],p.BACKUP,BACKUP)),
            (self.worker,before[1],replace_work(before[1],p.WORKER_REPO,WORKER)),
            (self.drop,before[0],replace_work(before[0],p.PANEL,PANEL)))

    def anchors(self):
        h=self.h;p=self.p
        require(sha(h.root_bytes(p.INTENT))==D663_INTENT_SHA
            and sha(h.root_bytes(p.RECEIPT))==D663_RECEIPT_SHA,"predecessor_receipt_changed")
        require(h.root_bytes(h.ACTIVATION)==h.canonical(self.old.new_marker)
            and h.root_bytes(h.M_DROP)==self.old.new_motor,"motor_selection_changed")
        require(sha(h.root_bytes(h.SYSTEM/TIMER))=="5a58c6cbb00a3afb99bf88074af686bcbfccb501d5fc2e0a9ea17b81fe81ab63"
            and sha(h.root_bytes(self.old.timer))=="114135c9658da191eacf01f97ea855a57a2ca71413aeb276cc396ff96434e567","timer_bytes_changed")
        for unit,path in ((SERVICE,self.worker),(TIMER,h.SYSTEM/TIMER),
                         (self.old.m.SERVICE,self.backup),(self.old.m.TIMER,self.old.timer)):
            require(h.show(unit,"FragmentPath")==str(path) and not h.show(unit,"DropInPaths"),"unit_override_changed")
        self.old.motor_config(True)

    def stage(self):
        h=self.h;p=self.p
        for path,pin,tree in PINS:h.stage(path,pin,tree)
        for prior,new,pin,tree,blobs in (
            (p.PANEL,PANEL,PANEL_PIN,PANEL_TREE,PANEL_BLOBS),
            (p.WORKER_REPO,WORKER,WORKER_PIN,WORKER_TREE,CORE),
            (p.BACKUP,BACKUP,BACKUP_PIN,BACKUP_TREE,BACKUP_BLOBS)):
            h.pin(new,pin,tree);h.verify_tree_as_owner(new,pin,tree)
            maps=[self.old.old.d650.tree_map(h.cmd(h.GIT,"-C",path,"ls-tree","-r","-z","HEAD")) for path in (prior,new)]
            p.exact_delta(*maps,blobs)

    def queue(self,repo):
        h=self.h
        code="""import json
from pathlib import Path
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue
from scripts.run_j3_annual_lifecycle_d658 import digest
q=CrossBenchmarkQueue(Path(%r))
rows=[]
listing=q.list()
for d in listing["drafts"]:
    x=q.status(d["id"])
    rows.append({"id":d["id"],"completed":x["completed"],"expected":x["expected"],
      "requested":x["run_request_sha256"] is not None,"status":x["status"],
      "followup_pending":sum(v["followup_control"]["request"] is not None for v in x["rows"]),
      "digest":digest(x)})
print(json.dumps({"listing_sha256":digest(listing),"rows":rows}))
""" % str(PROFILE)
        result=json.loads(h.owner(h.VENV,"-B","-c",code,cwd=repo,timeout=65))
        validate_queue(result["rows"])
        return result

    def record(self,profile,queue_digest):
        return {"schema":"d667-return-lab-intent-v1","pins":[[str(p),c,t] for p,c,t in PINS],
            "motor":MOTOR_PIN,"profile_sha256":profile,"queue_sha256":queue_digest,
            "files":[[str(p),sha(a),sha(b)] for p,a,b in self.files],
            "predecessor_receipt_sha256":D663_RECEIPT_SHA,"predecessor_acceptance_sha256":D663_ACCEPT_SHA,
            "orders_sent":False,"market_work_requested":False}

    def marker(self,record):
        return self.h.canonical({"schema":"d667-reviewed-lab-acceptance-v1",
            "intent_sha256":sha(self.h.canonical(record)),"worker":WORKER_PIN,
            "predecessor_acceptance_sha256":D663_ACCEPT_SHA,"orders_sent":False,"market_work_requested":False})

    def check_recognized(self,record):
        h=self.h
        require(all(h.root_bytes(p) in (a,b) for p,a,b in self.files),"unexpected_unit_bytes")
        require(h.root_bytes(ACCEPT) in (self.old_accept,self.marker(record)),"unexpected_acceptance_marker")

    def pause_timer(self):
        h=self.h
        require(h.show(TIMER,"UnitFileState")=="enabled","worker_timer_not_enabled")
        h.cmd(h.CTL,"stop",TIMER,timeout=30)
        require(h.show(TIMER,"ActiveState")=="inactive" and h.show(SERVICE,"ActiveState")=="inactive",
                "worker_not_idle")

    def start_timer(self):
        h=self.h
        h.cmd(h.CTL,"start",TIMER,timeout=30)
        require(h.show(TIMER,"ActiveState")=="active" and h.show(TIMER,"UnitFileState")=="enabled","worker_timer_not_restored")

    def panel_runtime(self,new):
        if not new:return self.old.panel_runtime(True)
        h=self.h;pid=h.show(h.PANEL,"MainPID")
        require(h.show(h.PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0
                and h.show(h.PANEL,"WorkingDirectory")==str(PANEL)
                and h.unit_args(h.show(h.PANEL,"ExecStart"))==self.old.panel_args(True)
                and h.show(h.PANEL,"MemoryMax")=="201326592" and h.show(h.PANEL,"NoNewPrivileges")=="yes"
                and h.show(h.PANEL,"User")==h.OWNER and h.show(h.PANEL,"Group")==h.OWNER
                and h.show(h.PANEL,"NeedDaemonReload")=="no","panel_loaded_contract")
        proc=Path("/proc")/pid
        require(proc.joinpath("cwd").resolve(strict=True)==PANEL
                and proc.joinpath("cmdline").read_bytes()==h.expected_argv(self.old.panel_args(True)),"panel_runtime")
        self.old.old.panel.p.PanelRelease(h).listener()
        require(h.show(h.PANEL,"MainPID")==pid,"panel_transition")

    def start_panel(self,new):
        h=self.h
        h.cmd(h.CTL,"start",h.PANEL,timeout=30)
        end=time.monotonic()+30
        while True:
            try:self.panel_runtime(new);return
            except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=end:raise
                time.sleep(.5)

    def snapshot(self,prefix):
        self.panel_runtime(True);h=self.h;panel=self.old.old.panel;p=panel.p
        d=p.snapshot_panel(modern=True);control=panel.base.owner_control()
        require(panel.d646.control_report(p.readonly(p.data("/api/paper-entry-control")),enabled=True)==control,"control_readback")
        for route,name in (("/","profile-lab.html"),("/profile-lab.js","profile-lab.js"),("/annual-results.js","annual-results.js")):
            require(p.get(route)==h.root_bytes(PANEL/"web/app"/name),"panel_asset_mismatch")
        trades=p.readonly(p.data("/api/paper-trades"))
        self.old.old.d651.check_trades(trades,d["finance"],d["positions"]);self.old.g.check_gross(trades)
        session=p.readonly(p.data("/api/paper-session?limit=10"))
        require(trades["history_revision"]==session["history_revision"] and trades["positions"]==session["position_count"],"history_transition")
        queue=p.readonly(p.data("/api/cross-benchmarks"))
        require(queue["schema"]=="d660-benchmark-request-v1" and queue["this_request_starts_market_work"] is False
                and type(queue["drafts"]) is list,"queue_readback")
        cross=p.readonly(p.data("/api/paper-cross-reference"))
        require(cross["reference_only"] is True and cross["orders_sent"] is False and cross["profile_modified"] is False,"cross_reference_readback")
        for route in ("/api/paper-trades","/api/paper-entry-control","/api/cross-benchmarks","/api/paper-cross-reference"):
            require(p.data(route,403,host="untrusted.invalid").get("status")=="loopback_only","host_validation")
        return {"profile":d["profile"],"archive":h.sha(h.canonical(d["archive"])),
                "annual":h.sha(h.canonical(d["annual"])),"positions":d["positions"],"intents":d["intents"],
                "finance":panel.d646.finance_counts(d["finance"],prefix),"control":control}

    def selected_contract(self):
        h=self.h
        require(all(h.root_bytes(p)==b for p,_,b in self.files),"selection_bytes")
        for unit,work,sandbox in (
            (SERVICE,WORKER,{"PrivateNetwork":"yes","ProtectHome":"read-only","ProtectSystem":"strict","MemoryMax":"1073741824"}),
            (self.old.m.SERVICE,BACKUP,{"PrivateNetwork":"yes","ProtectHome":"read-only","ProtectSystem":"strict","StateDirectory":"cia-paper-recovery-d655"})):
            require(h.show(unit,"WorkingDirectory")==str(work) and h.show(unit,"NeedDaemonReload")=="no"
                and h.show(unit,"User")==h.OWNER and h.show(unit,"Group")==h.OWNER and h.show(unit,"NoNewPrivileges")=="yes"
                and all(h.show(unit,k)==v for k,v in sandbox.items()),"loaded_service_contract")
        pair=json.loads(h.owner(h.VENV,"-B","-c",
            "import json;from scripts import create_paper_recovery_d655 as r;print(json.dumps(r.runtime_pair(r.sup.read_activation())))",
            cwd=BACKUP,timeout=35))
        require(pair==[MOTOR_PIN,PANEL_PIN],"backup_runtime_pair")
        require(h.show(self.old.m.TIMER,"ActiveState")=="active" and h.show(self.old.m.TIMER,"UnitFileState")=="enabled","backup_timer_changed")
        self.anchors()

    def restore(self,record):
        h=self.h
        require(not present(RECEIPT),"completed_selection_not_rollback_target")
        self.check_recognized(record)
        require(h.show(self.old.m.SERVICE,"ActiveState")=="inactive","backup_active_restore_deferred")
        self.pause_timer()
        h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
        for path,a,b in reversed(self.files):
            if h.root_bytes(path)==b:h.atomic_file(path,a,replace=True)
        if h.root_bytes(ACCEPT)!=self.old_accept:h.atomic_file(ACCEPT,self.old_accept,replace=True)
        h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.old.backup_config(True)
        self.start_panel(False)
        self.old.pair(MOTOR_PIN,self.p.PANEL_PIN)
        self.start_timer()
        self.anchors()
        require(all(h.root_bytes(p)==a for p,a,_ in self.files)
                and h.root_bytes(ACCEPT)==self.old_accept,"restore_bytes_mismatch")

    def publish(self):
        h=self.h;p=self.p
        require(not present(RECEIPT),"selection_already_completed")
        self.anchors();self.old.static();self.old.idle()
        record0=self.old.read_record();prefix=record0["prefix"]
        require(h.root_bytes(p.RECEIPT)==self.old.receipt(record0),"predecessor_receipt_invalid")
        require(all(h.root_bytes(path)==a for path,a,_ in self.files) and h.root_bytes(ACCEPT)==self.old_accept,"predecessor_units_changed")
        self.old.backup_config(True);self.old.panel_runtime(True);self.old.pair(MOTOR_PIN,p.PANEL_PIN)
        proof,_=self.old.proof(True,prefix);require(proof["runtime_verified"] is True,"motor_runtime_unverified")
        before=self.old.snapshot(prefix,True)
        q=self.queue(p.WORKER_REPO);require(self.queue(WORKER)==q,"queue_projection_changed")
        require(before["profile"]==proof["profile_sha256"],"profile_changed")
        record=self.record(before["profile"],sha(h.canonical(q)))
        self.old.idle()
        if present(INTENT):
            require(h.root_bytes(INTENT)==h.canonical(record),"intent_changed_after_recovery")
        else:h.atomic_file(INTENT,h.canonical(record))
        try:
            self.pause_timer()
        except BaseException:
            self.start_timer()
            raise
        try:
            # Only the panel restarts. No motor, backup or collection command.
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            require(self.queue(p.WORKER_REPO)==q,"queue_changed_before_selection")
            for path,a,b in self.files:
                require(h.root_bytes(path)==a,"selection_conflict")
                h.atomic_file(path,b,replace=True)
            h.cmd("/usr/bin/systemd-analyze","verify",self.backup,self.worker,h.SYSTEM/TIMER,self.old.timer,timeout=45)
            h.cmd(h.CTL,"daemon-reload",timeout=45)
            self.start_panel(True);self.selected_contract()
            after=self.snapshot(prefix);self.old.old.panel.compatible(before,after)
            proof_after,_=self.old.proof(True,prefix)
            require(proof_after["runtime_verified"] is True and before["profile"]==after["profile"]==proof_after["profile_sha256"]
                and self.queue(WORKER)==q,"state_changed")
            h.atomic_file(ACCEPT,self.marker(record),replace=True)
            self.start_timer()
            h.atomic_file(RECEIPT,h.canonical({"schema":"d667-return-lab-selection-receipt-v1",
                "intent_sha256":sha(h.canonical(record)),"acceptance_sha256":sha(self.marker(record)),
                "motor_restart_requested":False,"profile_modified":False,"backup_timer_preserved":True,
                "orders_sent":False,"market_work_requested":False}))
        except BaseException:
            self.restore(record)
            raise
        print("D667_SELECTION=PASS\nD667_PAPER_MOTOR=PRESERVED\nD667_MARKET_WORK_REQUESTED=NO\nD667_ORDERS_SENT=NO")

    def recover(self):
        h=self.h
        require(present(INTENT) and not present(RECEIPT),"no_interrupted_selection")
        raw=h.root_bytes(INTENT);record=json.loads(raw)
        require(raw==h.canonical(self.record(record["profile_sha256"],record["queue_sha256"])),"intent_conflict")
        self.anchors();self.old.idle()
        self.restore(record)
        print("D667_PREDECESSOR_RESTORED=PASS")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument("--confirm-reviewed-return-lab",action="store_true")
    modes.add_argument("--recover-interrupted-selection",action="store_true")
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("panel",choices=(PANEL_PIN,));p.add_argument("worker",choices=(WORKER_PIN,));p.add_argument("backup",choices=(BACKUP_PIN,))
    a=p.parse_args(argv)
    try:
        gate();os.umask(0o022)
        prior,old=load_previous();r=Release(prior,old);h=r.h
        lock=old.old.prior.d641.LOCK
        os.mkdir(lock,0o700)
        try:
            r.stage()
            with ExitStack() as stack:
                for path in (h.HOME/"d539-history.lock",old.old.prior.d641.PROFILE_LOCK,QUEUE/".d528-collect.lock"):
                    stack.enter_context(h.existing_owner_lock(path))
                if a.recover_interrupted_selection:r.recover()
                else:r.publish()
        finally:os.rmdir(lock)
    except (OSError,ValueError,KeyError,TypeError,RuntimeError,ArithmeticError,subprocess.SubprocessError) as e:
        print("D667_STOP="+(str(e) if isinstance(e,Stop) else type(e).__name__),file=sys.stderr)
        return 65
    return 0

if __name__=="__main__":raise SystemExit(main())
