"""Dropship orchestrator tests — the atravessador flow, end to end.

Proves:
1. Only VERIFIED orders are fulfilled (checkpoint gatekeeper)
2. The supplier order includes the customer's address (direct shipment)
3. Fulfillment failure → product quarantined
4. Success → supplier order ID + tracking recorded
"""

import dataclasses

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
    "province": "São Paulo",   # doc: REQUIRED by ds.order.create
    "country": "BR",
    "cpf": "031.054.681-88",   # doc: BR needs it, bare digits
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
    # dobrado: a árvore AE guarda "Sao Paulo" (prova viva 2026-10-09)
    assert ae["province"] == "Sao Paulo"
    assert ae["city"] == "Sao Paulo"
    assert ae["address"] == "Rua das Flores, 123"
    assert ae["address2"] == "apto 42"
    assert ae["mobile_no"] == "11999998888"      # bare digits
    assert ae["full_name"] == "João Silva"
    assert ae["contact_person"] == "João Silva"
    assert ae["cpf"] == "03105468188"            # doc: BARE digits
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


def test_phone_country_follows_the_destination():
    """Doc: phone_country is "country code of the phone" — the old
    fixed "55" rang Brazil for every customer on earth."""
    from mape.runtime.dropship import to_logistics_address

    us = to_logistics_address({
        "full_name": "John Doe", "phone": "4155551234",
        "address1": "123 Market St", "city": "San Francisco",
        "zip": "94105", "province": "California", "country": "US",
    })
    assert us["phone_country"] == "1"

    br = to_logistics_address(ADDRESS)
    assert br["phone_country"] == "55"

    # An explicit caller value always wins (AE field pass-through).
    explicit = to_logistics_address({**ADDRESS, "phone_country": "44"})
    assert explicit["phone_country"] == "44"

    # Unknown destination: the OPTIONAL field is omitted, never a lie.
    unknown = to_logistics_address({
        "full_name": "A B", "mobile_no": "123",
        "country": "XX", "province": "P", "city": "C", "address": "A",
    })
    assert "phone_country" not in unknown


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


# ---------------------------------------------------------------------------
# Doc mechanics: address gate, freight/sku at order time, response parsing
# ---------------------------------------------------------------------------


def _orchestrator(stack, placer, product_info=None, freight=None,
                  cost_composer=None, on_placed=None):
    return DropshipOrchestrator(
        order_store=stack["orders"],
        product_store=stack["products"],
        tracer=Tracer(),
        order_placer=placer,
        product_info=product_info,
        freight_quoter=freight,
        cost_composer=cost_composer,
        on_placed=on_placed,
    )


def test_missing_province_fails_before_ordering(stack):
    """Doc FAQ 1775: a missing province = VALIDATE_FAIL AFTER ordering.
    We refuse BEFORE the money moves — and never quarantine the product."""
    placed = []
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    address = {k: v for k, v in ADDRESS.items() if k != "province"}
    result = _orchestrator(stack, lambda p: placed.append(p)).fulfill("DS-1", address)

    assert result.status == "failed"
    assert placed == []                       # NO supplier call
    product = stack["products"].find_by_sku("MUG-01")
    assert product.stage == "verified"        # NOT quarantined


def test_br_order_without_cpf_fails(stack):
    """DS_ORDER_FIELDS: BR needs the CPF (bare digits) — fail fast."""
    placed = []
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    address = {k: v for k, v in ADDRESS.items() if k != "cpf"}
    result = _orchestrator(stack, lambda p: placed.append(p)).fulfill("DS-1", address)

    assert result.status == "failed"
    assert placed == []
    assert stack["products"].find_by_sku("MUG-01").stage == "verified"


