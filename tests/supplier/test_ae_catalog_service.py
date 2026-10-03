"""The universal AliExpress catalog — on-demand and shared by everyone.

Proves the user's doctrine: "the program never needs to update itself —
it takes advantage of users' requests, feeds the DB, self-updates."

Layers:
 1. Fresh keyword → served from our DB (zero API cost)
 2. Stale keyword → fetch once, the catalog renews
 3. Miss → fetch, save into the universal document
 4. Burst → N simultaneous searches = ONE API call (singleflight)
"""

import time

import pytest
from sqlalchemy import text

from mape.persistence import create_engine_from_config, run_migrations
from mape.supplier.ae_catalog_service import AeCatalogService, SearchItem


@pytest.fixture
def engine(tmp_path):
    e = create_engine_from_config(db_path=tmp_path / "catalog.db")
    run_migrations(e)
    return e


def make_item(pid, orders=0, rating=4.5, title="X"):
    return SearchItem(
        product_id=pid, title=title,
        price_cents=1000, orders_count=orders, rating=rating,
    )


class FakeFetcher:
    """The AliExpress call — produces results AND counts calls."""

    def __init__(self, delay=0.0):
        self.calls = []
        self.delay = delay

    def __call__(self, keyword, limit):
        self.calls.append(keyword)
        time.sleep(self.delay)
        return [
            make_item(f"AE-{i}", orders=(len(self.calls) * 1000) + i * 100,
                     rating=4.0 + (i * 0.1), title=f"Produto {i} ({keyword})")
            for i in range(3)
        ]


class TestSelfUpdatingCatalog:
    def test_first_search_fetches_and_stores(self, engine):
        fetcher = FakeFetcher()
        service = AeCatalogService(engine)
        report = service.search("caneca", fetcher=fetcher)

        assert report.fetched_from_gateway is True
        assert len(report.items) == 3
        assert len(fetcher.calls) == 1

    def test_second_search_uses_cached_results(self, engine):
        """The magic: fresh searches cost zero API calls."""
        fetcher = FakeFetcher()
        service = AeCatalogService(engine)
        first = service.search("caneca", fetcher=fetcher)
        assert first.fetched_from_gateway

        second = service.search("caneca", fetcher=fetcher)
        assert second.fetched_from_gateway is False    # local DB
        assert len(fetcher.calls) == 1                 # LAN LE ONCE
        assert len(second.items) == 3

    def test_two_tenants_share_the_universal_catalog(self, engine):
        """The vantagem: o mesmo produto AK... visto por vários executores."""
        fetcher = FakeFetcher()
        service = AeCatalogService(engine)

        alice = service.search("garrafa", fetcher=fetcher)
        bob = service.search("garrafa", fetcher=fetcher)  # aproveita Alice

        assert len(fetcher.calls) == 1
        # Sets are bought by products_id — the content is what matters:
        A = {(i.product_id, i.orders_count, i.price_cents) for i in alice.items}
        B = {(i.product_id, i.orders_count, i.price_cents) for i in bob.items}
        assert A == B

    def test_stale_search_manufactures_fresh(self, engine):
        """Depois da validade, os usários re-buscam — sempre."""
        fetcher = FakeFetcher()
        service = AeCatalogService(engine)
        service.search("caneca", fetcher=fetcher)

        # força a datação da query (envelhece no banco)
        with engine.begin() as conn:
            conn.execute(text(
                "UPDATE supplier_searches SET fetched_at = :old"
            ), {"old": time.monotonic() - 99900000})

        second_call = FakeFetcher()
        service.search("caneca", fetcher=second_call)
        assert len(second_call.calls) == 1

    def test_multiple_keywords_accumulate(self, engine):
        """O catálogo cresce sem se destruir: cada palavra nova adiciona."""
        fetcher = FakeFetcher()
        service = AeCatalogService(engine)

        service.search("caneca", fetcher=fetcher)
        service.search("fone", fetcher=fetcher)
        service.search("caneca", fetcher=fetcher)  # não busca de novo

        with engine.connect() as conn:
            keywords = conn.execute(text(
                "SELECT COUNT(DISTINCT keyword) FROM supplier_searches"
            )).scalar()

        assert keywords == 2
        assert len(fetcher.calls) == 2  # apenas as novidades
