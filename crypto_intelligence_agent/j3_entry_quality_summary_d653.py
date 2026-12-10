"""D653 aggregate-only interpretation of a checked conditional D529 report.

Compare each veto against its own parent, not unrelated candidate sets.
No accepted path means unavailable P&L, never a winning strategy.
The report's original hash and cohort/pilot scope must be retained by callers.
"""
from dataclasses import asdict
from decimal import Decimal, Context, localcontext
from hashlib import sha256
import json

from .j3_entry_quality_d653 import parse_quality
from .j3_financial_evidence_d542 import summarize_financial_replay, ORDERS
from .market_data import DataValidationError

CTX = Context(prec=128)


def require(ok):
    if not ok:
        raise DataValidationError("D653 inconsistent quality comparison")


def money(value):
    return None if value is None else format(value, "f")


def amount(value, n):
    if n == 0:
        require(value is None)
        return None
    require(type(value) is str)
    d = Decimal(value)
    require(d.is_finite())
    return d


def count(value):
    require(type(value) is int and value >= 0)
    return value


def canonical_value(value):
    return json.loads(json.dumps(value, default=str, allow_nan=False))


def side_totals(row):
    n = count(row["complete_path_count"])
    c = count(row["candidate_count"])
    sides = row["by_side"]
    require(type(sides) is dict and set(sides) == {"LONG", "SHORT"})
    require(sum(count(s["candidate_count"]) for s in sides.values()) == c)
    require(sum(count(s["complete_path_count"]) for s in sides.values()) == n)
    for side, v in sides.items():
        require(v["candidate_count"] == row["directions"][side]
                and v["complete_path_count"] == row["directions"]["covered_"+side])
    for order in ORDERS:
        total = amount(row[order]["conditional_before_funding_quote"], n)
        side_net = [amount(v[order]["conditional_before_funding_quote"],
                           v["complete_path_count"]) for v in sides.values()]
        if n:
            require(sum((x for x in side_net if x is not None), Decimal(0)) == total)
    return {side:{"candidates":v["candidate_count"],"complete":v["complete_path_count"],
                  "pre_funding_quote_by_order":[v[o]["conditional_before_funding_quote"] for o in ORDERS]}
            for side,v in sides.items()}


def compare_quality_report(report, matrix_raw):
    try:
        with localcontext(CTX):
            return _compare(report, matrix_raw)
    except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError) as exc:
        raise DataValidationError("D653 malformed quality comparison report") from exc