def test_us_address_needs_no_cpf(stack):
    """cpf/BR rules apply only to BR destinations."""
    captured = {}
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    us = {
        "full_name": "John Doe", "phone": "4155551234",
        "address1": "123 Market St", "city": "San Francisco",
        "zip": "94105", "province": "California", "country": "US",
    }
    result = _orchestrator(
        stack, lambda p: captured.update(p) or {"order_id": "AE-US"}
    ).fulfill("DS-1", us)
    assert result.status == "placed"
    assert "cpf" not in captured["logistics_address"]


def test_sku_attr_and_freight_code_ride_product_items(stack):
    """Doc flow: product.get → sku_attr, freight.query → the delivery
    `code` sent as logistics_service_name."""
    captured = {}
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    def product_info(product_id, sku_id=""):
        assert product_id == "MUG-01"
        return {"sku_attr": "14:1052", "sku_id": "12000023999200390",
                "available_stock": 57}

    def freight(product_id, quantity, province, sku_id):
        assert province == "Sao Paulo"  # forma da árvore AE
        assert sku_id == "12000023999200390"
        return {"code": "CAINIAO_FULFILLMENT_STD", "free_shipping": False}

    result = _orchestrator(
        stack,
        lambda p: captured.update(p) or {"order_id": "AE-77"},
        product_info=product_info, freight=freight,
    ).fulfill("DS-1", ADDRESS)

    item = captured["product_items"][0]
    assert item["sku_attr"] == "14:1052"
    assert item["logistics_service_name"] == "CAINIAO_FULFILLMENT_STD"
    assert set(item) == {"product_id", "product_count", "sku_attr",
                         "logistics_service_name"}   # doc fields only
    assert result.status == "placed"


def test_out_of_stock_quarantines_before_ordering(stack):
    """ds.product.get says stock=0 → no order, product quarantined."""
    placed = []
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    result = _orchestrator(
        stack,
        lambda p: placed.append(p),
        product_info=lambda pid, sku_id="": {"sku_attr": "1:1", "available_stock": 0},
    ).fulfill("DS-1", ADDRESS)

    assert result.status == "failed"
    assert placed == []
    assert stack["products"].find_by_sku("MUG-01").stage == "quarantined"


def test_address_not_deliverable_fails_without_quarantine(stack):
    """freight.query: DELIVERY_NOT_AVAILABLE → address problem, not the
    product's fault."""
    placed = []
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    def undeliverable(pid, qty, province, sku_id):
        raise RuntimeError(
            "DELIVERY_NOT_AVAILABLE_TO_YOUR_ADDRESS — not deliverable")

    result = _orchestrator(
        stack, lambda p: placed.append(p), freight=undeliverable,
    ).fulfill("DS-1", ADDRESS)

    assert result.status == "failed"
    assert placed == []
    assert stack["products"].find_by_sku("MUG-01").stage == "verified"


def test_freight_failure_does_not_block_the_order(stack):
    """A transient freight error ≠ cannot ship: the create API re-checks
    the delivery method anyway (logistics_service_name is optional)."""
    captured = {}
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    def broken_freight(pid, qty, province, sku_id):
        raise RuntimeError("connection reset")

    result = _orchestrator(
        stack,
        lambda p: captured.update(p) or {"order_id": "AE-8"},
        freight=broken_freight,
    ).fulfill("DS-1", ADDRESS)

    assert result.status == "placed"
    assert "logistics_service_name" not in captured["product_items"][0]


