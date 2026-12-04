"""D595: explicit development-only exclusions; never manufacture candles.

The versioned evidence describes archived observations, not a provider
guarantee that no trade occurred. Publication of its exact reviewed code and
evidence is a separate administrative gate. Ordinary D547 stays strict.
"""
from datetime import date, datetime, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import re

from .j3_gap_quarantine_d587 import TradeGapLedger, canonical
from .j3_long_history_d528 import read_window
from .j3_mark_campaign_d547 import replay_readiness
from .market_data import DataValidationError

FIVE = 300_000
DAY = 86_400_000
SCHEMA = "d595-reviewed-development-trade-gaps-v1"
READY = "ready_with_reviewed_development_gaps"
EVIDENCE = Path(__file__).resolve().parents[1] / "docs/examples/d595_reviewed_development_gaps.json"
_SHA = re.compile(r"[0-9a-f]{64}\Z")
_ROW_KEYS = {"symbol", "start_ms", "end_ms", "missing_rows", "response_sha256",
             "archive_day", "archive_sha256", "archive_trade_rows",
             "archive_compressed_bytes", "first_archived_trade_ms", "archived_trades_in_gap"}


def require(ok):
    if not ok:
        raise DataValidationError("D595 reviewed development gap evidence rejected")


def is_sha(s):
    return type(s) is str and _SHA.fullmatch(s) is not None


def read_evidence():
    require(EVIDENCE.is_file() and not EVIDENCE.is_symlink())
    with EVIDENCE.open("rb") as stream:
        raw = stream.read(16_385)
    require(0 < len(raw) <= 16_384)
    try:
        d = json.loads(raw)
        require(type(d) is dict and canonical(d) == raw
                and set(d) == {"schema", "plan_sha256", "gap_ledger_sha256",
                               "requested_days", "trade_saved", "trade_expected",
                               "evidence_issue_comment", "ranges"}
                and d["schema"] == SCHEMA and d["requested_days"] == 365
                and is_sha(d["plan_sha256"]) and is_sha(d["gap_ledger_sha256"])
                and all(type(d[k]) is int for k in
                        ("trade_saved", "trade_expected", "evidence_issue_comment"))
                and 0 < d["trade_saved"] < d["trade_expected"]
                and d["evidence_issue_comment"] > 0
                and type(d["ranges"]) is list and 1 <= len(d["ranges"]) <= 128)
        return d, sha256(raw).hexdigest()
    except (ValueError, TypeError, KeyError, UnicodeError, RecursionError) as exc:
        raise DataValidationError("D595 malformed evidence") from exc


def evidence_applies(plan):
    d, _ = read_evidence()
    return plan.digest == d["plan_sha256"]


