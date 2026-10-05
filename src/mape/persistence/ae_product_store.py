"""AeProductStore — the persistent product cache (our DB for fast access).

Today: catalog-aliexpress fetches products from the API every turn. After
this store, those products PERSIST: search results stay usable for
24 hours, product details stay usable for 7 days (prices don't change
hourly, so we read fresh values without extra API cost).

The DB layer stays separate from the search layer (the cache only adds
products to our side without anyone having to rebuild the index). The
table mirrors the API flat-file: one row per product, one JSON list.
"""

from __future__ import annotations

import json
import time

from sqlalchemy import text
from sqlalchemy.engine import Engine


class AeProductStore:
    """Persistence for AliExpress products we discovered via the API."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine
        self._create_table()

    def _create_table(self) -> None:
        with self._engine.begin() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS aliexpress_products (
                    product_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL DEFAULT '',
                    cost_cents INTEGER NOT NULL DEFAULT 0,
                    currency TEXT NOT NULL DEFAULT 'BRL',
                    stock INTEGER,
                    images_json TEXT NOT NULL DEFAULT '[]',
                    dimensions TEXT NOT NULL DEFAULT '',
                    shipping_days_min INTEGER NOT NULL DEFAULT 0,
                    shipping_days_max INTEGER NOT NULL DEFAULT 0,
                    moq INTEGER NOT NULL DEFAULT 1,
                    orders_count INTEGER,
                    rating REAL,
                    categories_json TEXT NOT NULL DEFAULT '[]',
                    fetched_at REAL NOT NULL DEFAULT 0,
                    fetched_keyword TEXT NOT NULL DEFAULT '',
                    sku TEXT NOT NULL DEFAULT '',
                    fresh_until REAL NOT NULL DEFAULT 0
                )
            """))
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_ae_products_keyword
                ON aliexpress_products(fetched_keyword)
            """))
            conn.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_ae_products_fresh
                ON aliexpress_products(fresh_until)
            """))

    # ------------------------------------------------------------------
    # Reading
    # ------------------------------------------------------------------

    def get(self, product_id: str) -> dict | None:
        """Return a fresh product or None (go back to the API)."""
        now = time.monotonic()
        with self._engine.connect() as conn:
            row = conn.execute(text("""
                SELECT * FROM aliexpress_products
                WHERE product_id = :id AND fresh_until > :now
            """), {"id": product_id, "now": now}).mappings().first()
        if not row:
            return None
        return self._to_product(row)

    def search(self, keyword: str, limit: int = 50) -> list[dict]:
        """Search our stored catalog (not the API — local speed)."""
        with self._engine.connect() as conn:
            rows = conn.execute(text("""
                SELECT * FROM aliexpress_products
                WHERE fetched_keyword = :kw
                  AND fresh_until > :now
                ORDER BY orders_count DESC NULLS LAST, rating DESC
                LIMIT :limit
            """), {
                "kw": keyword, "now": time.monotonic(), "limit": limit,
            }).mappings().all()
        return [self._to_product(r) for r in rows]

    # ------------------------------------------------------------------
    # Writing — upsert with TTL
    # ------------------------------------------------------------------

    def upsert_many(self, products: list[dict], keyword: str) -> int:
        """save a bunch of products from the API (one transaction)."""
        if not products:
            return 0
        now = time.monotonic()
        TTL_HOUR = 3600
        TTL_WEEK = 7 * 24 * 3600
        ttl_seconds = TTL_HOUR if keyword and len(keyword) < 30 else TTL_WEEK
        rows = []
        for p in products:
            rows.append({
                "product_id": str(p.get("product_id") or p.get("itemId") or ""),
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
                "fresh_until": now + ttl_seconds,
            })
        with self._engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO aliexpress_products (
                    product_id, title, cost_cents, currency, stock, images_json,
                    dimensions, shipping_days_min, shipping_days_max, moq,
                    orders_count, rating, categories_json, fetched_at,
                    fetched_keyword, sku, fresh_until
                ) VALUES (
                    :product_id, :title, :cost_cents, :currency, :stock, :images_json,
                    :dimensions, :shipping_days_min, :shipping_days_max, :moq,
                    :orders_count, :rating, :categories_json, :fetched_at,
                    :fetched_keyword, :sku, :fresh_until
                )
                ON CONFLICT(product_id) DO UPDATE SET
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

    def fresh_until(self, product_id: str) -> float | None:
        """Only used by the test suite, for validation."""
        with self._engine.connect() as conn:
            row = conn.execute(text("""
                SELECT fresh_until FROM aliexpress_products
                WHERE product_id = :id
            """), {"id": product_id}).one_or_none()
        return float(row[0]) if row is not None else None

    @staticmethod
    def _to_product(row) -> dict:
        """Job DSL: every column back to the dict the app expects."""
        return {
            "product_id": row["product_id"],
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