class TestCreateResponseParsing:
    """ds.order.create answers (doc + live shapes)."""

    def test_order_list_object_number_shape(self):
        from mape.runtime.dropship import parse_create_response

        parsed = parse_create_response({
            "code": "0",
            "result": {"is_success": True,
                       "order_list": {"number": ["500123456789"]}},
        })
        assert parsed["order_id"] == "500123456789"   # dict → the VALUE

    def test_order_list_scalar_and_list(self):
        from mape.runtime.dropship import parse_create_response

        assert parse_create_response({
            "result": {"is_success": True, "order_list": [1000000000]},
        })["order_id"] == "1000000000"
        assert parse_create_response({
            "result": {"is_success": "true", "order_list": 42},
        })["order_id"] == "42"

    def test_string_true_is_success(self):
        from mape.runtime.dropship import parse_create_response

        parsed = parse_create_response({
            "result": {"is_success": "true", "order_list": [7]},
        })
        assert parsed["order_id"] == "7"
        assert parsed["warning"] == ""

    def test_success_with_junk_error_msg_is_a_warning(self):
        """Doc response example: is_success=true AND error_msg set."""
        from mape.runtime.dropship import parse_create_response

        parsed = parse_create_response({
            "result": {"is_success": True, "error_msg": "PARM_ILLEGL",
                       "order_list": [9]},
        })
        assert parsed["order_id"] == "9"
        assert parsed["warning"] == "PARM_ILLEGL"

    def test_repeated_order_error_is_the_same_order(self):
        """out_order_id idempotency: the retry must NOT double-order."""
        from mape.runtime.dropship import parse_create_response

        parsed = parse_create_response({
            "result": {"is_success": False,
                       "error_code": "REPEATED_ORDER_ERROR",
                       "error_msg": "Duplicate order",
                       "order_list": [500999]},
        })
        assert parsed["order_id"] == "500999"

    def test_repeated_without_id_raises(self):
        from mape.runtime.dropship import parse_create_response
        import pytest as _pytest

        with _pytest.raises(RuntimeError, match="REPEATED_ORDER_ERROR"):
            parse_create_response({
                "result": {"is_success": False,
                           "error_code": "REPEATED_ORDER_ERROR",
                           "order_list": []},
            })

    def test_inventory_error_raises_with_code_and_msg(self):
        from mape.runtime.dropship import parse_create_response
        import pytest as _pytest

        with _pytest.raises(RuntimeError, match="INVENTORY_HOLD_ERROR"):
            parse_create_response({
                "result": {"is_success": False,
                           "error_code": "INVENTORY_HOLD_ERROR",
                           "error_msg": "Inventory is insufficient"},
            })

    def test_mock_shape_still_works(self):
        from mape.runtime.dropship import parse_create_response

        parsed = parse_create_response({
            "order_id": "AE-1", "order_amount": "12.00",
            "tracking_number": "T-1",
        })
        assert parsed["order_id"] == "AE-1"
        assert parsed["order_amount"] == "12.00"


def test_doc_error_response_quarantines_and_keeps_margin(stack):
    """Real envelope answer → failed + quarantine + honest margin."""
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    def doc_failure(params):
        return {"code": "0", "result": {
            "is_success": False, "error_code": "INVENTORY_HOLD_ERROR",
            "error_msg": "Inventory is insufficient"}}

    result = _orchestrator(stack, doc_failure).fulfill("DS-1", ADDRESS)
    assert result.status == "failed"
    assert result.supplier_order_id == ""
    assert stack["products"].find_by_sku("MUG-01").stage == "quarantined"


def test_doc_success_response_extracts_order_id(stack):
    stack["products"].save(_product("MUG-01"))
    stack["orders"].save(_verified_order())

    def doc_success(params):
        return {"code": "0", "request_id": "req-1", "result": {
            "is_success": True, "order_list": [500123456789]}}

    result = _orchestrator(stack, doc_success).fulfill("DS-1", ADDRESS)
    assert result.status == "placed"
    assert result.supplier_order_id == "500123456789"
    # ds.order.create returns NO amount → catalog cost is the honest one
    assert result.supplier_cost_cents == 1200


