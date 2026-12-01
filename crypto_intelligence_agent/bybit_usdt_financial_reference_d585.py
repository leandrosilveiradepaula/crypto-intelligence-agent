"""D585: explicit Bybit linear USDT order-cost / isolated liquidation scenarios.

Public formula reference, NOT actual exchange account, current risk tier,
margin balance, fee schedule, liquidation guarantee or order authority.
Existing D454/D568 and D538 historical stress are unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, localcontext

from .market_data import DataValidationError
from .synthetic_cost_scenarios import BPS_DENOMINATOR, _EXACT_CONTEXT, _amount, _rate


def _side_leverage(side: str, leverage: int):
    if side not in ("LONG", "SHORT") or type(side) is not str or type(leverage) is not int or not 1 <= leverage <= 200:
        raise DataValidationError("D585 explicit USDT linear side/leverage required")
    return Decimal(1 if side == "LONG" else -1), Decimal(leverage)


@dataclass(frozen=True)
class ReferenceOrderCost:
    initial_margin_quote: Decimal
    assumed_open_taker_fee_quote: Decimal
    estimated_close_fee_reserve_quote: Decimal
    total_order_cost_quote: Decimal
    max_notional_if_total_budget_quote: Decimal

    def report(self):
        return {
            "schema_version": "d585-usdt-order-cost-scenario-v1",
            "source": "bybit_public_order_cost_formula_assumed_rates",
            **{k: format(v, "f") for k, v in vars(self).items()},
            "fee_reserve_is_realized_charge": False,
            "venue_fee_schedule_verified": False,
            "account_balance_verified": False,
            "lot_and_risk_tier_sizing_verified": False,
            "orders_sent": False,
        }


def reference_order_cost(*, side: str, leverage: int, notional: Decimal,
                         total_budget: Decimal, open_taker_bps: Decimal,
                         reserve_non_vip_taker_bps: Decimal) -> ReferenceOrderCost:
    """Order price notional, not live mark-based margin. Close fee is a reserve."""
    sign, lev = _side_leverage(side, leverage)
    _amount(notional, "reference order notional")
    _amount(total_budget, "reference total budget")
    _rate(open_taker_bps, "opening taker bps", signed=False)
    _rate(reserve_non_vip_taker_bps, "reserve non-VIP taker bps", signed=False)
    with localcontext(_EXACT_CONTEXT):
        inverse = Decimal(1) / lev
        close_factor = Decimal(1) - sign * inverse
        fee_rate = open_taker_bps / BPS_DENOMINATOR
        reserve_rate = reserve_non_vip_taker_bps / BPS_DENOMINATOR
        margin = notional / lev
        fee = notional * fee_rate
        reserve = notional * close_factor * reserve_rate
        return ReferenceOrderCost(margin, fee, reserve, margin + fee + reserve,
                                  total_budget / (inverse + fee_rate + close_factor * reserve_rate))


@dataclass(frozen=True)
class IsolatedReferenceLiquidation:
    reference_liquidation_price_quote: Decimal | None
    adverse_distance_pct: Decimal | None
    stop_relation: str
    status: str


def reference_isolated_liquidation(*, side: str, leverage: int, entry_price: Decimal,
                                    units: Decimal, maintenance_bps: Decimal,
                                    mm_deduction_quote: Decimal, extra_margin_quote: Decimal,
                                    taker_bps: Decimal, stop_mark_price: Decimal) -> IsolatedReferenceLiquidation:
    """Single fixed-tier isolated scenario; not cross/portfolio margin or a fill.

    A non-adverse threshold is flagged, not offered as a usable liquidation level.
    Never assume extra margin, maintenance deduction or historical tier.
    """
    sign, lev = _side_leverage(side, leverage)
    for value, name in ((entry_price, "entry price"), (units, "quantity"), (stop_mark_price, "stop mark")):
        _amount(value, name)
    for value, name in ((maintenance_bps, "maintenance bps"), (taker_bps, "taker bps")):
        _rate(value, name, signed=False)
        if value >= BPS_DENOMINATOR:
            raise DataValidationError("D585 rate must be below 100 percent")
    for value, name in ((mm_deduction_quote, "maintenance deduction"), (extra_margin_quote, "extra margin")):
        if type(value) is not Decimal or not value.is_finite() or value < 0:
            raise DataValidationError("D585 explicit nonnegative " + name + " required")
        if value:
            _amount(value, name)
    with localcontext(_EXACT_CONTEXT):
        n = units * entry_price
        mm = maintenance_bps / BPS_DENOMINATOR
        fee = taker_bps / BPS_DENOMINATOR
        if mm_deduction_quote > n * mm:
            raise DataValidationError("D585 maintenance deduction exceeds entry maintenance")
        # Bybit UTA isolated USDT formula, using one assumed fixed risk tier.
        numerator = n * (1 - sign / lev) - sign * (
            extra_margin_quote / (1 - sign * fee) + mm_deduction_quote)
        denominator = units * (1 - sign * mm)
        threshold = numerator / denominator
        if threshold <= 0:
            return IsolatedReferenceLiquidation(None, None, "unknown",
                                                 "no_positive_threshold_in_scenario")
        distance = sign * (entry_price - threshold) / entry_price * 100
        stop_distance = sign * (entry_price - stop_mark_price)
        if distance <= 0:
            relation = "no_adverse_room_in_scenario"
        elif stop_distance <= 0:
            relation = "stop_not_adverse_to_entry"
        elif sign * (stop_mark_price - threshold) <= 0:
            relation = "liquidation_at_or_before_stop"
        else:
            relation = "stop_before_liquidation"
        return IsolatedReferenceLiquidation(threshold, distance, relation,
                                             "conditional_fixed_tier_isolated_only")
