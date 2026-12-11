"""D487 - local, owner-only PAPER profile controls and historical preview.

Separate from production J5 8765. No websocket, exchange orders, account
credentials, real trading or service management. Server binds only loopback
on 8766, and only with explicit opt-in and an already owned 0600 D453 file.
POST edits apply only to a subsequent D453 session, never held positions.
"""
from __future__ import annotations

import argparse
from decimal import Decimal
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import time

from crypto_intelligence_agent.market_data import DataValidationError, DataGapError, MarketDataError
from crypto_intelligence_agent.j5_annual_research_d552 import read_annual_results
from crypto_intelligence_agent.synthetic_margin_envelope import SyntheticMarginBasis
from crypto_intelligence_agent.j3_intrahour_replay_d518 import read_latest_intrahour
from crypto_intelligence_agent.j3_local_research_job_d522 import ResearchJob, ResearchBusy
from crypto_intelligence_agent.j3_cross_benchmark_queue_d660 import CrossBenchmarkQueue
from crypto_intelligence_agent.j3_research_archive_d572 import ResearchArchive
from crypto_intelligence_agent.j3_paper_scorecard_d511 import paper_closed_scorecard
from crypto_intelligence_agent.j3_retrospective_warmup_d516 import read_latest_supplement
from crypto_intelligence_agent.j3_archived_strategy_comparison_d512 import (
    compare_archived_strategies, read_comparison_archives,
)
from crypto_intelligence_agent.paper_closed_route_archive_d502 import (
    read_closed_route_archive,
)
from scripts.inspect_paper_positions import multi_paper_snapshot
from crypto_intelligence_agent.paper_position_inspection import inspect_paper_positions
from crypto_intelligence_agent.paper_profile_d487 import save, snapshot
from crypto_intelligence_agent.paper_entry_control_d645 import read_entry_control, change_entry_control
from crypto_intelligence_agent.j2_rest_n50_history_d461 import (
    reopen_frozen_rest_n50_for_research, research_rest_n50_24h,
)
from crypto_intelligence_agent.j4_private_paper_ws_operator_d425 import (
    _private_directory, load_private_paper_routes,
)
from scripts.run_j2_j4_public_paper_resident_d453 import read_owner_paper_policy
from crypto_intelligence_agent.paper_order_store import (
    SQLitePaperOrderJournal, _TABLES as ORDER_TABLES,
    _VERSION as ORDER_VERSION,
)
from crypto_intelligence_agent.paper_position_inspection import _read_database, inspect_paper_position
from crypto_intelligence_agent.j5_owner_paper_positions_d446 import (
    read_owner_paper_positions, OwnerPaperPositionsUnavailable,
)
from crypto_intelligence_agent.paper_position_reservations import (
    _TABLES as POSITION_TABLES, _VERSION as POSITION_VERSION,
)
from crypto_intelligence_agent.j5_resident_paper_status_d456 import (
    read_resident_paper_status, ResidentPaperStatusUnavailable,
)
from crypto_intelligence_agent.j5_paper_decision_funnel_d509 import (
    read_paper_decision_funnel, PaperDecisionUnavailable,
)

HOST, PORT = "127.0.0.1", 8766
HTML = Path(__file__).resolve().parents[1] / "web/app/profile-lab.html"
JS = Path(__file__).resolve().parents[1] / "web/app/profile-lab.js"
ANNUAL_JS = JS.with_name("annual-results.js")
_NAME = re.compile(r"rest-history-d461-[0-9a-f]{18}-([0-9]{13})(?:-w([0-9]{2,3}))?[.]json\Z")
_MAX_SESSION_POSITIONS = 50  # recent history; older active positions are always pinned
_MAX_HISTORY_ROWS = 4096


def _strategy_comparison(*, paper_file: Path, history_directory: Path,
                         ema_periods: tuple[int, int, int], now_ms: int,
                         retrospective: bool = False,
                         horizon_hours: int | None = None,
                         resolution: str = "1h") -> dict:
    cfg = read_owner_paper_policy(paper_file)
    archives = read_comparison_archives(history_directory, now_ms=now_ms)
    supplement = (read_latest_supplement(history_directory, now_ms=now_ms)
                  if retrospective else None)
    if retrospective and supplement is None:
        return {"status": "retrospective_warmup_not_available", "orders_sent": False}
    if resolution not in ("1h", "5m") or (resolution == "5m" and horizon_hours is None):
        raise DataValidationError("D518 invalid replay resolution")
    intrahour = (read_latest_intrahour(history_directory, now_ms=now_ms)
                 if resolution == "5m" else None)
    if resolution == "5m" and intrahour is None:
        return {"status": "intrahour_supplement_not_available", "orders_sent": False}
    return compare_archived_strategies(
        archives, config=cfg.research, ema_periods=ema_periods,
        reference_notional=cfg.margin_quote * Decimal(cfg.leverage.for_new_positions),
        entry_fee_bps=cfg.exits.entry_fee_bps,
        exit_fee_bps=cfg.exits.exit_fee_bps,
        entry_slippage_bps=cfg.exits.entry_adverse_slippage_bps,
        exit_slippage_bps=cfg.exits.exit_adverse_slippage_bps,
        stop_distance_bps=cfg.exits.stop_distance_bps,
        target_distances_bps=cfg.exits.target_distances_bps,
        now_ms=now_ms, warmup_supplement=supplement,
        replay_horizon_hours=horizon_hours,
        replay_margin=(SyntheticMarginBasis(
            cfg.margin_quote, cfg.leverage.for_new_positions,
            cfg.margin_quote * Decimal(cfg.leverage.for_new_positions), "SYNTHETIC_USDT")
            if horizon_hours is not None else None),
        exit_policy=cfg.exits if horizon_hours is not None else None,
        intrahour_supplement=intrahour,
    )