class TestIdempotentRetry:
    """A retry NEVER re-buys: the persisted supplier_order_id is the
    resume point (the spec's crash scenario — order placed, crash
    before anything else, retry must continue, not repeat)."""

    def test_retry_after_crash_places_exactly_one_order(self, stack):
        stack["products"].save(_product("MUG-01"))
        stack["orders"].save(_verified_order())
        placed = []

        def placing_placer(params):
            placed.append(params["out_order_id"])
            return {"order_id": "AE-77", "order_amount": "45.90"}

        orch = _orchestrator(stack, placing_placer)

        first = orch.fulfill("DS-1", ADDRESS)
        assert first.supplier_order_id == "AE-77"
        assert first.status == "placed"
        assert len(placed) == 1

        # THE CRASH: whatever happens next, the row already carries
        # the supplier id. The retry:
        second = orch.fulfill("DS-1", ADDRESS)
        assert second.status == "placed"
        assert second.supplier_order_id == "AE-77"
        # and the platform heard from us ONCE:
        assert len(placed) == 1

    def test_retry_persists_flow_facts_on_the_row(self, stack):
        """The crash anchor proof: after one fulfill, the ROW carries
        supplier id + freight + logistics code + states — a fresh
        orchestrator (a new process) reads them."""
        stack["products"].save(_product("MUG-01"))
        stack["orders"].save(_verified_order())

        def placer(params):
            assert params["product_items"][0]["logistics_service_name"] \
                == "CAINIAO_STD"
            return {"order_id": "AE-901"}

        _orchestrator(
            stack, placer,
            product_info=lambda pid, sku_id="": {
                "sku_attr": "1:1", "sku_id": "42", "available_stock": 9,
            },
            freight=lambda pid, q, prov, sku_id="": {
                "code": "CAINIAO_STD", "freight_cents": 300,
            },
        ).fulfill("DS-1", ADDRESS)

        order = stack["orders"].find_by_external_id("DS-1")
        assert order.supplier_order_id == "AE-901"
        assert order.logistics_code == "CAINIAO_STD"
        assert order.freight_cents == 300
        assert order.sku_id == "42"
        assert order.fulfillment_state == "order_created"
        assert order.payment_state == "pending"
        # the LANDED cost and the corrected margin persisted with it:
        # catalog cost 1200 (no amount in the answer) + 300 freight;
        # expected margin 950 + 1200 − 1500.
        assert order.landed_cost_cents == 1500
        assert order.realized_margin_cents == 650

        # a FRESH process resumes — zero placements, the known answer
        replays = []
        fresh = _orchestrator(
            stack, lambda p: replays.append(p) or {"order_id": "AE-901"})
        resumed = fresh.fulfill("DS-1", ADDRESS)
        assert resumed.supplier_order_id == "AE-901"
        assert replays == []
        # the resumed answer carries the persisted economics
        assert resumed.landed_cost_cents == 1500
        assert resumed.realized_margin_cents == 650

    def test_realized_margin_uses_the_landed_cost(self, stack):
        """The engine's honest number: the expected margin corrected by
        what the acquisition ACTUALLY cost (product + real freight)."""
        stack["products"].save(_product("MUG-01"))   # catalog 1200
        stack["orders"].save(_verified_order())       # expected margin 950

        result = _orchestrator(
            stack,
            lambda p: {"order_id": "AE-9", "order_amount": "12.00"},
            freight=lambda pid, q, prov, sku_id="": {
                "code": "CAINIAO_STD", "freight_cents": 300,
            },
        ).fulfill("DS-1", ADDRESS)

        assert result.supplier_cost_cents == 1200    # 12.00 product
        assert result.freight_cents == 300           # the real quote
        assert result.landed_cost_cents == 1500      # product + freight
        assert result.realized_margin_cents == 650   # 950 + 1200 − 1500
        order = stack["orders"].find_by_external_id("DS-1")
        assert order.landed_cost_cents == 1500
        assert order.realized_margin_cents == 650

    def test_realized_margin_without_a_freight_quote(self, stack):
        """No quote ≠ invented zero: the landed cost is what was known
        (the product), and the correction still happens."""
        stack["products"].save(_product("MUG-01"))
        stack["orders"].save(_verified_order())

        def broken_freight(pid, qty, province, sku_id):
            raise RuntimeError("connection reset")

        result = _orchestrator(
            stack, lambda p: {"order_id": "AE-10"},
            freight=broken_freight,
        ).fulfill("DS-1", ADDRESS)

        assert result.status == "placed"
        assert result.freight_cents == 0
        assert result.landed_cost_cents == 1200      # product only, known
        assert result.realized_margin_cents == 950   # catalog == paid


