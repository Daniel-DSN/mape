"""Dropship orchestrator tests — the atravessador flow, end to end.

Proves:
1. Only VERIFIED orders are fulfilled (checkpoint gatekeeper)
2. The supplier order includes the customer's address (direct shipment)
3. Fulfillment failure → product quarantined
4. Success → supplier order ID + tracking recorded
"""

import pytest

from mape.core.contracts import StoredOrder, StoredProduct
from mape.persistence import (
    SqliteOrderRepository, SqliteProductRepository,
    create_engine_from_config, run_migrations,
)
from mape.runtime.dropship import DropshipOrchestrator
from mape.debug import Tracer


@pytest.fixture
def stack(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "dropship.db")
    run_migrations(engine)
    return {
        "orders": SqliteOrderRepository(engine),
        "products": SqliteProductRepository(engine),
    }


ADDRESS = {
    "full_name": "João Silva",
    "phone": "+55 11 99999-8888",
    "address1": "Rua das Flores, 123",
    "city": "São Paulo",
    "zip": "01234-000",
    "country": "BR",
}


def _verified_order(sku="MUG-01", order_id="DS-1", price=2500, commission=350, margin=950):
    return StoredOrder(
        external_order_id=order_id,
        channel="marketplace",
        sku=sku,
        quantity=1,
        unit_price_cents=price,
        commission_cents=commission,
        buyer_paid_shipping_cents=0,
        verdict="proceed",
        real_margin_cents=margin,
    )


def _product(sku, stage="verified"):
    return StoredProduct(sku=sku, title=sku, stage=stage, unit_cost_cents=1200)


def _supplier_response(params):
    return {
        "order_id": "AE-12345",
        "order_amount": "12.00",
        "tracking_number": "LP00123456789",
    }


def test_verified_order_is_fulfilled(stack):
    """A VERIFIED order → supplier order placed → tracking recorded."""
    stack["products"].save(_product("MUG-01", "verified"))
    stack["orders"].save(_verified_order())

    orchestrator = DropshipOrchestrator(
        order_store=stack["orders"],
        product_store=stack["products"],
        tracer=Tracer(),
        order_placer=_supplier_response,
    )
    result = orchestrator.fulfill("DS-1", ADDRESS)

    assert result is not None
    assert result.status == "placed"
    assert result.supplier_order_id == "AE-12345"
    assert result.expected_margin_cents == 950
    assert result.tracking_number == "LP00123456789"


def test_unverified_order_is_rejected(stack):
    """A RECHECK order (not PROCEED) → no supplier order placed."""
    stack["orders"].save(StoredOrder(
        external_order_id="DS-RECHECK",
        channel="marketplace", sku="X", quantity=1,
        unit_price_cents=1000, commission_cents=140,
        buyer_paid_shipping_cents=0, verdict="recheck",  # NOT PROCEED
    ))

    orchestrator = DropshipOrchestrator(
        order_store=stack["orders"],
        product_store=stack["products"],
        tracer=Tracer(),
        order_placer=_supplier_response,
    )
    result = orchestrator.fulfill("DS-RECHECK", ADDRESS)
    assert result is None  # gatekeeper: only PROCEED gets fulfilled


def test_nonexistent_order_returns_none(stack):
    orchestrator = DropshipOrchestrator(
        order_store=stack["orders"],
        product_store=stack["products"],
        tracer=Tracer(),
        order_placer=_supplier_response,
    )
    result = orchestrator.fulfill("GHOST-1", ADDRESS)
    assert result is None


def test_supplier_failure_quarantines_product(stack):
    """When the supplier order fails, the product is quarantined."""
    stack["products"].save(_product("MUG-01", "verified"))
    stack["orders"].save(_verified_order())

    def failing_supplier(params):
        raise RuntimeError("supplier out of stock")

    orchestrator = DropshipOrchestrator(
        order_store=stack["orders"],
        product_store=stack["products"],
        tracer=Tracer(),
        order_placer=failing_supplier,
    )
    result = orchestrator.fulfill("DS-1", ADDRESS)

    assert result.status == "failed"
    product = stack["products"].find_by_sku("MUG-01")
    assert product.stage == "quarantined"
    assert product.stage_before_quarantine == "verified"  # restoration info preserved


