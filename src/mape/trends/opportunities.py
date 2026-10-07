"""OpportunityFinder — where to invest the next announcement slot.

Combines every signal the system already computes into ONE ranked
list. An opportunity is a trend that:
1. Is HOT (trend score across sources, seasonally adjusted)
2. Can be SOURCED (a supplier has a matching product)
3. Is PROFITABLE (the formula clears the margin floor with room)
4. Is AVAILABLE (stock, or dropship without stock constraints)

The opportunity score:

    score = trend_score × margin_health

    margin_health = expected_margin / floor_margin, capped at 2.0

A trend that just clears the floor (health 1.0) is not an opportunity
— it's survival. Health 2.0+ means the margin is double the floor:
room for price wars, shipping spikes, and returns.

Pure logic: the runtime feeds it trends + supplier quotes and gets
ranked opportunities back.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal
from types import SimpleNamespace

from ..core.contracts import ConsolidatedTrend
from ..core.formula import (
    PricingInputs,
    SaleSnapshot,
    compute_margin,
    minimum_viable_price,
)
from ..core.laws import MarginFloors
from ..market.cash_flow import ML_COMMISSION_RATE, ML_PLANNING_SHIPPING_CENTS


@dataclass(frozen=True)
class Opportunity:
    """One ranked sourcing opportunity."""

    trend_keyword: str
    sku: str
    supplier: str
    """Which catalog won the routing (cheapest)."""
    cost_cents: int
    suggested_price_cents: int
    expected_margin_cents: int
    floor_margin_cents: int
    """The minimum acceptable margin at the suggested price."""
    margin_health: Decimal
    """expected_margin / floor_margin — 1.0 = at the floor, 2.0 = double."""
    trend_score: Decimal
    """The aggregator's seasonally-adjusted score."""
    opportunity_score: Decimal
    """trend_score × margin_health (capped) — the ranking key."""
    stock: int | None
    """Units available (None = dropship, unknown)."""
    orders_count: int | None = None
    """The market's vote: real sales this product already has."""
    rating: float | None = None
    popularity_factor: Decimal = Decimal("1")
    """1.0 (unknown/no sales) → 2.0 (thousands of proven orders)."""


class OpportunityFinder:
    """Ranks sourcing opportunities from trends + supplier catalogs."""

    def __init__(
        self,
        router,
        floors: MarginFloors | None = None,
        commission_rate: Decimal = ML_COMMISSION_RATE,
        shipping_cost_cents: int = ML_PLANNING_SHIPPING_CENTS,
    ) -> None:
        """router: a SupplierRouter (multi-catalog, cheapest wins)."""
        self._router = router
        self._floors = floors or MarginFloors()
        self._commission_rate = commission_rate
        self._shipping = shipping_cost_cents

    def evaluate(
        self,
        trend: ConsolidatedTrend,
        match_fn=None,
    ) -> Opportunity | None:
        """Score ONE trend against the supplier catalogs.

        match_fn(keyword) → list of SKUs: lets the caller plug any
        catalog search (CSV keywords, AliExpress search). Defaults to
        a simple keyword search on every catalog that supports it.
        """
        entries = self._find_entries(trend.keyword, match_fn)
        if not entries:
            return None

        best: Opportunity | None = None
        for entry in entries:
            sku = entry.sku
            decision = self._router.route(sku)
            if decision is None:
                continue
            quote = decision.chosen

            suggested = minimum_viable_price(PricingInputs(
                unit_cost_cents=quote.unit_cost_cents,
                commission_rate=self._commission_rate,
                net_shipping_cents=self._shipping,
                minimum_margin_cents=self._floors.minimum_margin_cents,
                minimum_margin_percent=self._floors.marketplace_percent,
            ))
            breakdown = compute_margin(SaleSnapshot(
                sku=sku, channel="marketplace",
                unit_price_cents=suggested,
                unit_cost_cents=quote.unit_cost_cents,
                commission_cents=int(Decimal(suggested) * self._commission_rate),
                shipping_cost_cents=self._shipping,
                minimum_margin_cents=self._floors.minimum_margin_cents,
                minimum_margin_percent=self._floors.marketplace_percent,
            ))

            floor_margin = self._floor_margin(suggested)
            if floor_margin <= 0:
                health = Decimal("1")
            else:
                health = (
                    Decimal(breakdown.real_margin_cents)
                    / Decimal(floor_margin)
                ).quantize(Decimal("0.01"))
            capped_health = min(health, Decimal("2"))

            # Popularity: the best-seller signal. Proven sales earn a
            # multiplier (1.0 unknown → 2.0 at 1000+ orders) — log10
            # scale, capped: a hit product stands out, an obscure one
            # is not punished to zero.
            orders = getattr(entry, "orders_count", None) or 0
            rating = getattr(entry, "rating", None)
            popularity = Decimal("1") + min(
                Decimal(str(math.log10(1 + orders) / 3)), Decimal("1")
            )

            score = (
                trend.trend_score * capped_health * popularity
            ).quantize(Decimal("0.01"))

            candidate = Opportunity(
                trend_keyword=trend.keyword,
                sku=sku,
                supplier=quote.supplier_name,
                cost_cents=quote.unit_cost_cents,
                suggested_price_cents=suggested,
                expected_margin_cents=breakdown.real_margin_cents,
                floor_margin_cents=floor_margin,
                margin_health=health,
                trend_score=trend.trend_score,
                opportunity_score=score,
                stock=quote.available_units,
                orders_count=orders if orders else None,
                rating=rating,
                popularity_factor=popularity.quantize(Decimal("0.01")),
            )

            # Keep the best-scoring candidate for this trend
            if best is None or candidate.opportunity_score > best.opportunity_score:
                best = candidate
        return best

    def rank(
        self,
        trends: list[ConsolidatedTrend],
        match_fn=None,
        limit: int = 10,
    ) -> list[Opportunity]:
        """Evaluate every trend and return the ranked opportunities."""
        opportunities = []
        for trend in trends:
            opportunity = self.evaluate(trend, match_fn)
            if opportunity is not None:
                opportunities.append(opportunity)
        opportunities.sort(key=lambda o: -o.opportunity_score)
        return opportunities[:limit]

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _floor_margin(self, price_cents: int) -> int:
        """The stricter of the two floors at this price."""
        percent_margin = int(
            (Decimal(price_cents) * self._floors.marketplace_percent / Decimal(100))
        )
        return max(percent_margin, self._floors.minimum_margin_cents)

    def _find_entries(self, keyword: str, match_fn):
        """Find candidate entries (sku + popularity) for a keyword.

        match_fn(keyword) → iterable of {sku,...} objects (the tests'
        lambdas stay compatible). Default: every catalog's own
        keyword search — the entries carry the market's vote
        (orders_count/rating) when the catalog knows it.
        """
        if match_fn is not None:
            return [SimpleNamespace(sku=item) for item in match_fn(keyword)]
        entries = []
        for name, catalog in self._router._catalogs.items():  # noqa: SLF001
            search = getattr(catalog, "search_by_keyword", None)
            if search is None:
                continue
            entries.extend(search(keyword))
        return entries