class TestAcquisitionComposition:
    """The USD→BRL ground: FX + spread + transfer + import as VISIBLE
    layers on the order row (core.costs through the orchestrator)."""

    def test_usd_cost_lands_in_brl_with_every_layer(self, stack):
        """ds.order.create answers USD; the books speak BRL. The
        composed landed converts with the live-rate and adds the
        fees — persisted cent by cent."""
        from decimal import Decimal as D

        from mape.core.costs import AcquisitionCost

        stack["products"].save(_product("MUG-01"))
        stack["orders"].save(_verified_order())

        def placer(params):
            # the supplier charged US$ 8.00 (order_amount in USD)
            return {"order_id": "AE-FX-1", "order_amount": "8.00"}

        def composer(supplier_cents, freight_cents, import_charges_cents=0):
            return AcquisitionCost(
                product_supplier_cents=supplier_cents,
                supplier_currency="USD",
                freight_cents=freight_cents,
                transfer_fee_cents=1500,
                fx_rate=D("5.50"), fx_spread_percent=D("1"),
                market_currency="BRL",
            )

        def freight(pid, q, prov, sku_id=""):
            return {"code": "CAINIAO_STD", "freight_cents": 2000}

        result = _orchestrator(
            stack, placer, cost_composer=composer,
            freight=freight,
            product_info=lambda pid, sku_id="": {"available_stock": 5},
        ).fulfill("DS-1", ADDRESS)
        assert result.supplier_order_id == "AE-FX-1"
        # product: 8.00 × 5.50 × 1.01 = R$ 44.44
        assert result.supplier_cost_cents == 4444
        # 44.44 + 20.00 (freight) + 15.00 (transfer) = R$ 79.44
        assert result.landed_cost_cents == 7944

        order = stack["orders"].find_by_external_id("DS-1")
        assert order.fx_rate == "5.50"
        assert order.transfer_fee_cents == 1500
        assert order.fx_fee_cents == 44  # the visible spread layer
        assert order.destination_currency == "BRL"

    def test_fx_down_after_placement_exposes_the_gap_never_crashes(self, stack):
        """The order PLACED and then the FX went down: no crash, no
        invented rate — the raw amount lands with fx_rate='' and the
        trace tells the truth."""
        stack["products"].save(_product("MUG-01"))
        stack["orders"].save(_verified_order())

        def placer(params):
            return {"order_id": "AE-FX-2", "order_amount": "9.00"}

        def composer(supplier_cents, freight_cents, import_charges_cents=0):
            from mape.market.fx import ConversionUnavailable

            raise ConversionUnavailable("no live rate, no cache")

        result = _orchestrator(
            stack, placer, cost_composer=composer,
            product_info=lambda pid, sku_id="": {"available_stock": 5},
        ).fulfill("DS-1", ADDRESS)
        assert result.supplier_order_id == "AE-FX-2"
        # raw fallback: the supplier amount + no conversion
        assert result.supplier_cost_cents == 900
        order = stack["orders"].find_by_external_id("DS-1")
        assert order.fx_rate == ""  # the EXPOSED gap
        assert order.supplier_order_id == "AE-FX-2"  # placement survived

    def test_without_composer_the_legacy_math_stays(self, stack):
        """Simulation/same-currency paths: no composer, no behavior
        change — the ground moves nothing it did not promise."""
        stack["products"].save(_product("MUG-01"))
        stack["orders"].save(_verified_order())

        def placer(params):
            return {"order_id": "AE-9", "order_amount": "10.00"}

        result = _orchestrator(
            stack, placer,
            product_info=lambda pid, sku_id="": {"available_stock": 5},
        ).fulfill("DS-1", ADDRESS)
        assert result.supplier_cost_cents == 1000
        assert result.landed_cost_cents == 1000


