"""D509: read-only decision funnel from the ACTUAL bounded PAPER lease.

The owner-only D459 receipt already exists after the lease. This module
projects only counters and fixed status classes; it never reads a Bybit account,
creates signals, places an order, or treats historical REST as WebSocket.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import stat

from .j4_private_paper_ws_operator_d425 import _private_directory, _owner_file
from .market_data import DataValidationError
from .j2_j4_paper_failure_d579 import STAGES, CATEGORIES
from .j2_kline_receive_buffer_d582 import valid_receive_summary
from .j4_durable_paper_risk_d452 import bounded_risk_diagnostics

_FILE = "paper-last-public-lease-d459.json"
_SCHEMA = "d459-operator-public-lease-diagnostic-v1"
_MAX_BYTES = 8192
_MAX_CLOCK_MS = 4_102_444_800_000
_MAX_AGE_MS = 24 * 60 * 60 * 1000
SAFE_PAPER_EVENT_COUNTS = frozenset((
    "confirmed_close_observed",
    "cohort_researched",
    "paper_open_pending_armed",
    "paper_position_created",
    "paper_open_expired_cancelled",
    "public_contract_refresh_pending",
    "configured_margin_does_not_fit_contract_lot",
    "paper_exit_lot_incompatible",
    "paper_expired_unarmed_open_cancelled",
    "paper_entry_replay_or_validation_blocked",
    "held_exit_quote_processed",
    "held_quote_noncausal_abstained",
    "cohort_waiting_for_closes_seen",
    "cohort_mixed_hours_seen",
    "cohort_stale_seen",
    "cohort_preparation_attempted",
    "cohort_rest_ws_join_rejected_seen",
    "cohort_join_input_seen",
    "cohort_join_archive_seen",
    "cohort_join_journal_seen",
    "cohort_join_missing_receipt_seen",
    "cohort_join_receipt_identity_seen",
    "cohort_join_server_lag_seen",
    "cohort_join_clock_seen",
    "cohort_ws_history_rejected_seen",
    "cohort_indicator_evaluation_rejected_seen",
    "cohort_last_bar_mismatch_seen",
    "cohort_technical_hypotheses",
    "cohort_btc_relative_rejections",
    "paper_contract_unavailable",
    "paper_contract_ready",
    "paper_risk_unavailable",
    "paper_risk_mark_coverage_missing",
    "paper_candidate_mark_retry_scheduled",
    "paper_candidate_window_expired",
    "paper_candidate_quote_clock_wait_seen",
    "paper_risk_legacy_loss_guard",
    "paper_risk_conditional_loss_unavailable",
    "paper_risk_observation_ready",
    "paper_risk_daily_loss_limit_seen",
    "paper_entry_screen_attempted",
    "paper_entry_margin_denied",
    "paper_entry_health_denied",
    "paper_entry_risk_denied",
    "no_current_observed_hypothesis",
    "observed_ticker_or_signal_stale",
    "hypothetical_target_cost_veto",
    "hypothetical_stop_margin_veto",
    "paper_entry_spread_veto",
    "paper_entry_top_book_liquidity_veto",
    "paper_entry_target_after_costs_veto",
    "paper_entry_stop_margin_veto",
    "open_fill_window_or_quote_stale",
    "paper_margin_denied_hypothetical_leverage_cap_exceeded",
    "paper_margin_denied_hypothetical_min_quantity_not_met",
    "paper_margin_denied_hypothetical_min_notional_not_met",
    "paper_health_denied_paper_open_unprotected",
    "paper_health_denied_paper_open_unverified_protection",
    "paper_health_denied_paper_open_health_unknown",
    "paper_other_open_pending_seen",
    "paper_health_denied_paper_local_open_pending_conflict",
    "paper_health_denied_paper_local_route_capacity",
    "paper_health_denied_paper_local_route_unavailable",
    "paper_health_denied_paper_local_symbol_already_held",
    "paper_entry_fill_pending_conflict",
    "paper_entry_fill_risk_denied",
    "paper_entry_fill_route_capacity",
    "paper_entry_fill_risk_unavailable",
    "paper_entry_fill_health_denied",
))
_COUNT_FIELDS = frozenset((
    "kline_subscription_acks", "ticker_subscription_acks",
    "accepted_confirmed_close_callbacks", "accepted_public_ticker_callbacks",
    "paper_quote_clock_abstentions",
    "ticker_frames_seen", "ticker_sessions_attempted", "ticker_reconnects",
    "paper_research_cohort_contracts", "paper_relative_btc_hypotheses",
    "paper_pending_open_count", "paper_cohort_researched_count",
    "kline_confirmed_events_appended", "kline_postclose_trade_clock_accepted",
    "kline_temporal_discard_count", "historical_rest_validated_closed_candles",
    "paper_contract_public_gets", "paper_contract_rules_unchanged",
    "paper_contract_rule_changes_denied",
))


class PaperDecisionUnavailable(Exception):
    """The private latest-lease receipt cannot be trusted or read."""


def _unique(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise DataValidationError("D509 duplicate lease report key")
        obj[k] = v
    return obj


def _reject_number(_):
    raise DataValidationError("D509 noninteger JSON number")


def read_paper_decision_funnel(*, directory: Path, now_ms: int) -> dict:
    """Summarize the last *completed* public lease, never current WS health."""
    try:
        if (type(now_ms) is not int
                or not 1_600_000_000_000 <= now_ms <= _MAX_CLOCK_MS):
            raise DataValidationError("D509 invalid observation time")
        home = _private_directory(directory)
        fd = _owner_file(home, _FILE)
        try:
            before = os.fstat(fd)
            if not 2 <= before.st_size <= _MAX_BYTES:
                raise DataValidationError("D509 lease size outside bound")
            raw = os.read(fd, _MAX_BYTES + 1)
            after = os.fstat(fd)
            path = home / _FILE
            current = path.lstat()
            if (len(raw) != before.st_size or before.st_size != after.st_size
                    or before.st_mtime_ns != after.st_mtime_ns
                    or (before.st_dev, before.st_ino) !=
                       (after.st_dev, after.st_ino)
                    or (current.st_dev, current.st_ino) !=
                       (before.st_dev, before.st_ino)
                    or not stat.S_ISREG(current.st_mode)
                    or path.is_symlink()):
                raise DataValidationError("D509 lease changed during read")
        finally:
            os.close(fd)
        value = json.loads(
            raw.decode("ascii"), object_pairs_hook=_unique,
            parse_float=_reject_number, parse_constant=_reject_number,
        )
        if (type(value) is not dict or value.get("schema_version") != _SCHEMA
                or value.get("primary_result") not in (
                    "returned", "raised_exception")
                or value.get("primary_status") not in (
                    "finite_public_paper_research_closed",
                    "finite_public_paper_research_degraded",
                    "finite_public_paper_research_stopped", "not_reported")
                or value.get("real_orders_sent") is not False
                or value.get("protected_positions_at_venue") is not False
                or type(value.get("observed_at_ms")) is not int):
            raise DataValidationError("D509 unexpected private lease schema")
        stage = value.get("primary_failure_stage", "not_reported")
        category = value.get("primary_failure_category", "not_reported")
        if (type(stage) is not str or stage not in STAGES
                or type(category) is not str or category not in CATEGORIES
                or (value["primary_result"] == "returned"
                    and (stage != "not_reported" or category != "not_reported"))):
            raise DataValidationError("D579 unsafe failure category")
        buffer = value.get("kline_receive_buffer_summary")
        if buffer is not None and (not valid_receive_summary(buffer)
                                   or value["primary_result"] != "returned"):
            raise DataValidationError("D582 invalid receive summary")
        timestamp = value["observed_at_ms"]
        age = now_ms - timestamp
        if (not 1_600_000_000_000 <= timestamp <= _MAX_CLOCK_MS
                or age < -5000):
            raise DataValidationError("D509 impossible lease clock")

        counts = {}
        for key in _COUNT_FIELDS:
            number = value.get(key)
            if number is not None and (
                type(number) is not int or not 0 <= number <= 5_000_000
            ):
                raise DataValidationError("D509 unsafe funnel counter")
            counts[key] = number
        ready = value.get("paper_research_cohort_complete")
        if ready is not None and type(ready) is not bool:
            raise DataValidationError("D509 nonboolean complete cohort")
        raw_events = value.get("paper_event_counts", {})
        if (type(raw_events) is not dict or
                set(raw_events) - SAFE_PAPER_EVENT_COUNTS or
                any(type(v) is not int or not 0 <= v <= 5_000_000
                    for v in raw_events.values())):
            raise DataValidationError("D509 untrusted PAPER events")
        # Old receipts populated every counter with zero on exception.
        # No returned cycle report means the counts are unknown, not zero.
        events = {name: (raw_events.get(name) if value["primary_result"] == "returned" else None)
                  for name in sorted(SAFE_PAPER_EVENT_COUNTS)}
        # D639 contains only bounded aggregate counters. Older receipts and
        # invalid optional details remain unknown, never inferred as zero.
        risk_diagnostics = (
            bounded_risk_diagnostics(value.get("risk_diagnostics_d639"))
            if value["primary_result"] == "returned" else None
        )
        # D459 is the latest completed lease only. 'now' always comes
        # from the separate D456 heartbeat and never from this receipt.
        if age > _MAX_AGE_MS:
            state = "last_lease_stale"
        elif value["primary_result"] == "raised_exception":
            state = "last_lease_abstained"
        elif value["primary_status"] == "finite_public_paper_research_stopped":
            state = "last_lease_stopped_for_operator"
        elif ready is not True:
            state = "confirmed_n50_cohort_not_proven"
        elif not counts["paper_cohort_researched_count"]:
            state = "confirmed_cohort_not_yet_researched"
        elif not counts["paper_relative_btc_hypotheses"]:
            state = "no_eligible_hypothesis_after_btc_filters"
        elif events["paper_position_created"]:
            state = "paper_position_recorded_in_lease"
        elif events["paper_open_pending_armed"]:
            state = "paper_open_pending_in_lease"
        else:
            state = "candidates_without_paper_fill"
        return {
            "schema_version": "d509-paper-decision-funnel-v1",
            "status": state,
            "last_lease_at_ms": timestamp,
            "sampled_at_ms": now_ms,
            "last_lease_age_ms": age,
            "primary_result": value["primary_result"],
            "primary_failure_stage": stage,
            "primary_failure_category": category,
            "kline_receive_buffer_summary": buffer,
            "research_cohort_complete": ready,
            "counters": dict(sorted(counts.items())),
            "paper_event_counts": events,
            "risk_diagnostics_d639": risk_diagnostics,
            "source": "previous_completed_public_lease_only",
            "websocket_live_health_verified": False,
            "exchange_orders_verified": False,
            "orders_sent": False,
        }
    except (OSError, DataValidationError, ValueError, UnicodeError,
            TypeError, OverflowError, AttributeError):
        raise PaperDecisionUnavailable(
            "paper_decision_funnel_not_available"
        ) from None
