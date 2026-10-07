"""AeProductStore — the per-country product cache (consultation only).

The catalog BROWSES the AliExpress API; this store caches what each
market saw so the second visit reads ours, never the API's:

- keyed (product_id, ship_to_country): a US price must never pose as
  the BR truth — one row per market, TTL 24h (best-seller pages
  change slower than that);
- wall-clock TTL (``time.time()``): the old ``time.monotonic()``
  basis reset on every boot/instance — a serverless cache with a
  per-boot clock is a cache that never expires, or expires always.

This is a CACHE, not the books: nothing here ever touches the
products/orders tables — browsing is consultation (the user's rule).
"""

from __future__ import annotations

import json
import time

from sqlalchemy import text
from sqlalchemy.engine import Engine


class AeProductStore:
    """Per-market persistence for AliExpress products we browsed."""

    TTL_HOUR = 3600
    TTL_WEEK = 7 * 24 * 3600

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    # ------------------------------------------------------------------
    # Reading
    # ------------------------------------------------------------------

    def get(
        self, product_id: str, ship_to: str = "BR",
    ) -> dict | None:
        """A fresh product FOR THAT MARKET, or None (dial the API)."""
        now = time.time()
        with self._engine.connect() as conn:
            row = conn.execute(text("""
                SELECT * FROM aliexpress_products
                WHERE product_id = :id AND ship_to_country = :mkt
                  AND fresh_until > :now
            """), {
                "id": product_id,
                "mkt": (ship_to or "BR").upper()[:2],
                "now": now,
            }).mappings().first()
        return self._to_product(row) if row else None

    def search(
        self, keyword: str, limit: int = 50, ship_to: str = "BR",
    ) -> list[dict]:
        """Search OUR stored catalog for that market (local speed)."""
        with self._engine.connect() as conn:
            rows = conn.execute(text("""
                SELECT * FROM aliexpress_products
                WHERE fetched_keyword = :kw
                  AND ship_to_country = :mkt
                  AND fresh_until > :now
                ORDER BY orders_count DESC NULLS LAST, rating DESC
                LIMIT :limit
            """), {
                "kw": keyword, "mkt": (ship_to or "BR").upper()[:2],
                "now": time.time(), "limit": limit,
            }).mappings().all()
        return [self._to_product(r) for r in rows]

    # ------------------------------------------------------------------
    # Writing — upsert with TTL (wall clock)
    # ------------------------------------------------------------------

    def upsert_many(
        self, products: list[dict], keyword: str, ship_to: str = "BR",
    ) -> int:
        """Cache a page of products FOR ONE MARKET (one transaction)."""
        if not products:
            return 0
        now = time.time()
        ttl = self.TTL_HOUR if keyword and len(keyword) < 30 else self.TTL_WEEK
        market = (ship_to or "BR").upper()[:2]
        rows = []
        for p in products:
            rows.append({
                "product_id": str(p.get("product_id") or p.get("itemId") or ""),
                "ship_to_country": market,
                "title": str(p.get("title") or "")[:120],
                "cost_cents": int(p.get("cost_cents") or 0),
                "currency": str(p.get("currency") or "BRL"),
                "stock": p.get("stock"),
                "images_json": json.dumps(list(p.get("images") or ())),
                "dimensions": str(p.get("dimensions") or ""),
                "shipping_days_min": int(p.get("shipping_days_min") or 0),
                "shipping_days_max": int(p.get("shipping_days_max") or 0),
                "moq": int(p.get("moq") or 1),
                "orders_count": p.get("orders_count"),
                "rating": p.get("rating"),
                "categories_json": json.dumps(list(p.get("categories") or ())),
                "fetched_at": now,
                "fetched_keyword": keyword,
                "sku": p.get("sku") or "",
                "fresh_until": now + ttl,
            })
        with self._engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO aliexpress_products (
                    product_id, ship_to_country, title, cost_cents, currency,
                    stock, images_json, dimensions, shipping_days_min,
                    shipping_days_max, moq, orders_count, rating,
                    categories_json, fetched_at, fetched_keyword, sku,
                    fresh_until
                ) VALUES (
                    :product_id, :ship_to_country, :title, :cost_cents,
                    :currency, :stock, :images_json, :dimensions,
                    :shipping_days_min, :shipping_days_max, :moq,
                    :orders_count, :rating, :categories_json, :fetched_at,
                    :fetched_keyword, :sku, :fresh_until
                )
                ON CONFLICT(product_id, ship_to_country) DO UPDATE SET
                    title = excluded.title,
                    cost_cents = excluded.cost_cents,
                    currency = excluded.currency,
                    stock = excluded.stock,
                    images_json = excluded.images_json,
                    dimensions = excluded.dimensions,
                    shipping_days_min = excluded.shipping_days_min,
                    shipping_days_max = excluded.shipping_days_max,
                    moq = excluded.moq,
                    orders_count = excluded.orders_count,
                    rating = excluded.rating,
                    categories_json = excluded.categories_json,
                    fetched_at = excluded.fetched_at,
                    fetched_keyword = excluded.fetched_keyword,
                    sku = excluded.sku,
                    fresh_until = excluded.fresh_until
            """), rows)
        return len(rows)

    def fresh_until(
        self, product_id: str, ship_to: str = "BR",
    ) -> float | None:
        """Test-suite probe."""
        with self._engine.connect() as conn:
            row = conn.execute(text("""
                SELECT fresh_until FROM aliexpress_products
                WHERE product_id = :id AND ship_to_country = :mkt
            """), {
                "id": product_id, "mkt": (ship_to or "BR").upper()[:2],
            }).one_or_none()
        return float(row[0]) if row is not None else None

    @staticmethod
    def _to_product(row) -> dict:
        return {
            "product_id": row["product_id"],
            "ship_to_country": row["ship_to_country"],
            "title": row["title"],
            "cost_cents": row["cost_cents"],
            "currency": row["currency"],
            "stock": row["stock"],
            "images": tuple(json.loads(row["images_json"] or "[]")),
            "dimensions": row["dimensions"],
            "shipping_days_min": row["shipping_days_min"],
            "shipping_days_max": row["shipping_days_max"],
            "moq": row["moq"],
            "orders_count": row["orders_count"],
            "rating": row["rating"],
            "categories": list(json.loads(row["categories_json"] or "[]")),
            "fetched_at": row["fetched_at"],
            "fetched_keyword": row["fetched_keyword"],
            "sku": row["sku"],
        }
