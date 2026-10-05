"""Aliexpress supplier — implements SupplierCatalogPort via the AliExpress API.

This is the REAL dropship supplier: when a trend says "cadeira gamer"
is hot on Mercado Livre, this supplier searches AliExpress, finds the
product at wholesale cost, and provides it to the core for pricing.

Architecture (mirrors the ML side):
    AliexpressClient (gateway) → AliexpressTranslator (normalizes) → AliexpressSupplier (Port)
"""

from __future__ import annotations

from ..core.contracts import SupplierCatalogPort
from ..translator.aliexpress import AliexpressTranslator


class AliexpressProductEntry:
    """A supplier entry that matches the CSV supplier's interface.

    The orchestrator uses the same search interface for both
    CSV supplier (manual) and Aliexpress supplier (API) — the Port
    makes them interchangeable.
    """

    def __init__(self, product_id: str, title: str, cost_cents: int,
                 category_id: str, dimensions: str, stock: int | None,
                 keywords: tuple[str, ...], images: tuple[str, ...] = (),
                 moq: int = 1, shipping_days: int = 0) -> None:
        self.sku = product_id
        self.title = title
        self.cost_cents = cost_cents
        self.category_id = category_id
        self.dimensions = dimensions
        self.stock = stock
        self.keywords = keywords
        self.images = images
        self.moq = moq
        self.shipping_days = shipping_days


class AliexpressSupplier(SupplierCatalogPort):
    """The AliExpress dropship supplier.

    Implements SupplierCatalogPort:
    - unit_cost_cents(sku) → the wholesale cost from AliExpress
    - available_units(sku) → stock (None if unknown)
    - search_by_keyword(keyword) → products matching a trend

    The supplier CACHES search results to avoid burning API quota
    (the same principle as the gateway's ResponseCache).
    """

    def __init__(self, translator: AliexpressTranslator) -> None:
        self._translator = translator
        self._cache: dict[str, list[AliexpressProductEntry]] = {}

    def unit_cost_cents(self, sku: str) -> int:
        entry = self._lookup(sku)
        return entry.cost_cents if entry else 0

    def available_units(self, sku: str) -> int | None:
        entry = self._lookup(sku)
        return entry.stock if entry else None

    def search_by_keyword(self, keyword: str) -> list[AliexpressProductEntry]:
        """Search AliExpress for products matching a trending keyword.

        Results are cached per keyword — repeated calls for the same
        trend (within the session) don't re-hit the API.
        """
        term = keyword.strip().lower()
        if not term:
            return []

        if term in self._cache:
            return self._cache[term]

        products = self._translator.search_by_keyword(term)
        entries = [
            AliexpressProductEntry(
                product_id=p.product_id,
                title=p.title,
                cost_cents=p.cost_cents,
                category_id="",  # AliExpress doesn't map to ML categories
                dimensions=p.dimensions,
                stock=p.stock,
                keywords=p.keywords,
                images=p.images,
                moq=p.moq,
                shipping_days=p.shipping_days_max,
            )
            for p in products
        ]
        self._cache[term] = entries
        return entries

    # ------------------------------------------------------------------

    def _lookup(self, sku: str) -> AliexpressProductEntry | None:
        """Find a cached entry by product_id."""
        for entries in self._cache.values():
            for entry in entries:
                if entry.sku == sku:
                    return entry
        return None

    def clear_cache(self) -> None:
        self._cache.clear()