def verified_development_gaps(home, plan):
    """Caller holds owner lock; reads only the reviewed development intervals."""
    d, proof_sha = read_evidence()
    require(plan.digest == d["plan_sha256"]
            and plan.source_mode == "public_rest_observed_unverified")
    ledger = TradeGapLedger(home, plan)
    summary = ledger.summary()
    missing = d["trade_expected"] - d["trade_saved"]
    require(summary["gap_ledger_sha256"] == d["gap_ledger_sha256"]
            and summary["observed_deferred_rows_at_capture"] == missing
            and len(d["ranges"]) == len(ledger.rows))
    actual = {(x["symbol"], x["start_ms"], x["end_ms"], x["response_sha256"])
              for x in ledger.rows}
    seen = set()
    total = 0
    members = dict(plan.members)
    dev_start, dev_end = plan.cutoff_ms - 365*DAY, plan.cutoff_ms - 36*DAY
    try:
        for x in d["ranges"]:
            require(type(x) is dict and set(x) == _ROW_KEYS
                    and type(x["symbol"]) is str and x["symbol"] in members
                    and all(type(x[k]) is int for k in ("start_ms", "end_ms",
                        "missing_rows", "archive_trade_rows", "archive_compressed_bytes",
                        "archived_trades_in_gap"))
                    and is_sha(x["response_sha256"]) and is_sha(x["archive_sha256"])
                    and x["archived_trades_in_gap"] == 0
                    and x["archive_trade_rows"] > 0 and x["archive_compressed_bytes"] > 0)
            a, b = x["start_ms"], x["end_ms"]
            first = max(dev_start, ((members[x["symbol"]]+FIVE-1)//FIVE)*FIVE)
            # Only absent prefixes, never internal omissions or reserved gaps.
            require(first == a and a % FIVE == b % FIVE == 0
                    and dev_start <= a < b and b+FIVE <= dev_end
                    and x["missing_rows"] == (b-a)//FIVE > 0)
            day = date.fromisoformat(x["archive_day"])
            day_ms = int(datetime(day.year, day.month, day.day, tzinfo=timezone.utc).timestamp())*1000
            require(type(x["first_archived_trade_ms"]) is str
                    and len(x["first_archived_trade_ms"]) <= 32)
            t = Decimal(x["first_archived_trade_ms"])
            require(t.is_finite() and day_ms <= a < b <= t < day_ms+DAY)
            key = (x["symbol"], a, b, x["response_sha256"])
            require(key in actual and key not in seen)
            seen.add(key)
            require(not read_window(home, plan, x["symbol"], "5m", a, b, allow_gaps=True))
            following = read_window(home, plan, x["symbol"], "5m", b, b+FIVE)
            require(len(following) == 1 and following[0].open_time_ms == b)
            total += x["missing_rows"]
    except (ValueError, TypeError, KeyError, ArithmeticError) as exc:
        raise DataValidationError("D595 invalid reviewed gap interval") from exc
    require(seen == actual and total == missing)
    return {"schema": SCHEMA, "evidence_sha256": proof_sha,
            "plan_sha256": plan.digest, "gap_ledger_sha256": d["gap_ledger_sha256"],
            "evidence_issue_comment": d["evidence_issue_comment"],
            "trade_saved": d["trade_saved"], "trade_expected": d["trade_expected"],
            "reviewed_development_missing_rows": missing,
            "reviewed_development_missing_ranges": len(seen),
            "archive_no_trades_observed_in_reviewed_ranges": True,
            "archive_completeness_verified": False,
            "canonical_trade_coverage_complete": False,
            "synthetic_candles": False, "partition": "development",
            "orders_sent": False}


def reviewed_readiness(*, home, plan, trade, mark, funding):
    original = replay_readiness(digest=plan.digest, trade=trade, mark=mark, funding=funding)
    if trade["missing_candles"] == 0 or not evidence_applies(plan):
        return original
    proof = verified_development_gaps(home, plan)
    require((trade["saved_candles"], trade["expected_candles"], trade["missing_candles"]) ==
            (proof["trade_saved"], proof["trade_expected"],
             proof["reviewed_development_missing_rows"]))
    # This is intentionally stronger than legacy D547's queried-gap semantics:
    # full canonical mark coverage, no deferred/observed missing mark rows.
    full_mark = (original["mark_saved"] == original["mark_expected_390d"]
                 and original["mark_missing_windows"] == 0
                 and original["mark_gap_windows"] == 0
                 and original["deferred_mark_windows"] == 0
                 and original["deferred_mark_observed_rows"] == 0
                 and original["deferred_mark_missing_rows"] == 0)
    # A quarantined page is still excluded from canonical saved_rows. If
    # ALL otherwise unqueried pages are the validated deferred observations
    # and every missing timestamp precedes the actual D529 derivative read
    # start (in-year absences additionally require the reviewed D595 prefix),
    # the required mark interval is covered. Never waive an exposure-time gap.
    preperiod = None
    deferred = original["deferred_mark_windows"]
    observed = original["deferred_mark_observed_rows"]
    absent = original["deferred_mark_missing_rows"]
    if (not full_mark and deferred>0
            and original["mark_missing_windows"]==deferred
            and original["mark_gap_windows"]==0
            and original["mark_saved"]+observed+absent==original["mark_expected_390d"]):
        from .j3_derivatives_history_d536 import verified_preperiod_mark_gaps
        candidate=verified_preperiod_mark_gaps(home,plan)
        if candidate is not None:
            require((candidate["deferred_pages"],candidate["observed_rows"],
                     candidate["missing_rows"])==(deferred,observed,absent))
            preperiod=candidate
    full_funding = (original["funding_query_complete"] == original["funding_planned"]
                    and funding["status"] == "query_coverage_complete")
    return {**original, "status": READY if (full_mark or preperiod is not None) and full_funding else "incomplete",
            **({"reviewed_preperiod_mark_evidence":preperiod} if preperiod is not None else {}),
            "reviewed_trade_gap_evidence": proof,
            "canonical_trade_coverage_complete": False}


def reviewed_preflight_from_disk(home, plan, wall_ms):
    from .j3_derivatives_history_d536 import collect_derivatives, trade_coverage
    def coverage(kind):
        return collect_derivatives(home=home, plan=plan, days=365, kind=kind,
                                   wall_ms=wall_ms, budget=50)
    return reviewed_readiness(home=home, plan=plan,
                              trade=trade_coverage(home, plan, 365, "5m"),
                              mark=coverage("mark-5m"), funding=coverage("funding"))
