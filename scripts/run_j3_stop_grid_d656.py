"""D656: PO-authorized, offline, common-path stop comparison; no live mutations."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import time

from crypto_intelligence_agent.j3_long_history_d528 import load_plan
from crypto_intelligence_agent.j3_long_replay_d529 import run_long_replay
from crypto_intelligence_agent.paper_profile_d487 import snapshot
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from scripts.run_j3_long_history_d528 import owner_lock
from crypto_intelligence_agent.market_data import DataValidationError

ROOT=Path(__file__).resolve().parents[1]
STOPS=(400,500,600)
STRATEGIES=("breakout","sma_20_50_pivot_bb_veto","sq_w04_v15")
HORIZONS=(6,24)
MAINTENANCE=(50,100,150)
PLAN="bb9a1bf5e8f69ad82f4d10f230245cdd9651d7c582ce9f6ea9a9b67256e84616"
ORDERS=("adverse_first","favorable_first")

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--policy-file",type=Path,required=True)
    p.add_argument("--expected-profile-revision",required=True)
    p.add_argument("--report",type=Path,required=True)
    p.add_argument("--symbols",nargs="+",help="Explicit partial cohort; omitted means all 49")
    p.add_argument("--annual-retrospective",action="store_true",help="365 days descriptive only; no fresh OOS claim; prior D549 reports preserved")
    a=p.parse_args(argv)
    if os.name!="posix" or os.geteuid()==0 or os.getuid()!=os.geteuid():
        raise DataValidationError("D656 private owner non-root only")
    os.umask(0o077);os.nice(10)
    from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
    _private_directory(a.report.parent)
    if a.report.exists() or a.report.is_symlink():raise DataValidationError("D656 preserve prior report")
    prefix="d657-" if a.annual_retrospective else "d656-"
    if not a.report.name.startswith(prefix) or a.report.suffix!=".json":
        raise DataValidationError("D656 separate report only")
    rev=snapshot(a.policy_file)["revision"]
    if rev!=a.expected_profile_revision:raise DataValidationError("D656 profile revision changed")
    policy=read_owner_paper_policy(a.policy_file)
    matrix=(ROOT/"docs/examples/d601_entry_quality_research_matrix.json").read_bytes()
    entries=(ROOT/"docs/examples/d532_squeeze_optimization.json").read_bytes()
    began=time.monotonic()
    with owner_lock(a.directory):
        plan=load_plan(a.directory)
        if plan.digest!=PLAN or plan.source_mode!="public_rest_observed_unverified":
            raise DataValidationError("D656 expected original 50-member plan")
        report=run_long_replay(home=a.directory,plan=plan,owner_policy=policy,
            matrix_raw=matrix,entry_experiments_raw=entries,days=365 if a.annual_retrospective else 90,partition="development",
            annual_stop_retrospective=a.annual_retrospective,
            horizons=HORIZONS,stops=STOPS,resolution="5m",strategy_names=STRATEGIES,
            separate_open_mark=True,target_diagnostics=True,observed_funding=True,
            maintenance_stress_bps=MAINTENANCE,include_no_stop=True,stop_study_symbols=a.symbols,
            progress=lambda n,total:print(f"D656 processed {n}/{total}",file=sys.stderr,flush=True))
        if load_plan(a.directory).digest!=plan.digest:raise DataValidationError("D656 plan changed")
    if snapshot(a.policy_file)["revision"]!=rev:raise DataValidationError("D656 profile changed")
    if report["status"]!="exploratory_replay_completed":raise DataValidationError("D656 no complete common paths")
    report["profile_revision"]=rev
    report["margin_quote"]=str(policy.margin_quote)
    report["leverage"]=policy.leverage.for_new_positions
    report["stop_study"]["duration_seconds"]=round(time.monotonic()-began,3)
    # Verify identical signal denominators before publishing any comparisons.
    common={}
    compact=[]
    for cell in report["scenarios"]:
        for row in cell["rows"]:
            key=(cell["horizon_hours"],row["name"])
            counts=(row["candidate_count"],row["complete_path_count"],row["missing_path_count"],row["directions"])
            if common.setdefault(key,counts)!=counts:raise DataValidationError("D656 nonpaired paths")
            compact.append({"h":key[0],"strategy":key[1],"stop_bps":cell["stop_bps"],
                "candidates":counts[0],"paths":counts[1],
                **{order:{k:row[order][k] for k in (
                    "positive_count","negative_count","flat_count","stop_count","fully_exited_count",
                    "residual_at_horizon_count","realized_after_incurred_cost_quote",
                    "open_after_assumed_exit_cost_quote","conditional_before_funding_quote",
                    "profit_factor","funding_matched_path_count","funding_matched_net_low_quote",
                    "funding_matched_net_high_quote","stress_50bps_evaluated_count",
                    "stress_50bps_possible_breach_count","stress_50bps_attribution_fixed_exposure_mark_only_paths",
                    "stress_50bps_attribution_no_observed_breach_net_low_quote",
                    "stress_50bps_attribution_no_observed_breach_net_high_quote",
                    "stress_100bps_possible_breach_count","stress_150bps_possible_breach_count")}
                    for order in ORDERS}})
    raw=json.dumps(report,default=str,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    # Exclusive publication on the same filesystem, preserve all prior evidence.
    import tempfile
    if not 2<=len(raw)<=32*1024*1024:raise DataValidationError("D656 report size")
    fd,tmp=tempfile.mkstemp(prefix=".d656-stage-",dir=a.report.parent)
    try:
        with os.fdopen(fd,"wb") as stream:
            stream.write(raw);stream.flush();os.fsync(stream.fileno())
        os.link(tmp,a.report,follow_symlinks=False)
        directory_fd=os.open(a.report.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(directory_fd)
        finally:os.close(directory_fd)
    finally:os.unlink(tmp)
    if a.report.read_bytes()!=raw:raise DataValidationError("D656 report readback differs")
    print(json.dumps({"status":"d657_annual_completed" if a.annual_retrospective else "d656_completed",
        "partition":report["partition"],"period":report["partition_ranges_ms"],"report_sha256":sha256(raw).hexdigest(),
        "profile_revision":rev,"plan":plan.digest,"selected_symbols":len(report["stop_study"]["selected_non_btc_members"]),
        "pilot_only":report["stop_study"]["cohort_pilot_only"],"margin_quote":str(policy.margin_quote),
        "leverage":policy.leverage.for_new_positions,"elapsed":report["stop_study"]["duration_seconds"],
        "scenarios":report["scenario_count"],"coverage":report["covered_symbol_hours_by_horizon"],
        "decision_range_ms":report["decision_range_ms"],"rows":compact,"orders_sent":False,
        "public_gets":0,"profile_modified":False},separators=(",",":")),flush=True)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
