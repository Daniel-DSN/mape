"""Supplier health — alive vs dead, the dimension that saves your business.

The user's doctrine: "não adianta ser o mais em conta se o fornecedor
não entrega o produto."

The health signals (from aliexpress.ds.product.get → ae_store_info):
- shipping_speed_rating  (0-5): does the supplier actually ship?
- communication_rating    (0-5): do they respond when things go wrong?
- item_as_described_rating (0-5): does the product match the listing?
- orders_count: proven sales (the market already trusted them)
- evaluateRate: percentage of positive evaluations

The verdict:
- ALIVE: all store ratings ≥ 3.0 AND orders > 0 (safe to buy)
- WARNING: any rating 2.0-2.9 OR low orders (buy with caution)
- DEAD: any rating < 2.0 OR zero orders (never buy)

The recommendation rule:
    cheapest among ALIVE suppliers — a dead supplier is not cheap,
    it's a loss (the product never arrives, the customer asks for
    a refund, and you pay the damage).
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class SupplierStatus(str, Enum):
    ALIVE = "alive"
    WARNING = "warning"
    DEAD = "dead"


@dataclass(frozen=True)
class SupplierHealth:
    """The supplier's operational vital signs."""

    store_id: str = ""
    store_name: str = ""
    store_country: str = ""

    shipping_speed: float = 0.0
    """0-5: do they ship on time?"""

    communication: float = 0.0
    """0-5: do they respond?"""

    as_described: float = 0.0
    """0-5: does the product match the photos?"""

    evaluate_rate: float = 0.0
    """0-100: percentage of positive evaluations."""

    orders_count: int = 0
    """Proven sales through this listing."""

    @property
    def status(self) -> SupplierStatus:
        """The verdict: alive, warning, or dead."""
        ratings = (self.shipping_speed, self.communication, self.as_described)
        if any(r < 2.0 for r in ratings) or self.orders_count == 0:
            return SupplierStatus.DEAD
        if any(r < 3.0 for r in ratings):
            return SupplierStatus.WARNING
        return SupplierStatus.ALIVE

    @property
    def is_buyable(self) -> bool:
        """True when the risk is acceptable (alive or strong warning)."""
        return self.status in (SupplierStatus.ALIVE, SupplierStatus.WARNING)

    @property
    def health_score(self) -> float:
        """0-10 composite: the life force of the supplier."""
        avg_rating = (self.shipping_speed + self.communication + self.as_described) / 3
        import math
        order_signal = math.log1p(self.orders_count) / math.log1p(50000)
        eval_signal = self.evaluate_rate / 100 if self.evaluate_rate else 0.5
        return round(
            avg_rating * 0.4 + order_signal * 5 * 0.3 + eval_signal * 10 * 0.3,
            2,
        )

    @classmethod
    def from_product_get(cls, raw: dict) -> "SupplierHealth":
        """Parse the ae_store_info + logistics from ds.product.get."""
        result = raw.get("result", {})
        store = result.get("ae_store_info", {}) or {}

        return cls(
            store_id=str(store.get("store_id", "")),
            store_name=(store.get("store_name") or "")[:60],
            store_country=store.get("store_country_code", ""),
            shipping_speed=float(store.get("shipping_speed_rating") or 0),
            communication=float(store.get("communication_rating") or 0),
            as_described=float(store.get("item_as_described_rating") or 0),
            evaluate_rate=float(
                store.get("positive_feedback_rate")
                or store.get("evaluate_rate")
                or 0
            ),
        )

    @classmethod
    def from_search_result(cls, p: dict) -> "SupplierHealth":
        """Build health from a search result (less data, still useful)."""
        orders_raw = str(p.get("orders", "0")).replace("+", "").replace(",", "")
        try:
            orders = int(orders_raw)
        except ValueError:
            orders = 0

        try:
            rating = float(p.get("score") or 0)
        except (ValueError, TypeError):
            rating = 0.0

        try:
            eval_rate = float(
                str(p.get("evaluateRate", "0")).replace("%", "").replace(",", ".")
            )
        except (ValueError, TypeError):
            eval_rate = 0.0

        return cls(
            store_name="",
            shipping_speed=rating,  # product score is the best proxy
            communication=rating,
            as_described=rating,
            evaluate_rate=eval_rate,
            orders_count=orders,
        )
