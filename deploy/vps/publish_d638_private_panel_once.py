#!/usr/bin/python3
"""D638: select the reviewed D637 panel only, with the existing private tunnel.

Explicit local administrator operation. No motor stop/start, market GET,
journal/profile edit, new funding claim, new listener address or access change.
The product pin is the already merged D637 tree, not this release script.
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
import time
from types import SimpleNamespace
from urllib.request import build_opener,ProxyHandler,Request
from urllib.error import HTTPError

PRODUCT_SHA="6dbfc33302cf3e39bb4cff818ccfab5305c3ea1c"
PRODUCT_TREE="691688e7895a80de51cf4430fd510c398035b91a"
OLD_SHA="e6b43c39a046c612ff2b0402bdaab5291e249bca"
OLD_TREE="ce4b48d810b59a59369d7aa842339470c46b87e7"
OLD_CONFIG="51d4216dcdfad02e75631ed2c2f03fdd888b24150c136a9d27472b978c2997df"
HELPER=Path("/opt/cia-collection-supervisor/d627-repo/deploy/vps/publish_d627_financial_once.py")
HELPER_SHA="b7300ddce10d8b9a623093a7990bae603e07d84aa0a42feedb55eb3d3fb12b5e"
SELECTOR_SHA="80dc0a752e798e7febc2c78e2d05d5997bf33ab1cedea99b2a4428bd2640acfb"
ROOT=Path("/opt/cia-paper-product")
OLD=ROOT/"d603-panel-repo"
NEW=ROOT/"d637-panel-repo"
RECEIPT=ROOT/"d638-panel-publication-receipt.json"
PANEL="cia-paper-config-d498.service"
MOTOR="cia-paper-research-d498.service"
DROP=Path("/etc/systemd/system")/(PANEL+".d")/"99-cia-zz-d638-panel.conf"
LOCK=Path("/run/cia-paper-d519-cutover.lock")
HOME=Path("/home/cia-probe/agent")
POLICY=HOME/"d487-profile-20261123/strategy.json"
EVIDENCE=HOME/"d621-recent-paper-funding"
PY=HOME/"ws-venv/bin/python"
PROFILE_LOCK=POLICY.parent/".paper-profile.lock"
ARGS=(str(PY),"-m","scripts.serve_paper_profile_lab_d487",
      "--enable-owner-paper-profile","--policy-file",str(POLICY),
      "--historical-directory",str(HOME/"d495-resident-20261123/j2"),
      "--paper-session-directory",str(POLICY.parent/"paper_live"),
      "--demo-position-directory",str(HOME/"d482-demo-20261123/paper"),
      "--annual-report-directory",str(HOME/"d541-research-results"))
NEW_ARGS=ARGS+("--funding-evidence-directory",str(EVIDENCE))
OTHER_UNITS=(MOTOR,"cia-collection-supervisor.service","cia-collection-supervisor.timer",
    "cia-j1-n50-ws.service","cia-j1-n50-ws.timer","cia-j1-n50-ws-rotate.service",
    "cia-j1-n50-ws-rotate.timer","cia-post-collection.service","cia-post-collection.timer",
    "cia-j1-rest-hourly.service","cia-j1-rest-hourly.timer","ssh.service")
HEX64=re.compile(r"[a-f0-9]{64}\Z")

class ReleaseStop(RuntimeError):
    pass

def require(ok,reason):
    if not ok:raise ReleaseStop(reason)

def local_gate():
    require(os.name=="posix" and os.getuid()==os.geteuid()==0 and
            sys.stdin.isatty() and socket.gethostname()=="srv1319424",
            "local_admin_terminal_required")

def load_helpers():
    for parent in reversed(HELPER.parents):
        s=parent.lstat()
        require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022,"unsafe_helper_parent")
    with os.fdopen(os.open(HELPER,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC),"rb") as f:
        s=os.fstat(f.fileno());raw=f.read(100001);end=os.fstat(f.fileno())
        require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1 and
                not s.st_mode&0o022 and 0<len(raw)==s.st_size<=100000 and
                (s.st_mtime_ns,s.st_ctime_ns)==(end.st_mtime_ns,end.st_ctime_ns)
                and hashlib.sha256(raw).hexdigest()==HELPER_SHA,"helper_pin_changed")
    ns={"__name__":"cia_verified_d627_helpers","__file__":str(HELPER)}
    exec(compile(raw,str(HELPER),"exec"),ns)
    return SimpleNamespace(**ns)

def drop_bytes():
    return ("[Service]\nWorkingDirectory="+str(NEW)+"\nExecStart=\nExecStart="
            +" ".join(NEW_ARGS)+"\n").encode("ascii")

def get(path,expected=200,*,host=None):
    # Strictly loopback; no ambient proxy and no redirects.
    from urllib.request import HTTPRedirectHandler
    class NoRedirect(HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs):return None
    req=Request("http://127.0.0.1:8766"+path,headers={"Host":host} if host else {})
    opener=build_opener(ProxyHandler({}),NoRedirect())
    # Annual report projection is CPU-limited by the existing 15% service
    # quota. Bound slow report reads separately from interactive requests.
    timeout=45 if path.startswith("/api/annual-research/") else 12
    try:
        with opener.open(req,timeout=timeout) as res:code,raw=res.status,res.read(4000001)
    except HTTPError as exc:code,raw=exc.code,exc.read(4000001)
    require(code==expected and 0<len(raw)<=4000000,"panel_http_contract")
    return raw

def data(path,expected=200,**kwargs):
    return json.loads(get(path,expected,**kwargs))

def readonly(d):
    require(type(d) is dict and d.get("orders_sent") is False,"paper_readback_not_verified")
    return d

def idle_research():
    j=readonly(data("/api/combination-research"))
    require(j.get("status")=="idle" and j.get("profile_modified") is False,"research_job_not_idle")


def snapshot_panel(*,modern=False):
    p=readonly(data("/api/profile"))
    require(p.get("applies_to")=="future_paper_sessions_only" and
            type(p.get("revision")) is str and HEX64.fullmatch(p["revision"]),"profile_readback")
    # A restart is not allowed to discard a live in-memory research job.
    idle_research()
    a=readonly(data("/api/combination-research/history?offset=0"))
    require(a.get("status")=="available" and a.get("unavailable_on_page")==0,
            "research_archive_not_verified")
    annual=[]
    for kind in ("1h","5m","comparison"):
        v=readonly(data("/api/annual-research/"+kind))
        require(v.get("profile_modified") is False,"annual_readback")
        annual.append(v)
    d=readonly(data("/api/paper-session?limit=10" if modern else "/api/paper-session"))
    n=d["position_count"];held=d["open_position_count"]
    require(d.get("status")=="paper_journal_readback" and d.get("live_trading_authorized") is False
            and type(n) is int and type(held) is int and 0<=held<=n
            and d["closed_position_count"]==n-held
            and sum(x["status"]!="CLOSED" for x in d["positions"])==held,
            "paper_positions_readback")
    if modern:
        revision=d["history_revision"]
        require(HEX64.fullmatch(revision) and d["history_start_offset"]==min(n,10)
                and len(d["positions"])<=10+held,"light_session_readback")
        h=readonly(data("/api/paper-history?offset="+str(d["history_start_offset"])+"&limit=25&revision="+revision))
        require(h["history_revision"]==revision and h["position_count"]==n,"history_readback")
        f=readonly(data("/api/paper-finance?bankroll=200"))
        require(f["schema_version"]=="d637-owner-paper-finance-v1" and
                f["positions"]>=n and f["position_inventory_stable_on_readback"] is True and
                f["funding_evidence_configured"] is True and f["funding_settlement_verified"] is False
                and f["account_balance_verified"] is False and f["public_gets"]==0
                and f["profile_modified"] is False and f["funding_resolved_closed_positions"]>=242,
                "finance_readback")
        require(data("/api/paper-finance?bankroll=0",400)["status"]=="invalid_reference_bankroll",
                "bankroll_validation")
        require(data("/api/profile",403,host="untrusted.invalid")["status"]=="loopback_only",
                "host_validation")
        html=get("/");js=get("/profile-lab.js")
        require(all(x in html for x in (b'p-target-count',b'p-exit-step8',b'p-budget-enabled',
                b'p-protect-partial-profit',b'finance-refresh',b'lab-history-refresh'))
                and b'd637-owner-paper-finance-v1' in js,"panel_assets")
    return {"profile":p["revision"],"archive":a,"annual":annual,"positions":n,"held":held,
            "intents":d["intent_count"],"finance":f if modern else None}

def compatible(before,after):
    # Motor/collector may advance independently. Never require flat inventory
    # or freeze market observation just to change the read-only panel code.
    require(before["profile"]==after["profile"] and before["archive"]==after["archive"]
            and before["annual"]==after["annual"] and after["positions"]>=before["positions"]
            and after["intents"]>=before["intents"],"preserved_readback_changed")

class PanelRelease:
    def __init__(self,h):self.h=h
    def other_config(self):
        return self.h.sha(self.h.cmd(self.h.CTL,"cat",*OTHER_UNITS))
    def config(self,modern):
        h=self.h
        require(h.show(PANEL,"WorkingDirectory")==str(NEW if modern else OLD)
                and h.unit_args(h.show(PANEL,"ExecStart"))==(NEW_ARGS if modern else ARGS)
                and h.show(PANEL,"User")==h.OWNER and h.show(PANEL,"Group")==h.OWNER
                and h.show(PANEL,"NoNewPrivileges")=="yes" and h.show(PANEL,"ProtectSystem")=="strict"
                and h.show(PANEL,"MemoryMax")=="201326592"
                and h.show(PANEL,"NeedDaemonReload")=="no","panel_unit_changed")
        if modern:
            require(h.root_bytes(DROP)==drop_bytes(),"panel_drop_changed")
        else:
            require(h.sha(h.cmd(h.CTL,"cat",PANEL))==OLD_CONFIG,"predecessor_unit_changed")
    def listener(self):
        # No new bind address or public port.
        for path in (Path("/proc/net/tcp"),Path("/proc/net/tcp6")):
            if not path.exists():continue
            for line in path.read_text().splitlines()[1:]:
                parts=line.split()
                if parts[3]=="0A" and parts[1].endswith(":223E"):
                    require(parts[1]=="0100007F:223E","unexpected_panel_listener")
        require(any(l.split()[1]=="0100007F:223E" and l.split()[3]=="0A"
                    for l in Path("/proc/net/tcp").read_text().splitlines()[1:]),
                "panel_listener_unavailable")
    def runtime(self,modern):
        h=self.h
        self.config(modern)
        pid=h.show(PANEL,"MainPID")
        require(h.show(PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0,
                "panel_inactive")
        proc=Path("/proc")/pid
        require(proc.joinpath("cwd").resolve(strict=True)==(NEW if modern else OLD)
                and proc.joinpath("cmdline").read_bytes()==h.expected_argv(NEW_ARGS if modern else ARGS),
                "panel_runtime_changed")
        self.listener()
        require(h.show(PANEL,"MainPID")==pid,"panel_runtime_transition")
        return pid
    def receipt(self):
        return self.h.canonical({"schema":"d638-private-panel-selection-v1","product":PRODUCT_SHA,
            "tree":PRODUCT_TREE,"predecessor":OLD_SHA,"funding_read_only":True,
            "listener":"127.0.0.1:8766","motor_restart_requested":False,
            "profile_modified":False,"orders_sent":False})
    def rollback(self):
        h=self.h
        if DROP.exists() or DROP.is_symlink():
            require(h.root_bytes(DROP)==drop_bytes(),"rollback_override_conflict")
            h.cmd(h.CTL,"stop",PANEL,timeout=30)
            DROP.unlink();h.fsync_dir(DROP.parent)
        h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.config(False)
        h.cmd(h.CTL,"start",PANEL,timeout=30)
        self.wait_ready(False)
    def wait_ready(self,modern):
        deadline=time.monotonic()+20
        while True:
            try:
                self.runtime(modern)
                p=readonly(data("/api/profile"))
                require(HEX64.fullmatch(p["revision"]),"panel_profile_not_ready")
                return
            except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=deadline:raise ReleaseStop("panel_not_ready")
                time.sleep(.5)
    def select(self):
        h=self.h
        require(h.sha(h.root_bytes(h.SELECTOR))==SELECTOR_SHA,"selector_changed")
        h.pin(OLD,OLD_SHA,OLD_TREE)
        if RECEIPT.exists() or RECEIPT.is_symlink():
            require(h.root_bytes(RECEIPT)==self.receipt(),"receipt_conflict")
            h.pin(NEW,PRODUCT_SHA,PRODUCT_TREE)
            self.runtime(True);snapshot_panel(modern=True)
            print("D638_ALREADY_SELECTED=YES")
            return
        h.absent(DROP);self.runtime(False)
        h.stage(NEW,PRODUCT_SHA,PRODUCT_TREE)
        # Preflight using the product's owner-only readers, not a root import
        # or market request. A bank of 200 is a read-only scenario.
        worker=("from scripts.preflight_coordinated_paper_d627 import PAPER,POLICY,EVIDENCE;"
                "from crypto_intelligence_agent.paper_profile_d487 import snapshot;"
                "from scripts.serve_paper_profile_lab_d487 import _paper_finance_read;"
                "from decimal import Decimal;import json;"
                "p=snapshot(POLICY);f=_paper_finance_read(directory=PAPER,bankroll=Decimal(200),funding_directory=EVIDENCE);"
                "print(json.dumps({'revision':p['revision'],'positions':f['positions'],"
                "'resolved':f['funding_resolved_closed_positions'],'orders_sent':f['orders_sent'],"
                "'public_gets':f['public_gets']}))")
        staged=json.loads(h.owner(h.VENV,"-B","-c",worker,cwd=NEW,timeout=30))
        require(staged["resolved"]>=242 and staged["orders_sent"] is False and staged["public_gets"]==0,
                "staged_finance_readback")
        with h.existing_owner_lock(PROFILE_LOCK):
            before=snapshot_panel()
            require(before["profile"]==staged["revision"],"profile_changed")
            self.runtime(False);other=self.other_config()
            idle_research()
            # Only the panel unit is stopped, then started. No history lock,
            # hour gate, J1 pause or interference with held positions.
            try:
                h.cmd(h.CTL,"stop",PANEL,timeout=30)
                h.atomic_file(DROP,drop_bytes())
                h.cmd(h.CTL,"daemon-reload",timeout=45)
                self.config(True)
                h.cmd(h.CTL,"start",PANEL,timeout=30)
                self.wait_ready(True)
                after=snapshot_panel(modern=True)
                compatible(before,after)
                require(self.other_config()==other,"other_units_changed")
                self.runtime(True)
                h.atomic_file(RECEIPT,self.receipt())
            except BaseException:
                # A receipt may already be linked if a directory fsync fails.
                # In that case retain verified selection for explicit review.
                if RECEIPT.exists() or RECEIPT.is_symlink():
                    print("D638_ROLLBACK=REVIEW_REQUIRED_RECEIPT_EXISTS",file=sys.stderr)
                    raise
                try:
                    self.rollback()
                    print("D638_ROLLBACK=PANEL_RESTORED",file=sys.stderr)
                except BaseException:
                    print("D638_ROLLBACK=REVIEW_REQUIRED",file=sys.stderr)
                    raise
                raise
        print("D638_PANEL_ONLY_RELEASE=PASS")
        print("D638_PRIVATE_LOOPBACK=PASS")
        print("D638_FUNDING_READBACK=PASS")
        print("D638_MOTOR_RESTARTED=NO")
        print("D638_PROFILE_MODIFIED=NO")
        print("D638_ORDERS_SENT=NO")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--confirm-private-panel-only",action="store_true",required=True)
    p.add_argument("host",choices=("srv1319424",))
    p.add_argument("product",choices=(PRODUCT_SHA,))
    p.add_argument("tree",choices=(PRODUCT_TREE,))
    p.parse_args()
    os.umask(0o077)
    try:
        local_gate()
        os.mkdir(LOCK,0o700)
        try:PanelRelease(load_helpers()).select()
        finally:os.rmdir(LOCK)
    except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError) as exc:
        print("D638_STOP="+(str(exc) if type(exc) is ReleaseStop else type(exc).__name__),file=sys.stderr)
        return 65
    return 0

if __name__=="__main__":raise SystemExit(main())