def _compare(report, matrix_raw):
    q = parse_quality(matrix_raw)
    meta = report["entry_quality"]
    manifest = report["manifest"]
    require(report["partition"] == "development"
            and meta["development_only"] is True and meta["forecast_verified"] is False
            and meta["signal_bar_excluded_from_room"] is True
            and meta["veto_after_original_trigger_and_cooldown"] is True
            and manifest["entry_quality_sha256"] == sha256(matrix_raw).hexdigest()
            and meta["matrix"] == canonical_value(asdict(q)))
    original = count(meta["original_plan_member_count"])
    evaluated = count(meta["evaluated_non_btc_member_count"])
    pilot = meta["cohort_pilot_only"]
    require(type(pilot) is bool and 1 <= evaluated < original <= 50)
    data = manifest["data"]
    require(type(data) is dict and "BTCUSDT" in data and len(data) == evaluated+1)
    if pilot:
        p = manifest["entry_quality_pilot_symbols"]
        require(type(p) is list and len(p) == evaluated and set(p) == set(data)-{"BTCUSDT"})
    else:
        require(evaluated == original-1 and "entry_quality_pilot_symbols" not in manifest)
    parents = manifest["selected_strategy_names"]
    require(type(parents) is list and bool(parents) and len(set(parents)) == len(parents))
    expected = set(parents)
    for parent in parents:
        for gate in q.gates:
            child = parent+"__"+gate.name
            require(child not in expected)
            expected.add(child)
    # Reuse the existing validator for conditional funding, scenario counts,
    # order-specific stress, monthly accounting and paired exit comparisons.
    financial = summarize_financial_replay(report)
    financial_rows = {(r["horizon_hours"],r["stop_bps"],r["exit_variant"],r["strategy"]):r
                      for r in financial["rows"]}
    comparisons = []
    for cell in report["scenarios"]:
        h,stop,variant=cell["horizon_hours"],cell["stop_bps"],cell.get("exit_variant","owner_baseline")
        rows={r["name"]:r for r in cell["rows"]}
        require(len(rows)==len(cell["rows"]) and set(rows)==expected)
        sides={k:side_totals(r) for k,r in rows.items()}
        for parent in parents:
            b=rows[parent]
            require("entry_quality" not in b)
            n=b["complete_path_count"]
            for gate in q.gates:
                child=parent+"__"+gate.name
                a=rows[child]
                m=a["complete_path_count"]
                v=a["entry_quality"]
                require(v["parent"]==parent and v["gate"]==canonical_value(asdict(gate))
                        and v["checked"]==b["candidate_count"]
                        and v["covered_checked"]==n
                        and v["rejected"]==b["candidate_count"]-a["candidate_count"]>=0
                        and v["covered_rejected"]==n-m>=0
                        and all(a["directions"][k]<=b["directions"][k] for k in b["directions"]))
                order_metrics={}
                for order in ORDERS:
                    x=amount(b[order]["conditional_before_funding_quote"],n)
                    y=amount(a[order]["conditional_before_funding_quote"],m)
                    # An empty accepted set has no estimated expectation.
                    order_metrics[order]={
                        "parent_total_pre_funding_quote":money(x),
                        "accepted_total_pre_funding_quote":money(y),
                        "parent_mean_per_complete_path_quote":money(x/n) if n else None,
                        "accepted_mean_per_complete_path_quote":money(y/m) if m else None,
                        "accepted_net_per_original_complete_opportunity_quote":money(y/n) if m else None,
                        "accepted_minus_parent_total_quote":money(y-x) if m else None,
                        "mean_improved":y/m>x/n if m else None,
                        "total_improved":y>x if m else None}
                fa=financial_rows[(h,stop,variant,child)]
                fb=financial_rows[(h,stop,variant,parent)]
                comparisons.append({"parent":parent,"gate":gate.name,"strategy":child,
                    "horizon_hours":h,"stop_bps":stop,"exit_variant":variant,
                    "parent_candidates":b["candidate_count"],"accepted_candidates":a["candidate_count"],
                    "parent_complete":n,"accepted_complete":m,
                    "accepted_fraction_complete":money(Decimal(m)/n) if n else None,
                    "status":"nonempty_subset" if m else "no_accepted_complete_paths",
                    "orders":order_metrics,
                    "mean_improved_in_both_orders":all(x["mean_improved"] for x in order_metrics.values()) if m else None,
                    "total_improved_in_both_orders":all(x["total_improved"] for x in order_metrics.values()) if m else None,
                    "parent_conditional_funding_range_quote":fb["full_match_conditional_net_range_quote"],
                    "accepted_conditional_funding_range_quote":fa["full_match_conditional_net_range_quote"],
                    "parent_by_side":sides[parent],"accepted_by_side":sides[child]})
    require(len(comparisons)==len(report["scenarios"])*len(parents)*len(q.gates))
    return {"schema_version":"d653-quality-comparison-v1","cohort_pilot_only":pilot,
            "evaluated_non_btc_member_count":evaluated,"original_plan_member_count":original,
            "plan_sha256":manifest["plan_sha256"],"quality_matrix_sha256":manifest["entry_quality_sha256"],
            "scenario_count":financial["scenario_count"],"gate_comparison_count":len(comparisons),
            "no_accepted_complete_paths":sum(r["accepted_complete"]==0 for r in comparisons),
            "mean_improved_both_orders_count":sum(r["mean_improved_in_both_orders"] is True for r in comparisons),
            "total_improved_both_orders_count":sum(r["total_improved_in_both_orders"] is True for r in comparisons),
            "method":"same_parent_path_subset_observational_no_reinvestment",
            "winner_selected":False,"portfolio_simulated":False,
            "independent_validation":False,"orders_sent":False,"comparisons":comparisons}