def _historical_scan(*, paper_file: Path, history_directory: Path) -> dict:
    _private_directory(history_directory)
    cfg = read_owner_paper_policy(paper_file)
    if cfg.research.entry_mode == "indicator_combo":
        min_required = cfg.research.indicators.minimum_closed_bars(
            cfg.research.features.quote_volume_period)
    elif cfg.research.entry_mode == "ema_cross":
        min_required = max(
            24, cfg.research.ema_cross_periods[-1] + 2,
            cfg.research.features.quote_volume_period + 1,
        )
    else:
        min_required = max(
            cfg.research.features.ema_period,
            cfg.research.features.atr_period,
            cfg.research.features.extrema_period,
            cfg.research.features.quote_volume_period,
            cfg.research.compression_bars + cfg.research.baseline_bars + 2,
            24,
        )
    archive_candidates = []
    for entry in history_directory.iterdir():
        match = _NAME.fullmatch(entry.name)
        if (match is not None and entry.is_file() and not entry.is_symlink()):
            hours = int(match.group(2) or 24)
            archive_candidates.append((int(match.group(1)), hours, entry.name))
    if not archive_candidates:
        return {
            "status": "historical_data_not_available",
            "candidate_count": 0, "orders_sent": False,
        }
    sufficient = [x for x in archive_candidates if x[1] >= min_required]
    # Prefer latest causal sample meeting the chosen lookback. When no
    # adequate history exists, report insufficiency, never fake a signal.
    _, _, file = max(sufficient or archive_candidates)
    history = reopen_frozen_rest_n50_for_research(
        private_j2_directory=history_directory, filename=file,
    )
    if min_required > history.history_hours:
        return {
            "status": "more_closed_candles_required",
            "needed_candles": min_required,
            "available_candles": history.history_hours,
            "snapshot_closed_end_ms": history.window_end_ms,
            "candidate_count": 0, "orders_sent": False,
        }
    result = research_rest_n50_24h(history=history, config=cfg.research)
    rows = result["rows"]
    btc = next((x for x in rows if x["symbol"] == "BTCUSDT"), None)
    if btc is None:
        raise DataValidationError("BTC missing from historical cohort")
    btc_ret = Decimal(btc["historical_24h_return_percent"])
    candidates = []
    decisions = []
    counts = {
        "btc_reference": 0, "no_technical_hypothesis": 0,
        "btc_relative_not_aligned": 0, "historical_candidate": 0,
    }
    for item in rows:
        symbol, side = item["symbol"], item["historical_hypothesis_side"]
        relative = Decimal(item["historical_24h_return_percent"]) - btc_ret
        if symbol == "BTCUSDT":
            decision = "btc_reference"
        elif not side:
            decision = "no_technical_hypothesis"
        elif (side == "LONG" and relative > 0) or (side == "SHORT" and relative < 0):
            decision = "historical_candidate"
            candidates.append({
                "symbol": symbol, "side": side,
                "btc_relative_percent": format(relative.quantize(Decimal("0.01")), "f"),
                "provenance": "public_rest_history_research_only",
            })
        else:
            decision = "btc_relative_not_aligned"
        counts[decision] += 1
        decisions.append({
            "symbol": symbol,
            "historical_side": side,
            "btc_relative_percent": format(
                relative.quantize(Decimal("0.01")), "f"
            ),
            "decision": decision,
        })
    decisions.sort(key=lambda row: (
        {"historical_candidate": 0, "btc_relative_not_aligned": 1,
         "no_technical_hypothesis": 2, "btc_reference": 3}[row["decision"]],
        -abs(Decimal(row["btc_relative_percent"])), row["symbol"],
    ))
    candidates.sort(
        key=lambda x: (-abs(Decimal(x["btc_relative_percent"])), x["symbol"])
    )
    return {
        "schema_version": "d487-real-rest-paper-profile-preview-v1",
        "status": "historical_research_only",
        "closed_end_ms": history.window_end_ms,
        "candle_interval": "1h",
        "closed_bars_per_symbol": history.history_hours,
        "symbols": len(history.series),
        "raw_hypotheses": result["potential_hypothesis_count"],
        "candidate_count": len(candidates),
        "candidates": candidates[:50],
        "decision_funnel": {
            "schema_version": "d509-rest-research-funnel-v1",
            "member_count": len(rows),
            "reason_counts": counts,
            "decisions": decisions,
            "source": "public_rest_history_not_websocket",
            "paper_orders_sent": False,
        },
        "source_mode": history.source_mode,
        "websocket_confirmation": False,
        "broker_fills": False,
        "orders_sent": False,
        "approved_for_live_use": False,
    }



def _project_runner(*, directory: Path, route, balance, status: str) -> dict | None:
    """Optional local checkpoint; no venue health or current execution claim."""
    if route is None or route.runner_policy is None:
        return None
    from crypto_intelligence_agent.paper_runner_journal import load_paper_runner_journal
    from crypto_intelligence_agent.paper_runner_trailing import CONTINUOUS_CHECKPOINT
    policy = route.runner_policy
    state = "awaiting_confirmed_partials"
    observed_stop = count = gaps = None
    orders = [x for x in balance.exit_orders if x.tranche_step == 0]
    if status == "CLOSED":
        state = "closed"
    elif orders:
        state = "exit_pending" if balance.runner_reserved_unfilled_units > 0 else "exit_review"
    elif (balance.confirmed_remaining_units == balance.runner_floor_units
          and balance.runner_floor_units > 0
          and all(x.filled_units == x.target_units for x in balance.tranches)):
        state = "awaiting_first_quote"
        if route.runner_path is not None and Path(route.runner_path).exists():
            try:
                report = load_paper_runner_journal(
                    route.runner_path, directory / "paper-positions.sqlite",
                    balance.position_id, policy=policy, as_of_ms=time.time_ns() // 1_000_000,
                )
                state = {
                    "WAITING_FOR_CONFIRMED_RUNNER": "awaiting_confirmed_partials",
                    "NOT_ACTIVATED": "not_activated",
                    "TRACKING": "tracking",
                    "TRIGGERED_HYPOTHETICAL_ONLY": "triggered",
                }[report.state.value]
                observed_stop = (None if report.last_stop_mark_quote is None
                                 else str(report.last_stop_mark_quote))
                count = report.observed_tick_count
                if policy.journal_mode == CONTINUOUS_CHECKPOINT:
                    gaps = report.observation_gap_count
            except (MarketDataError, OSError, KeyError):
                state = "checkpoint_unavailable_or_stale"
    return {
        "status": state, "journal_mode": policy.journal_mode,
        "activation_bps": str(policy.activation_bps),
        "trail_distance_bps": str(policy.trail_distance_bps),
        "last_observed_stop_mark_quote": observed_stop,
        "observed_tick_count": count, "observation_gap_count": gaps,
        "native_stop_verified": False,
    }


