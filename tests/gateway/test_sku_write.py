"""SKU price/stock writes — the unit APIs that keep the refusal.

The batch endpoint (`solution.batch.product.*.update`) answers a
boolean and discards WHY a write was refused. That is why a price below
the goods value, an audit lock, or a suspended account could sit behind
a green result for months. These tests pin the unit-level contract from
the documentation, above all the rule that a refusal is never a success.
"""

import json

import httpx
import pytest

from mape.gateway.aliexpress import (
    AliexpressApiError, AliexpressClient, AliexpressToken,
    AliexpressTokenStore, SkuWriteOutcome, _money,
)


def _client_with_token():
    """A signed client with a live token (the same pattern the other
    gateway tests use — `_send` demands one before any call)."""
    store = AliexpressTokenStore()
    store.save(AliexpressToken(
        access_token="at", refresh_token="rt",
        expires_in_seconds=3600, refresh_expires_in_seconds=86400,
    ))
    return store


def _client(payload, *, raise_error=None):
    """Builds the client around a mock transport that records the call
    and replays the doc's exact envelope."""
    captured: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(request)
        if raise_error is not None:
            try:
                status = int(raise_error.code)
            except (TypeError, ValueError):
                status = 500
            # The GOP error envelope (doc 1366): code/type/message/
            # request_id at the ROOT — request_id is what support asks for.
            return httpx.Response(status, json={
                "code": str(raise_error.code or status),
                "type": raise_error.category,
                "message": str(raise_error),
                "request_id": raise_error.request_id,
            })
        return httpx.Response(200, json=payload)

    client = AliexpressClient(
        "key", "secret", store=_client_with_token(),
        transport=httpx.MockTransport(handler),
    )
    return client, captured


def _body(captured):
    """API params ride the POST BODY; system params ride the query.

    Reads the LAST request: a test that reuses one client to check two
    prices must see the second call, not the first.
    """
    from urllib.parse import parse_qs

    last = captured[-1]
    return {k: v[0] for k, v in parse_qs(last.content.decode()).items()}


# ── the happy path, in the doc's envelope ───────────────────────────────

def test_unit_price_edit_reports_applied():
    """Doc: result.success true + modify_count 1."""
    client, transport = _client({"result": {
        "success": True, "modify_count": 1, "product_id": 100500,
        "error_code": "", "error_message": "",
    }})
    outcome = client.edit_sku_price(100500, "12000023999200390", "19.99")
    assert outcome.applied is True
    assert outcome.kind == "APPLIED"
    assert outcome.modify_count == 1


def test_price_travels_with_two_decimals():
    """The doc: "2位小数如果是整数请补0比如2.00" — an integer is refused."""
    client, transport = _client({"result": {"success": True, "modify_count": 1}})
    client.edit_sku_price(100500, "sku-1", 20)
    assert _body(transport)["sku_price"] == "20.00"

    client.edit_sku_price(100500, "sku-1", "19.5")
    assert _body(transport)["sku_price"] == "19.50"

    client.edit_sku_price(100500, "sku-1", 19.994)
    assert _body(transport)["sku_price"] == "19.99"  # rounded, never truncated


def test_promotional_price_is_a_separate_field():
    """sku_price vs sale_price: the batch carries ONE value, so a
    promotion could not be expressed at all."""
    client, transport = _client({"result": {"success": True, "modify_count": 1}})
    client.edit_sku_price(100500, "sku-1", "25.00", sale_price="19.90")
    body = _body(transport)
    assert body["sku_price"] == "25.00"
    assert body["sale_price"] == "19.90"


def test_promotional_price_is_omitted_when_not_given():
    """Sending an empty sale_price would CLEAR a running promotion."""
    client, transport = _client({"result": {"success": True, "modify_count": 1}})
    client.edit_sku_price(100500, "sku-1", "25.00")
    assert "sale_price" not in _body(transport)


def test_many_sku_prices_in_one_call():
    """offer.product.skuprices.edit — {sku_id: price}."""
    client, transport = _client({"result": {"success": True, "modify_count": 3}})
    outcome = client.edit_sku_prices(100500, {"a": "9.99", "b": 15, "c": "20.00"})
    assert outcome.applied
    sent = json.loads(_body(transport)["sku_id_price_map"])
    assert sent == {"a": "9.99", "b": "15.00", "c": "20.00"}


def test_stock_edit_is_an_int_not_a_string_price():
    client, transport = _client({"result": {"success": True, "modify_count": 1}})
    client.edit_sku_stock(100500, "sku-1", 42)
    assert _body(transport)["ipm_sku_stock"] == "42"

    client.edit_sku_stocks(100500, {"sku-1": 0, "sku-2": 7})
    sent = json.loads(_body(transport)["sku_stocks"])
    assert sent == {"sku-1": 0, "sku-2": 7}


# ── the heart of it: a refusal is NOT a success ──────────────────────────

