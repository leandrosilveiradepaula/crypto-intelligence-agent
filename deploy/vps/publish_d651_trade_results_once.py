#!/usr/bin/python3
"""D651: select the exact browser-certified D649 results workspace.

Preserve D644 motor, original financial calculation and D648 controls.
Explicit local visual/admin gate, panel-only cutover and recoverable receipt.
"""
from __future__ import annotations

import argparse
from hashlib import sha1
from decimal import Decimal,localcontext
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace

PRODUCT_COMMIT="63dd640e3227c8e1266fad50ab487cbac5713c09"
PRODUCT_TREE="ff237f94b960c527eae0a10e2b1876b581de4c71"
PREVIOUS_COMMIT="6afa19b2cbf4ec42f3db46de0619da6c2ec14106"
PREVIOUS_TREE="d3f258cba4efa855046e940a9d20b7e11c5c5fce"
BASE=Path("/opt/cia-paper-product")
OLD_PANEL=BASE/"d647-panel-repo"
NEW_PANEL=BASE/"d649-panel-repo"
INTENT=BASE/"d651-panel-selection-intent.json"
RECEIPT=BASE/"d651-panel-publication-receipt.json"
HELPER_URL=("https://raw.githubusercontent.com/leandrosilveiradepaula/"
            "crypto-intelligence-agent/fdfccf55b48f40b07e276870b624b5dc69d38274/"
            "deploy/vps/publish_d648_clinia_panel_once.py")
HELPER_BLOB="5ddef9b166092a3dc901d3fded168abe5d77023e"
ASSETS=frozenset(("web/app/profile-lab.html","web/app/profile-lab.js"))
RUNTIME=ASSETS|frozenset((
    "crypto_intelligence_agent/j4_funding_cohorts_d635.py",
    "crypto_intelligence_agent/j4_paper_portfolio_finance_d619.py",
    "crypto_intelligence_agent/j4_paper_recent_funding_d621.py",
    "crypto_intelligence_agent/paper_trade_dashboard_d649.py",
    "scripts/serve_paper_profile_lab_d487.py",
))
NON_RUNTIME=frozenset((
    "deploy/vps/publish_d648_clinia_panel_once.py",
    "scripts/audit_j5_clinia_workspace_browser.py",
    "tests/test_clinia_panel_release_d648.py",
    "tests/test_j4_paper_funding_protection_d621_d622.py",
    "tests/test_paper_trade_dashboard_d649.py",
))


class Stop(RuntimeError):
    pass


def require(ok,reason):
    if not ok:raise Stop(reason)


def exists(path):
    return path.exists() or path.is_symlink()


def local_gate():
    import socket
    require(os.name=="posix" and os.getuid()==os.geteuid()==0
            and sys.stdin.isatty() and socket.gethostname()=="srv1319424",
            "local_admin_and_visual_acceptance_required")


