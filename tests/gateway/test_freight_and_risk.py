"""The 2026 freight APIs and the seller-side risk calls — wire format.

These are the newest APIs in the corpus (2026-03-06), so their inner
schema is the least battle-tested: the md5hash must survive a round
trip verbatim, `sku_list` must stay a JSON list, and the risk calls
must not smuggle an empty string where the doc wants a value.
"""

import json
from urllib.parse import parse_qs, urlparse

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
        access_token="at", refresh_token="rt", expires_in_seconds=3600))
    return AliexpressClient(
        "key", "secret", store=store, transport=httpx.MockTransport(handler)
    ), captured


def _body(captured):
    return {k: v[0] for k, v in parse_qs(captured[-1].content.decode()).items()}


def _path(captured):
    return urlparse(str(captured[-1].url)).path


# ── the diagnosis→finish round trip ────────────────────────────────────

def test_the_md5hash_survives_a_round_trip_verbatim():
    """The doc: 原封不动 — the hash the detail returned, unchanged. A
    reformatted hash means adopting a diagnosis for a state that no
    longer exists."""
    client, cap = _client({"result": {"success": True}})
    client.finish_price_task(
        "100500", "T1", "HASH-abc-123", "PT1",
        sku_list=[{"sku_id": "s1", "postage_id": "999"}], currency="USD")
    assert _body(cap)["md5hash"] == "HASH-abc-123"
    assert _body(cap)["task_id"] == "T1"
    assert _body(cap)["product_price_diagnosis_task_id"] == "PT1"
    assert _body(cap)["item_id"] == "100500"


def test_finish_requires_the_five_mandatory_fields():
    client, cap = _client({"result": {"success": True}})
    client.finish_price_task("100500", "T1", "H", "PT1", sku_list=[])
    body = _body(cap)
    for field in ("item_id", "task_id", "product_price_diagnosis_task_id",
                  "md5hash", "currency"):
        assert field in body, field


def test_the_sku_list_stays_a_json_list():
    """`sku_list` is typed Object[]; the wire carries it as a JSON
    string, like every other object param in this gateway."""
    client, cap = _client({"result": {"success": True}})
    skus = [{"sku_id": "s1", "postage_id": "999", "global_price": "12.50"}]
    client.freight_price_detail("100500", skus, cat_id_list=[500000],
                                postage_id="999", currency="USD")
    sent = json.loads(_body(cap)["sku_list"])
    assert sent == skus
    assert _body(cap)["item_id"] == "100500"


def test_the_seller_freight_suggestion_can_be_written_back():
    client, cap = _client({"result": {"sku_freight_mapping_list": []}})
    skus = [{"sku_id": "s1", "suggest_country_list": [
        {"country": "BR", "freight": "15.00"}]}]
    client.save_freight_price("100500", skus, currency="BRL",
                              postage_id="777")
    body = _body(cap)
    assert json.loads(body["sku_list"]) == skus
    assert body["postage_id"] == "777"
    assert _path(cap).endswith("/restaliexpress.product.freight.price.save")


def test_the_task_queue_can_be_asked_without_a_type():
    """Asking with no task_type lists everything — that is how the
    vocabulary is discovered."""
    client, cap = _client({"result": {"product_task": [], "total": 0}})
    client.product_tasks(page_no=2)
    body = _body(cap)
    assert body["page_no"] == "2"
    assert "task_type" not in body
    assert _path(cap).endswith("/restaliexpress.product.task.product.list")


def test_recommendation_keeps_the_docs_fixed_flag():
    """compressFlag is '写死传true' — always true, and always sent."""
    client, cap = _client({"data": {}, "success": True})
    client.recommend_freight_template("BASE64PAYLOAD")
    body = _body(cap)
    assert body["compressFlag"] == "true"
    assert body["compressedData"] == "BASE64PAYLOAD"


def test_calculate_freight_sends_every_required_dimension():
    """The doc marks weight/height/width/length/count/template REQ — a
    call without the package is a call the doc will refuse."""
    client, cap = _client({"result": {"result_success": True}})
    client.calculate_freight(
        country="BR", weight="0.5", height=10, width=10, length=10,
        count=1, freight_template_id=777)
    body = _body(cap)
    for field in ("country", "weight", "height", "width", "length",
                  "count", "freight_template_id", "is_custom_pack_weight"):
        assert field in body, field
    assert body["is_custom_pack_weight"] == "N"


# ── the risk calls ─────────────────────────────────────────────────────

def test_order_base_info_sends_the_id_inside_param1():
    client, cap = _client({"result": {"order": {"fund_status": "PAY_SUCCESS"}}})
    client.order_base_info(123)
    assert json.loads(_body(cap)["param1"]) == {"order_id": "123"}
    assert _path(cap).endswith("/restaliexpress.trade.redefining.findorderbaseinfo")


def test_order_list_respects_the_documented_page_size_ceiling():
    client, cap = _client({"result": {"order_list": []}})
    client.order_list(page=1, page_size=50, order_status="WAIT_SELLER_SEND_GOODS")
    query = json.loads(_body(cap)["param1"])
    assert query["page_size"] == "50"
    assert query["order_status"] == "WAIT_SELLER_SEND_GOODS"


def test_a_refusal_cannot_be_sent_without_a_reason():
    """The doc makes `memo` REQ — it is what the buyer reads. A refusal
    with no reason is a refusal the buyer cannot answer, so the gateway
    refuses to build one."""
    client, _ = _client({"result": {"success": True}})
    with pytest.raises(ValueError) as raised:
        client.refuse_order_cancel(123, "buyer", "")
    assert "memo" in str(raised.value)


def test_a_refusal_carries_its_memo_and_buyer():
    client, cap = _client({"result": {"success": True, "target": True}})
    client.refuse_order_cancel(123, "buyer_login", "já despachado")
    request = json.loads(_body(cap)["param_order_cancel_request"])
    assert request["memo"] == "já despachado"
    assert request["order_id"] == "123"
    assert request["buyer_login_id"] == "buyer_login"


def test_accepting_a_cancellation_needs_no_reason():
    client, cap = _client({"result": {"success": True, "target": True}})
    client.accept_order_cancel(123, "buyer_login")
    request = json.loads(_body(cap)["param_order_cancel_request"])
    assert "memo" not in request
    assert _path(cap).endswith("/restaliexpress.trade.seller.order.acceptcancel")