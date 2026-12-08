"""D579: closed, sanitized categories for primary PAPER startup failures.

No message text, provider payload, path, symbol, request or credential
leaves this boundary. No change to transport, risk, or recovery policy.
"""
from dataclasses import dataclass

from .bybit_public_j1_transport import J1BybitCaptureError
from .market_data import DataGapError, DataValidationError, MarketDataError

STAGES = frozenset((
    "not_reported", "admission", "n50_capture", "epoch_pin", "rest_warmup",
    "contract_source", "paper_state_load", "dual_streams", "receipt",
))
_TRANSPORT = frozenset((
    "provider_retcode_invalid_no_retry", "provider_region_restriction",
    "provider_rate_limit_no_retry", "provider_request_parameters_rejected_no_retry",
    "provider_server_unavailable_no_retry", "provider_route_or_symbol_unavailable_no_retry",
    "provider_access_or_permission_denied_no_retry", "provider_request_identity_rejected_no_retry",
    "provider_unclassified_ret_code_no_retry", "access_region_or_rate_limit_no_retry",
    "provider_http_error_no_retry", "network_error_no_retry", "invalid_provider_json",
    "origin_or_media_type_rejected", "response_size_rejected",
    "response_body_type_or_size_rejected", "origin_or_get_budget_rejected",
    "unexpected_market_data_query_rejected", "shared_public_rest_lease_busy",
))
CATEGORIES = _TRANSPORT | frozenset((
    "not_reported", "data_gap", "data_validation", "other_market_data",
    "owner_permission_denied", "io_failure", "internal_failure",
    "warmup_clock_window", "owner_status_unavailable", "other_public_capture_failure",
))


@dataclass
class PaperPrimaryProgress:
    stage: str = "not_reported"

    def enter(self, stage):
        if type(stage) is not str or stage not in STAGES:
            raise DataValidationError("D579 invalid startup stage")
        self.stage = stage


def classify_primary_failure(error):
    """Recognize only the existing finite transport vocabulary."""
    args = error.args
    message = args[0] if len(args) == 1 and type(args[0]) is str else None
    if type(error) is J1BybitCaptureError:
        return message if message in _TRANSPORT else "other_public_capture_failure"
    if isinstance(error, DataGapError):
        if message in (
            "D462 too late to prepare safe REST warmup before WS close",
            "D461 REST retrieval outside permitted clock window",
            "D461 cohort REST capture crossed UTC window",
        ):
            return "warmup_clock_window"
        return "data_gap"
    if isinstance(error, DataValidationError):
        if message == "D468 owner status heartbeat unavailable":
            return "owner_status_unavailable"
        return "data_validation"
    if isinstance(error, MarketDataError):
        return "other_market_data"
    if isinstance(error, PermissionError):
        return "owner_permission_denied"
    if isinstance(error, OSError):
        return "io_failure"
    return "internal_failure"


def held_summary(value):
    """Only the bounded completed fallback report, never an active-feed claim."""
    statuses = ("held_paper_lease_completed", "held_paper_lease_degraded",
                "held_paper_lease_stopped", "no_held_paper_positions")
    out = {"last_held_status": "not_reported",
           "last_held_financial_quote_callbacks": None,
           "last_held_noncausal_quote_abstentions": None,
           "last_held_contract_count": None, "last_held_ticker_acks": None}
    if type(value) is not dict or value.get("orders_sent") is not False:
        return out
    status = value.get("status")
    if type(status) is not str or status not in statuses:
        return out
    out["last_held_status"] = status
    if status == "no_held_paper_positions":
        return out
    for src, dst, cap in (
        ("held_financial_quote_callbacks", "last_held_financial_quote_callbacks", 5_000_000),
        ("held_noncausal_quote_abstentions", "last_held_noncausal_quote_abstentions", 5_000_000),
        ("held_contract_count", "last_held_contract_count", 50),
        ("ticker_acks", "last_held_ticker_acks", 1),
    ):
        n = value.get(src)
        if type(n) is int and 0 <= n <= cap:
            out[dst] = n
    return out
