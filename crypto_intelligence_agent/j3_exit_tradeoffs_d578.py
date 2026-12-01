"""D578: compare exit policies without replay or automated selection.

Only consume a D552 projection produced by the existing validated reader.
Counts describe strategy/horizon cells, not independent trades or p-values.
"""
from collections import Counter
from decimal import Decimal, Context, localcontext
from itertools import combinations
import re

from .market_data import DataValidationError

ORDERS = ("adverse_first", "favorable_first")
OUTCOMES = ("left", "right", "mixed_or_equal", "unavailable")
STRESS = ("50", "100", "150")


def require(ok):
    if not ok:
        raise DataValidationError("D578 inconsistent exit comparison")


def count(x):
    require(type(x) is int and x >= 0)
    return x


def amount(x):
    require(type(x) is str and re.fullmatch(r"-?[0-9]{1,100}(?:\.[0-9]{1,100})?", x))
    return Decimal(x)


def direction(deltas):
    """Agreement in both orders, with one strict improvement sufficient."""
    if all(x >= 0 for x in deltas) and any(x > 0 for x in deltas):
        return "left"
    if all(x <= 0 for x in deltas) and any(x < 0 for x in deltas):
        return "right"
    return "mixed_or_equal"


def cell(a, b, pair):
    n = count(pair["complete_trade_paths"])
    require(n == count(a["complete_trade_paths"]) == count(b["complete_trade_paths"]))
    for k in ("candidate_count", "missing_trade_paths"):
        require(count(a[k]) == count(b[k]))
    require(n + a["missing_trade_paths"] == a["candidate_count"])
    if pair["status"] == "full_match_conditional_comparison":
        require(n > 0)
        lo, hi = map(amount, pair["left_minus_right_quote"])
        require(lo <= hi)
        net = "left" if lo > 0 else "right" if hi < 0 else "mixed_or_equal"
        for row in (a, b):
            require(row["conditional_net_range_quote"] is not None)
            require(all(row["orders"][o]["funding_matched_paths"] == n
                        and row["orders"][o]["funding_unavailable_paths"] == 0
                        for o in ORDERS))
    else:
        require(pair["status"] == "insufficient_paired_funding_evidence"
                and pair["left_minus_right_quote"] is None)
        net = "unavailable"
    realized = "unavailable"
    if n:
        realized = direction([
            amount(a["orders"][o]["pre_funding_realized_after_cost_quote"])
            - amount(b["orders"][o]["pre_funding_realized_after_cost_quote"])
            for o in ORDERS
        ])
    risk = {}
    for limit in STRESS:
        complete = n > 0
        deltas = []
        for o in ORDERS:
            x, y = (row["orders"][o]["stress"][limit] for row in (a, b))
            for s in (x, y):
                require(count(s["evaluated"]) + count(s["unavailable"]) == n
                        and count(s["possible_breaches"]) <= s["evaluated"])
                complete = complete and s["evaluated"] == n
            # Lower count of possible breaches is preferable.
            deltas.append(y["possible_breaches"] - x["possible_breaches"])
        risk[limit] = direction(deltas) if complete else "unavailable"
    return {"conditional_net": net, "realized_pre_funding": realized,
            "stress_possible_breaches": risk}


def aggregate(cells):
    def tally(values):
        c = Counter(values)
        return {k: c[k] for k in OUTCOMES}

    return {
        "comparison_cells": len(cells),
        "conditional_net": tally(c["conditional_net"] for c in cells),
        "realized_pre_funding": tally(c["realized_pre_funding"] for c in cells),
        "stress_possible_breaches": {
            limit: tally(c["stress_possible_breaches"][limit] for c in cells)
            for limit in STRESS
        },
        # Joint counts, not an arbitrary score or rank. Strict net improvement
        # and risk improvement with agreement across reference orders; missing stays missing.
        "joint_net_and_stress_improvement": {
            limit: {side: sum(c["conditional_net"] == side
                              and c["stress_possible_breaches"][limit] == side
                              for c in cells) for side in ("left", "right")}
            for limit in STRESS
        },
    }