@pytest.mark.parametrize("code,expected_kind,fragment", [
    ("13080013", "PRICE", "varejo"),
    ("13080044", "PRICE", "50%"),
    ("1307001032", "PERMISSION", "envio"),
    ("13656018", "PERMISSION", "SUSPENSA"),
])
def test_documented_refusal_codes_are_named(code, expected_kind, fragment):
    """Each documented code becomes a KIND, not a bare False."""
    client, _ = _client({"result": {
        "success": False, "modify_count": 0,
        "error_code": code, "error_message": "",
    }})
    outcome = client.edit_sku_price(100500, "sku-1", "1.00")
    assert outcome.applied is False
    assert outcome.kind == expected_kind
    assert fragment in outcome.reason


def test_price_below_goods_value_is_a_margin_problem():
    """The refusal the batch hides most often, and the one that is
    BUSINESS information rather than a bug: our ask was under water."""
    client, _ = _client({"result": {
        "success": False, "modify_count": 0,
        "error_code": "", "error_message": "ISP ERROR:SKU零售价低于货值",
    }})
    outcome = client.edit_sku_price(100500, "sku-1", "1.00")
    assert outcome.applied is False
    assert outcome.is_business_problem
    assert "valor de custo" in outcome.reason


def test_price_locked_under_audit_is_also_a_price_problem():
    client, _ = _client({"result": {
        "success": False, "modify_count": 0, "error_code": "",
        "error_message": "商品处于审核中/锁价",
    }})
    outcome = client.edit_sku_price(100500, "sku-1", "1.00")
    assert outcome.kind == "PRICE"
    assert "auditoria" in outcome.reason


def test_suspended_rights_are_an_operational_alarm():
    client, _ = _client({"result": {
        "success": False, "modify_count": 0, "error_code": "13656018",
        "error_message": "",
    }})
    outcome = client.edit_sku_price(100500, "sku-1", "1.00")
    assert outcome.kind == "PERMISSION"
    assert outcome.is_business_problem is False


def test_stale_logistics_attributes_ask_for_a_refresh():
    """isv.13CHK_SKU_LOGISTIC_ATTR_EMPTY: our view is old. Retryable —
    unlike a price refusal, retrying the same ask is pointless."""
    client, _ = _client({"result": {
        "success": False, "modify_count": 0, "error_code": "",
        "error_message": "isv.13CHK_SKU_LOGISTIC_ATTR_EMPTY",
    }})
    outcome = client.edit_sku_stocks(100500, {"sku-1": 1})
    assert outcome.kind == "STALE"
    assert outcome.retryable is True


def test_a_price_refusal_is_not_retryable():
    """Retrying an under-water price would hammer the platform for a
    result that cannot change."""
    client, _ = _client({"result": {
        "success": False, "modify_count": 0,
        "error_code": "13080013", "error_message": "",
    }})
    assert client.edit_sku_price(100500, "sku-1", "1.00").retryable is False


def test_a_raised_error_is_also_an_outcome_not_a_crash():
    """The write layer must not explode on refusal: the caller needs
    the verdict, and the request_id for support."""
    client, _ = _client(None, raise_error=AliexpressApiError(
        "NoPermission: no permission", code="403", category="ISV",
        request_id="req-42",
    ))
    outcome = client.edit_sku_price(100500, "sku-1", "1.00")
    assert outcome.applied is False
    assert outcome.kind == "PERMISSION"
    assert outcome.request_id == "req-42"


def test_a_platform_fault_is_unavailable_not_refused():
    """SYSTEM/ISP happens BEFORE any authorization decision — calling
    it a PRICE problem would blame our margin for a hiccup."""
    client, _ = _client(None, raise_error=AliexpressApiError(
        "system error", code="500", category="SYSTEM",
    ))
    outcome = client.edit_sku_price(100500, "sku-1", "1.00")
    assert outcome.kind == "UNAVAILABLE"
    assert outcome.retryable is True
    assert outcome.is_business_problem is False


def test_root_level_envelope_is_also_read():
    """Builds differ: some answer at the root instead of under result."""
    client, _ = _client({"success": True, "modify_count": 1, "product_id": 9})
    assert client.edit_sku_price(9, "sku-1", "5.00").applied is True


def test_count_alone_proves_the_write():
    """modify_count is the doc's other signal when success is absent."""
    client, _ = _client({"result": {"modify_count": 1}})
    assert client.edit_sku_price(9, "sku-1", "5.00").applied is True
    client, _ = _client({"result": {"modify_count": 0}})
    assert client.edit_sku_price(9, "sku-1", "5.00").applied is False


# ── the unit helper ─────────────────────────────────────────────────────

@pytest.mark.parametrize("value,expected", [
    (20, "20.00"), (20.5, "20.50"), ("19.994", "19.99"), ("19.999", "20.00"),
    (0, "0.00"), ("", "0.00"), (None, "0.00"), ("abc", "0.00"),
])
def test_money_always_two_decimals(value, expected):
    assert _money(value) == expected


def test_outcome_is_immutable_evidence():
    """It records a financial decision; mutating it afterwards would
    rewrite what the platform actually said."""
    with pytest.raises(Exception):
        SkuWriteOutcome(applied=True).applied = False