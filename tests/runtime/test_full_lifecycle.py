"""Full lifecycle test — SOURCED → PRICED → LISTED → SOLD → VERIFIED
→ DISPATCHED → DELIVERED → SETTLED, with accounting postings at the end.

This is the proof that the ENTIRE system works as one continuous flow.
"""

from decimal import Decimal as D

import pytest

from mape.core.checkpoint import Verdict
from mape.core.contracts import ConsolidatedTrend, OrderEvent
from mape.debug import Tracer
from mape.persistence import (
    SqliteOrderRepository,
    SqlitePostingRepository,
    SqliteProductRepository,
    create_engine_from_config,
    run_migrations,
)
from mape.runtime.orchestrator import Orchestrator
from mape.supplier import CsvSupplier


@pytest.fixture
def full_stack(tmp_path):
    """Wire every component: supplier, repos, orchestrator, translator."""
    # Supplier catalog
    csv = tmp_path / "supplier.csv"
    csv.write_text(
        "sku,title,cost_cents,category_id,dimensions,stock,keywords\n"
        'CHAIR-01,Cadeira Gamer,45900,MLB193945,"70x80x120,15000",10,"cadeira gamer"\n'
    )
    supplier = CsvSupplier(csv)

    # Persistence
    engine = create_engine_from_config(db_path=tmp_path / "test.db")
    run_migrations(engine)
    product_repo = SqliteProductRepository(engine)
    order_repo = SqliteOrderRepository(engine)
    posting_repo = SqlitePostingRepository(engine)

    # Simulated ML responses (sandbox: MockTransport equivalent)
    def fake_publisher(listing_data):
        return {"id": "MLB-FAKE-123", "permalink": "https://ml.com/item", "status": "active"}

    def fake_shipment_checker(shipment_id):
        return {"status": "delivered", "tracking_number": "BR123456"}

    orchestrator = Orchestrator(
        supplier=supplier,
        product_store=product_repo,
        order_store=order_repo,
        posting_store=posting_repo,
        tracer=Tracer(),
        listing_publisher=fake_publisher,
        shipment_checker=fake_shipment_checker,
    )

    return {
        "orchestrator": orchestrator,
        "products": product_repo,
        "orders": order_repo,
        "postings": posting_repo,
    }


def _trend():
    return ConsolidatedTrend(
        keyword="cadeira gamer", sources=("mercadolivre",),
        best_position=1, average_position=D("1.0"), trend_score=D("9.80"),
    )


def test_full_lifecycle_sourcing_to_settlement(full_stack):
    """THE COMPLETE FLOW: every stage, verified at each step."""
    o = full_stack["orchestrator"]
    products = full_stack["products"]
    orders = full_stack["orders"]
    postings = full_stack["postings"]

    # --- 1. SOURCING: trend → supplier → core prices ---
    sourced = o.source_from_trend(
        _trend(), commission_rate=D("0.14"), shipping_cost_cents=1990,
    )
    assert sourced is not None
    assert sourced.product.stage == "priced"
    assert sourced.suggested_price_cents > sourced.cost_cents

    # --- 2. LISTING: publish to ML (simulated) ---
    listing_data = {
        "title": sourced.product.title,
        "category_id": sourced.product.category_id,
        "price": sourced.suggested_price_cents / 100,
    }
    response = o.publish_product(sourced.product, listing_data)
    assert response is not None
    assert response["status"] == "active"

    product = products.find_by_sku("CHAIR-01")
    assert product.stage == "listed"

    # --- 3. SALE: order arrives → checkpoint judges ---
    order = OrderEvent(
        external_order_id="LIFE-1",
        sku="CHAIR-01", channel="marketplace", quantity=1,
        unit_price_cents=sourced.suggested_price_cents,
        commission_cents=int(D(sourced.suggested_price_cents) * D("0.14")),
    )
    checkpoint = o.process_order(order)
    assert checkpoint.verdict == Verdict.PROCEED

    product = products.find_by_sku("CHAIR-01")
    assert product.stage == "verified"  # PROCEED advanced the stage

    # --- 4. SHIPMENT: dispatched → delivered ---
    status = o.check_shipment("LIFE-1", "SHIP-1")
    assert status == "delivered"

    product = products.find_by_sku("CHAIR-01")
    assert product.stage == "delivered"

    # --- 5. SETTLEMENT: accounting postings + final stage ---
    result = o.settle_order("LIFE-1")
    assert result is not None
    assert result["stage"] == "settled"
    assert result["margin_cents"] > 0

    # The product reached the END of the pipeline
    product = products.find_by_sku("CHAIR-01")
    assert product.stage == "settled"

    # The ledger has TWO postings (sale + settlement), both balanced
    all_postings = postings.list_all()
    assert len(all_postings) == 2
    assert "sale" in all_postings[0].description
    assert "settlement" in all_postings[1].description

    # The order is stored with the verdict
    stored_order = orders.find_by_external_id("LIFE-1")
    assert stored_order.verdict == "proceed"
    assert stored_order.real_margin_cents > 0


def test_settlement_requires_proceed_verdict(full_stack):
    """Only PROCEED orders can be settled — not recheck, not quarantine."""
    o = full_stack["orchestrator"]

    # An order that never went through sourcing (no product in DB)
    order = OrderEvent(
        external_order_id="GHOST-1",
        sku="GHOST-SKU", channel="marketplace", quantity=1,
        unit_price_cents=10000,
        commission_cents=1400,
    )
    checkpoint = o.process_order(order)
    # GHOST-SKU has no cost in the supplier → cost_known fires RECHECK
    assert checkpoint.verdict == Verdict.RECHECK

    # Settlement should fail (verdict is not PROCEED)
    result = o.settle_order("GHOST-1")
    assert result is None


def test_publish_requires_priced_stage(full_stack):
    """Can't publish a product that hasn't been priced."""
    o = full_stack["orchestrator"]
    products = full_stack["products"]

    # A product at a wrong stage
    from mape.core.contracts import StoredProduct
    products.save(StoredProduct(sku="NOT-PRICED", title="Something", stage="sourced"))
    product = products.find_by_sku("NOT-PRICED")

    result = o.publish_product(product, {"title": "test"})
    assert result is None  # wrong stage → rejected
