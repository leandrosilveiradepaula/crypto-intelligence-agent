"""Read-only closed PAPER funding reconciliation against an existing D536 plan."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _private_directory
from crypto_intelligence_agent.j4_paper_funding_reconciliation_d586 import read_closed_position_funding
from crypto_intelligence_agent.market_data import DataValidationError
from crypto_intelligence_agent.paper_position_inspection import _read_database
from crypto_intelligence_agent.paper_position_reservations import _TABLES, _VERSION


def run(*, paper_directory: Path, history_directory: Path, resolution: str,
        confirm_owner_readonly: bool):
    if confirm_owner_readonly is not True:
        raise DataValidationError("D586 explicit owner read-only confirmation required")
    home=_private_directory(paper_directory)
    with _read_database(home/"paper-positions.sqlite",_TABLES,"paper_position_meta",_VERSION) as db:
        ids=tuple(x[0] for x in db.execute("SELECT position_id FROM paper_positions ORDER BY position_id LIMIT 129"))
    if len(ids)>128:
        raise DataValidationError("D586 explicit bounded position batch required")
    rows=[read_closed_position_funding(paper_directory=home,history_directory=history_directory,
               position_id=pid,resolution=resolution) for pid in ids]
    return {"schema_version":"d586-owner-funding-reconciliation-v1",
            "positions_checked":len(rows),"status_counts":dict(Counter(r["status"] for r in rows)),
            "positions":rows,"funding_calendar_verified":False,"funding_settlement_verified":False,
            "orders_sent":False,"public_gets":0,"profile_modified":False}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper-directory",type=Path,required=True)
    parser.add_argument("--history-directory",type=Path,required=True)
    parser.add_argument("--resolution",choices=("1h","5m"),default="1h")
    parser.add_argument("--confirm-owner-readonly",action="store_true")
    print(json.dumps(run(**vars(parser.parse_args())),ensure_ascii=True,sort_keys=True))
