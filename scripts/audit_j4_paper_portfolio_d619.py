"""Read-only D619 PAPER portfolio replay from the existing private journals."""
from __future__ import annotations
import argparse
from decimal import Decimal
import json
from pathlib import Path
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_portfolio

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--paper-directory",type=Path,required=True)
    p.add_argument("--reference-bankroll",type=Decimal,required=True)
    p.add_argument("--history-directory",type=Path)
    p.add_argument("--resolution",choices=("1h","5m"),default="5m")
    p.add_argument("--alternate-fee-bps",type=Decimal,nargs=2,metavar=("ENTRY","EXIT"))
    p.add_argument("--isolated-scenario-bps",type=Decimal,nargs=2,metavar=("MMR","TAKER"))
    p.add_argument("--audit-funding-capture",action="store_true")
    p.add_argument("--j2-history-directory",type=Path)
    scope=p.add_mutually_exclusive_group()
    scope.add_argument("--recent-funding-cutoff-ms",type=int)
    scope.add_argument("--recent-funding-plan-sha256")
    p.add_argument("--recent-funding-directory",type=Path)
    p.add_argument("--audit-winners",action="store_true")
    p.add_argument("--confirm-owner-readonly",action="store_true",required=True)
    a=p.parse_args()
    print(json.dumps(read_portfolio(
        paper_directory=a.paper_directory,bankroll=a.reference_bankroll,
        audit_funding_capture=a.audit_funding_capture,j2_history_directory=a.j2_history_directory,
        history_directory=a.history_directory,resolution=a.resolution,
        recent_funding_cutoff_ms=a.recent_funding_cutoff_ms,
        recent_funding_plan_sha256=a.recent_funding_plan_sha256,
        recent_funding_directory=a.recent_funding_directory,audit_winners=a.audit_winners,
        alternate_fee_bps=None if a.alternate_fee_bps is None else tuple(a.alternate_fee_bps),
        isolated_scenario_bps=None if a.isolated_scenario_bps is None else tuple(a.isolated_scenario_bps),
    ),ensure_ascii=True,sort_keys=True))

if __name__=="__main__":
    main()
