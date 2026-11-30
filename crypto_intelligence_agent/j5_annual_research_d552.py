"""D552: private, read-only projections of existing annual research reports.

No download, replay, portfolio inference, ranking or configuration mutation.
The HTTP client chooses only a known report resolution, never a filename.
"""
from __future__ import annotations

from decimal import Context, Decimal, localcontext
from hashlib import sha256
import re

from .j3_financial_evidence_d542 import summarize_financial_replay
from .j3_frozen_validation_d549 import decode_json
from .j3_resolution_comparison_d550 import (
    HORIZONS, STRESS, MAX_REPORT_BYTES, compare_annual_reports,
)
from .j4_private_paper_ws_operator_d425 import _private_directory
from .market_data import DataValidationError
from scripts.compare_j3_annual_resolution_d550 import read_private_report

SCHEMA = "d552-annual-results-v1"
_ANNUAL = re.compile(r"annual-[0-9]{8}T[0-9]{6}-[0-9]{1,12}\.json\Z")
_ORDERS = ("adverse_first", "favorable_first")


def _require(ok):
    if not ok:
        raise DataValidationError("D552 incompatible annual research report")


def _label(value, fallback):
    if value is None:
        return fallback
    _require(type(value) is str and 0 < len(value) <= 160
             and not any(ord(c) < 32 or ord(c) == 127 for c in value))
    return value


def _select_report(directory, resolution):
    home = _private_directory(directory)
    if resolution == "5m":
        return home / "annual5m-d547.json"
    _require(resolution == "1h")
    names = sorted(p.name for p in home.iterdir() if _ANNUAL.fullmatch(p.name))
    _require(len(names) == 1)
    return home / names[0]


def _catalog(report, names, variants):
    labels = {}
    for case in report["scenarios"]:
        for row in case["rows"]:
            name = row["name"]
            label = _label(row.get("label"), name)
            _require(labels.setdefault(name, label) == label)
    _require(set(labels) == set(names))
    exit_labels = {}
    for variant in variants:
        entry = report.get("exit_variants", {}).get(variant, {})
        exit_labels[variant] = _label(entry.get("label"), variant)
    return {
        "strategies": [{"id": n, "label": labels[n]} for n in names],
        "exit_variants": [{"id": v, "label": exit_labels[v]} for v in variants],
    }


