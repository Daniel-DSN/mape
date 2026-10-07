"""Order flow persistence — the columns, the in-place evolution of a
database born before them, and the full-row roundtrip.

The crash-recovery contract: everything needed to RESUME lives on
the row (variant, destination, supplier order, freight, states,
tracking) — a fresh process reads it and continues, no re-buying.
"""

import sqlite3

from mape.core.contracts import (
    FulfillmentState, PaymentState, StoredOrder,
)
from mape.persistence import (
    SqliteOrderRepository, create_engine_from_config, run_migrations,
)
from sqlalchemy import create_engine, text


def _flow_order(**overrides):
    base = dict(
        external_order_id="ML-9001", channel="mercado_livre",
        sku="AE-1005006", quantity=2, unit_price_cents=14000,
        commission_cents=1120, buyer_paid_shipping_cents=0,
        verdict="proceed", real_margin_cents=2500,
        sku_id="12000023999200390",
        destination_country="BR", destination_currency="BRL",
        supplier_name="aliexpress", supplier_order_id="AE-88771",
        supplier_cost_cents=9600, freight_cents=300,
        logistics_code="CAINIAO_STD",
        landed_cost_cents=9900, realized_margin_cents=1600,
        fulfillment_state=FulfillmentState.ORDER_CREATED,
        payment_state=PaymentState.PENDING,
        tracking_number="LP0099", tracking_carrier="CAINIAO",
        tracking_status="shipped", tracked_at="2026-10-07 12:00:00",
    )
    base.update(overrides)
    return StoredOrder(**base)


def test_full_flow_row_roundtrips(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'db.sqlite'}", future=True)
    run_migrations(engine)
    repo = SqliteOrderRepository(engine, tenant_id="default")

    repo.save(_flow_order())
    loaded = repo.find_by_external_id("ML-9001")

    assert loaded.sku_id == "12000023999200390"      # the variant
    assert loaded.destination_country == "BR"        # the market
    assert loaded.destination_currency == "BRL"
    assert loaded.supplier_order_id == "AE-88771"    # the idempotency
    assert loaded.supplier_cost_cents == 9600
    assert loaded.freight_cents == 300               # the real freight
    assert loaded.logistics_code == "CAINIAO_STD"    # the order's key
    assert loaded.landed_cost_cents == 9900          # product + freight
    assert loaded.realized_margin_cents == 1600      # corrected margin
    assert loaded.fulfillment_state == FulfillmentState.ORDER_CREATED
    assert loaded.payment_state == PaymentState.PENDING
    assert loaded.tracking_number == "LP0099"
    assert loaded.tracking_carrier == "CAINIAO"
    assert loaded.tracking_status == "shipped"
    assert loaded.tracked_at == "2026-10-07 12:00:00"


def test_update_fulfillment_advances_without_touching_economics(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'db.sqlite'}", future=True)
    run_migrations(engine)
    repo = SqliteOrderRepository(engine, tenant_id="default")
    repo.save(_flow_order())

    # The supplier id lands THE MOMENT it exists (the crash anchor)
    repo.update_fulfillment("ML-9001",
                            fulfillment_state=FulfillmentState.PAID,
                            payment_state=PaymentState.PAID)
    loaded = repo.find_by_external_id("ML-9001")
    assert loaded.fulfillment_state == FulfillmentState.PAID
    assert loaded.payment_state == PaymentState.PAID
    # economics never moved
    assert loaded.unit_price_cents == 14000
    assert loaded.real_margin_cents == 2500


def test_pre_flow_database_evolves_in_place(tmp_path):
    """A database born BEFORE the flow columns (the production DB's
    exact situation) gains them via ALTER — data intact."""
    path = tmp_path / "old.sqlite"
    raw = sqlite3.connect(path)
    raw.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            external_order_id TEXT NOT NULL UNIQUE,
            channel TEXT NOT NULL DEFAULT '',
            sku TEXT NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 1,
            unit_price_cents INTEGER NOT NULL DEFAULT 0,
            commission_cents INTEGER NOT NULL DEFAULT 0,
            buyer_paid_shipping_cents INTEGER NOT NULL DEFAULT 0,
            verdict TEXT NOT NULL DEFAULT 'proceed',
            real_margin_cents INTEGER NOT NULL DEFAULT 0,
            fraud_flagged INTEGER NOT NULL DEFAULT 0,
            tenant_id TEXT NOT NULL DEFAULT 'default',
            created_at TEXT
        )
    """)
    raw.execute(
        "INSERT INTO orders (external_order_id, channel, sku, quantity,"
        " unit_price_cents, commission_cents, verdict) "
        "VALUES ('ML-1', 'ml', 'MUG-01', 1, 5000, 700, 'proceed')"
    )
    raw.commit()
    raw.close()

    engine = create_engine(f"sqlite:///{path}", future=True)
    run_migrations(engine)      # the in-place evolution

    repo = SqliteOrderRepository(engine, tenant_id="default")
    old = repo.find_by_external_id("ML-1")
    assert old.unit_price_cents == 5000            # the data survived
    assert old.sku_id == ""                        # the new defaults
    assert old.supplier_order_id == ""

    # and the row accepts the flow facts now
    repo.update_fulfillment("ML-1", supplier_order_id="AE-42",
                           fulfillment_state=FulfillmentState.ORDER_CREATED)
    assert repo.find_by_external_id("ML-1").supplier_order_id == "AE-42"


def test_crash_recovery_reads_the_whole_truth(tmp_path):
    """The acceptance scenario end-to-end at the persistence layer:
    a process saved order+supplier id+freight and died before paying;
    a FRESH engine+repo reads everything and the flow continues."""
    first_engine = create_engine(
        f"sqlite:///{tmp_path / 'db.sqlite'}", future=True)
    run_migrations(first_engine)
    SqliteOrderRepository(first_engine, tenant_id="default").save(
        _flow_order()
    )
    first_engine.dispose()      # the "crash"

    fresh_engine = create_engine(
        f"sqlite:///{tmp_path / 'db.sqlite'}", future=True)
    repo = SqliteOrderRepository(fresh_engine, tenant_id="default")
    order = repo.find_by_external_id("ML-9001")

    # everything the resume needs is ON the row
    assert order.supplier_order_id            # → pay, never re-create
    assert order.sku_id                       # → the exact variant
    assert order.logistics_code               # → the delivery method
    assert order.freight_cents == 300         # → the real freight paid
    assert order.landed_cost_cents == 9900    # → what the acquisition cost
    assert order.realized_margin_cents == 1600  # → the honest margin
    assert order.fulfillment_state == FulfillmentState.ORDER_CREATED
    fresh_engine.dispose()
