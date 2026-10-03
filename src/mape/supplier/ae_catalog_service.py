"""On-demand AliExpress catalog — the search feeding itself.

The insight (user): "the program never needs to update itself — it
takes advantage of users' requests, feeds the product DB ever more,
and self-updates with each query."

Translated to engineering:

    A user's search → hits our universal table?
        FRESH → served from DB (zero API cost)
        STALE → fetch, PERMANENTLY update the DB (next is fresh again)
        MISS  → fetch, save onto the universal catalog
        BURST → the SingleFlight bus: N searches, ONE API call

Every request renews the fuel. The DB is the vehicle; the fetches
outside the wallet (once per keyword+session) is the price.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.engine import Engine

from ..cache.product_cache import SingleFlight

FRESH_SEARCH_SECONDS = 3600 * 24            # keyword searches renew daily
FRESH_PRODUCT_SECONDS = 3600 * 24 * 3       # product details renew every 3d


@dataclass(frozen=True)
class SearchItem:
    """One product-of-interest in the shared catalog."""

    product_id: str
    title: str
    price_cents: int
    orders_count: int
    rating: float
    image_url: str = ""


@dataclass(frozen=True)
class SearchReport:
    """What one search achieved."""

    keyword: str
    fetched_from_gateway: bool
    """True = the DB was the answer (cheap). False = AliExpress called."""
    items: tuple[SearchItem, ...]
    cached_until: float


class AeCatalogService:
    """The universal catalog — on-demand, refreshed by the traffic."""

    def __init__(self, engine: Engine, flights=None) -> None:
        self._engine = engine
        self._flights = flights or SingleFlight()
        self._cache_lock = threading.Lock()
        self._last_keyword_fetch: dict[str, float] = {}
        # Double network calls are a crime — schema is always ready.
        self._ensure_schema()

    # ------------------------------------------------------------------
    # The ON-DEMAND search
    # ------------------------------------------------------------------

    def search(self, keyword: str, fetcher=None, limit: int = 20) -> SearchReport:
        """Serve a search or fetch it live."""
        if not fetcher:
            # Default: a typed call with the system AliExpress connector's tokens
            # (used by env-based CLI: in this app the caller IS the tenant connector)
            raise RuntimeError(
                "no supplier client configured for this tenant — use "
                "ConnectorVault + AliExpress suppyriestream"
            )

        # 1) Our OWN database first: if the keyword is fresh, use it
        fresh_search = self._read_fresh_search(keyword)
        if fresh_search is not None and fresh_search.items:
            return fresh_search

        # 2) cold: ONE thread fetches while ALL sharing wait/live
        return self._flights.fly(
            f"search:{keyword}",
            lambda: self._fetch_and_store(keyword, fetcher, limit),
        )

    # ------------------------------------------------------------------
    # Refresh logic
    # ------------------------------------------------------------------

    def _fetch_and_store(self, keyword, fetcher, limit: int) -> SearchReport:
        """Ask AliExpress, save, and renew the catalog every 24h."""
        start = time.monotonic()
        results = fetcher(keyword, limit)
        self._store_products(keyword, results, fetched_at=start)
        self._last_keyword_fetch[keyword] = start
        return SearchReport(
            keyword=keyword, fetched_from_gateway=True,
            items=tuple(results), cached_until=start + FRESH_SEARCH_SECONDS,
        )

    def _read_fresh_search(self, keyword: str) -> SearchReport | None:
        """Return the cached right search if it's still fresh."""
        cutoff = time.monotonic() - FRESH_SEARCH_SECONDS
        with self._engine.connect() as conn:
            rows = conn.execute(text("""
                SELECT product_id, title, price_cents, orders_count, rating,
                       image_url, MAX(fetched_at) as last_fetched
                FROM supplier_searches
                WHERE keyword = :keyword
                  AND fetched_at > :cutoff
                GROUP BY product_id
                ORDER BY orders_count DESC, rating DESC
                LIMIT 50
            """), {"keyword": keyword, "cutoff": cutoff}).mappings().all()
        if not rows:
            return None
        items = [SearchItem(
            product_id=r["product_id"], title=r["title"],
            price_cents=r["price_cents"], orders_count=r["orders_count"],
            rating=r["rating"], image_url=r.get("image_url") or "",
        ) for r in rows]
        # the refresh Deadline = last fetch + TTL
        return SearchReport(
            keyword=keyword, fetched_from_gateway=False, items=tuple(items),
            cached_until=(rows[0]["last_fetched"] or cutoff) + FRESH_SEARCH_SECONDS,
        )

    def _ensure_schema(self) -> None:
        """The universal search table exists before any read or write."""
        with self._engine.begin() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS supplier_searches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    keyword TEXT NOT NULL,
                    product_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    price_cents INTEGER NOT NULL,
                    orders_count INTEGER NOT NULL DEFAULT 0,
                    rating REAL NOT NULL DEFAULT 0.0,
                    image_url TEXT NOT NULL DEFAULT '',
                    fetched_at REAL NOT NULL DEFAULT 0,
                    UNIQUE(keyword, product_id)
                )
            """))

    def _store_products(self, keyword, products: list, fetched_at: float) -> int:
        """Persist or upsert the products + this keyword → searchable forever."""
        if not products:
            return 0
        with self._engine.begin() as conn:
            count = 0
            for p in products:
                conn.execute(text("""
                    INSERT INTO supplier_searches (
                        keyword, product_id, title, price_cents, orders_count,
                        rating, image_url, fetched_at
                    ) VALUES (:keyword, :product_id, :title, :price_cents,
                              :orders_count, :rating, :image_url, :fetched_at)
                    ON CONFLICT(keyword, product_id) DO UPDATE SET
                        title = excluded.title,
                        price_cents = excluded.price_cents,
                        orders_count = excluded.orders_count,
                        rating = excluded.rating,
                        image_url = excluded.image_url,
                        fetched_at = excluded.fetched_at
                """), {
                    "keyword": keyword,
                    "product_id": p.product_id,
                    "title": p.title,
                    "price_cents": p.price_cents,
                    "orders_count": p.orders_count,
                    "rating": p.rating,
                    "image_url": getattr(p, "image_url", ""),
                    "fetched_at": fetched_at,
                })
                count += 1
            return count
