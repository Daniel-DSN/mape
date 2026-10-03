"""Cheapest Source Finder — the same product, every supplier, best price.

The question: "nosso sistema é capaz de buscar o mais barato do mesmo
produto?" — YES. The engine:

1. Takes a product (title, keywords, current cost)
2. Searches AliExpress for the SAME product (keyword + sortBy price)
3. Groups results by TITLE SIMILARITY (Jaccard > 50%)
4. Within each group: ranks by price, rating, and proven orders
5. Returns the cheapest supplier for the same physical product

The dropshipper's edge: the same item has 3-10 sellers on AliExpress
with prices varying up to 40%. Finding the cheapest supplier is
FREE MARGIN — zero risk, zero effort.

This module is PURE logic: the caller provides the search results,
the finder groups and ranks them.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


# ---------------------------------------------------------------------------
# One supplier's offer for the same product
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SupplierOffer:
    """One seller's price for the same physical product."""

    product_id: str
    title: str
    price_cents: int
    rating: float = 0.0
    """0-5 stars."""

    orders_count: int = 0
    """Proven sales — the market's vote."""

    image_url: str = ""
    store_name: str = ""
    shipping_days: int = 0

    health: object = None
    """SupplierHealth — alive vs dead (None = not assessed)."""

    @property
    def trust_score(self) -> float:
        """Trust that accounts for HEALTH — dead suppliers score zero."""
        import math
        base = self.rating * math.log1p(self.orders_count)
        if self.health is None:
            return base
        from .supplier_health import SupplierStatus
        if self.health.status == SupplierStatus.DEAD:
            return 0.0  # dead = zero trust, no matter the price
        if self.health.status == SupplierStatus.WARNING:
            return base * 0.5  # warning = half trust
        return base
        """Honest trust: rating × log(orders+1) — proven quality wins."""
        import math

        return self.rating * math.log1p(self.orders_count)


@dataclass(frozen=True)
class ProductCluster:
    """A group of offers that are THE SAME physical product."""

    offers: tuple[SupplierOffer, ...] = field(default_factory=tuple)

    @property
    def cheapest(self) -> SupplierOffer | None:
        return min(self.offers, key=lambda o: o.price_cents) if self.offers else None

    @property
    def priciest(self) -> SupplierOffer | None:
        return max(self.offers, key=lambda o: o.price_cents) if self.offers else None

    @property
    def savings_cents(self) -> int:
        """The money saved by buying from the cheapest supplier."""
        if not self.offers:
            return 0
        return self.priciest.price_cents - self.cheapest.price_cents

    @property
    def savings_percent(self) -> float:
        if not self.offers or not self.cheapest or self.cheapest.price_cents == 0:
            return 0.0
        return self.savings_cents / self.cheapest.price_cents * 100

    @property
    def best_offer(self) -> SupplierOffer | None:
        """The RECOMMENDED supplier: cheapest ALIVE with good trust.

        The rule (health FIRST, price second):
        1. Filter to suppliers that actually deliver (alive/warning)
        2. Among those, take the cheapest
        3. Within 10% of the cheapest alive price, pick best trust

        A DEAD supplier is never recommended — R$ 5 that never
        arrives is not cheap, it's a loss (refund + damage + time).
        """
        if not self.offers:
            return None

        # Gate 1: only suppliers that deliver
        buyable = [
            o for o in self.offers
            if o.health is None or o.health.is_buyable
        ]
        if not buyable:
            # everything is dead — fall back to the cheapest (with warning)
            return self.cheapest

        # Gate 2: cheapest among the alive
        cheapest_alive = min(buyable, key=lambda o: o.price_cents)
        threshold = cheapest_alive.price_cents * 1.10

        # Gate 3: within 10%, the best trust wins
        near = [o for o in buyable if o.price_cents <= threshold]
        return max(near, key=lambda o: o.trust_score)


# ---------------------------------------------------------------------------
# The grouping engine (pure logic)
# ---------------------------------------------------------------------------


def _normalize_words(title: str) -> set[str]:
    """Extract meaningful words from a product title."""
    stop_words = {
        "the", "and", "for", "with", "new", "hot", "sale", "free",
        "shipping", "high", "quality", "pcs", "pc", "set", "pack",
        "from", "china", "oem", "odm",
    }
    return {
        w.lower().strip(".,!?:;()[]{}\"'")
        for w in title.split()
        if len(w) > 2 and w.lower() not in stop_words
    }


