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
    """One supplier's offer for one SKU — every component named.

    The legacy CSV/DB flow fills the first four fields (cost-only
    catalogs); the full dropship flow fills the freight/total/market
    columns. The components stay SEPARATE: product price, freight,
    and total are three numbers — never one blended "cost" that
    hides which part moved.
    """

    supplier_name: str
    unit_cost_cents: int
    """The PRODUCT's per-unit cost (no freight inside)."""
    available_units: int | None
    shipping_days: int
    """Estimated delivery time; lower = better."""

    # ── the full-flow columns (defaulted: CSV quotes stay valid) ──
    product_id: str = ""
    sku_id: str = ""
    """The variant this quote is FOR — a sale for this SKU ships it."""
    destination: str = ""
    """ISO-2 where it ships TO."""
    origin: str = ""
    """Where the supplier ships FROM (ship_from_country)."""
    currency: str = ""
    freight_cents: int = 0
    """The delivery fee for THIS destination (0 = not quoted yet)."""
    total_cost_cents: int = 0
    """product + freight. 0 until freight is known — a quote with no
    freight is a PARTIAL quote (never treat total as final)."""
    min_delivery_days: int = 0
    max_delivery_days: int = 0
    logistics_code: str = ""
    """The chosen delivery option's code (ds.freight.query)."""
    tracking: bool = False
    quoted_at: float = 0.0
    """Epoch seconds — quotes age; the timestamp survives."""
    valid: bool = True
    """False when the quote expired/was superseded."""

    @property
    def honest_total_cents(self) -> int:
        """unit_cost + freight when both are known; the unit cost
        alone when the catalog never quoted freight (legacy path)."""
        if self.freight_cents:
            return self.unit_cost_cents + self.freight_cents
        return self.unit_cost_cents

    @property
    def is_total(self) -> bool:
        """True when the quote carries freight (decision-grade)."""
        return bool(self.freight_cents) and bool(self.total_cost_cents)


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
        """The best supplier for this SKU, or None if nobody has it.

        Ranked by the HONTEST total (unit cost + freight when the
        quote carries freight; the bare cost otherwise — the legacy
        CSV path is unchanged). Invalid/expired quotes never win.
        """
        quotes = [q for q in self.quote_all(sku) if q.valid]
        if not quotes:
            return None

        # Sort: cheapest honest total first; tie → more units; tie →
        # faster shipping; tie → original order (insertion stable).
        ranked = sorted(
            enumerate(quotes),
            key=lambda pair: (
                pair[1].honest_total_cents,
                -(pair[1].available_units or 0),
                pair[1].shipping_days,
                pair[0],
            ),
        )
        chosen = ranked[0][1]
        alternatives = tuple(q for _, q in ranked[1:])
        most_expensive = max(q.honest_total_cents for q in quotes)
        return RoutingDecision(
            sku=sku,
            chosen=chosen,
            alternatives=alternatives,
            savings_cents=most_expensive - chosen.honest_total_cents,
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
