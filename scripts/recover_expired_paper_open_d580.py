"""D580: inspect or cancel exactly one expired unfilled local PAPER OPEN."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import time

from crypto_intelligence_agent.j4_automatic_entry_materializer_d448 import recover_expired_paper_open
from crypto_intelligence_agent.market_data import MarketDataError


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--paper-directory", type=Path, required=True)
    p.add_argument("--expected-created-at-ms", type=int, required=True)
    p.add_argument("--expected-units", type=Decimal, required=True)
    p.add_argument("--confirm-expired-paper-cancel", action="store_true")
    a = p.parse_args(argv)
    try:
        out = recover_expired_paper_open(
            private_paper_directory=a.paper_directory,
            expected_created_at_ms=a.expected_created_at_ms, expected_units=a.expected_units,
            as_of_ms=time.time_ns()//1_000_000, apply=a.confirm_expired_paper_cancel)
        print(json.dumps(out, sort_keys=True, separators=(",", ":")))
        return 0
    except (MarketDataError, OSError, ValueError, TypeError, ArithmeticError) as exc:
        print(json.dumps({"status":"paper_expiry_repair_denied","error_type":type(exc).__name__,
                          "orders_sent":False}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