def test_shipping_address_passed_to_supplier(stack):
    """The customer's address goes directly to AliExpress (dropshipping)."""
    captured = {}
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    def capturing_supplier(params):
        captured.update(params)
        return {"order_id": "AE-1", "order_amount": "12.00", "tracking_number": "T-1"}

    orchestrator = DropshipOrchestrator(
        order_store=stack["orders"],
        product_store=stack["products"],
        tracer=Tracer(),
        order_placer=capturing_supplier,
    )
    orchestrator.fulfill("DS-1", ADDRESS)

    assert captured["logistics_address"]["full_name"] == "João Silva"
    assert captured["logistics_address"]["zip"] == "01234-000"
    assert captured["product_items"][0]["product_id"] == "MUG-01"


def test_ml_address_is_mapped_to_ae_fields():
    """Doc: country/province/city/address/mobile_no are REQUIRED names."""
    from mape.runtime.dropship import to_logistics_address

    ae = to_logistics_address({
        "full_name": "João Silva",
        "phone": "(11) 99999-8888",
        "address1": "Rua das Flores, 123",
        "address2": "apto 42",
        "city": "São Paulo",
        "zip": "01234-000",
        "state": "São Paulo",
        "country": "br",
        "cpf": "031.054.681-88",
    })
    assert ae["country"] == "BR"
    assert ae["province"] == "São Paulo"
    assert ae["city"] == "São Paulo"
    assert ae["address"] == "Rua das Flores, 123"
    assert ae["address2"] == "apto 42"
    assert ae["mobile_no"] == "11999998888"      # bare digits
    assert ae["full_name"] == "João Silva"
    assert ae["contact_person"] == "João Silva"
    assert ae["cpf"] == "031.054.681-88"
    assert "address1" not in ae and "phone" not in ae and "state" not in ae


def test_ae_shaped_address_passes_through():
    from mape.runtime.dropship import to_logistics_address

    already = {"country": "CL", "province": "Santiago", "city": "Santiago",
               "address": "Av. Providencia 123", "mobile_no": "912345678",
               "rut_no": "12-K"}
    ae = to_logistics_address(already)
    assert ae["country"] == "CL"
    assert ae["address"] == "Av. Providencia 123"
    assert ae["rut_no"] == "12-K"   # already-AE field is kept


def test_product_items_carry_only_documented_fields(stack):
    """product_price is NOT part of the ds.order.create contract."""
    captured = {}
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    orchestrator = DropshipOrchestrator(
        order_store=stack["orders"], product_store=stack["products"],
        tracer=Tracer(),
        order_placer=lambda p: captured.update(p) or {
            "order_id": "AE-9", "order_amount": "12.00", "tracking_number": "T"},
    )
    result = orchestrator.fulfill("DS-1", ADDRESS)

    item = captured["product_items"][0]
    assert set(item) == {"product_id", "product_count"}
    assert captured["out_order_id"] == "DS-1"      # idempotency key
    assert result.supplier_order_id == "AE-9"


def test_bulk_quantity_fulfilled(stack):
    """A bulk order (5 units) passes the correct quantity to the supplier."""
    captured = {}
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(StoredOrder(
        external_order_id="DS-BULK",
        channel="marketplace", sku="MUG-01",
        quantity=5,
        unit_price_cents=2500, commission_cents=1750,
        buyer_paid_shipping_cents=0, verdict="proceed",
        real_margin_cents=5000,
    ))

    def capturing_supplier(params):
        captured.update(params)
        return {"order_id": "AE-BULK", "order_amount": "60.00", "tracking_number": "T-BULK"}

    orchestrator = DropshipOrchestrator(
        order_store=stack["orders"],
        product_store=stack["products"],
        tracer=Tracer(),
        order_placer=capturing_supplier,
    )
    result = orchestrator.fulfill("DS-BULK", ADDRESS)

    assert result.status == "placed"
    assert captured["product_items"][0]["product_count"] == 5
