"""Stock management — ruptures, minimums, reordering, and alerts.

The operational layer that watches stock levels and warns BEFORE the
product runs out. Three things:
1. StockAlert: a product below its minimum
2. ReorderPoint: when to order more (including lead time)
3. RuptureReport: what's already out and how much revenue is lost

This module is PURE — no I/O, no database, no network. The runtime
feeds it stock levels and it returns decisions.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class AlertSeverity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    OUT_OF_STOCK = "out_of_stock"


@dataclass(frozen=True)
class StockAlert:
    """One alert about a product's stock level."""

    sku: str
    channel: str
    available: int
    minimum: int
    severity: AlertSeverity
    """INFO = above reorder point
       WARNING = below reorder point
       CRITICAL = below minimum
       OUT_OF_STOCK = zero"""
    reorder_quantity: int = 0
    """How many units to order (0 = no reorder needed)."""


@dataclass(frozen=True)
class RuptureImpact:
    """The economic impact of being out of stock."""

    sku: str
    days_out_of_stock: int
    estimated_lost_sales: int
    estimated_lost_margin_cents: int


@dataclass(frozen=True)
class StockPolicy:
    """Stock rules for one product.

    minimum: below this = CRITICAL alert
    reorder_point: below this = WARNING alert + suggested reorder
    lead_time_days: how long the supplier takes to deliver
    daily_sales_rate: average units sold per day
    """

    sku: str
    minimum: int = 5
    reorder_point: int = 10
    lead_time_days: int = 7
    daily_sales_rate: float = 0.5


class StockManager:
    """Pure stock logic: alerts, reorder points, rupture impact."""

    @staticmethod
    def check(
        sku: str,
        available: int,
        policy: StockPolicy,
    ) -> StockAlert:
        """Evaluate one product's stock against its policy."""
        if available <= 0:
            return StockAlert(
                sku=sku, channel="all", available=0,
                minimum=policy.minimum,
                severity=AlertSeverity.OUT_OF_STOCK,
                reorder_quantity=StockManager.reorder_quantity(policy, 0),
            )
        if available < policy.minimum:
            return StockAlert(
                sku=sku, channel="all", available=available,
                minimum=policy.minimum,
                severity=AlertSeverity.CRITICAL,
                reorder_quantity=StockManager.reorder_quantity(policy, available),
            )
        if available < policy.reorder_point:
            return StockAlert(
                sku=sku, channel="all", available=available,
                minimum=policy.minimum,
                severity=AlertSeverity.WARNING,
                reorder_quantity=StockManager.reorder_quantity(policy, available),
            )
        return StockAlert(
            sku=sku, channel="all", available=available,
            minimum=policy.minimum,
            severity=AlertSeverity.INFO,
        )

    @staticmethod
    def reorder_quantity(policy: StockPolicy, current: int) -> int:
        """How many units to order: cover lead time demand + buffer to reorder point.

        Formula:
            demand_during_lead_time = daily_rate × lead_time_days
            target = max(reorder_point, demand_during_lead_time + minimum)
            order = max(0, target − current)
        """
        demand = int(policy.daily_sales_rate * policy.lead_time_days)
        target = max(policy.reorder_point, demand + policy.minimum)
        # Negative stock (inventory adjustments) never inflates the order
        return max(0, target - max(0, current))

    @staticmethod
    def rupture_impact(
        sku: str,
        days_out: int,
        average_price_cents: int,
        average_margin_cents: int,
        daily_sales_rate: float = 0.5,
    ) -> RuptureImpact:
        """The revenue and margin lost from being out of stock."""
        lost_sales = int(days_out * daily_sales_rate)
        return RuptureImpact(
            sku=sku,
            days_out_of_stock=days_out,
            estimated_lost_sales=lost_sales,
            estimated_lost_margin_cents=lost_sales * average_margin_cents,
        )

    @staticmethod
    def batch_check(
        stock_levels: dict[str, int],
        policies: dict[str, StockPolicy],
    ) -> list[StockAlert]:
        """Check multiple products at once; returns sorted by severity."""
        alerts = []
        for sku, available in stock_levels.items():
            policy = policies.get(sku)
            if policy is None:
                continue
            alerts.append(StockManager.check(sku, available, policy))

        severity_order = {
            AlertSeverity.OUT_OF_STOCK: 0,
            AlertSeverity.CRITICAL: 1,
            AlertSeverity.WARNING: 2,
            AlertSeverity.INFO: 3,
        }
        alerts.sort(key=lambda a: severity_order[a.severity])
        return alerts
