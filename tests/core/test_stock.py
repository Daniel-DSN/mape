"""Tests for the stock management module.

Covers:
1. All four severity levels (info, warning, critical, out of stock)
2. Reorder quantity math (lead time demand + buffer)
3. Rupture impact estimation
4. Batch checking with sorted severity
5. Edge cases: zero daily rate, zero lead time, huge numbers
"""

import pytest

from mape.core.stock import (
    AlertSeverity,
    StockManager,
    StockPolicy,
)


class TestSeverityLevels:
    def test_info_when_above_reorder_point(self):
        policy = StockPolicy(sku="MUG-01", minimum=5, reorder_point=10)
        alert = StockManager.check("MUG-01", 20, policy)
        assert alert.severity is AlertSeverity.INFO
        assert alert.reorder_quantity == 0

    def test_warning_below_reorder_point(self):
        policy = StockPolicy(sku="MUG-01", minimum=5, reorder_point=10)
        alert = StockManager.check("MUG-01", 8, policy)
        assert alert.severity is AlertSeverity.WARNING
        assert alert.reorder_quantity > 0

    def test_critical_below_minimum(self):
        policy = StockPolicy(sku="MUG-01", minimum=5, reorder_point=10)
        alert = StockManager.check("MUG-01", 3, policy)
        assert alert.severity is AlertSeverity.CRITICAL

    def test_out_of_stock_at_zero(self):
        policy = StockPolicy(sku="MUG-01", minimum=5, reorder_point=10)
        alert = StockManager.check("MUG-01", 0, policy)
        assert alert.severity is AlertSeverity.OUT_OF_STOCK

    def test_exact_reorder_point_is_info(self):
        policy = StockPolicy(sku="MUG-01", minimum=5, reorder_point=10)
        alert = StockManager.check("MUG-01", 10, policy)
        assert alert.severity is AlertSeverity.INFO

    def test_exact_minimum_is_warning(self):
        policy = StockPolicy(sku="MUG-01", minimum=5, reorder_point=10)
        alert = StockManager.check("MUG-01", 5, policy)
        assert alert.severity is AlertSeverity.WARNING


class TestReorderQuantity:
    def test_no_reorder_when_stock_sufficient(self):
        policy = StockPolicy(sku="X", minimum=5, reorder_point=10, lead_time_days=7, daily_sales_rate=0.5)
        assert StockManager.reorder_quantity(policy, 50) == 0

    def test_reorder_covers_lead_time_demand(self):
        # daily 2 × lead 10 = 20 demand, + minimum 5 → target 25
        policy = StockPolicy(sku="X", minimum=5, reorder_point=10, lead_time_days=10, daily_sales_rate=2.0)
        assert StockManager.reorder_quantity(policy, 0) == 25

    def test_reorder_respects_reorder_point_when_higher(self):
        # daily 0.1 × lead 7 = 0 demand, + minimum 5 → 5, but reorder_point 20 wins
        policy = StockPolicy(sku="X", minimum=5, reorder_point=20, lead_time_days=7, daily_sales_rate=0.1)
        assert StockManager.reorder_quantity(policy, 10) == 10

    def test_zero_daily_rate_zero_lead_time(self):
        policy = StockPolicy(sku="X", minimum=0, reorder_point=0, lead_time_days=0, daily_sales_rate=0.0)
        assert StockManager.reorder_quantity(policy, 0) == 0

    def test_partial_reorder(self):
        # target 25, have 20 → order 5
        policy = StockPolicy(sku="X", minimum=5, reorder_point=10, lead_time_days=10, daily_sales_rate=2.0)
        assert StockManager.reorder_quantity(policy, 20) == 5

    def test_negative_current_stock_treated_as_zero(self):
        # damaged/inventory adjustments can go negative; treat as 0
        policy = StockPolicy(sku="X", minimum=5, reorder_point=10, lead_time_days=0, daily_sales_rate=0)
        assert StockManager.reorder_quantity(policy, -3) == 10


class TestRuptureImpact:
    def test_full_rupture_impact(self):
        impact = StockManager.rupture_impact(
            sku="CHAIR-01", days_out=10,
            average_price_cents=67451, average_margin_cents=12108,
            daily_sales_rate=0.5,
        )
        assert impact.estimated_lost_sales == 5
        assert impact.estimated_lost_margin_cents == 5 * 12108

    def test_zero_days_no_impact(self):
        impact = StockManager.rupture_impact(
            sku="X", days_out=0,
            average_price_cents=1000, average_margin_cents=200,
        )
        assert impact.estimated_lost_sales == 0
        assert impact.estimated_lost_margin_cents == 0

    def test_high_velocity_rupture(self):
        impact = StockManager.rupture_impact(
            sku="X", days_out=30,
            average_price_cents=2000, average_margin_cents=500,
            daily_sales_rate=10.0,
        )
        assert impact.estimated_lost_sales == 300
        assert impact.estimated_lost_margin_cents == 150000


class TestBatchCheck:
    def test_batch_returns_sorted_by_severity(self):
        policies = {
            "A": StockPolicy(sku="A", minimum=5, reorder_point=10),
            "B": StockPolicy(sku="B", minimum=5, reorder_point=10),
            "C": StockPolicy(sku="C", minimum=5, reorder_point=10),
            "D": StockPolicy(sku="D", minimum=5, reorder_point=10),
        }
        stock = {"A": 0, "B": 3, "C": 8, "D": 50}
        alerts = StockManager.batch_check(stock, policies)
        severities = [a.severity for a in alerts]
        assert severities == [
            AlertSeverity.OUT_OF_STOCK,
            AlertSeverity.CRITICAL,
            AlertSeverity.WARNING,
            AlertSeverity.INFO,
        ]

    def test_batch_skips_unknown_skus(self):
        policies = {"A": StockPolicy(sku="A", minimum=5, reorder_point=10)}
        alerts = StockManager.batch_check({"A": 3, "UNKNOWN": 0}, policies)
        assert len(alerts) == 1
        assert alerts[0].sku == "A"

    def test_batch_empty_inputs(self):
        assert StockManager.batch_check({}, {}) == []


class TestStockAlertImmutability:
    def test_alert_is_frozen(self):
        policy = StockPolicy(sku="X", minimum=5, reorder_point=10)
        alert = StockManager.check("X", 3, policy)
        with pytest.raises(Exception):
            alert.sku = "HACKED"