def scenario_profile(rows):
    """Describe residual dependence without treating a mark as a fill."""
    signs = Counter()
    realized_negative = positive_with_negative_realized = marked_positive = missing = 0
    for row in rows:
        n = count(row["complete_trade_paths"])
        bounds = row["conditional_net_range_quote"]
        if bounds is None:
            sign = "unavailable"
        else:
            require(n > 0)
            lo, hi = map(amount, bounds)
            require(lo <= hi)
            sign = "positive" if lo > 0 else "negative" if hi < 0 else "mixed_or_zero"
        signs[sign] += 1
        if not n:
            missing += 1
            continue
        negative = all(amount(row["orders"][o]["pre_funding_realized_after_cost_quote"]) < 0
                       for o in ORDERS)
        open_positive = all(amount(row["orders"][o]["pre_funding_open_after_assumed_exit_cost_quote"]) > 0
                            for o in ORDERS)
        realized_negative += negative
        positive_with_negative_realized += sign == "positive" and negative
        marked_positive += sign == "positive" and negative and open_positive
    return {
        "scenario_count": len(rows),
        "conditional_net_signs": {k: signs[k] for k in (
            "positive", "negative", "mixed_or_zero", "unavailable")},
        "realized_pre_funding_negative_both_orders": realized_negative,
        "positive_conditional_net_and_negative_realized_both_orders": positive_with_negative_realized,
        "positive_net_negative_realized_and_positive_mark_both_orders": marked_positive,
        "no_complete_trade_paths": missing,
    }


def summarize_exit_tradeoffs(projection):
    """Summarize all unordered exit contrasts in the same annual report."""
    try:
        with localcontext(Context(prec=256)):
            return _summarize(projection)
    except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError) as exc:
        raise DataValidationError("D578 malformed annual projection") from exc


def _summarize(p):
    require(p["schema_version"] == "d552-annual-results-v1"
            and p["status"] == "annual_report_available"
            and p["partition"] == "development"
            and p["resolution"] in ("1h", "5m")
            and p["requested_days"] == 365 and p["scenario_count"] == 240
            and p["stop_bps"] == 150 and p["leverage"] == 50
            and p["public_gets"] == 0
            and all(p[k] is False for k in ("winner_selected", "portfolio_simulated",
                "liquidation_verified", "funding_calendar_verified",
                "out_of_sample_results_validated", "profile_modified", "orders_sent")))
    require(re.fullmatch(r"[0-9a-f]{64}", p["source_report_sha256"]))
    require(p["paired_exit_comparison_method"]
            == "same_report_same_strategy_horizon_stop_full_funding_match_both_orders")
    names = sorted(x["id"] for x in p["strategies"])
    variants = sorted(x["id"] for x in p["exit_variants"])
    require(len(names) == len(set(names)) == 8
            and len(variants) == len(set(variants)) == 6)
    horizons = p["horizons_hours"]
    require(horizons == [48, 168, 720, 1440, 2160])
    rows = {(x["strategy"], x["horizon_hours"], x["exit_variant"]): x for x in p["rows"]}
    require(len(rows) == len(p["rows"]) == 240
            and set(rows) == {(s, h, v) for s in names for h in horizons for v in variants})
    pairs = {}
    for q in p["paired_exit_comparisons"]:
        s, h, left, right = (q[k] for k in ("strategy", "horizon_hours", "left_exit", "right_exit"))
        key = (s, h, left, right)
        require(s in names and h in horizons and left in variants and right in variants
                and left < right and q["stop_bps"] == p["stop_bps"] and key not in pairs)
        pairs[key] = cell(rows[s, h, left], rows[s, h, right], q)
    require(len(pairs) == 600)
    contrasts = []
    for left, right in combinations(variants, 2):
        by_horizon = []
        all_cells = []
        for h in horizons:
            cells = [pairs[s, h, left, right] for s in names]
            all_cells.extend(cells)
            by_horizon.append({"horizon_hours": h, **aggregate(cells)})
        contrasts.append({"left_exit": left, "right_exit": right,
                          "by_horizon": by_horizon, "all_horizons": aggregate(all_cells),
                          "by_strategy": [{"strategy": s, **aggregate(
                              [pairs[s, h, left, right] for h in horizons])} for s in names]})
    profiles = []
    for variant in variants:
        profiles.append({
            "exit_variant": variant,
            "all_horizons": scenario_profile([rows[s, h, variant] for s in names for h in horizons]),
            "by_horizon": [{"horizon_hours": h, **scenario_profile(
                [rows[s, h, variant] for s in names])} for h in horizons],
        })
    return {"schema_version": "d578-exit-tradeoffs-v1",
            "source_report_sha256": p["source_report_sha256"],
            "resolution": p["resolution"], "partition": "development",
            "requested_days": p["requested_days"], "leverage": p["leverage"],
            "stop_bps": p["stop_bps"], "scenario_count": 240,
            "comparison_cells": 600, "contrasts": contrasts, "exit_profiles": profiles,
            "method": "same_report_cells_not_independent_trades",
            "stress_requires_complete_evidence_both_orders": True,
            "realized_pre_funding_not_net_profit": True,
            "winner_selected": False, "portfolio_simulated": False,
            "liquidation_verified": False, "out_of_sample_results_validated": False,
            "orders_sent": False, "profile_modified": False, "public_gets": 0}