def _project_positions(*, directory: Path,
                       position_ids: tuple[str, ...] | None = None,
                       router=None) -> list[dict]:
    """Project selected AUTO4 balances and route levels; never a broker fill.

    Explicit paged IDs are obtained only from the owner SQLite journal, with
    full replay/digest validation and archive fallback for closed routes.
    """
    if position_ids is None:
        original = read_owner_paper_positions(
            directory=directory, include_conditional_pnl=True,
        )
    else:
        records = inspect_paper_positions(
            directory / "paper-positions.sqlite", position_ids,
        )
        original = multi_paper_snapshot(records)
        from crypto_intelligence_agent.j4_paper_conditional_pnl_d454 import (
            conditional_paper_pnls_from_existing_fills,
        )
        priced = tuple(p["position_id"] for p in original["positions"]
                       if p["position_id"].startswith("fixture_d448_pos_"))
        projections = dict(zip(priced, conditional_paper_pnls_from_existing_fills(
            private_paper_directory=directory, position_ids=priced,
        ), strict=True)) if priced else {}
        for position in original["positions"]:
            pid = position["position_id"]
            if pid in projections:
                position["conditional_paper_pnl"] = projections[pid].sanitized_report()
            else:
                position["conditional_paper_pnl"] = {
                    "status": "legacy_paper_position_without_priced_strategy",
                    "true_realized_net_pnl_available": False,
                }
    if original.get("orders_sent") is not False:
        raise DataValidationError("PAPER-only snapshot required")
    router = load_private_paper_routes(directory) if router is None else router
    projected = []
    # Check the entire selected balance snapshot once after projecting costs.
    # Retain the existing per-position checkpoint/quantity consistency checks.
    selected_ids = tuple(p["position_id"] for p in original["positions"])
    checked_balances = {x.balance.position_id: x.balance for x in inspect_paper_positions(
        directory / "paper-positions.sqlite", selected_ids,
    )} if selected_ids else {}
    if position_ids is not None and any(
        checked_balances[x.balance.position_id] != x.balance for x in records
    ):
        raise DataGapError("PAPER journal changed across readback")
    for position in original["positions"]:
        symbol = position["symbol_fixture"]
        route = router.route_for_position(position["position_id"])
        archived = None
        if route is None:
            archived = read_closed_route_archive(
                directory, position["position_id"],
            )
            if archived is None:
                raise DataValidationError("PAPER route missing from manifest and archive")
        b = checked_balances[position["position_id"]]
        if (b.symbol != symbol or b.side.value != position["side"]
                or str(b.initial_confirmed_units) != position["initial_confirmed_units"]
                or str(b.confirmed_remaining_units) != position["confirmed_remaining_units"]
                or str(b.filled_exit_units) != position["filled_exit_units"]):
            raise DataValidationError("PAPER journal changed across readback")
        status = (
            "CLOSED" if b.confirmed_remaining_units == 0
            else "PARTIAL" if b.filled_exit_units > 0 else "OPEN"
        )
        stop_fill = any(
            x.tranche_step == -1 and x.snapshot.status.value == "FILLED"
            for x in b.exit_orders
        )
        runner_fill = any(x.tranche_step == 0 and x.snapshot.status.value == "FILLED"
                          for x in b.exit_orders)
        closure = (
            "STOP" if status == "CLOSED" and stop_fill
            else "RUNNER" if status == "CLOSED" and runner_fill
            else "TARGETS" if status == "CLOSED" and all(
                x.filled_units == x.target_units for x in b.tranches
            )
            else "OTHER" if status == "CLOSED" else "NONE"
        )
        conditional = position.get("conditional_paper_pnl")
        pnl = (
            conditional.get("conditional_realized_before_funding_quote")
            if type(conditional) is dict and conditional.get("status")
               == "conditional_paper_reference_before_unverified_funding"
            else None
        )
        margin = position["margin_intent_requested"]
        if margin is not None and type(margin) is not dict:
            raise DataValidationError("invalid PAPER margin receipt")
        cost_breakdown = conditional.get("cost_breakdown") if type(conditional) is dict else None
        if cost_breakdown is not None:
            # No mixed checkpoints between D454 and the displayed balance.
            if (type(cost_breakdown) is not dict or pnl is None or margin is None
                    or cost_breakdown["as_of_ms"] != b.as_of_ms
                    or Decimal(conditional["priced_entry_units"]) != b.initial_confirmed_units
                    or Decimal(conditional["realized_exit_units"]) != b.filled_exit_units
                    or cost_breakdown["leverage_at_intent"] != b.leverage_at_intent
                    or Decimal(cost_breakdown["requested_margin_quote"]) != b.requested_margin_quote
                    or cost_breakdown["net_before_funding_quote"] != pnl):
                raise DataGapError("D584 PAPER costs changed across readback")
        projected.append({
            "symbol": symbol,
            "side": position["side"],
            "status": status,
            "closure_reason": closure,
            "runner_trailing": _project_runner(directory=directory, route=route, balance=b, status=status),
            "opened_at_ms": b.opened_at_ms,
            "as_of_ms": b.as_of_ms,
            "initial_units": position["initial_confirmed_units"],
            "remaining_units": position["confirmed_remaining_units"],
            "filled_exit_units": position["filled_exit_units"],
            "leverage_at_intent": (
                None if margin is None else margin["leverage_at_intent"]
            ),
            "requested_margin_quote": (
                None if margin is None else margin["requested_margin_quote"]
            ),
            "stop_mark_price": (
                archived["stop_mark_price"] if archived is not None
                else str(route.stop_rule.stop_mark_price)
            ),
            "target_prices": (
                archived["target_prices"] if archived is not None
                else [str(x) for x in route.target_policy.prices]
            ),
            "exit_orders": [{
                "kind": ("STOP" if x.tranche_step == -1 else "RUNNER" if x.tranche_step == 0 else "TARGET"),
                "status": x.snapshot.status.value,
                "filled_units": str(x.snapshot.filled_total_units),
            } for x in b.exit_orders],
            "conditional_result_before_funding_quote": pnl,
            "cost_breakdown": cost_breakdown,
            "funding_not_verified": True,
            "native_stop_verified": False,
            "real_orders_sent": False,
        })
    return projected


