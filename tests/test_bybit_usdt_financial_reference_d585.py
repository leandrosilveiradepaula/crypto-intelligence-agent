"""Official linear USDT formula examples + explicit hypothetical boundaries."""
from decimal import Decimal as D
import unittest

from crypto_intelligence_agent.bybit_usdt_financial_reference_d585 import (
    reference_order_cost, reference_isolated_liquidation,
)
from crypto_intelligence_agent.market_data import DataValidationError


class D585BybitFinancialReferenceTests(unittest.TestCase):
    def test_official_order_cost_long_example(self):
        r = reference_order_cost(side="LONG", leverage=10, notional=D("50000"),
                                 total_budget=D("5052.25"), open_taker_bps=D("5.5"),
                                 reserve_non_vip_taker_bps=D("5.5"))
        self.assertEqual(r.initial_margin_quote, D("5000"))
        self.assertEqual(r.assumed_open_taker_fee_quote, D("27.5"))
        self.assertEqual(r.estimated_close_fee_reserve_quote, D("24.75"))
        self.assertEqual(r.total_order_cost_quote, D("5052.25"))
        self.assertEqual(r.max_notional_if_total_budget_quote, D("50000"))
        self.assertFalse(r.report()["fee_reserve_is_realized_charge"])
        self.assertFalse(r.report()["account_balance_verified"])

    def test_short_50x_reserve_and_cost_cap(self):
        r = reference_order_cost(side="SHORT", leverage=50, notional=D("50"),
                                 total_budget=D("1"), open_taker_bps=D("5.5"),
                                 reserve_non_vip_taker_bps=D("5.5"))
        self.assertEqual(r.total_order_cost_quote, D("1.05555"))
        self.assertEqual(r.estimated_close_fee_reserve_quote, D("0.02805"))
        self.assertEqual(r.max_notional_if_total_budget_quote.quantize(D("0.00001")), D("47.36867"))
        self.assertFalse(r.report()["venue_fee_schedule_verified"])

    def test_open_and_reserve_rates_are_independent(self):
        r = reference_order_cost(side="SHORT", leverage=50, notional=D("50"),
                                 total_budget=D("1"), open_taker_bps=D("4"),
                                 reserve_non_vip_taker_bps=D("5.5"))
        self.assertEqual(r.total_order_cost_quote, D("1.04805"))

    def test_official_isolated_long_example(self):
        r = reference_isolated_liquidation(side="LONG", leverage=50, entry_price=D("40000"),
              units=D("1"), maintenance_bps=D("50"), mm_deduction_quote=D("0"),
              extra_margin_quote=D("3000"), taker_bps=D("5.5"), stop_mark_price=D("39000"))
        self.assertEqual(r.reference_liquidation_price_quote.quantize(D("0.01")), D("36380.25"))
        self.assertEqual(r.stop_relation, "stop_before_liquidation")

    def test_short_fixed_tier_can_precede_half_percent_stop(self):
        args = dict(side="SHORT", leverage=50, entry_price=D("100"), units=D("0.5"),
                    mm_deduction_quote=D("0"), extra_margin_quote=D("0"),
                    taker_bps=D("5.5"), stop_mark_price=D("100.5"))
        for mm, expected in (("50","stop_before_liquidation"),("100","stop_before_liquidation"),
                             ("150","liquidation_at_or_before_stop"),("200","no_adverse_room_in_scenario")):
            with self.subTest(mm=mm):
                r = reference_isolated_liquidation(**args, maintenance_bps=D(mm))
                self.assertEqual(r.stop_relation, expected)
        r = reference_isolated_liquidation(**args, maintenance_bps=D("150"))
        self.assertEqual(r.adverse_distance_pct.quantize(D("0.000001")), D("0.492611"))

    def test_deduction_and_extra_margin_change_fixed_tier_threshold(self):
        args = dict(side="SHORT", leverage=50, entry_price=D("100"), units=D("1"),
                    maintenance_bps=D("100"), taker_bps=D("5.5"), stop_mark_price=D("100.5"))
        a = reference_isolated_liquidation(**args, mm_deduction_quote=D("0"), extra_margin_quote=D("0"))
        b = reference_isolated_liquidation(**args, mm_deduction_quote=D("0.2"), extra_margin_quote=D("1"))
        self.assertGreater(b.reference_liquidation_price_quote, a.reference_liquidation_price_quote)

    def test_invalid_terms_not_coerced(self):
        args = dict(side="SHORT", leverage=50, entry_price=D("100"), units=D("1"),
                    maintenance_bps=D("50"), mm_deduction_quote=D("0"),
                    extra_margin_quote=D("0"), taker_bps=D("5.5"), stop_mark_price=D("100.5"))
        for bad in ({"side":"BUY"}, {"leverage":True}, {"units":1.0},
                    {"maintenance_bps":D("NaN")}, {"maintenance_bps":D("10000")},
                    {"mm_deduction_quote":D("1")}, {"extra_margin_quote":D("-1")}):
            with self.subTest(bad=bad), self.assertRaises(DataValidationError):
                reference_isolated_liquidation(**{**args, **bad})
        with self.assertRaises(DataValidationError):
            reference_order_cost(side="SHORT", leverage=50, notional=D("50"),
                                 total_budget=D("1"), open_taker_bps=D("-1"),
                                 reserve_non_vip_taker_bps=D("5.5"))
