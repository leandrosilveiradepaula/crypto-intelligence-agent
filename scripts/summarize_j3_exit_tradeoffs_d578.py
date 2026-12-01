"""Read an existing annual report and print exit trade-offs. No replay or writes."""
import argparse
import json
from pathlib import Path

from crypto_intelligence_agent.j5_annual_research_d552 import read_annual_results
from crypto_intelligence_agent.j3_exit_tradeoffs_d578 import summarize_exit_tradeoffs
from crypto_intelligence_agent.market_data import MarketDataError


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report-directory", required=True, type=Path)
    parser.add_argument("--resolution", required=True, choices=("1h", "5m"))
    args = parser.parse_args(argv)
    try:
        result = summarize_exit_tradeoffs(read_annual_results(args.report_directory, args.resolution))
        print(json.dumps(result, sort_keys=True, separators=(",", ":")))
        return 0
    except (MarketDataError, OSError, ValueError, TypeError, ArithmeticError,
            RecursionError, MemoryError) as exc:
        print(json.dumps({"status": "d578_report_unavailable", "error_type": type(exc).__name__,
                          "orders_sent": False, "profile_modified": False}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
