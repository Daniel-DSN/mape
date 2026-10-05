"""Supplier routing — pick the best supplier for each SKU.

When the same product exists in multiple catalogs (CSV + AliExpress,
or two AliExpress sellers), this module decides where to buy:

1. Cheapest cost wins (the atravessador's prime directive)
2. Same cost → more available units wins
3. Same both → faster shipping wins
4. Tie → the first supplier in priority order (stable choice)

The dropship model is capital-free: we buy ONLY after the customer
pays, so cost is what determines margin. Routing is pure logic.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..core.contracts import SupplierCatalogPort


@dataclass(frozen=True)
class SupplierQuote:
    """One supplier's offer for one SKU."""

    supplier_name: str
    unit_cost_cents: int
    available_units: int | None
    shipping_days: int
    """Estimated delivery time; lower = better."""


@dataclass(frozen=True)
class RoutingDecision:
    """The chosen supplier and why."""

    sku: str
    chosen: SupplierQuote
    alternatives: tuple[SupplierQuote, ...]
    savings_cents: int
    """Versus the most expensive alternative."""


class SupplierRouter:
    """Routes each SKU to the best available supplier."""

    def __init__(self, catalogs: dict[str, SupplierCatalogPort]) -> None:
        """catalogs: name → catalog port. Order = tie-break priority."""
        if not catalogs:
            raise ValueError("at least one supplier catalog is required")
        self._catalogs = catalogs

    def quote_all(self, sku: str) -> list[SupplierQuote]:
        """Collect a quote from every catalog that has this SKU."""
        quotes: list[SupplierQuote] = []
        for name, catalog in self._catalogs.items():
            cost = catalog.unit_cost_cents(sku)
            if cost is None or cost <= 0:
                continue
            quotes.append(SupplierQuote(
                supplier_name=name,
                unit_cost_cents=cost,
                available_units=catalog.available_units(sku),
                shipping_days=self._shipping_days(name),
            ))
        return quotes

    def route(self, sku: str) -> RoutingDecision | None:
        """The best supplier for this SKU, or None if nobody has it."""
        quotes = self.quote_all(sku)
        if not quotes:
            return None

        # Sort: cheapest first; tie → more units; tie → faster shipping;
        # tie → original order (stable, by dict insertion order).
        ranked = sorted(
            enumerate(quotes),
            key=lambda pair: (
                pair[1].unit_cost_cents,
                -(pair[1].available_units or 0),
                pair[1].shipping_days,
                pair[0],
            ),
        )
        chosen = ranked[0][1]
        alternatives = tuple(q for _, q in ranked[1:])
        most_expensive = max(q.unit_cost_cents for q in quotes)
        return RoutingDecision(
            sku=sku,
            chosen=chosen,
            alternatives=alternatives,
            savings_cents=most_expensive - chosen.unit_cost_cents,
        )

    def route_many(self, skus: list[str]) -> dict[str, RoutingDecision]:
        """Route several SKUs at once; missing SKUs are omitted."""
        return {
            sku: decision
            for sku in skus
            if (decision := self.route(sku)) is not None
        }

    @staticmethod
    def _shipping_days(name: str) -> int:
        """Default shipping time estimates per supplier type."""
        name_lower = name.lower()
        if "aliexpress" in name_lower or "aliexpress" in name_lower:
            return 20  # international dropship
        if "csv" in name_lower or "local" in name_lower:
            return 3   # national supplier
        return 15      # unknown default