def project_annual_report(raw, resolution):
    """Validate financial evidence and emit only the display contract."""
    try:
        report = decode_json(raw, MAX_REPORT_BYTES)
        _require(resolution in ("1h", "5m")
                 and report.get("resolution") == resolution
                 and report.get("requested_days") == 365
                 and report.get("partition") == "development"
                 and report.get("separate_open_mark") is True
                 and report.get("horizons_hours") == list(HORIZONS)
                 and report.get("maintenance_stress_bps") == list(STRESS)
                 and report.get("stop_grid_bps") == [150]
                 and report.get("scenario_count") == 240)
        summary = summarize_financial_replay(report)
        rows = summary["rows"]
        names = sorted({x["strategy"] for x in rows})
        variants = sorted({x["exit_variant"] for x in rows})
        _require(len(names) == 8 and len(variants) == 6
                 and {(x["strategy"], x["exit_variant"], x["horizon_hours"])
                      for x in rows} ==
                 {(n, v, h) for n in names for v in variants for h in HORIZONS}
                 and len(rows) == 240)
        catalog = _catalog(report, names, variants)
        entries = []
        counts = {s: 0 for s in ("positive", "negative", "mixed", "unavailable")}
        by_horizon = {str(h): dict(counts) for h in HORIZONS}
        for x in rows:
            bounds = x["full_match_conditional_net_range_quote"]
            sign = ("unavailable" if bounds is None else
                    "positive" if Decimal(bounds[0]) > 0 else
                    "negative" if Decimal(bounds[1]) < 0 else "mixed")
            counts[sign] += 1
            by_horizon[str(x["horizon_hours"])][sign] += 1
            item = {k: x[k] for k in ("strategy", "exit_variant", "horizon_hours",
                                     "candidate_count", "complete_trade_paths",
                                     "missing_trade_paths", "monthly_entry_cohorts")}
            with localcontext(Context(prec=128)):
                mean = ([format((Decimal(v) / x["complete_trade_paths"]).quantize(
                    Decimal(".000000000001")), "f") for v in bounds]
                    if bounds is not None and x["complete_trade_paths"] else None)
            item.update({"conditional_net_range_quote": bounds,
                         "conditional_mean_per_complete_path_quote": mean, "sign": sign,
                         "orders": {}})
            for order in _ORDERS:
                v = x["orders"][order]
                item["orders"][order] = {k: v[k] for k in (
                    "funding_matched_paths", "funding_unavailable_paths",
                    "observed_funding_cost_interval_quote",
                    "open_at_horizon", "pre_funding_realized_after_cost_quote",
                    "pre_funding_open_after_assumed_exit_cost_quote")}
                item["orders"][order]["stress"] = {
                    bps: {k: a[k] for k in ("evaluated", "possible_breaches", "unavailable")}
                    for bps, a in v["stress"].items()}
            entries.append(item)
        pairs = summary["paired_exit_comparisons"]
        # Every pair uses the existing D542 same-report comparison, not
        # subtraction across strategies/resolutions or partially matched paths.
        _require(len(pairs) == 600)
        return {"schema_version": SCHEMA, "status": "annual_report_available",
                "resolution": resolution, "partition": "development",
                "requested_days": 365, "scenario_count": 240,
                "source_report_sha256": sha256(raw).hexdigest(),
                "sign_counts": counts, "sign_counts_by_horizon": by_horizon,
                "horizons_hours": list(HORIZONS), **catalog,
                "stop_bps": 150, "leverage": 50,
                "funding_calendar_verified": False, "liquidation_verified": False,
                "portfolio_simulated": False, "out_of_sample_results_validated": False,
                "winner_selected": False, "profile_modified": False,
                "orders_sent": False, "public_gets": 0, "rows": entries,
                "paired_exit_comparisons": pairs,
                "paired_exit_comparison_method": summary["comparison_method"]}
    except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError, RecursionError) as exc:
        raise DataValidationError("D552 malformed annual report") from exc


def project_annual_comparison(hourly_raw, fine_raw):
    """D553: reuse D550, never infer equal path membership or a paired delta."""
    try:
        result = compare_annual_reports(hourly_raw, fine_raw)
        rows = result["rows"]
        names = sorted({x["strategy"] for x in rows})
        variants = sorted({x["exit_variant"] for x in rows})
        _require(len(rows) == 240 and len(names) == 8 and len(variants) == 6)
        coarse = decode_json(hourly_raw, MAX_REPORT_BYTES)
        catalog = _catalog(coarse, names, variants)
        return {
            **{k: result[k] for k in (
                "hourly_report_sha256", "five_minute_report_sha256", "scenario_count",
                "same_hourly_inputs_and_configuration", "same_observed_funding_inputs",
                "path_membership_independently_verified", "paired_effect_estimated",
                "comparison_scope", "coverage_by_horizon",
                "conditional_sign_transitions_by_horizon", "winner_selected",
                "liquidation_verified", "funding_calendar_verified",
                "out_of_sample_results_validated", "portfolio_simulated",
                "public_gets", "orders_sent", "rows")},
            "schema_version": "d553-annual-comparison-view-v1",
            "status": "annual_comparison_available", "resolution": "comparison",
            "partition": "development", "requested_days": 365,
            "horizons_hours": list(HORIZONS), "stop_bps": 150, "leverage": 50,
            "profile_modified": False, **catalog,
        }
    except (KeyError, TypeError, ValueError, ArithmeticError, AttributeError, RecursionError) as exc:
        raise DataValidationError("D553 malformed comparison projection") from exc


def read_annual_results(directory, resolution):
    if resolution == "comparison":
        hourly = read_private_report(_select_report(directory, "1h"))
        fine = read_private_report(_select_report(directory, "5m"))
        return project_annual_comparison(hourly, fine)
    return project_annual_report(read_private_report(_select_report(directory, resolution)),
                                 resolution)
