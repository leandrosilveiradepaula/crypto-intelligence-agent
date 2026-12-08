"""Read-only conditional funding aggregate for explicit frozen cohorts."""
import argparse
import json
from pathlib import Path
from decimal import Decimal
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_portfolio

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--paper-directory",type=Path,required=True)
    p.add_argument("--evidence-directory",type=Path,required=True)
    p.add_argument("--primary-plan-sha256",required=True)
    p.add_argument("--supplement-plan-sha256",action="append",required=True)
    p.add_argument("--reference-bankroll",type=Decimal,required=True)
    p.add_argument("--confirm-owner-readonly",action="store_true",required=True)
    a=p.parse_args()
    report=read_portfolio(paper_directory=a.paper_directory,bankroll=a.reference_bankroll,
        recent_funding_directory=a.evidence_directory,recent_funding_plan_sha256=a.primary_plan_sha256,
        recent_funding_supplemental_plan_sha256s=tuple(a.supplement_plan_sha256))
    print(json.dumps({"funding":report["funding"],
        "position_inventory_sha256":report["position_inventory_sha256"],
        "cashflow_before_funding_quote":report["cashflow_before_funding_quote"],
        "conditional_cashflow_after_funding_low_quote":report["conditional_cashflow_after_funding_low_quote"],
        "conditional_cashflow_after_funding_high_quote":report["conditional_cashflow_after_funding_high_quote"],
        "read_only":True,"orders_sent":False,"public_gets":0},sort_keys=True))

if __name__=="__main__":main()
