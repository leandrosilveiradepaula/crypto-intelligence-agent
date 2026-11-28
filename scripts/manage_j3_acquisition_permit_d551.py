"""D551: inspect or issue one explicit, private annual acquisition permit.

No network, no data migration, no plan mutation, no service activation.
An existing permit is never replaced. The operator supplies the exact
original plan SHA256 and a finite UTC deadline as epoch milliseconds.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import time

from crypto_intelligence_agent.j3_acquisition_permit_d551 import (
    AcquisitionPermit, ORIGINAL_AGE_MS, MAX_ACQUISITION_AGE_MS,
    load_optional_permit, publish_permit_once, permit_evidence,
)
from crypto_intelligence_agent.j3_long_history_d528 import load_plan
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
from crypto_intelligence_agent.market_data import DataValidationError, MarketDataError
from scripts.run_j3_long_history_d528 import owner_lock


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--directory",type=Path,required=True)
    p.add_argument("--expected-plan-sha256",required=True)
    p.add_argument("--issue",action="store_true")
    p.add_argument("--deadline-ms",type=int)
    p.add_argument("--confirm-annual-retrospective-continuity",action="store_true")
    a=p.parse_args(argv)
    try:
        if (a.issue != a.confirm_annual_retrospective_continuity
                or a.issue != (a.deadline_ms is not None)):
            raise DataValidationError("D551 explicit permit issuance required")
        os.umask(0o077)
        home=_private_directory(a.directory)
        if (not home.name.startswith("d528-history") or any(x.startswith("j1-") for x in home.parts)
                or os.geteuid()!=os.getuid() or os.geteuid()==0):
            raise DataValidationError("D551 existing private research owner required")
        with owner_lock(home):
            plan=load_plan(home)
            if plan.source_mode!="public_rest_observed_unverified" or plan.digest!=a.expected_plan_sha256:
                raise DataValidationError("D551 expected original public history plan required")
            now=time.time_ns()//1_000_000
            permit=load_optional_permit(home,plan)
            if a.issue:
                if permit is not None or now<plan.observed_at_ms:
                    raise DataValidationError("D551 permit exists or clock invalid")
                permit=AcquisitionPermit(plan.digest,now,a.deadline_ms)
                publish_permit_once(home,plan,permit)
                if load_optional_permit(home,plan)!=permit:
                    raise DataValidationError("D551 permit readback mismatch")
            deadline=(permit.deadline_ms if permit is not None
                      else plan.observed_at_ms+ORIGINAL_AGE_MS)
            out={"kind":"d551_acquisition_permit","status":"issued" if a.issue else "inspected",
                 "plan_sha256":plan.digest,"permit_present":permit is not None,
                 "original_observation_ms":plan.observed_at_ms,
                 "original_deadline_ms":plan.observed_at_ms+ORIGINAL_AGE_MS,
                 "maximum_deadline_ms":plan.observed_at_ms+MAX_ACQUISITION_AGE_MS,
                 "effective_deadline_ms":deadline,
                 "acquisition_window_open":plan.observed_at_ms<=now<deadline,
                 "plan_modified":False,"public_gets":0,"orders_sent":False,
                 **permit_evidence(permit)}
        print(json.dumps(out,sort_keys=True,separators=(",",":")))
        return 0
    except (MarketDataError,OSError,ValueError,TypeError,ArithmeticError) as exc:
        print(json.dumps({"kind":"d551_acquisition_permit","status":"stopped",
                          "error_type":type(exc).__name__,"public_gets":0,
                          "plan_modified":False,"orders_sent":False},sort_keys=True))
        return 1


if __name__=="__main__":
    raise SystemExit(main())
