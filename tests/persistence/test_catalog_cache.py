"""The per-country catalog stores — cache-only, market-keyed.

The doctrine under test: a US price never poses as the BR truth
(one row per product PER MARKET), the TTL walks the WALL clock
(monotonic resets per boot — a serverless cache with a per-boot
clock lies), and the freight cache answers the second view without
a single API call.
"""

import time

from mape.persistence import (
    AeFreightStore, AeProductStore, create_engine_from_config,
    run_migrations,
)


def _engine(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "cache.sqlite")
    run_migrations(engine)
    return engine


def _product(pid="100", cost=2590, currency="BRL", **extra):
    return {
        "product_id": pid, "title": f"Produto {pid}",
        "cost_cents": cost, "currency": currency,
        "stock": 50, "images": ["http://img/1.jpg"],
        "dimensions": "", "shipping_days_min": 5, "shipping_days_max": 12,
        "moq": 1, "orders_count": 3000, "rating": 4.9,
        "sku": f"AE-{pid}", "categories": [],
        **extra,
    }


class TestPerMarketIsolation:
    def test_same_product_two_markets_never_bleed(self, tmp_path):
        """The cache's whole reason: the row is (product, COUNTRY) —
        the US price stays in the US row, BR in BR's."""
        engine = _engine(tmp_path)
        store = AeProductStore(engine)
        store.upsert_many([_product(cost=2590, currency="BRL")],
                          keyword="caneca", ship_to="BR")
        store.upsert_many([_product(cost=647, currency="USD")],
                          keyword="caneca", ship_to="US")

        br = store.get("100", ship_to="BR")
        us = store.get("100", ship_to="US")
        assert br["cost_cents"] == 2590 and br["currency"] == "BRL"
        assert us["cost_cents"] == 647 and us["currency"] == "USD"
        engine.dispose()

    def test_default_market_is_br_backcompat(self, tmp_path):
        engine = _engine(tmp_path)
        store = AeProductStore(engine)
        store.upsert_many([_product()], keyword="caneca")
        assert store.get("100")["cost_cents"] == 2590  # no market → BR
        engine.dispose()

    def test_search_is_scoped_per_market(self, tmp_path):
        engine = _engine(tmp_path)
        store = AeProductStore(engine)
        store.upsert_many([_product(pid="100")], keyword="copo", ship_to="BR")
        store.upsert_many([_product(pid="200")], keyword="copo", ship_to="US")
        assert [p["product_id"] for p in store.search("copo")] == ["100"]
        assert [p["product_id"] for p in store.search("copo", ship_to="US")] == ["200"]
        assert store.search("copo", ship_to="DE") == []
        engine.dispose()


class TestWallClockTtl:
    def test_freshness_walks_the_wall_clock(self, tmp_path):
        """The old monotonic basis died with every boot; wall-clock
        rows survive restarts (serverless reality)."""
        engine = _engine(tmp_path)
        store = AeProductStore(engine)
        store.upsert_many([_product()], keyword="caneca")
        until = store.fresh_until("100")
        # a WALL-clock value (≈1.79e9), never a per-boot small number
        assert until > 1_700_000_000
        assert until - time.time() < 8 * 24 * 3600
        engine.dispose()

    def test_expired_row_returns_none(self, tmp_path):
        engine = _engine(tmp_path)
        store = AeProductStore(engine)
        store.upsert_many([_product()], keyword="caneca")
        with engine.begin() as conn:
            from sqlalchemy import text

            conn.execute(text(
                "UPDATE aliexpress_products SET fresh_until = 1 "
                "WHERE product_id = '100'"
            ))
        assert store.get("100") is None  # expired → dial the API
        engine.dispose()


class TestFreightCache:
    def _options(self):
        return [
            {"code": "CAINIAO_STD", "company": "CAINIAO",
             "ship_from_country": "BR", "is_local": True,
             "freight_cents": 340, "currency": "BRL",
             "min_days": 3, "max_days": 7, "tracking": True,
             "available_stock": 12},
            {"code": "INTL_STD", "company": "Post",
             "ship_from_country": "CN", "is_local": False,
             "freight_cents": 1800, "currency": "BRL",
             "min_days": 20, "max_days": 40, "tracking": False,
             "available_stock": None},
        ]

    def test_roundtrip_and_freshness(self, tmp_path):
        engine = _engine(tmp_path)
        cache = AeFreightStore(engine)
        assert cache.get_fresh("100", ship_to="BR") is None
        cache.put("100", self._options(), ship_to="BR")
        loaded = cache.get_fresh("100", ship_to="BR")
        assert loaded == self._options()      # verbatim, both origins
        assert cache.get_fresh("100", ship_to="US") is None  # market wall
        assert cache.get_fresh("100", ship_to="BR", sku_id="9") is None
        engine.dispose()

    def test_second_view_hits_the_cache_not_the_api(self, tmp_path):
        engine = _engine(tmp_path)
        cache = AeFreightStore(engine)
        cache.put("100", self._options(), ship_to="BR")
        # expire it: the second view (after TTL) dials again
        with engine.begin() as conn:
            from sqlalchemy import text

            conn.execute(text(
                "UPDATE aliexpress_freight_cache SET fresh_until = 1"
            ))
        assert cache.get_fresh("100", ship_to="BR") is None
        engine.dispose()


class TestCacheSchemaMigration:
    def test_old_single_pk_cache_is_recreated(self, tmp_path):
        """A database born with the product_id-only PK cache evolves:
        the old table is dropped (it IS a cache) and the new
        market-keyed schema takes its place — the app boots clean."""
        import sqlite3

        path = tmp_path / "old.sqlite"
        raw = sqlite3.connect(path)
        raw.execute("""
            CREATE TABLE aliexpress_products (
                product_id TEXT PRIMARY KEY,
                title TEXT NOT NULL DEFAULT '',
                cost_cents INTEGER NOT NULL DEFAULT 0,
                currency TEXT NOT NULL DEFAULT 'BRL',
                stock INTEGER, images_json TEXT NOT NULL DEFAULT '[]',
                dimensions TEXT NOT NULL DEFAULT '',
                shipping_days_min INTEGER NOT NULL DEFAULT 0,
                shipping_days_max INTEGER NOT NULL DEFAULT 0,
                moq INTEGER NOT NULL DEFAULT 1,
                orders_count INTEGER, rating REAL,
                categories_json TEXT NOT NULL DEFAULT '[]',
                fetched_at REAL NOT NULL DEFAULT 0,
                fetched_keyword TEXT NOT NULL DEFAULT '',
                sku TEXT NOT NULL DEFAULT '',
                fresh_until REAL NOT NULL DEFAULT 0
            )
        """)
        raw.execute(
            "INSERT INTO aliexpress_products (product_id, title, cost_cents)"
            " VALUES ('7', 'velho', 100)"
        )
        raw.commit()
        raw.close()

        engine = create_engine_from_config(db_path=path)
        run_migrations(engine)

        store = AeProductStore(engine)
        # the new schema accepts the market key — the old row is gone
        # (cache: re-fetched on the next browse)
        assert store.get("7", ship_to="BR") is None
        store.upsert_many([_product(pid="7")], keyword="novo", ship_to="BR")
        assert store.get("7", ship_to="BR") is not None
        engine.dispose()