def _history_index(db):
    """One checked ordered index; opaque revision prevents shifting pages."""
    rows=tuple(tuple(row) for row in db.execute(
        "SELECT position_id,checkpoint_at_ms,digest FROM paper_positions "
        "ORDER BY checkpoint_at_ms DESC, position_id DESC LIMIT ?",(_MAX_HISTORY_ROWS+1,)))
    if len(rows)>_MAX_HISTORY_ROWS:
        raise DataValidationError("D637 bounded history inventory exceeded")
    revision=sha256(json.dumps(rows,ensure_ascii=True,separators=(",",":")).encode()).hexdigest()
    return tuple(row[0] for row in rows),revision


class HistoryChanged(DataGapError):
    pass


def _paper_session_read(*, directory: Path, recent_limit: int | None = None) -> dict:
    """Integrity-checked readback of observed OPEN intent and durable positions."""
    _private_directory(directory)
    limit=_MAX_SESSION_POSITIONS if recent_limit is None else recent_limit
    if type(limit) is not int or not 1<=limit<=_MAX_SESSION_POSITIONS:
        raise DataValidationError("D637 invalid recent session limit")
    orders = directory / "paper-orders.sqlite"
    positions = directory / "paper-positions.sqlite"
    if not orders.is_file() or not positions.is_file():
        return {"status":"paper_session_not_started",
                "intents":[], "position_count":0,
                "open_position_count":0, "closed_position_count":0,
                "positions":[], "history_start_offset":0,
                "history_revision":None,"orders_sent":False}
    with _read_database(
        orders, ORDER_TABLES, "paper_order_meta", ORDER_VERSION
    ) as db:
        intent_count = db.execute(
            "SELECT COUNT(*) FROM paper_order_intents WHERE effect='OPEN'"
        ).fetchone()[0]
        names = [x[0] for x in db.execute(
            "SELECT intent_id FROM paper_order_intents "
            "WHERE effect='OPEN' "
            "ORDER BY checkpoint_as_of_ms DESC, intent_id DESC LIMIT ?", (limit,)
        )]
        intents=[]
        for ident in names:
            entry=SQLitePaperOrderJournal._checked_entry(db,ident)
            intents.append({
                "symbol":entry.intent.symbol,
                "side":entry.intent.position_side.value,
                "status":entry.snapshot.status.value,
                "requested_units":str(entry.intent.requested_units),
                "filled_units":str(entry.snapshot.filled_total_units),
                "created_at_ms":entry.intent.created_at_ms,
            })
    # The existing J5 owner reader deliberately abstains when no position
    # has EVER been materialized. Distinguish verified empty journal from a
    # corrupt/unreadable nonempty journal rather than masking both as zero.
    with _read_database(
        positions, POSITION_TABLES, "paper_position_meta", POSITION_VERSION,
    ) as position_db:
        history_ids,history_revision=_history_index(position_db)
        materialized_count=len(history_ids)
        newest_ids=history_ids[:limit]
    if materialized_count:
        router = load_private_paper_routes(directory)
        # D505: checkpoint times on CLOSED positions advance on exit. Thus
        # a still-OPEN older position can fall outside the latest 50 rows.
        # Always pin ALL presently monitored non-flat positions to the J5
        # readback, while preserving the latest 50 for consistent pagination.
        monitored=tuple(router.monitored_position_ids)
        inspected=inspect_paper_positions(positions,monitored) if monitored else ()
        active_ids=tuple(x.balance.position_id for x in inspected
                         if x.balance.confirmed_remaining_units>0)
        active_count = len(router.monitored_symbols)
        if (len(active_ids) != active_count or active_count > 50
                or active_count > materialized_count):
            raise DataValidationError("PAPER active route inventory mismatch")
        recent = set(newest_ids)
        pinned = tuple(ident for ident in active_ids if ident not in recent)
        displayed = _project_positions(
            directory=directory, position_ids=newest_ids + pinned,router=router,
        )
        if (len(displayed) != len(newest_ids) + len(pinned)
                or sum(p["status"] != "CLOSED" for p in displayed)
                   != active_count):
            raise DataValidationError("PAPER visible active position count mismatch")
        displayed.sort(
            key=lambda p: (p["status"] == "CLOSED", -p["as_of_ms"],
                           p["symbol"], p["side"]),
        )
    else:
        displayed, active_count = [], 0
    with _read_database(positions,POSITION_TABLES,"paper_position_meta",POSITION_VERSION) as db:
        if _history_index(db)[1]!=history_revision:
            raise HistoryChanged("D637 history changed during session projection")
    position_count = materialized_count
    scorecard = paper_closed_scorecard(
        displayed, total_positions=position_count,
        total_closed_positions=position_count - active_count,
    )
    return {
        "schema_version":"d487-local-paper-session-readback-v1",
        "paper_scorecard": scorecard,
        "status":"paper_journal_readback",
        "intents":intents,
        "position_count":position_count,
        "open_position_count":active_count,
        "closed_position_count":position_count - active_count,
        "displayed_position_count":len(displayed),
        "more_history_available":position_count > len(newest_ids),
        "history_start_offset":len(newest_ids),"history_revision":history_revision,
        "intent_count":intent_count,
        "intents_more_available":intent_count > len(intents),
        "positions":displayed,
        "orders_sent":False,
        "source":"owner_only_local_paper_sqlite",
        "live_trading_authorized":False,
    }


def _paper_history_page(*, directory: Path, offset: int, limit: int,
                        revision: str | None = None) -> dict:
    """Read one bounded page of immutable owner AUTO4 history, no writes."""
    _private_directory(directory)
    if (type(offset) is not int or not 0 <= offset <= 1_000_000
            or type(limit) is not int or not 1 <= limit <= 50):
        raise DataValidationError("D502 bounded history pagination required")
    with _read_database(
        directory / "paper-positions.sqlite",
        POSITION_TABLES, "paper_position_meta", POSITION_VERSION,
    ) as db:
        history_ids,current_revision=_history_index(db)
        total=len(history_ids)
        if revision is not None and current_revision!=revision:
            raise HistoryChanged("D637 history pagination changed")
        ids=history_ids[offset:offset+limit]
    displayed = (
        _project_positions(directory=directory, position_ids=ids)
        if ids else []
    )
    with _read_database(directory/"paper-positions.sqlite",POSITION_TABLES,
                        "paper_position_meta",POSITION_VERSION) as db:
        if _history_index(db)[1]!=current_revision:
            raise HistoryChanged("D637 history changed during page projection")
    return {
        "schema_version": "d502-owner-paper-history-page-v1",
        "history_revision":current_revision,
        "status": "paper_history_readonly",
        "offset": offset, "limit": limit,
        "position_count": total, "positions": displayed,
        "more_available": offset + len(displayed) < total,
        "orders_sent": False, "approved_for_live_use": False,
    }


