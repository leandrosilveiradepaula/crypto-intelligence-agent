"""Read only bounded aggregate PAPER risk diagnostics from an existing receipt."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import stat

from crypto_intelligence_agent.j4_durable_paper_risk_d452 import bounded_risk_diagnostics
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import _owner_file, _private_directory
from crypto_intelligence_agent.market_data import DataValidationError

_NAME = "paper-last-public-lease-d459.json"
_MAX_BYTES = 8192


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key")
        obj[key] = value
    return obj


def audit(directory: Path, *, confirmed: bool = False) -> dict:
    """Return fixed counts only; no orders, mutations, identifiers or paths."""
    result = {"status": "private_audit_not_confirmed", "risk_diagnostics_d639": None,
              "lease_observed_at_ms": None, "orders_sent": False}
    if confirmed is not True:
        return result
    result["status"] = "private_audit_unavailable"
    try:
        home = _private_directory(directory)
        fd = _owner_file(home, _NAME)
        try:
            before = os.fstat(fd)
            if not 2 <= before.st_size <= _MAX_BYTES:
                return result
            raw = os.read(fd, _MAX_BYTES + 1)
            after = os.fstat(fd)
            current = (home / _NAME).lstat()
            if (len(raw) != before.st_size or before.st_size != after.st_size
                    or before.st_mtime_ns != after.st_mtime_ns
                    or (before.st_dev, before.st_ino) != (after.st_dev, after.st_ino)
                    or (current.st_dev, current.st_ino) != (before.st_dev, before.st_ino)
                    or not stat.S_ISREG(current.st_mode) or (home / _NAME).is_symlink()):
                return result
        finally:
            os.close(fd)
        data = json.loads(raw.decode("ascii"), object_pairs_hook=_unique)
        if (type(data) is not dict
                or data.get("schema_version") != "d459-operator-public-lease-diagnostic-v1"
                or data.get("primary_result") != "returned"
                or data.get("real_orders_sent") is not False
                or data.get("protected_positions_at_venue") is not False
                or type(data.get("observed_at_ms")) is not int
                or not 1_600_000_000_000 <= data["observed_at_ms"] <= 4_102_444_800_000):
            return result
        details = bounded_risk_diagnostics(data.get("risk_diagnostics_d639"))
        if details is None:
            result["status"] = "risk_detail_not_recorded_or_invalid"
            return result
        result.update(status="risk_detail_available", risk_diagnostics_d639=details,
                      lease_observed_at_ms=data["observed_at_ms"])
        return result
    except (OSError, ValueError, TypeError, UnicodeError, DataValidationError):
        return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paper-directory", required=True, type=Path)
    parser.add_argument("--confirm-private-readonly-audit", action="store_true")
    args = parser.parse_args(argv)
    result = audit(args.paper_directory, confirmed=args.confirm_private_readonly_audit)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0 if result["status"] == "risk_detail_available" else 65


if __name__ == "__main__":
    raise SystemExit(main())
