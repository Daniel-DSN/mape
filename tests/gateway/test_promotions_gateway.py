"""Promotion gateway calls — the doc's exact envelopes and param shapes.

These are money calls: a mis-encoded `discount` or a dropped
`conflict_products` costs real margin. Every request body is asserted
against the contract read from the local corpus.
"""

import json
from urllib.parse import parse_qs

import httpx
import pytest

from mape.gateway.aliexpress import AliexpressClient, AliexpressToken, AliexpressTokenStore


def _client(payload):
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        return httpx.Response(200, json=payload)

    store = AliexpressTokenStore()
    store.save(AliexpressToken(
        access_token="at", refresh_token="rt", expires_in_seconds=3600,
    ))
    return AliexpressClient(
        "key", "secret", store=store, transport=httpx.MockTransport(handler)
    ), captured


def _body(captured):
    from urllib.parse import urlparse
    return {k: v[0] for k, v in parse_qs(captured[-1].content.decode()).items()}


def _path(captured):
    """The GOP URL is {BASE}/rest{method} — no separator after /rest."""
    from urllib.parse import urlparse
    return urlparse(str(captured[-1].url)).path


def test_list_promotions_sends_the_required_type():
    """Doc: promotion_type is REQUIRED inside promotion_query_dto."""
    client, cap = _client({"data_list": [], "total_count": 0})
    client.list_promotions("ProductDiscount", page_no=2, page_size=20)
    dto = json.loads(_body(cap)["promotion_query_dto"])
    assert dto == {"promotion_type": "ProductDiscount",
                   "current_page": "2", "page_size": "20"}
    assert _path(cap).endswith("/restaliexpress.marketing.storepromotions.list")


def test_optional_filters_are_absent_until_asked_for():
    """An empty status would filter by nothing, but sending it as "" can
    be read as a filter value."""
    client, cap = _client({"data_list": []})
    client.list_promotions("FreeShipping")
    dto = json.loads(_body(cap)["promotion_query_dto"])
    assert "status" not in dto and "promotion_name" not in dto
    client.list_promotions("FreeShipping", status="Ongoing", promotion_name="x")
    dto = json.loads(_body(cap)["promotion_query_dto"])
    assert dto["status"] == "Ongoing"
    assert dto["promotion_name"] == "x"


def test_product_promotions_is_the_cheap_read():
    """The reprice path calls this per product — the payload must stay
    one scalar, not a wrapper object."""
    client, cap = _client({"promotion_list": []})
    client.product_promotions(12345)
    assert _body(cap)["product_id"] == "12345"
    assert _path(cap).endswith(
        "/restaliexpress.marketing.storepromotions.querybyproduct"
    )


def test_promotion_products_requires_its_three_fields():
    client, cap = _client({"product_list": []})
    client.promotion_products(777, page_no=1, page_size=50)
    dto = json.loads(_body(cap)["promotion_product_query_dto"])
    assert dto == {"promotion_id": "777", "page_no": "1", "page_size": "50"}


def test_create_promotion_sends_the_four_required_fields():
    """Doc: promotion_name, start, end and has_promo are all REQ."""
    client, cap = _client({"target": 112233})
    client.create_promotion("Outono", "2026-10-01 00:00:00",
                            "2026-10-31 23:59:59")
    dto = json.loads(_body(cap)["param_limited_disc_input_dto"])
    assert dto == {
        "promotion_name": "Outono",
        "promotion_start_time": "2026-10-01 00:00:00",
        "promotion_end_time": "2026-10-31 23:59:59",
        "has_promo": False,
    }
    assert _path(cap).endswith(
        "/restaliexpress.marketing.limitdiscountpromotion.create"
    )


def test_add_promotion_products_encodes_the_object_list_as_json():
    """The doc types product_objects as Object[]; the wire format is a
    JSON string inside the form field (same as the other object params)."""
    client, cap = _client({"is_success": True, "target": {}})
    objects = [{"product_id": 111,
                "product_discount_list": [{"discount": 90, "terminal": "ALL"}]}]
    client.add_promotion_products(777, objects, store_club_discount_rate=90)
    dto = json.loads(_body(cap)["limited_disc_product_input_dto"])
    assert dto["promotion_id"] == "777"
    assert json.loads(dto["product_objects"]) == objects
    assert dto["store_club_discount_rate"] == "90"


def test_fans_discount_is_omitted_rather_than_blanked():
    """Sending an empty store_club_discount_rate could reset a live fans'
    discount. Omitted means untouched."""
    client, cap = _client({"is_success": True, "target": {}})
    client.add_promotion_products(777, [{"product_id": 1}])
    dto = json.loads(_body(cap)["limited_disc_product_input_dto"])
    assert "store_club_discount_rate" not in dto


def test_edit_promotion_products_sends_the_required_fans_rate():
    """Doc: on edit, store_club_discount_rate is REQUIRED (it only writes
    when it differs from the existing one)."""
    client, cap = _client({"is_success": True, "target": {}})
    client.edit_promotion_products(777, [{"product_id": 1}], 85)
    dto = json.loads(_body(cap)["param_limited_disc_product_input_dto"])
    assert dto["promotion_id"] == "777"
    assert dto["store_club_discount_rate"] == "85"
    assert dto["product_objects"] == [{"product_id": 1}]


def test_coupon_activities_filters_by_status():
    client, cap = _client({"result": {"activity_list": []}})
    client.coupon_activities(status="releasing")
    dto = json.loads(_body(cap)["param_seller_coupon_activity_api_query"])
    assert dto["status"] == "releasing"
    assert _path(cap).endswith("/restaliexpress.marketing.redefining.getactlist")


def test_the_conflict_field_is_reachable_from_the_raw_answer():
    """The gateway must NOT swallow conflict_products: it is the field
    that says a product stayed out of the promotion while the call
    reported success."""
    client, cap = _client({
        "is_success": True, "target": {"conflict_products": "12345"},
    })
    raw = client.add_promotion_products(777, [{"product_id": 12345}])
    assert raw["target"]["conflict_products"] == "12345"


def test_sku_exclusion_by_quantity_zero_survives_the_wire():
    """quantity 0 means "this SKU does not join" (shared inventory)."""
    client, cap = _client({"is_success": True, "target": {}})
    objects = [{"product_id": 1,
                "sku_inventory_list": [{"sku_attr": "14:29", "quantity": 0}]}]
    client.add_promotion_products(777, objects)
    sent = json.loads(
        json.loads(_body(cap)["limited_disc_product_input_dto"])["product_objects"]
    )
    assert sent[0]["sku_inventory_list"][0]["quantity"] == 0