"""Offline owner research over D528 history; never contacts the exchange."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import time

from crypto_intelligence_agent.j3_combination_research_d520 import MAX_MATRIX_BYTES
from crypto_intelligence_agent.j3_entry_research_d530 import MAX_BYTES as MAX_ENTRY_BYTES
from crypto_intelligence_agent.j3_exit_research_d531 import MAX_BYTES as MAX_EXIT_BYTES
from crypto_intelligence_agent.j3_entry_quality_d653 import MAX_BYTES as MAX_QUALITY_BYTES
from crypto_intelligence_agent.j3_long_history_d528 import load_plan
from crypto_intelligence_agent.j3_long_replay_d529 import run_long_replay, DEFAULT_STOPS, DEFAULT_HORIZONS
from crypto_intelligence_agent.market_data import MarketDataError
from crypto_intelligence_agent.j3_reviewed_development_gaps_d595 import (
    evidence_applies, reviewed_preflight_from_disk, READY, require as require_review,
)
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_long_history_d528 import owner_lock


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--policy-file",type=Path,required=True)
    p.add_argument("--matrix-file",type=Path,default=Path(__file__).resolve().parents[1]/
                   "docs/examples/d526_rsi_filter_research_matrix.json")
    p.add_argument("--entry-experiments-file",type=Path)
    p.add_argument("--exit-experiments-file",type=Path)
    p.add_argument("--strategy-names",nargs="+")
    p.add_argument("--entry-quality-file",type=Path,help="D653 focused development-only quality comparison")
    p.add_argument("--entry-quality-symbols",nargs="+",help="D653 pilot only; preserve original cohort plan")
    p.add_argument("--research-max-horizon-hours",type=int,default=72,help="Explicit research cap, up to 4320 hours (180 days)")
    p.add_argument("--separate-open-mark",action="store_true")
    p.add_argument("--preserve-recent-90d",action="store_true")
    p.add_argument("--target-diagnostics",action="store_true")
    p.add_argument("--exposure-diagnostics",action="store_true",help="Development only: overlap and concentration of independent paths, not portfolio")
    p.add_argument("--observed-funding",action="store_true",help="Conditional on observed D536 rates only; development; no liquidation")
    p.add_argument("--maintenance-stress-bps",type=int,nargs="+",default=(),help="Explicit hypothetical maintenance rates, 1..3 ordered bps; requires observed funding")
    p.add_argument("--days",type=int,default=90)
    p.add_argument("--partition",choices=("development","validation","holdout"),default="development")
    p.add_argument("--horizon-hours",type=int,nargs="+",default=DEFAULT_HORIZONS)
    p.add_argument("--stop-grid-bps",type=int,nargs="+",default=DEFAULT_STOPS)
    p.add_argument("--resolution",choices=("1h","5m"),default="1h")
    p.add_argument("--confirm-frozen-hypotheses",action="store_true")
    p.add_argument("--low-priority",action="store_true")
    a=p.parse_args(argv)
    stage="setup"
    try:
        if a.low_priority and os.name=="posix":
            os.nice(10)
        stage="history_plan"
        plan=load_plan(a.directory)
        if plan.source_mode!="public_rest_observed_unverified":
            raise ValueError("D529 real research requires real retrospective plan")
        stage="profile_read"
        rev=snapshot(a.policy_file)["revision"]
        policy=read_owner_paper_policy(a.policy_file)
        if snapshot(a.policy_file)["revision"]!=rev:
            raise ValueError("profile changed during read")
        stage="matrix_read"
        with a.matrix_file.open("rb") as f:
            matrix=f.read(MAX_MATRIX_BYTES+1)
        extra=None
        if a.entry_experiments_file is not None:
            with a.entry_experiments_file.open("rb") as f:
                extra=f.read(MAX_ENTRY_BYTES+1)
        exit_extra=None
        if a.exit_experiments_file is not None:
            with a.exit_experiments_file.open("rb") as f:
                exit_extra=f.read(MAX_EXIT_BYTES+1)
        quality_raw=None
        if a.entry_quality_file is not None:
            with a.entry_quality_file.open("rb") as f:
                quality_raw=f.read(MAX_QUALITY_BYTES+1)
        stage="history_lock"
        with owner_lock(a.directory):
            reviewed = None
            reviewed_mark = None
            # The registered annual financial D547 study only; other exploratory
            # D529 grids retain their original behavior and cannot inherit a waiver.
            if (a.days == 365 and a.partition == "development" and a.resolution == "5m"
                    and a.preserve_recent_90d and a.research_max_horizon_hours == 2160
                    and tuple(a.horizon_hours) == (48,168,720,1440,2160)
                    and tuple(a.stop_grid_bps) == (150,)
                    and a.observed_funding and a.separate_open_mark and a.target_diagnostics
                    and a.exposure_diagnostics and tuple(a.maintenance_stress_bps) == (50,100,150)
                    and a.strategy_names is not None and len(a.strategy_names) == 8
                    and quality_raw is None and evidence_applies(plan)):
                stage="reviewed_development_preflight"
                readiness=reviewed_preflight_from_disk(a.directory,plan,lambda:time.time_ns()//1_000_000)
                require_review(readiness["status"] in ("ready",READY))
                reviewed=readiness.get("reviewed_trade_gap_evidence")
                reviewed_mark=readiness.get("reviewed_preperiod_mark_evidence")
            stage="replay"
            report=run_long_replay(home=a.directory,plan=plan,owner_policy=policy,
                matrix_raw=matrix,days=a.days,partition=a.partition,
                horizons=a.horizon_hours,stops=a.stop_grid_bps,resolution=a.resolution,
                confirm_frozen_hypotheses=a.confirm_frozen_hypotheses,
                entry_experiments_raw=extra,exit_experiments_raw=exit_extra,
                strategy_names=a.strategy_names,
                entry_quality_raw=quality_raw,entry_quality_symbols=a.entry_quality_symbols,
                research_max_horizon_hours=a.research_max_horizon_hours,
                target_diagnostics=a.target_diagnostics,
                separate_open_mark=a.separate_open_mark,
                preserve_recent_90d=a.preserve_recent_90d,
                exposure_diagnostics=a.exposure_diagnostics,
                observed_funding=a.observed_funding,
                maintenance_stress_bps=a.maintenance_stress_bps,
                **({"review_preperiod_mark":True} if reviewed_mark is not None else {}),
                progress=lambda n,total:print("D529 symbols processed: %d/%d"%(n,total),
                                             file=sys.stderr,flush=True))
            if reviewed is not None:
                report["reviewed_trade_gap_evidence"]=reviewed
            if reviewed_mark is not None:
                report["reviewed_preperiod_mark_evidence"]=reviewed_mark
        stage="profile_final_check"
        if snapshot(a.policy_file)["revision"]!=rev:
            raise ValueError("profile changed during replay")
        report["profile_revision"]=rev
        stage="report_serialization"
        print(json.dumps(report,default=str,sort_keys=True,separators=(",",":")))
        return 0 if report["status"]=="exploratory_replay_completed" else 2
    except (MarketDataError,OSError,TypeError,ValueError,ArithmeticError) as exc:
        print(json.dumps({"status":"d529_replay_unavailable","error_type":type(exc).__name__,
                          "failure_stage":stage,
                          "orders_sent":False,"profile_modified":False}))
        return 1


if __name__=="__main__":
    raise SystemExit(main())