def verified_helper(raw):
    require(0<len(raw)<=100000 and sha1(
        b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==HELPER_BLOB,
        "d648_helper_pin")
    namespace={"__name__":"verified_d648_release","__file__":"pinned_d648.py"}
    exec(compile(raw,"pinned_d648.py","exec"),namespace)
    return SimpleNamespace(**namespace)


def load_previous():
    raw=subprocess.run(("/usr/bin/curl","--fail","--silent","--show-error",
        "--location","--proto","=https","--proto-redir","=https",
        "--max-time","90","--max-filesize","100000",HELPER_URL),
        check=True,capture_output=True,timeout=95).stdout
    d648=verified_helper(raw)
    return d648,d648.Release(*d648.load_previous())


def panel_delta(before,after):
    changed={k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
    require(RUNTIME<=changed and not (set(before)-set(after))
            and all(k in RUNTIME or k in NON_RUNTIME or k.startswith("docs/") for k in changed)
            and all(k in before and k in after and before[k][0]==after[k][0]=="100644"
                    for k in ASSETS)
            and all(after[k][0]=="100644" and (k not in before or before[k][0]=="100644")
                    for k in RUNTIME),"unexpected_runtime_delta")
    return changed


def check_trades(report,finance,positions):
    """Require the full new endpoint to reconcile with the existing readback.

    No data is emitted or persisted by the installer. A concurrent diary
    revision refuses selection rather than inventing matching totals.
    """
    require(type(report) is dict and report.get("schema_version")==
            "d649-owner-paper-trade-dashboard-v1"
            and report.get("position_inventory_stable_on_readback") is True
            and all(report.get(k) is False for k in (
                "orders_sent","account_balance_verified","funding_settlement_verified",
                "mark_to_market_available","profile_modified"))
            and report.get("public_gets")==0
            and type(positions) is int and 0<=positions<=4096
            and report.get("positions")==positions==finance.get("positions")
            and type(report.get("rows")) is list and len(report["rows"])==positions,
            "trade_dashboard_contract")
    rows=report["rows"];counts=Counter(r["status"] for r in rows)
    require(set(counts)<={"CLOSED","OPEN","PARTIAL"}
            and counts["CLOSED"]==report["closed"]==finance["position_results"]["closed"]
            and counts["OPEN"]+counts["PARTIAL"]==report["open"]
            and report["winner"]+report["loser"]+report["flat"]==report["closed"]
            and report["funding_resolved_closed"]==finance["funding_resolved_closed_positions"]
            and len({r["key"] for r in rows})==positions,
            "trade_inventory_reconciliation")
    with localcontext() as ctx:
        ctx.prec=100
        for k in ("gross_realized_quote","modeled_fees_quote","modeled_slippage_quote",
                  "cashflow_before_funding_quote"):
            a,b=Decimal(report[k]),Decimal(finance[k])
            require(a.is_finite() and b.is_finite() and a==b,"trade_financial_reconciliation")
        for field,aggregate in (("gross_quote","gross_realized_quote"),
                                ("fees_quote","modeled_fees_quote"),
                                ("slippage_quote","modeled_slippage_quote"),
                                ("net_before_funding_quote","cashflow_before_funding_quote")):
            values=[Decimal(r[field]) for r in rows]
            require(all(x.is_finite() for x in values)
                    and sum(values,Decimal(0))==Decimal(report[aggregate]),
                    "trade_row_reconciliation")
        for trade,old in (("closed_net_after_funding_low_quote","closed_conditional_net_after_funding_low_quote"),
                          ("closed_net_after_funding_high_quote","closed_conditional_net_after_funding_high_quote")):
            x,y=report[trade],finance[old]
            require((x is None and y is None) or (x is not None and y is not None
                    and Decimal(x).is_finite() and Decimal(x)==Decimal(y)),"trade_funding_reconciliation")


class Release:
    def __init__(self,d648,previous):
        self.d648=d648;self.previous=previous
        self.d646=previous.d646;self.base=previous.previous
        self.h=previous.h;self.p=previous.p;self.drop=previous.drop

    def old_drop(self):
        return self.previous.new_drop()

    def new_drop(self):
        old=self.old_drop()
        marker=("WorkingDirectory="+str(OLD_PANEL)+"\n").encode()
        require(old.count(marker)==1 and old.count(str(OLD_PANEL).encode())==1,
                "unexpected_predecessor_drop")
        return old.replace(marker,("WorkingDirectory="+str(NEW_PANEL)+"\n").encode())

    def verify_product(self):
        h=self.h
        self.previous.verify_product()
        h.pin(OLD_PANEL,PREVIOUS_COMMIT,PREVIOUS_TREE)
        h.pin(NEW_PANEL,PRODUCT_COMMIT,PRODUCT_TREE)
        h.verify_tree_as_owner(NEW_PANEL,PRODUCT_COMMIT,PRODUCT_TREE)
        maps=[self.base.d644.tree_map(h.cmd(h.GIT,"-C",repo,"ls-tree","-r","-z","HEAD"))
              for repo in (OLD_PANEL,NEW_PANEL)]
        return panel_delta(*maps)

    def shared(self):
        p,profile,digest=self.previous.shared()
        record=self.previous.read_intent(p,digest)
        h=self.h;d=self.d648
        require(h.root_bytes(d.RECEIPT)==self.previous.receipt(record),
                "d648_predecessor_receipt_conflict")
        fixed=h.sha(h.canonical({"shared":digest,
            "previous_intent":h.sha(h.root_bytes(d.INTENT)),
            "previous_receipt":h.sha(h.root_bytes(d.RECEIPT))}))
        return p,profile,fixed

    def config(self,new,*,loaded=True):
        if not new:
            self.previous.config(True,loaded=loaded)
            return
        h=self.h;want=self.new_drop()
        require(h.root_bytes(self.drop)==want,"unexpected_panel_override")
        raw=h.cmd(h.CTL,"cat",h.PANEL)
        require(raw.count(want)==1 and h.sha(raw.replace(want,self.base.old_drop()))
                ==self.base.d644.OLD_PANEL_CONFIG_SHA,"nonpanel_unit_changed")
        if loaded:
            require(h.show(h.PANEL,"WorkingDirectory")==str(NEW_PANEL)
                    and h.unit_args(h.show(h.PANEL,"ExecStart"))==self.base.args(True)
                    and h.show(h.PANEL,"User")==h.OWNER and h.show(h.PANEL,"Group")==h.OWNER
                    and h.show(h.PANEL,"NoNewPrivileges")=="yes"
                    and h.show(h.PANEL,"ProtectSystem")=="strict"
                    and h.show(h.PANEL,"MemoryMax")=="201326592"
                    and h.show(h.PANEL,"NeedDaemonReload")=="no","new_panel_unit_changed")

    def runtime(self,new):
        if not new:
            self.previous.runtime(True)
            return
        self.config(True);h=self.h
        pid=h.show(h.PANEL,"MainPID")
        require(h.show(h.PANEL,"ActiveState")=="active" and pid.isdecimal() and int(pid)>0,
                "panel_inactive")
        proc=Path("/proc")/pid
        require(proc.joinpath("cwd").resolve(strict=True)==NEW_PANEL
                and proc.joinpath("cmdline").read_bytes()==h.expected_argv(self.base.args(True)),
                "new_panel_runtime_changed")
        self.p.PanelRelease(h).listener()
        require(h.show(h.PANEL,"MainPID")==pid,"panel_runtime_transition")

    def wait(self,new):
        deadline=time.monotonic()+20
        while True:
            try:
                self.runtime(new);self.p.readonly(self.p.data("/api/profile"));return
            except (OSError,ValueError,KeyError,RuntimeError,subprocess.SubprocessError):
                if time.monotonic()>=deadline:raise Stop("panel_not_ready")
                time.sleep(.5)

    def snapshot(self,prefix,*,new):
        if not new:return self.previous.snapshot(prefix,new=True)
        h=self.h;p=self.p;d=p.snapshot_panel(modern=True)
        control=self.base.owner_control()
        require(self.d646.control_report(p.readonly(p.data("/api/paper-entry-control")),
                                        enabled=True)==control,"entry_control_readback")
        require(p.data("/api/paper-entry-control",403,host="untrusted.invalid").get("status")
                =="loopback_only","entry_control_host_validation")
        for route,name in (("/","profile-lab.html"),("/profile-lab.js","profile-lab.js"),
                           ("/annual-results.js","annual-results.js")):
            require(p.get(route)==h.root_bytes(NEW_PANEL/"web/app"/name),"panel_asset_mismatch")
        trades=p.readonly(p.data("/api/paper-trades"))
        check_trades(trades,d["finance"],d["positions"])
        session=p.readonly(p.data("/api/paper-session?limit=10"))
        require(self.base.d644.HEX64.fullmatch(trades["history_revision"])
                and trades["history_revision"]==session["history_revision"]
                and trades["positions"]==session["position_count"],"trade_history_revision_changed")
        require(p.data("/api/paper-trades",403,host="untrusted.invalid").get("status")
                =="loopback_only","trade_host_validation")
        return {"profile":d["profile"],"archive":h.sha(h.canonical(d["archive"])),
                "annual":h.sha(h.canonical(d["annual"])),"positions":d["positions"],
                "intents":d["intents"],"finance":self.d646.finance_counts(d["finance"],prefix),
                "control":control}

    def compatible(self,before,after):
        # Both UI generations support the same persistent control. A legitimate
        # operator action during cutover must never be reverted or hidden.
        a,b=before["control"],after["control"]
        require(b["sequence"]>=a["sequence"] and (b["sequence"]!=a["sequence"] or a==b),
                "entry_control_regression")
        self.previous.compatible({**before,"control":b},after)

    def intent(self,prefix,shared,before):
        return {"schema":"d651-trade-results-panel-intent-v1","product":PRODUCT_COMMIT,
                "tree":PRODUCT_TREE,"previous":PREVIOUS_COMMIT,
                "motor":self.d646.MOTOR_COMMIT,"prefix":prefix,"shared":shared,
                "old_drop":self.h.sha(self.old_drop()),"new_drop":self.h.sha(self.new_drop()),
                "before":before,"entry_control_enabled":True,"orders_sent":False}

    def read_intent(self,prefix,shared):
        raw=self.h.root_bytes(INTENT);v=json.loads(raw)
        require(type(v) is dict and raw==self.h.canonical(self.intent(prefix,shared,v["before"])),
                "publication_intent_conflict")
        b=v["before"];hex64=self.base.d644.HEX64
        require(type(b) is dict and set(b)=={"profile","archive","annual","positions","intents","finance","control"}
                and all(type(b[k]) is str and hex64.fullmatch(b[k]) for k in ("profile","archive","annual"))
                and all(type(b[k]) is int and b[k]>=0 for k in ("positions","intents"))
                and type(b["finance"]) is dict and set(b["finance"])=={"resolved","cohorts","positions","public_gets"}
                and all(type(x) is int and x>=0 for x in b["finance"].values()),"intent_baseline_invalid")
        self.d646.control_report({**b["control"],"mutation_enabled":False},enabled=False)
        return v

    def receipt(self,record):
        return self.h.canonical({"schema":"d651-trade-results-panel-v1","product":PRODUCT_COMMIT,
            "tree":PRODUCT_TREE,"previous":PREVIOUS_COMMIT,"motor":self.d646.MOTOR_COMMIT,
            "intent_sha256":self.h.sha(self.h.canonical(record)),"listener":"127.0.0.1:8766",
            "entry_control_enabled":True,"switch_written_by_installer":False,
            "profile_modified":False,"funding_reset":False,"motor_restart_requested":False,
            "orders_sent":False})

    def reconcile(self,new):
        self.config(new,loaded=False);h=self.h
        if h.show(h.PANEL,"NeedDaemonReload")=="yes":h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.config(new)
        try:self.runtime(new)
        except (OSError,ValueError,RuntimeError,subprocess.SubprocessError):
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            h.cmd(h.CTL,"start",h.PANEL,timeout=30)
            self.wait(new)

    def rollback(self):
        h=self.h;actual=h.root_bytes(self.drop)
        require(actual in (self.old_drop(),self.new_drop()),"rollback_override_conflict")
        self.config(actual==self.new_drop(),loaded=False)
        if actual==self.new_drop():
            h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
            h.atomic_file(self.drop,self.old_drop(),replace=True)
        h.cmd(h.CTL,"daemon-reload",timeout=45)
        self.config(False)
        h.cmd(h.CTL,"start",h.PANEL,timeout=30)
        self.wait(False)

    def preflight(self):
        self.previous.verify_product()
        prefix,profile,_=self.shared()
        self.runtime(False)
        current=self.snapshot(prefix,new=False)
        require(current["profile"]==profile,"profile_snapshot_changed")
        self.p.idle_research()
        require(not exists(INTENT) and not exists(RECEIPT),"successor_already_staged_for_selection")
        return current

    def select(self):
        h=self.h
        self.verify_product()
        prefix,profile,shared=self.shared()
        if exists(RECEIPT):
            record=self.read_intent(prefix,shared)
            require(h.root_bytes(RECEIPT)==self.receipt(record),"publication_receipt_conflict")
            self.runtime(True)
            require(self.snapshot(prefix,new=True)["profile"]==profile,"profile_snapshot_changed")
            print("D651_ALREADY_SELECTED=YES")
            return
        actual=h.root_bytes(self.drop)
        require(actual in (self.old_drop(),self.new_drop()),"unexpected_panel_override")
        new=actual==self.new_drop()
        if exists(INTENT):
            record=self.read_intent(prefix,shared)
            self.reconcile(new)
            self.compatible(record["before"],self.snapshot(prefix,new=new))
        else:
            require(not new,"new_panel_without_intent")
            self.runtime(False)
            before=self.snapshot(prefix,new=False)
            require(before["profile"]==profile,"profile_snapshot_changed")
            record=self.intent(prefix,shared,before)
            h.atomic_file(INTENT,h.canonical(record))
        try:
            if not new:
                self.runtime(False);self.p.idle_research()
                h.cmd(h.CTL,"stop",h.PANEL,timeout=30)
                require(h.root_bytes(self.drop)==self.old_drop(),"panel_override_changed")
                h.atomic_file(self.drop,self.new_drop(),replace=True)
                h.cmd(h.CTL,"daemon-reload",timeout=45)
                self.config(True)
                h.cmd(h.CTL,"start",h.PANEL,timeout=30)
                self.wait(True)
            after=self.snapshot(prefix,new=True)
            self.compatible(record["before"],after)
            p,v,d=self.shared()
            require(p==prefix and v==profile==after["profile"] and d==shared,
                    "nonpanel_state_changed")
            self.runtime(True)
            h.atomic_file(RECEIPT,self.receipt(record))
            print("D651_OPERATOR_SEQUENCE_CHANGED="+(
                "YES" if after["control"]["sequence"]!=record["before"]["control"]["sequence"] else "NO"))
        except BaseException:
            if exists(RECEIPT):
                print("D651_ROLLBACK=REVIEW_RECEIPT_EXISTS",file=sys.stderr)
            else:
                try:
                    self.rollback()
                    print("D651_ROLLBACK=PANEL_RESTORED",file=sys.stderr)
                except BaseException:
                    print("D651_ROLLBACK=REVIEW_REQUIRED",file=sys.stderr)
                    raise
            raise

    def publish(self):
        with self.h.existing_owner_lock(self.base.d641.PROFILE_LOCK):
            self.select()
        print("D651_TRADE_RESULTS_PANEL=PASS")
        print("D651_ENTRY_CONTROL_ENABLED=YES")
        print("D651_SWITCH_WRITTEN_BY_INSTALLER=NO")
        print("D651_MOTOR_RESTARTED=NO")
        print("D651_PROFILE_MODIFIED=NO")
        print("D651_FUNDING_RESET=NO")
        print("D651_ORDERS_SENT=NO")


def publish():
    local_gate()
    d648,previous=load_previous()
    h=previous.h;lock=previous.previous.d641.LOCK
    os.mkdir(lock,0o700)
    try:
        h.stage(NEW_PANEL,PRODUCT_COMMIT,PRODUCT_TREE)
        Release(d648,previous).publish()
    finally:os.rmdir(lock)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-trade-results-panel",required=True,action="store_true",
                        help="Confirm reviewed visual candidate and local panel-only selection")
    parser.add_argument("host",choices=("srv1319424",))
    parser.add_argument("product",choices=(PRODUCT_COMMIT,))
    parser.add_argument("tree",choices=(PRODUCT_TREE,))
    parser.parse_args();os.umask(0o077)
    try:publish()
    except (OSError,KeyError,TypeError,ValueError,ArithmeticError,RuntimeError,subprocess.SubprocessError) as e:
        print("D651_STOP="+(str(e) if type(e) is Stop else type(e).__name__),file=sys.stderr)
        return 65
    return 0


if __name__=="__main__":
    raise SystemExit(main())
