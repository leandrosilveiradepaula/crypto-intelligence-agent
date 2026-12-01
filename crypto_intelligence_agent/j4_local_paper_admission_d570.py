"""D570: admit concurrent *locally simulated* positions, not native stops.

Only the existing dynamic PAPER path opts in. The caller holds the AUTO2
write transaction and the resident's per-action owner lock. Unknown, missing
or inconsistent evidence still blocks OPEN. Serialize entry reservations;
held positions are governed by exposure caps, one active net position per
symbol and existing technical capacity, not a fixed target.
"""
from dataclasses import replace
from pathlib import Path

from .market_data import DataGapError, DataValidationError
from .paper_open_health import PaperOpenHealth, PaperProtectionState
from .paper_position_inspection import inspect_paper_position
from .synthetic_order_lifecycle import PaperOrderEffect, PaperOrderIntent, PaperOrderStatus, PaperVenue
from .j4_private_paper_ws_operator_d425 import _JOURNAL, _private_directory, load_private_paper_routes


def checked_routed_paper_health(*, health, entries, receipts, order_path: Path,
                               position_path: Path, intent: PaperOrderIntent,
                               for_fill: bool) -> PaperOpenHealth:
    """Never relabel a hypothetical stop as native or override UNKNOWN."""
    from .j4_automatic_entry_materializer_d448 import (
        _ORDER_FILE, _MAX_POSITIONS, _read_plan, _read_routes, _expected_route,
    )
    if (type(health) is not PaperOpenHealth or type(for_fill) is not bool
            or type(intent) is not PaperOrderIntent
            or intent.effect is not PaperOrderEffect.OPEN
            or intent.venue is not PaperVenue.BYBIT_V5
            or not intent.intent_id.startswith("fixture_observed_open_")
            or order_path.name != _ORDER_FILE or position_path.name != _JOURNAL
            or order_path.parent != position_path.parent):
        raise DataValidationError("D570 exact local observed PAPER journals required")
    home = _private_directory(order_path.parent)
    def deny(reason):
        return replace(health, new_open_allowed=False, reason=reason)
    states = {f.protection_state for f in health.fills}
    if states - {PaperProtectionState.CLOSED_FLAT_HYPOTHETICAL_ONLY,
                 PaperProtectionState.PROTECTED_HYPOTHETICAL_ONLY}:
        return health
    if any(e.snapshot.requires_reconciliation or e.snapshot.status is PaperOrderStatus.UNKNOWN
           for e in entries):
        return deny("paper_open_health_unknown")
    pending = [e for e in entries if e.intent.effect is PaperOrderEffect.OPEN
               and e.snapshot.status in (PaperOrderStatus.PENDING, PaperOrderStatus.ACKNOWLEDGED,
                                         PaperOrderStatus.PARTIALLY_FILLED)]
    if for_fill:
        if (len(pending) != 1 or pending[0].intent != intent
                or pending[0].events or pending[0].snapshot.status is not PaperOrderStatus.PENDING):
            return deny("paper_local_open_pending_conflict")
    elif pending:
        return deny("paper_local_open_pending_conflict")
    active = tuple(f for f in health.fills
                   if f.protection_state is PaperProtectionState.PROTECTED_HYPOTHETICAL_ONLY)
    if len(active) >= _MAX_POSITIONS:
        return deny("paper_local_route_capacity")
    try:
        manifest = _read_routes(home)
        by_id = {x["position_id"]: x for x in manifest}
        by_open = {e.intent.intent_id: e for e in entries}
        symbols = set()
        for fill in active:
            if fill.position_id is None or fill.position_id not in by_id:
                return deny("paper_local_route_unavailable")
            entry = by_open[fill.intent_id]
            receipt = receipts.get(fill.intent_id)
            if receipt is None:
                return deny("paper_local_route_unavailable")
            plan = _read_plan(home, entry.intent, receipt)
            view = inspect_paper_position(position_path, fill.position_id).balance
            if (view.confirmed_remaining_units <= 0 or view.reserved_unfilled_units != 0
                    or view.opening_intent_id != fill.intent_id
                    or view.opening_margin_intent != receipt
                    or view.plan_version != plan["plan_version"]
                    or view.position_id != plan["position_id"]
                    or view.symbol != plan["symbol"] or view.side.value != plan["side"]
                    or by_id[fill.position_id] != _expected_route(plan)
                    or view.symbol in symbols):
                return deny("paper_local_route_unavailable")
            symbols.add(view.symbol)
        if manifest and load_private_paper_routes(home).monitored_symbols != frozenset(symbols):
            return deny("paper_local_route_unavailable")
        if intent.symbol in symbols:
            return deny("paper_local_symbol_already_held")
    except (DataGapError, DataValidationError, OSError, ValueError, KeyError, TypeError, ArithmeticError):
        return deny("paper_local_route_unavailable")
    return replace(health, new_open_allowed=True,
                   reason="local_paper_routes_checked_not_native")