class TestAcquisitionJournal:
    """The on_placed port: the ledger sees the acquisition the MOMENT
    it exists — once per FRESH placement, never on resume."""

    def test_fires_once_with_every_layer(self, stack):
        stack["products"].save(_product("MUG-01"))
        stack["orders"].save(_verified_order())
        calls = []

        def placer(params):
            return {"order_id": "AE-J1", "order_amount": "10.00"}

        def journal(**layers):
            calls.append(layers)

        result = _orchestrator(
            stack, placer,
            product_info=lambda pid, sku_id="": {"available_stock": 5},
            on_placed=journal,
        ).fulfill("DS-1", ADDRESS)
        assert result.supplier_order_id == "AE-J1"
        assert len(calls) == 1
        assert calls[0]["order_id"] == "DS-1"
        assert calls[0]["supplier_order_id"] == "AE-J1"
        assert calls[0]["product_in_market_cents"] == 1000
        assert calls[0]["freight_cents"] == 0

    def test_never_fires_on_resume(self, stack):
        stack["products"].save(_product("MUG-01"))
        # the order was ALREADY placed — the resume path answers
        stack["orders"].save(dataclasses.replace(
            _verified_order(), supplier_order_id="AE-J1",
        ))
        calls = []

        result = _orchestrator(
            stack, lambda p: (_ for _ in ()).throw(AssertionError(
                "re-buy attempted")),
            on_placed=lambda **kw: calls.append(kw),
        ).fulfill("DS-1", ADDRESS)
        assert result.supplier_order_id == "AE-J1"
        assert calls == []  # resume ≠ new acquisition

    def test_journal_failure_never_fails_the_order(self, stack):
        stack["products"].save(_product("MUG-01"))
        stack["orders"].save(_verified_order())

        def placer(params):
            return {"order_id": "AE-J2"}

        def broken_journal(**layers):
            raise RuntimeError("ledger down")

        result = _orchestrator(
            stack, placer,
            product_info=lambda pid, sku_id="": {"available_stock": 5},
            on_placed=broken_journal,
        ).fulfill("DS-1", ADDRESS)
        # the order PLACED — the journal failure is a trace, not a
        # business failure
        assert result.supplier_order_id == "AE-J2"
        assert stack["orders"].find_by_external_id(
            "DS-1").supplier_order_id == "AE-J2"


class TestUsdPaymentTruth:
    """The create API answers no amount — the USD list price at order
    time (product_info) is the honest cost the composer converts."""

    def test_usd_truth_beats_catalog_cost(self, stack):
        from decimal import Decimal as D

        from mape.core.costs import AcquisitionCost

        stack["products"].save(_product("AE-1005001234567890"))
        stack["orders"].save(_verified_order(sku="AE-1005001234567890"))

        def placer(params):
            return {"order_id": "AE-USD-1"}  # NO amount in the answer

        def composer(supplier_cents, freight_cents, import_charges_cents=0):
            return AcquisitionCost(
                product_supplier_cents=supplier_cents,
                supplier_currency="USD",
                freight_cents=freight_cents,
                fx_rate=D("5.00"),
                market_currency="BRL",
            )

        result = _orchestrator(
            stack, placer, cost_composer=composer,
            product_info=lambda pid, sku_id="": {
                "available_stock": 9,
                "unit_cost_supplier_cents": 699,  # US$ 6.99
            },
        ).fulfill("DS-1", ADDRESS)
        # US$ 6.99 × 5.00 = R$ 34.95 — the USD truth converted ONCE
        assert result.supplier_cost_cents == 3495
        assert result.landed_cost_cents == 3495

    def test_catalog_cost_without_product_info_stays_raw(self, stack):
        """No product_info → catalog cost in the books' currency, no
        composer wired — the legacy path never double-converts."""
        stack["products"].save(_product("MUG-01"))
        stack["orders"].save(_verified_order())

        def placer(params):
            return {"order_id": "AE-CAT-1"}

        result = _orchestrator(
            stack, placer,
        ).fulfill("DS-1", ADDRESS)
        assert result.supplier_cost_cents == 1200  # catalog BRL as-is


