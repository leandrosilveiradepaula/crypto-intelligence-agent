"""Bounded, read-only D663 followup projection. Preserve the base result."""
from pathlib import Path
import re

from .j3_cross_margin_d660 import require
from .j4_private_paper_ws_operator_d425 import _private_directory
from scripts.run_j3_annual_lifecycle_d658 import read
NAME=re.compile(r"until-([0-9]{13})\Z")
MAX_SEGMENTS=32

def bounded_read(p):
    require(not p.is_symlink() and p.is_file() and p.stat().st_size<=1024*1024,
            "bounded followup projection")
    return read(p)

def project_followup(scenario:Path,base,base_sha):
    root=scenario/"followups"
    original=base["summary"]
    eligible=(base["full_entry_window_processed"] is True and original["status"]=="data_end"
              and original["open"]>0)
    result={"eligible":eligible,"segments_completed":0,"status":"not_started" if eligible else "not_eligible",
            "latest":None,"new_entries":0,"orders_sent":False}
    if not root.exists() and not root.is_symlink():return result
    require(eligible,"followup on ineligible scenario")
    _private_directory(root)
    children=sorted(root.iterdir())
    require(len(children)<=MAX_SEGMENTS,"bounded followup chain")
    parent=base_sha;boundary=base["entry_end_ms"];parent_checkpoint=base["checkpoint_sha256"]
    admitted=original["counts"].get("admitted",0)
    can_continue=True
    for i,p in enumerate(children):
        name=NAME.fullmatch(p.name)
        require(name is not None and can_continue,"followup chain directory")
        _private_directory(p)
        cpath=p/"contract.json"
        if not cpath.exists() and not cpath.is_symlink():
            require(i==len(children)-1,"incomplete nonterminal followup")
            result["status"]="preparing";break
        c,ch=bounded_read(cpath)
        require(c["schema"]=="d663-cross-followup-v1" and c["original_identity"]==base["identity"]
                and c["parent_summary_sha256"]==parent and c["parent_checkpoint_sha256"]==parent_checkpoint
                and c["entry_end_ms"]==base["entry_end_ms"]
                and c["start_ms"]==boundary<c["end_ms"]==int(name.group(1))
                and c["new_entries_allowed"] is False and c["orders_sent"] is False,
                "followup projection parent")
        sp=p/"summary.json"
        if not sp.exists() and not sp.is_symlink():
            require(i==len(children)-1,"incomplete nonterminal followup")
            result["status"]="in_progress";break
        m,mh=bounded_read(p/"observations.json")
        require(m["schema"]=="d663-cross-followup-observations-v1" and m["contract_sha256"]==ch
                and m["source_plan_sha256"]==c["source_plan_sha256"],"followup observation identity")
        d,sh=bounded_read(sp)
        expected={"extension_sha256":ch,"stage_sha256":mh,"parent_summary_sha256":parent,
                  "original_identity":base["identity"]}
        s=d["summary"]
        require(d["schema"]=="d663-cross-followup-summary-v1" and d["identity"]==expected
                and d["entry_end_ms"]==c["entry_end_ms"] and d["followup_start_ms"]==boundary
                and d["followup_data_end_ms"]==c["end_ms"]
                and boundary<=d["processed_until_ms"]<=c["end_ms"]
                and d["new_entries"]==0 and d["original_admitted"]==admitted
                and s["counts"].get("admitted",0)==admitted
                and s["status"] in ("data_end","unresolved_data_gap","account_stress_liquidated","account_balance_exhausted")
                and s["margin_mode"]=="cross" and s["costs_enabled"]==original["costs_enabled"]
                and s["processed_until_ms"]==d["processed_until_ms"]
                and d["all_positions_closed"]==(s["open"]==0)
                and s["orders_sent"] is False and d["orders_sent"] is False,
                "followup projection identity")
        parent=sh;parent_checkpoint=d["checkpoint_sha256"];boundary=d["processed_until_ms"]
        can_continue=s["status"]=="data_end" and s["open"]>0 and boundary==c["end_ms"]
        result["segments_completed"]+=1
        result["status"]="open_after_followup" if can_continue else "resolved" if s["open"]==0 else "unresolved"
        result["latest"]={k:s[k] for k in ("status","open","closed","wins","losses","closed_net_quote",
            "open_realized_net_quote","wallet_quote","equity_quote","recovery_reinforced","recovery_zero")}
        if s.get("capital_mode")=="nonbinding_research":
            require(original.get("capital_mode")==s["capital_mode"],"followup capital mode")
            result["latest"].update({k:s[k] for k in ("capital_mode","realized_net_pnl_quote",
                "marked_net_pnl_quote","reference_capital_lower_bound_quote")})
        result["latest"].update(processed_until_ms=boundary,followup_data_end_ms=c["end_ms"],
            summary_sha256=sh,end_reason=d["followup_end_reason"],new_entries=0)
    return result
