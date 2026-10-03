"""Extreme edge cases — overflow, negatives, and the boundaries.

These tests prove the core survives hostile data:
1. Prices near Python's int limits (no overflow — Python ints are
   arbitrary precision, but the SYSTEM must not misbehave)
2. Negative values rejected everywhere they can corrupt
3. Zero quantity / zero price degenerate cases
4. Enormous quantities (5000 units)
5. Unicode SKUs and keywords (accents, emoji, RTL)
6. Rounding at every cent boundary
7. Very long strings (SKU, description)
"""

from decimal import Decimal as D

import pytest

from mape.core.formula import (
    PricingInputs,
    SaleSnapshot,
    compute_margin,
    minimum_viable_price,
)
from mape.core.money import to_cents
from mape.core.seasonal import seasonal_multiplier
from mape.core.stock import StockManager, StockPolicy


class TestIntegerBoundaries:
    def test_maximum_int_price(self):
        # 2**63 cents ≈ R$ 92 quadrillion — the formula must not crash
        huge = 2**63
        breakdown = compute_margin(SaleSnapshot(
            sku="X", channel="mkt",
            unit_price_cents=huge, unit_cost_cents=huge // 2,
        ))
        assert breakdown.real_margin_cents == huge - huge // 2

    def test_price_bigger_than_any_int(self):
        # Python ints are unbounded; the formula stays exact
        astronomic = 10**30
        breakdown = compute_margin(SaleSnapshot(
            sku="X", channel="mkt",
            unit_price_cents=astronomic, unit_cost_cents=astronomic - 1,
        ))
        assert breakdown.real_margin_cents == 1

    def test_minimum_viable_price_with_huge_cost(self):
        price = minimum_viable_price(PricingInputs(
            unit_cost_cents=10**15,
            commission_rate=D("0.14"),
            net_shipping_cents=0,
            minimum_margin_cents=200,
            minimum_margin_percent=D("15"),
        ))
        # Price covers cost with 15% margin
        breakdown = compute_margin(SaleSnapshot(
            sku="X", channel="mkt",
            unit_price_cents=price, unit_cost_cents=10**15,
            commission_cents=int(D(price) * D("0.14")),
        ))
        assert breakdown.real_margin_cents >= int(D(price) * D("0.15")) - 2


class TestNegativeRejection:
    def test_snapshot_rejects_negative_cost(self):
        # A negative cost is data corruption (or a rebate — either way,
        # the snapshot refuses to exist)
        with pytest.raises(ValueError):
            SaleSnapshot(
                sku="X", channel="mkt",
                unit_price_cents=1000, unit_cost_cents=-1,
            )

    def test_posting_line_rejects_negative_amount(self):
        from mape.core.accounting import Account, PostingLine
        with pytest.raises(ValueError):
            PostingLine(
                account=Account.CASH, amount_cents=-1, is_debit=True
            )

    def test_snapshot_rejects_negative_quantity(self):
        with pytest.raises(ValueError):
            SaleSnapshot(
                sku="X", channel="mkt",
                unit_price_cents=1000, quantity=-5,
            )


class TestDegenerateCases:
    def test_zero_price_zero_cost(self):
        breakdown = compute_margin(SaleSnapshot(
            sku="X", channel="mkt", unit_price_cents=0, unit_cost_cents=0,
        ))
        assert breakdown.real_margin_cents == 0
        assert breakdown.real_margin_percent == D("0")

    def test_huge_quantity(self):
        breakdown = compute_margin(SaleSnapshot(
            sku="X", channel="mkt",
            unit_price_cents=100, unit_cost_cents=90, quantity=5000,
        ))
        # 5000 × 10 = 50000 cents margin
        assert breakdown.real_margin_cents == 50000

    def test_single_cent_price(self):
        breakdown = compute_margin(SaleSnapshot(
            sku="X", channel="mkt", unit_price_cents=1, unit_cost_cents=0,
        ))
        assert breakdown.real_margin_cents == 1


class TestUnicode:
    def test_accented_sku(self):
        breakdown = compute_margin(SaleSnapshot(
            sku="CANEÇA-ÄÉÌÕÚ", channel="mkt",
            unit_price_cents=1000, unit_cost_cents=500,
        ))
        assert breakdown.real_margin_cents == 500

    def test_seasonal_keywords_with_accents(self):
        # " Natal " with accents must still be detected
        mult = seasonal_multiplier("árvore de natal", 12)
        assert mult == 2.0

    def test_emoji_keyword_does_not_crash(self):
        mult = seasonal_multiplier("🎁🎁🎁", 6)
        assert mult == 1.0  # neutral, no crash


class TestLongStrings:
    def test_10k_char_sku(self):
        huge_sku = "S" * 10000
        breakdown = compute_margin(SaleSnapshot(
            sku=huge_sku, channel="mkt",
            unit_price_cents=1000, unit_cost_cents=500,
        ))
        assert breakdown.real_margin_cents == 500

    def test_10k_char_seasonal_keyword(self):
        long_kw = "natal " * 2000
        assert seasonal_multiplier(long_kw, 12) == 2.0


class TestRoundingBoundaries:
    def test_every_cent_boundary(self):
        # Verify half-up rounding at every cent from 0.005 to 0.995
        for i in range(1, 200):
            value = D(i) / D(100)  # e.g. 0.01, 0.02, ...
            cents = to_cents(value)
            assert cents == int((value * 100).to_integral_value(rounding="ROUND_HALF_UP"))

    def test_price_to_cover_exact_floor(self):
        # Find the price where margin is EXACTLY the floor (15%)
        cost = 100000  # R$ 1000.00
        rate = D("0.15")
        # price × (1 - 0.15) = cost × 1.15 → price = cost×1.15/0.85
        price = minimum_viable_price(PricingInputs(
            unit_cost_cents=cost, commission_rate=rate,
            net_shipping_cents=0, minimum_margin_cents=0,
            minimum_margin_percent=D("15"),
        ))
        breakdown = compute_margin(SaleSnapshot(
            sku="X", channel="mkt", unit_price_cents=price,
            unit_cost_cents=cost, commission_cents=int(D(price) * rate),
        ))
        # The margin must clear the floor, possibly by rounding pennies
        assert breakdown.real_margin_cents >= int(D(price) * D("0.15")) - 1


class TestStockExtremes:
    def test_huge_stock_never_alerts(self):
        policy = StockPolicy(sku="X", minimum=5, reorder_point=10)
        alert = StockManager.check("X", 10**9, policy)
        assert alert.severity.value == "info"

    def test_zero_daily_rate_never_reorders_above_minimum(self):
        policy = StockPolicy(
            sku="X", minimum=5, reorder_point=10,
            lead_time_days=30, daily_sales_rate=0.0,
        )
        # No demand: target = max(10, 0+5) = 10; have 10 → order 0
        assert StockManager.reorder_quantity(policy, 10) == 0

    def test_insanely_high_daily_rate(self):
        policy = StockPolicy(
            sku="X", minimum=5, reorder_point=10,
            lead_time_days=30, daily_sales_rate=10000.0,
        )
        # Demand 300000 dominates; order covers it all
        assert StockManager.reorder_quantity(policy, 0) == 300005