def _paper_finance_read(*,directory:Path,bankroll:Decimal,funding_directory:Path|None=None,include_trade_dashboard=False):
    """Explicit full read; no automatic refresh, market calls or profile writes."""
    from crypto_intelligence_agent.j4_paper_portfolio_finance_d619 import read_portfolio
    from crypto_intelligence_agent.j4_recent_funding_supervision_d624 import read_activation,ROLLING_ACTIVATION_SCHEMA
    from crypto_intelligence_agent import j4_rolling_funding_d640 as rolling
    activation=read_activation() if funding_directory is not None else None
    enabled=activation is not None and activation["schema"]==ROLLING_ACTIVATION_SCHEMA
    states=rolling.read_states(rolling.STATE_HOME,activation) if enabled else None
    chain=(rolling.plan_chain(rolling.STATE_HOME,activation,states=states) if enabled else
           rolling.authorized_plan_chain(activation) if activation is not None else ())
    kwargs={}
    if chain:
        kwargs={"recent_funding_directory":funding_directory,
                "recent_funding_plan_sha256":chain[0],
                "recent_funding_supplemental_plan_sha256s":chain[1:]}
    if include_trade_dashboard:kwargs["include_trade_dashboard"]=True
    report=read_portfolio(paper_directory=directory,bankroll=bankroll,**kwargs)
    if funding_directory is not None and (read_activation()!=activation or
            (enabled and rolling.read_states(rolling.STATE_HOME,activation)!=states) or
            (activation is not None and not enabled and rolling.authorized_plan_chain(activation)!=chain)):
        raise DataGapError("D637 funding authorization changed during report")
    if (report["orders_sent"] is not False or report["position_inventory_stable_on_readback"] is not True
            or report["funding_settlement_verified"] is not False):
        raise DataValidationError("D637 unverified PAPER financial report")
    if include_trade_dashboard:
        return {**report["trade_dashboard"],"position_inventory_stable_on_readback":True,
                "observed_at_ms":time.time_ns()//1_000_000}
    keys=("positions","position_results","fill_events","reference_bankroll_quote",
          "gross_realized_quote","modeled_fees_quote","modeled_slippage_quote",
          "cashflow_before_funding_quote","reference_balance_before_funding_quote",
          "realized_cashflow_drawdown_quote","remaining_requested_margin_pro_rata_quote",
          "conditional_cashflow_after_funding_low_quote","conditional_cashflow_after_funding_high_quote",
          "position_inventory_stable_on_readback","funding_settlement_verified",
          "account_balance_verified","orders_sent")
    funding=report["funding"]
    closed=report["position_results"]["closed"]
    all_closed=(activation is not None and type(closed) is int and closed>0
                and funding.get("resolved_closed_positions")==closed
                and funding.get("outside_frozen_cohort_closed")==0
                and funding.get("pending_requests")==0)
    capacity=rolling.capacity_summary(activation,states,funding) if enabled else None
    return {**{key:report[key] for key in keys},
            "schema_version":"d637-owner-paper-finance-v1",
            "funding_evidence_configured":activation is not None,
            "funding_resolved_closed_positions":funding.get("resolved_closed_positions"),
            "funding_pending_requests":funding.get("pending_requests"),
            "funding_outside_frozen_cohort_closed":funding.get("outside_frozen_cohort_closed"),
            "funding_rolling_enabled":enabled,"funding_capacity":capacity,
            "closed_conditional_net_after_funding_low_quote":funding.get(
                "covered_subset_conditional_net_after_funding_low_quote") if all_closed else None,
            "closed_conditional_net_after_funding_high_quote":funding.get(
                "covered_subset_conditional_net_after_funding_high_quote") if all_closed else None,
            "public_gets":0,"profile_modified":False}


class OwnerPaperProfileHandler(BaseHTTPRequestHandler):
    paper_file: Path | None = None
    history_directory: Path | None = None
    paper_session_directory: Path | None = None
    demo_position_directory: Path | None = None
    research_job: ResearchJob | None = None
    cross_benchmark_queue: CrossBenchmarkQueue | None = None
    research_archive: ResearchArchive | None = None
    annual_report_directory: Path | None = None
    funding_evidence_directory: Path | None = None
    paper_entry_control_enabled: bool = False

    def log_message(self, fmt, *args):
        # Never log arbitrary client path, private profile or JSON body.
        return

    def _respond(self, status: int, value: dict | bytes, ctype="application/json; charset=utf-8"):
        data = value if isinstance(value, bytes) else json.dumps(
            value, sort_keys=True, ensure_ascii=True,
            separators=(",", ":")).encode("ascii")
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        if ctype.startswith("text/html"):
            self.send_header("Content-Security-Policy",
                "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; "
                "connect-src 'self'; form-action 'none'; frame-ancestors 'none'; "
                "base-uri 'none'")
        self.end_headers()
        self.wfile.write(data)

    def _allowed(self) -> bool:
        return (self.client_address[0] in ("127.0.0.1", "::1")
                and self.headers.get("Host") in (
                    f"127.0.0.1:{PORT}", f"localhost:{PORT}"))

    def do_GET(self):
        if not self._allowed():
            return self._respond(403, {"status":"loopback_only"})
        if self.path == "/":
            return self._respond(200, HTML.read_bytes(), "text/html; charset=utf-8")
        if self.path == "/profile-lab.js":
            return self._respond(200, JS.read_bytes(), "text/javascript; charset=utf-8")
        if self.path == "/annual-results.js":
            return self._respond(200, ANNUAL_JS.read_bytes(), "text/javascript; charset=utf-8")
        if self.path in ("/api/annual-research/1h", "/api/annual-research/5m",
                         "/api/annual-research/comparison"):
            directory = type(self).annual_report_directory
            if directory is None:
                return self._respond(503, {"status":"annual_report_reader_disabled","orders_sent":False})
            try:
                return self._respond(200, read_annual_results(directory, self.path.rsplit("/",1)[1]))
            except (MarketDataError,OSError,ValueError,TypeError,ArithmeticError,
                    RecursionError,MemoryError):
                return self._respond(503, {"status":"annual_report_unavailable","orders_sent":False})
        if self.path=="/api/cross-benchmarks" or re.fullmatch(r"/api/cross-benchmarks/d660-[a-f0-9]{32}",self.path):
            queue=type(self).cross_benchmark_queue
            if queue is None:return self._respond(503,{"status":"cross_benchmark_disabled","orders_sent":False})
            try:
                return self._respond(200,queue.list() if self.path=="/api/cross-benchmarks" else queue.status(self.path.rsplit("/",1)[1]))
            except (MarketDataError,OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError):
                return self._respond(503,{"status":"cross_benchmark_unavailable","orders_sent":False})
        if self.path == "/api/paper-trades":
            path=type(self).paper_session_directory
            if path is None:
                return self._respond(503,{"status":"paper_trade_reader_disabled","orders_sent":False})
            try:
                # Bankroll is a required internal replay reference, not an
                # account value. The dashboard emits only bankroll-independent
                # trade economics, never balance or reference capital.
                return self._respond(200,_paper_finance_read(directory=path,bankroll=Decimal(1),
                    funding_directory=type(self).funding_evidence_directory,include_trade_dashboard=True))
            except (MarketDataError,OSError,ValueError,TypeError,ArithmeticError,KeyError):
                return self._respond(503,{"status":"paper_trades_unavailable","orders_sent":False})
        if self.path=="/api/paper-cross-reference":
            path=type(self).paper_session_directory
            policy=type(self).paper_file
            if path is None or policy is None:
                return self._respond(503,{"status":"cross_reference_disabled","orders_sent":False})
            from crypto_intelligence_agent.j4_cross_paper_reference_d663 import read_cross_reference
            try:
                return self._respond(200,read_cross_reference(paper_directory=path,policy_file=policy))
            except (MarketDataError,OSError,ValueError,TypeError,ArithmeticError,KeyError):
                return self._respond(503,{"status":"cross_reference_unavailable","orders_sent":False})
        if self.path.startswith("/api/paper-finance"):
            matched=re.fullmatch(r"/api/paper-finance[?]bankroll=((?:0|[1-9][0-9]{0,24})(?:[.][0-9]{1,18})?)",self.path)
            path=type(self).paper_session_directory
            if matched is None:
                return self._respond(400,{"status":"invalid_reference_bankroll","orders_sent":False})
            if path is None:
                return self._respond(503,{"status":"paper_finance_reader_disabled","orders_sent":False})
            try:
                bank=Decimal(matched[1])
                if not 0<bank<=Decimal("1e24"):
                    return self._respond(400,{"status":"invalid_reference_bankroll","orders_sent":False})
                return self._respond(200,_paper_finance_read(directory=path,bankroll=bank,
                    funding_directory=type(self).funding_evidence_directory))
            except (MarketDataError,OSError,ValueError,TypeError,ArithmeticError,KeyError):
                return self._respond(503,{"status":"paper_finance_unavailable","orders_sent":False})
        if self.path.startswith("/api/paper-session"):
            matched=re.fullmatch(r"/api/paper-session(?:[?]limit=([0-9]{1,2}))?",self.path)
            if matched is None or (matched[1] is not None and not 1<=int(matched[1])<=_MAX_SESSION_POSITIONS):
                return self._respond(400,{"status":"invalid_session_limit"})
            path = type(self).paper_session_directory
            if path is None:
                return self._respond(503, {"status":"paper_session_reader_disabled"})
            try:
                return self._respond(200,_paper_session_read(directory=path,
                    recent_limit=int(matched[1]) if matched[1] is not None else None))
            except (MarketDataError, OSError, ValueError,
                    TypeError, OwnerPaperPositionsUnavailable):
                return self._respond(503, {"status":"paper_session_not_ready"})
        if self.path.startswith("/api/paper-history"):
            path = type(self).paper_session_directory
            if path is None:
                return self._respond(503, {"status":"paper_history_reader_disabled"})
            matched = re.fullmatch(
                r"/api/paper-history[?]offset=([0-9]{1,7})&limit=([0-9]{1,2})(?:&revision=([a-f0-9]{64}))?",
                self.path,
            )
            if matched is None:
                return self._respond(400, {"status":"invalid_history_pagination"})
            try:
                page = _paper_history_page(
                    directory=path, offset=int(matched[1]), limit=int(matched[2]),revision=matched[3],
                )
                return self._respond(200, page)
            except HistoryChanged:
                return self._respond(409, {"status":"paper_history_changed"})
            except (MarketDataError, OSError, ValueError, TypeError,
                    OwnerPaperPositionsUnavailable):
                return self._respond(503, {"status":"paper_history_not_ready"})
        if self.path == "/api/paper-decision-funnel":
            path = type(self).paper_session_directory
            if path is None:
                return self._respond(503, {
                    "status":"paper_funnel_reader_disabled",
                    "orders_sent":False,
                })
            try:
                report = read_paper_decision_funnel(
                    directory=path, now_ms=time.time_ns() // 1_000_000,
                )
                return self._respond(200, report)
            except (PaperDecisionUnavailable, OSError, ValueError, TypeError):
                return self._respond(503, {
                    "status":"no_valid_completed_public_lease",
                    "orders_sent":False,
                })
        if self.path == "/api/paper-entry-control":
            path = type(self).paper_session_directory
            if path is None:
                return self._respond(503, {"status":"entry_control_unavailable","orders_sent":False})
            try:
                return self._respond(200, read_entry_control(
                    path, enabled=type(self).paper_entry_control_enabled))
            except (MarketDataError, OSError, ValueError, TypeError, sqlite3.DatabaseError):
                return self._respond(503, {"status":"entry_control_unavailable","orders_sent":False})
        if self.path == "/api/paper-operator":
            path = type(self).paper_session_directory
            if path is None:
                return self._respond(503, {"status":"paper_operator_reader_disabled"})
            try:
                x = read_resident_paper_status(
                    directory=path, now_ms=time.time_ns() // 1_000_000,
                )
                return self._respond(200, x)
            except (ResidentPaperStatusUnavailable, OSError, ValueError):
                return self._respond(503, {
                    "status":"no_fresh_operator_heartbeat",
                    "paper_protection_verified":False,
                })
        if self.path == "/api/paper-demo":
            path = type(self).demo_position_directory
            if path is None:
                return self._respond(503, {"status":"paper_demo_reader_disabled"})
            try:
                return self._respond(200, {
                    "status":"separate_manual_paper_demo",
                    "positions":_project_positions(directory=path),
                    "orders_sent":False,
                    "market_entry_signal":False,
                })
            except (DataValidationError, OSError, ValueError,
                    OwnerPaperPositionsUnavailable, TypeError):
                return self._respond(503, {"status":"paper_demo_not_available"})
        if self.path == "/api/profile":
            try:
                return self._respond(200, snapshot(type(self).paper_file))
            except (DataValidationError, OSError, ValueError, TypeError):
                return self._respond(503, {"status":"profile_not_available"})
        if self.path == "/api/combination-research":
            job=type(self).research_job
            if job is None:
                return self._respond(503, {"status":"research_job_disabled","orders_sent":False})
            return self._respond(200,job.status())
        if self.path.startswith("/api/combination-research/history"):
            store=type(self).research_archive
            page=re.fullmatch(r"/api/combination-research/history(?:[?]offset=([0-9]{1,3}))?",self.path)
            item=re.fullmatch(r"/api/combination-research/history/([0-9a-f]{32})",self.path)
            if page is None and item is None:
                return self._respond(404,{"status":"not_found","orders_sent":False})
            if store is None:
                return self._respond(503,{"status":"research_archive_disabled","orders_sent":False})
            try:
                value=store.history(offset=int(page[1] or "0")) if page else store.get(item[1])
                return self._respond(200,value)
            except (DataValidationError,OSError,ValueError,TypeError,KeyError,ArithmeticError):
                return self._respond(503,{"status":"research_archive_unavailable","orders_sent":False})
        if self.path.startswith("/api/strategy-comparison"):
            matched = re.fullmatch(
                r"/api/strategy-comparison[?]fast=([0-9]{1,3})&mid=([0-9]{1,3})&trend=([0-9]{1,3})(&retro=1)?(?:&horizon=([0-9]{1,2})(?:&resolution=(1h|5m))?)?",
                self.path,
            )
            if matched is None:
                return self._respond(400, {"status":"invalid_comparison_periods","orders_sent":False})
            try:
                periods = tuple(int(v) for v in matched.groups()[:3])
                horizon = int(matched[5]) if matched[5] is not None else None
                if (not 2 <= periods[0] < periods[1] < periods[2] <= 120
                        or (horizon is not None and not 1 <= horizon <= 12)):
                    return self._respond(400, {"status":"invalid_comparison_periods","orders_sent":False})
                return self._respond(200, _strategy_comparison(
                    paper_file=type(self).paper_file,
                    history_directory=type(self).history_directory,
                    ema_periods=periods, now_ms=time.time_ns() // 1_000_000,
                    retrospective=matched[4] is not None, horizon_hours=horizon,
                    resolution=matched[6] or "1h",
                ))
            except (DataValidationError, DataGapError, OSError, ValueError, TypeError, ArithmeticError):
                return self._respond(503, {
                    "status":"historical_comparison_unavailable","orders_sent":False,
                })
        if self.path == "/api/research-preview":
            try:
                return self._respond(200, _historical_scan(
                    paper_file=type(self).paper_file,
                    history_directory=type(self).history_directory,
                ))
            except (DataValidationError, OSError, ValueError, TypeError):
                return self._respond(503, {"status":"historical_research_unavailable"})
        return self._respond(404, {"status":"not_found"})

    def _post_entry_control(self):
        path = type(self).paper_session_directory
        if type(self).paper_entry_control_enabled is not True or path is None:
            return self._respond(403, {"status":"entry_control_disabled","orders_sent":False})
        host = self.headers.get("Host")
        for key, expected in (
            ("Host", host), ("Origin", f"http://{host}"),
            ("X-CIA-Paper-Entry-Control", "1"), ("Content-Type", "application/json"),
        ):
            if self.headers.get_all(key) != [expected]:
                return self._respond(403, {"status":"same_origin_control_required","orders_sent":False})
        lengths = self.headers.get_all("Content-Length") or []
        if (self.headers.get_all("Transfer-Encoding") or len(lengths) != 1
                or re.fullmatch(r"[0-9]{1,3}", lengths[0]) is None
                or not 2 <= int(lengths[0]) <= 512):
            return self._respond(400, {"status":"invalid_entry_control_request","orders_sent":False})
        try:
            self.connection.settimeout(5)
            data = json.loads(self.rfile.read(int(lengths[0])).decode("ascii"),
                object_pairs_hook=_no_duplicates, parse_constant=_reject_number,
                parse_float=_reject_number)
            result = change_entry_control(path, request=data, enabled=True,
                now_ms=time.time_ns() // 1_000_000)
            return self._respond(200, result)
        except (MarketDataError, OSError, ValueError, TypeError, sqlite3.DatabaseError, OverflowError):
            return self._respond(409, {"status":"entry_control_refused_reload","orders_sent":False})

    def do_POST(self):
        if not self._allowed():
            return self._respond(403, {"status":"loopback_only"})
        if self.path == "/api/paper-entry-control":
            return self._post_entry_control()
        run_request=re.fullmatch(r"/api/cross-benchmarks/(d660-[a-f0-9]{32})/request-run",self.path)
        follow_request=re.fullmatch(r"/api/cross-benchmarks/(d660-[a-f0-9]{32})/request-followup",self.path)
        if self.path not in ("/api/profile","/api/combination-research","/api/cross-benchmarks") and not run_request and not follow_request:
            return self._respond(405, {"status":"profile_or_research_only"})
        host = self.headers.get("Host")
        if (self.headers.get("Origin") != f"http://{host}"
                or self.headers.get("X-CIA-Paper-Profile") != "1"
                or self.headers.get("Content-Type") != "application/json"):
            return self._respond(403, {"status":"same_origin_json_required"})
        if self.path=="/api/cross-benchmarks" or run_request or follow_request:
            queue=type(self).cross_benchmark_queue
            if queue is None:return self._respond(503,{"status":"cross_benchmark_disabled","orders_sent":False})
            try:
                length=int(self.headers.get("Content-Length","0"))
                if not 2<=length<=150000:raise DataValidationError("bounded cross benchmark draft")
                data=json.loads(self.rfile.read(length).decode("utf-8"),object_pairs_hook=_no_duplicates,
                                parse_constant=_reject_number,parse_float=_reject_number)
                if run_request:
                    if not queue.execution_enabled:return self._respond(403,{"status":"cross_execution_not_enabled","orders_sent":False})
                    return self._respond(202,queue.request_run(run_request.group(1),data))
                if follow_request:
                    if not queue.execution_enabled:return self._respond(403,{"status":"cross_execution_not_enabled","orders_sent":False})
                    return self._respond(202,queue.request_followup(follow_request.group(1),data))
                return self._respond(201,queue.save(data))
            except (MarketDataError,OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError):
                return self._respond(400,{"status":"cross_benchmark_config_rejected","orders_sent":False})
        if self.path == "/api/combination-research":
            job=type(self).research_job
            if job is None:
                return self._respond(503, {"status":"research_job_disabled","orders_sent":False})
            try:
                length=int(self.headers.get("Content-Length","0"))
                if not 2<=length<=70_000:
                    raise DataValidationError("D522 bounded request required")
                # Browser JSON labels in Portuguese are UTF-8. Keep the
                # same origin, size, unique-key and typed-number validation.
                data=json.loads(self.rfile.read(length).decode("utf-8"),
                    object_pairs_hook=_no_duplicates,parse_constant=_reject_number,
                    parse_float=_reject_number)
                return self._respond(202,job.start(data))
            except ResearchBusy:
                return self._respond(409,{"status":"research_busy","orders_sent":False})
            except (DataValidationError,OSError,ValueError,TypeError,ArithmeticError):
                return self._respond(400,{"status":"research_request_rejected","orders_sent":False})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 2 <= length <= 4096:
                raise DataValidationError("bounded JSON body required")
            data = json.loads(
                self.rfile.read(length).decode("ascii"),
                object_pairs_hook=_no_duplicates, parse_constant=_reject_number,
                parse_float=_reject_number,
            )
            if (type(data) is not dict
                    or set(data) != {"revision", "edits"}
                    or type(data["edits"]) is not dict):
                raise DataValidationError("invalid profile patch")
            result = save(type(self).paper_file,
                          revision=data["revision"], edits=data["edits"])
            return self._respond(200, result)
        except (DataValidationError, OSError, ValueError, UnicodeError,
                TypeError, OverflowError):
            return self._respond(409, {
                "status":"profile_change_rejected_reload_and_review",
                "orders_sent":False,
            })

    def do_PUT(self):
        return self._respond(405, {"status":"method_not_allowed"})
    def do_DELETE(self):
        return self._respond(405, {"status":"method_not_allowed"})
    def do_OPTIONS(self):
        return self._respond(405, {"status":"method_not_allowed"})


def _reject_number(_):
    raise DataValidationError("noninteger JSON number forbidden")


def _no_duplicates(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise DataValidationError("duplicate patch key")
        out[k]=v
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--enable-owner-paper-profile", action="store_true")
    parser.add_argument("--policy-file", type=Path)
    parser.add_argument("--historical-directory", type=Path)
    parser.add_argument("--paper-session-directory", type=Path)
    parser.add_argument("--enable-owner-paper-entry-control", action="store_true",
                        help="Separately reviewed local PAPER opening pause/resume only")
    parser.add_argument("--enable-cross-benchmark-requests",action="store_true",
                        help="After functional acceptance, allow explicit offline run receipts; no worker launched here")
    parser.add_argument("--demo-position-directory", type=Path)
    parser.add_argument("--annual-report-directory", type=Path,
                        help="Explicit opt-in to private finalized annual research reports")
    parser.add_argument("--funding-evidence-directory",type=Path,
                        help="Explicit owner-only evidence path for activated funding cohorts")
    args=parser.parse_args(argv)
    if (args.enable_owner_paper_profile is not True
            or args.policy_file is None or args.historical_directory is None
            or os.name != "posix" or os.geteuid()==0
            or os.getuid()!=os.geteuid()):
        print(json.dumps({"status":"owner_paper_profile_optin_required",
                          "orders_sent":False}))
        return 65
    try:
        read_owner_paper_policy(args.policy_file)
        archive=ResearchArchive(policy_file=args.policy_file)
        cross_queue=CrossBenchmarkQueue(args.policy_file,execution_enabled=args.enable_cross_benchmark_requests)
        _private_directory(args.historical_directory)
        if args.paper_session_directory is not None:
            _private_directory(args.paper_session_directory)
        if args.enable_owner_paper_entry_control:
            if args.paper_session_directory is None:
                raise DataValidationError("D645 existing PAPER journal required")
            read_entry_control(args.paper_session_directory, enabled=True)
        if args.demo_position_directory is not None:
            _private_directory(args.demo_position_directory)
        if args.annual_report_directory is not None:
            _private_directory(args.annual_report_directory)
        if args.funding_evidence_directory is not None:
            _private_directory(args.funding_evidence_directory)
    except (DataValidationError,OSError,ValueError,TypeError):
        print(json.dumps({"status":"safe_profile_directory_unavailable",
                          "orders_sent":False}))
        return 65
    OwnerPaperProfileHandler.paper_file = args.policy_file
    OwnerPaperProfileHandler.history_directory = args.historical_directory
    OwnerPaperProfileHandler.paper_session_directory = args.paper_session_directory
    OwnerPaperProfileHandler.paper_entry_control_enabled = args.enable_owner_paper_entry_control
    OwnerPaperProfileHandler.demo_position_directory = args.demo_position_directory
    OwnerPaperProfileHandler.annual_report_directory = args.annual_report_directory
    OwnerPaperProfileHandler.funding_evidence_directory = args.funding_evidence_directory
    OwnerPaperProfileHandler.research_archive = archive
    OwnerPaperProfileHandler.cross_benchmark_queue = cross_queue
    OwnerPaperProfileHandler.research_job = ResearchJob(policy_file=args.policy_file,
        history_directory=args.historical_directory,archive=archive)
    try:
        with HTTPServer((HOST,PORT),OwnerPaperProfileHandler) as srv:
            print(json.dumps({"status":"owner_paper_profile_loopback_ready",
                  "address":f"http://{HOST}:{PORT}/",
                  "paper_only":True, "orders_sent":False}),flush=True)
            srv.serve_forever(poll_interval=.5)
    except KeyboardInterrupt:
        return 0
    except OSError:
        print(json.dumps({"status":"profile_loopback_bind_failed",
                          "orders_sent":False}))
        return 65
    return 0


if __name__ == "__main__":
    sys.exit(main())
