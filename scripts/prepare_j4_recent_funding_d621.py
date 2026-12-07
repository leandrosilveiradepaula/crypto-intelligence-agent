"""Freeze/resume one private closed PAPER funding cohort; zero market GETs."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_traces
from crypto_intelligence_agent.j4_paper_recent_funding_d621 import (
    frozen_plan,decode_frozen_plan,persist_frozen_plan,read_frozen_plan,
    confirm_frozen_inventory,assess_recent_funding,
)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--paper-directory",type=Path,required=True)
    p.add_argument("--evidence-directory",type=Path,required=True)
    modes=p.add_mutually_exclusive_group(required=True)
    modes.add_argument("--freeze-cutoff-ms",type=int)
    modes.add_argument("--read-plan-sha256")
    p.add_argument("--confirm-owner-private-evidence",action="store_true",required=True)
    a=p.parse_args()
    traces,inventory=read_traces(a.paper_directory)
    if a.freeze_cutoff_ms is not None:
        raw=frozen_plan(traces,inventory_sha256=inventory,closed_before_ms=a.freeze_cutoff_ms)
        digest,written=persist_frozen_plan(a.evidence_directory,raw)
        frozen,cutoff,_,original=decode_frozen_plan(raw)
    else:
        frozen,cutoff,digest,original=read_frozen_plan(a.evidence_directory,a.read_plan_sha256)
        written=False
    confirm_frozen_inventory(frozen,traces)
    report,_=assess_recent_funding(frozen,evidence_directory=a.evidence_directory,
                                  closed_before_ms=cutoff)
    print(json.dumps({**report,"plan_sha256":digest,"plan_created":written,
            "original_inventory_sha256":original,"current_inventory_sha256":inventory,
            "closed_before_ms":cutoff,"frozen_positions_still_match":True,
            "profile_modified":False,"network_started":False},sort_keys=True))
if __name__=="__main__":
    main()
