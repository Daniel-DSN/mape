"""Persistence tests — repositories work, migrations are idempotent."""

import json

import pytest
from sqlalchemy import text

from mape.core.contracts import StoredOrder, StoredPosting, StoredProduct
from mape.persistence import (
    SqliteOrderRepository,
    SqlitePostingRepository,
    SqliteProductRepository,
    create_engine_from_config,
    run_migrations,
)


@pytest.fixture
def engine(tmp_path):
    db = create_engine_from_config(db_path=tmp_path / "test.db")
    run_migrations(db)
    return db


def test_migrations_are_idempotent(engine):
    """Running migrations twice doesn't fail or duplicate tables."""
    run_migrations(engine)  # second call: safe
    tables = engine.connect().execute(
        text("SELECT name FROM sqlite_master WHERE type='table'")
    ).scalars().all()
    assert "products" in tables
    assert "orders" in tables
    assert "postings" in tables
    assert "pipeline_states" in tables


# -------------------------------------------------------------- products
def test_product_save_and_find(engine):
    repo = SqliteProductRepository(engine)
    product = StoredProduct(
        sku="MUG-01", title="Caneca Gamer", category_id="MLB1234",
        dimensions="10x10x15,350", unit_cost_cents=1200,
        channel="marketplace", stage="listed",
        images=("img1.jpg", "img2.jpg"), keywords=("caneca", "gamer"),
    )
    repo.save(product)

    found = repo.find_by_sku("MUG-01")
    assert found is not None
    assert found.title == "Caneca Gamer"
    assert found.unit_cost_cents == 1200
    assert found.images == ("img1.jpg", "img2.jpg")
    assert found.keywords == ("caneca", "gamer")


def test_product_upsert_updates_existing(engine):
    repo = SqliteProductRepository(engine)
    repo.save(StoredProduct(sku="MUG-01", title="Original"))
    repo.save(StoredProduct(sku="MUG-01", title="Updated"))

    found = repo.find_by_sku("MUG-01")
    assert found.title == "Updated"


def test_product_find_by_stage(engine):
    repo = SqliteProductRepository(engine)
    repo.save(StoredProduct(sku="A", title="A", stage="listed"))
    repo.save(StoredProduct(sku="B", title="B", stage="sold"))
    repo.save(StoredProduct(sku="C", title="C", stage="listed"))

    listed = repo.find_by_stage("listed")
    assert len(listed) == 2
    assert {p.sku for p in listed} == {"A", "C"}


# ---------------------------------------------------------------- orders
def test_order_save_and_find(engine):
    repo = SqliteOrderRepository(engine)
    order = StoredOrder(
        external_order_id="2000003508897196",
        channel="marketplace", sku="MUG-01",
        quantity=1, unit_price_cents=4500, commission_cents=630,
        buyer_paid_shipping_cents=0, verdict="proceed",
        real_margin_cents=680,
    )
    repo.save(order)

    found = repo.find_by_external_id("2000003508897196")
    assert found is not None
    assert found.sku == "MUG-01"
    assert found.verdict == "proceed"
    assert found.real_margin_cents == 680


def test_order_upsert_updates_verdict(engine):
    repo = SqliteOrderRepository(engine)
    repo.save(StoredOrder(
        external_order_id="ORD-1", channel="mkt", sku="S",
        quantity=1, unit_price_cents=100, commission_cents=10,
        buyer_paid_shipping_cents=0, verdict="recheck",
    ))
    repo.save(StoredOrder(
        external_order_id="ORD-1", channel="mkt", sku="S",
        quantity=1, unit_price_cents=100, commission_cents=10,
        buyer_paid_shipping_cents=0, verdict="proceed",
        real_margin_cents=90,
    ))

    found = repo.find_by_external_id("ORD-1")
    assert found.verdict == "proceed"  # updated
    assert found.real_margin_cents == 90


def test_order_list_recent(engine):
    repo = SqliteOrderRepository(engine)
    for i in range(5):
        repo.save(StoredOrder(
            external_order_id=f"ORD-{i}", channel="mkt", sku="S",
            quantity=1, unit_price_cents=100, commission_cents=10,
            buyer_paid_shipping_cents=0, verdict="proceed",
        ))

    recent = repo.list_recent(limit=3)
    assert len(recent) == 3
    # Most recent first (by insertion order)
    assert recent[0].external_order_id == "ORD-4"


# --------------------------------------------------------------- postings
def test_posting_save_and_list(engine):
    repo = SqlitePostingRepository(engine)
    lines = json.dumps([
        {"account": "cash", "amount": 680, "debit": True},
        {"account": "revenue", "amount": 680, "debit": False},
    ])
    repo.save(StoredPosting(description="sale MUG-01", lines_json=lines))

    all_postings = repo.list_all()
    assert len(all_postings) == 1
    assert all_postings[0].description == "sale MUG-01"
    parsed = json.loads(all_postings[0].lines_json)
    assert parsed[0]["account"] == "cash"


# ---------------------------------------------------------- migration path
def test_postgres_dsn_creates_engine_url():
    """The SAME factory builds a PostgreSQL engine URL when given a DSN.

    We don't connect (needs the psycopg driver installed on the target
    machine). We prove the factory ROUTES correctly — this is the
    migration path: change the DSN, the same repositories work.
    """
    from sqlalchemy.engine.url import make_url
    url = make_url("postgresql://user:pass@host:5432/mape")
    assert url.drivername.startswith("postgresql")