from mape.runtime.dropship import to_logistics_address


class TestPhoneNormalization:
    """phone_country carries the country prefix; mobile_no is the
    LOCAL 10-11 digits — '+55 61 ...' must not answer VALIDATE_FAIL."""

    def test_international_prefix_strips_to_local(self):
        addr = to_logistics_address({
            "full_name": "Daniel da Silva Nonato",
            "phone": "+55 61 98183-9037",
            "address1": "Rua Lins, Q25 L19 Apto 201",
            "city": "Luziânia", "zip": "72850-630",
            "province": "Goias", "country": "BR",
            "cpf": "031.054.681-88",
        })
        assert addr["phone_country"] == "55"
        assert addr["mobile_no"] == "61981839037"  # 11 LOCAL digits

    def test_local_digits_stay_untouched(self):
        addr = to_logistics_address({
            "full_name": "Fulana Silva", "phone": "(55) 98765-4321",
            "address1": "x", "city": "Pelotas", "zip": "96010",
            "province": "Rio Grande do Sul", "country": "BR",
        })
        # 55 is ALSO a Brazilian DDD (Pelotas) — local length stays
        assert addr["mobile_no"] == "55987654321"
        assert addr["phone_country"] == "55"


class TestPlaceNameFolding:
    """AE's tree keeps names ASCII-folded — 'Luziânia' answered
    VALIDATE_FAIL; 'Luziania' placed the real order (live 2026-10-09)."""

    def test_accented_city_folds_to_the_tree_form(self):
        addr = to_logistics_address({
            "full_name": "Daniel da Silva Nonato",
            "phone": "61981839037", "address1": "Rua Lins, Q25 L19",
            "city": "Luziânia", "zip": "72850-630",
            "province": "Goiás", "country": "BR", "cpf": "031.054.681-88",
        })
        assert addr["city"] == "Luziania"
        assert addr["province"] == "Goias"

    def test_already_folded_names_stay(self):
        addr = to_logistics_address({
            "full_name": "Fulana Silva", "address1": "x",
            "city": "Sao Paulo", "province": "Sao Paulo",
            "country": "BR",
        })
        assert addr["city"] == "Sao Paulo"


class TestAddressFaultsDoNotQuarantine:
    """CPF/phone/city rejections are OUR data — the product is
    innocent (doctrine; learned live: quarantined twice by hand)."""

    def test_delivery_address_family_keeps_product_alive(self, stack):
        stack["products"].save(_product("AE-1005001234567890"))
        stack["orders"].save(_verified_order(sku="AE-1005001234567890"))

        def placer(params):
            raise RuntimeError(
                "AE DS order.create failed: "
                "B_DROPSHIPPER_DELIVERY_ADDRESS_CPF_NOT_MATCH"
            )

        result = _orchestrator(
            stack, placer,
            product_info=lambda pid, sku_id="": {"available_stock": 5},
        ).fulfill("DS-1", ADDRESS)
        assert result.status == "failed"
        product = stack["products"].find_by_sku("AE-1005001234567890")
        assert product.stage != "quarantined"

    def test_real_supplier_faults_still_quarantine(self, stack):
        stack["products"].save(_product("AE-1005001234567890"))
        stack["orders"].save(_verified_order(sku="AE-1005001234567890"))

        def placer(params):
            raise RuntimeError("INVENTORY_HOLD_ERROR: seller locked stock")

        result = _orchestrator(
            stack, placer,
            product_info=lambda pid, sku_id="": {"available_stock": 5},
        ).fulfill("DS-1", ADDRESS)
        assert result.status == "failed"
        product = stack["products"].find_by_sku("AE-1005001234567890")
        assert product.stage == "quarantined"