def _jaccard(a: set[str], b: set[str]) -> float:
    """Similarity: overlap ÷ union (0 = nothing shared, 1 = identical)."""
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def cluster_products(
    products: list[dict],
    similarity_threshold: float = 0.45,
) -> list[ProductCluster]:
    """Group raw search results into clusters of the same product.

    Args:
        products: raw dicts from aliexpress.ds.text.search
                 (must have title + price fields)
        similarity_threshold: Jaccard score to consider "same product"

    Returns clusters sorted by savings (biggest savings first).
    """
    clusters: list[dict] = []  # [{words: set, offers: [SupplierOffer]}]

    for p in products:
        title = p.get("title", "") or p.get("subject", "")
        price_raw = (
            p.get("targetSalePrice")
            or p.get("offer_sale_price")
            or p.get("salePrice")
            or "0"
        )
        try:
            price_cents = int((float(price_raw) * 100))
        except (ValueError, TypeError):
            continue

        orders_raw = str(p.get("orders", "0")).replace("+", "").replace(",", "")
        try:
            orders = int(orders_raw)
        except ValueError:
            orders = 0

        try:
            rating = float(p.get("score") or p.get("evaluateRate") or 0)
        except (ValueError, TypeError):
            rating = 0.0

        from .supplier_health import SupplierHealth

        offer = SupplierOffer(
            product_id=str(p.get("itemId") or p.get("product_id") or ""),
            title=title[:120],
            price_cents=price_cents,
            rating=rating,
            orders_count=orders,
            image_url=p.get("itemMainPic") or p.get("image_url") or "",
            health=SupplierHealth.from_search_result(p),
        )

        # Try to place in an existing cluster
        words = _normalize_words(title)
        placed = False
        for cluster in clusters:
            if _jaccard(words, cluster["words"]) >= similarity_threshold:
                cluster["offers"].append(offer)
                # Merge words for better future matching
                cluster["words"] = cluster["words"] | words
                placed = True
                break
        if not placed:
            clusters.append({"words": words, "offers": [offer]})

    # Convert to frozen ProductCluster, keep only multi-supplier groups
    result = []
    for c in clusters:
        if len(c["offers"]) >= 2:
            result.append(ProductCluster(offers=tuple(
                sorted(c["offers"], key=lambda o: o.price_cents)
            )))

    # Sort by savings (most money to save first)
    result.sort(key=lambda c: -c.savings_cents)
    return result


def find_cheapest_suppliers(
    search_fn: Callable[[str, int], list[dict]],
    product_title: str,
    limit: int = 50,
    similarity_threshold: float = 0.45,
) -> list[ProductCluster]:
    """The complete hunt: search + group + rank.

    Args:
        search_fn: callable(keyword, page_size) → list of product dicts
        product_title: the product to find the cheapest supplier for
        limit: how many search results to analyze
    """
    # Search for the same product
    results = search_fn(product_title, limit)
    if not results:
        return []

    # Group into clusters of the same product
    return cluster_products(results, similarity_threshold)


# ---------------------------------------------------------------------------
# The SUPPLIER PANORAMA — all suppliers of the same product, by price
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SupplierPanorama:
    """The complete landscape: every supplier, cheapest tier highlighted."""

    product_title: str
    our_cost_cents: int = 0
    """Our current cost (from catalog). 0 = unknown."""

    offers: tuple[SupplierOffer, ...] = ()
    """ALL suppliers, sorted cheapest first."""

    @property
    def cheapest(self) -> SupplierOffer | None:
        return self.offers[0] if self.offers else None

    @property
    def cheap_tier(self) -> tuple[SupplierOffer, ...]:
        """All ALIVE suppliers within 25% of the cheapest.
        Dead suppliers are never in the tier — cheap and dead is not cheap.
        """
        if not self.offers:
            return ()
        alive = [
            o for o in self.offers
            if o.health is None or o.health.is_buyable
        ]
        if not alive:
            return ()
        threshold = alive[0].price_cents * 1.25
        return tuple(o for o in alive if o.price_cents <= threshold)

    @property
    def alive_offers(self) -> tuple[SupplierOffer, ...]:
        """Only suppliers that actually deliver."""
        return tuple(
            o for o in self.offers
            if o.health is None or o.health.is_buyable
        )

    @property
    def dead_offers(self) -> tuple[SupplierOffer, ...]:
        """Suppliers to NEVER buy from — no matter the price."""
        return tuple(
            o for o in self.offers
            if o.health is not None and not o.health.is_buyable
        )

    @property
    def savings_vs_ours(self) -> int:
        """Positive = the cheapest supplier is cheaper than our current."""
        if not self.offers or not self.our_cost_cents:
            return 0
        return self.our_cost_cents - self.offers[0].price_cents

    @property
    def our_rank(self) -> int:
        """Where our current cost ranks (1 = we ARE the cheapest)."""
        if not self.offers or not self.our_cost_cents:
            return 0
        return sum(1 for o in self.offers if o.price_cents < self.our_cost_cents) + 1

    @property
    def summary(self) -> str:
        if not self.offers:
            return f"{self.product_title[:40]}: no suppliers found"
        c = self.cheapest
        rank = f" (our rank #{self.our_rank})" if self.our_cost_cents else ""
        return (
            f"{self.product_title[:40]}: "
            f"{len(self.offers)} suppliers | "
            f"cheapest R$ {c.price_cents / 100:.2f} ({c.orders_count}+ sales) | "
            f"cheap tier: {len(self.cheap_tier)}{rank}"
        )


def build_panorama(
    offers: list[dict],
    product_title: str = "",
    our_cost_cents: int = 0,
    similarity_threshold: float = 0.40,
) -> SupplierPanorama:
    """From raw search results → the complete supplier panorama.

    Groups by similarity, picks the biggest cluster, returns ALL
    suppliers of the same product sorted by price (cheapest first).
    """
    clusters = cluster_products(offers, similarity_threshold)
    if not clusters:
        return SupplierPanorama(
            product_title=product_title,
            our_cost_cents=our_cost_cents,
            offers=(),
        )

    # The cluster with the most offers AND biggest savings
    best = max(clusters, key=lambda c: (len(c.offers), c.savings_cents))
    all_sorted = tuple(sorted(best.offers, key=lambda o: o.price_cents))

    return SupplierPanorama(
        product_title=product_title,
        our_cost_cents=our_cost_cents,
        offers=all_sorted,
    )
