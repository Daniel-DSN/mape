"""Report metrics — the frozen value objects every report is built from."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class DailyMetrics:
    """One day of PDV operations, distilled into numbers."""

    date: str
    """YYYY-MM-DD"""

    # Sales
    total_sales: int = 0
    """Number of sales completed."""

    total_revenue_cents: int = 0
    """Gross revenue (before discounts)."""

    total_discount_cents: int = 0
    """Discounts applied."""

    total_net_cents: int = 0
    """Revenue after discounts."""

    total_cost_cents: int = 0
    """Cost of goods sold."""

    total_margin_cents: int = 0
    """Net margin (revenue - cost - fees)."""

    total_payment_fees_cents: int = 0
    """Acquirer fees (maquininha)."""

    # By payment method
    sales_by_method: dict[str, int] = field(default_factory=dict)
    """{"pix": 5, "dinheiro": 3, "debito": 2}"""

    revenue_by_method_cents: dict[str, int] = field(default_factory=dict)
    """{"pix": 25000, "dinheiro": 15000, "debito": 10000}"""

    # By SKU (top sellers)
    sales_by_sku: dict[str, int] = field(default_factory=dict)
    """{"MUG-01": 5, "CHAIR-01": 1}"""

    revenue_by_sku_cents: dict[str, int] = field(default_factory=dict)

    # Cash sessions
    cash_sessions_opened: int = 0
    cash_sessions_closed: int = 0
    cash_expected_cents: int = 0
    cash_counted_cents: int = 0
    cash_difference_cents: int = 0

    # Returns
    returns_count: int = 0
    returns_damage_cents: int = 0

    # Derived
    @property
    def average_ticket_cents(self) -> int:
        return self.total_net_cents // self.total_sales if self.total_sales else 0

    @property
    def margin_percent(self) -> float:
        if self.total_net_cents == 0:
            return 0.0
        return round(self.total_margin_cents / self.total_net_cents * 100, 2)

    def to_dict(self) -> dict:
        return {
            "date": self.date,
            "total_sales": self.total_sales,
            "total_revenue_cents": self.total_revenue_cents,
            "total_discount_cents": self.total_discount_cents,
            "total_net_cents": self.total_net_cents,
            "total_cost_cents": self.total_cost_cents,
            "total_margin_cents": self.total_margin_cents,
            "total_payment_fees_cents": self.total_payment_fees_cents,
            "sales_by_method": self.sales_by_method,
            "revenue_by_method_cents": self.revenue_by_method_cents,
            "sales_by_sku": self.sales_by_sku,
            "revenue_by_sku_cents": self.revenue_by_sku_cents,
            "cash_sessions_opened": self.cash_sessions_opened,
            "cash_sessions_closed": self.cash_sessions_closed,
            "cash_expected_cents": self.cash_expected_cents,
            "cash_counted_cents": self.cash_counted_cents,
            "cash_difference_cents": self.cash_difference_cents,
            "returns_count": self.returns_count,
            "returns_damage_cents": self.returns_damage_cents,
            "average_ticket_cents": self.average_ticket_cents,
            "margin_percent": self.margin_percent,
        }


@dataclass(frozen=True)
class PeriodComparison:
    """Two periods compared — growth, trends, anomalies."""

    period_a: DailyMetrics | None
    period_b: DailyMetrics | None
    """period_b is the more RECENT one (today), period_a is baseline (yesterday)."""

    revenue_growth_cents: int = 0
    """period_b.revenue - period_a.revenue (positive = growth)."""

    revenue_growth_percent: float = 0.0

    sales_growth: int = 0
    """Difference in sales count."""

    margin_growth_cents: int = 0

    average_ticket_growth_cents: int = 0

    anomalies: list[str] = field(default_factory=list)
    """Detected anomalies: sudden drops, spikes, cash discrepancies."""
