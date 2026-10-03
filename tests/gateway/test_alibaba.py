"""Alibaba gateway + translator + supplier tests — zero network."""

import httpx
import pytest

from mape.core.money import to_cents
from mape.gateway.alibaba import (
    AlibabaClient, AlibabaToken, AlibabaTokenStore, AliExpressWebhookVerifier,
)
from mape.supplier.alibaba_supplier import AlibabaSupplier
from mape.translator.alibaba import AlibabaTranslator, AlibabaProduct


APP_KEY = "test-app-key-12345"
APP_SECRET = "test-app-secret-67890"

AUTH_RESPONSE = {
    "access_token": "ae-token-abc123",
    "refresh_token": "ae-refresh-def456",
    "country": "sg",
    "account_id": "7063844",
    "code": "0",
    "user_info": {"country": "GLOBAL", "loginId": "test", "seller_id": "1001"},
    "expires_in": "10",
    "refresh_expires_in": "60",
}

PRODUCT_LIST_RESPONSE = {
    # The REAL GOP text.search shape (captured live from the API)
    "code": "0",
    "data": {
        "pageIndex": 1,
        "pageSize": 20,
        "totalCount": 2,
        "products": [
            {
                "itemId": 123456,
                "title": "Gaming Chair Ergonomic Reclining",
                "targetSalePrice": "45.90",
                "targetOriginalPriceCurrency": "BRL",
                "salePriceFormat": "R$45,90",
                "itemMainPic": "https://ae.com/img1.jpg",
                "orders": "1,000+",
                "evaluateRate": "96.2%",
                "score": "4.8",
            },
            {
                "itemId": 789012,
                "title": "Gaming Chair RGB LED",
                "targetSalePrice": "62.00",
                "targetOriginalPriceCurrency": "BRL",
                "salePriceFormat": "R$62,00",
                "itemMainPic": "https://ae.com/img2.jpg",
                "orders": "500+",
                "evaluateRate": "94.1%",
                "score": "4.6",
            },
        ],
    },
}


def _client(transport_handler) -> AlibabaClient:
    return AlibabaClient(
        app_key=APP_KEY,
        app_secret=APP_SECRET,
        transport=httpx.MockTransport(transport_handler),
    )


def _full_handler(request: httpx.Request) -> httpx.Response:
    """Handles ALL requests: auth, refresh, and product search.

    GOP protocol: the method rides the URL (/rest/auth/token/create);
    the API params ride the POST body.
    """
    url = str(request.url)
    if "auth/token/create" in url:
        return httpx.Response(200, json=AUTH_RESPONSE)
    if "auth/token/refresh" in url:
        return httpx.Response(200, json={
            "access_token": "new-refreshed-token",
            "refresh_token": "ae-refresh-def456",
            "expires_in": "10",
        })
    return httpx.Response(200, json=PRODUCT_LIST_RESPONSE)


def _authed_client() -> AlibabaClient:
    """A client with a valid token already stored."""
    client = _client(_full_handler)
    client.create_token("test-code")
    return client


# ---------------------------------------------------------------------------
# Gateway: signing
# ---------------------------------------------------------------------------


def test_signing_is_correct_hmac_sha256():
    store = AlibabaTokenStore()
    client = AlibabaClient(
        app_key=APP_KEY, app_secret=APP_SECRET, store=store,
        transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})),
    )
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["body"] = request.content.decode()
        return httpx.Response(200, json=AUTH_RESPONSE)

    client = AlibabaClient(
        app_key=APP_KEY, app_secret=APP_SECRET, store=store,
        transport=httpx.MockTransport(handler),
    )
    client.create_token("the-code")

    # GOP shape: method in the URL, signed params merged in the sign
    assert "/rest/auth/token/create" in captured["url"]
    assert "sign_method=sha256" in captured["url"]
    assert "app_key=" + APP_KEY in captured["url"]
    # The api params ride the body (the code, no uuid by default)
    assert "code=the-code" in captured["body"]
    assert "uuid" not in captured["body"]

    # The signature: HMAC-SHA256 (uppercase hex) over method + sorted params
    import hashlib
    import hmac as hmac_mod
    from urllib.parse import parse_qs, urlparse

    query = parse_qs(urlparse(captured["url"]).query)
    sign = query["sign"][0]
    params = {k: v[0] for k, v in query.items() if k != "sign"}
    params["code"] = "the-code"  # body params join the sign
    plain = "/auth/token/create" + "".join(
        f"{k}{v}" for k, v in sorted(params.items()) if v != ""
    )
    expected = hmac_mod.new(
        APP_SECRET.encode(), plain.encode(), hashlib.sha256
    ).hexdigest().upper()
    assert sign == expected


# ---------------------------------------------------------------------------
# Gateway: auth
# ---------------------------------------------------------------------------


def test_create_token_stores_and_returns():
    client = _client(_full_handler)
    token = client.create_token("test-auth-code")
    assert token.access_token == "ae-token-abc123"
    assert token.seller_id == "1001"
    assert token.expires_in_seconds == 10
    assert client.token_status()["connected"] is True


def test_auto_refresh_before_expiry():
    """When the token is near expiry, the client refreshes before the API call."""
    call_count = [0]

    def handler(request: httpx.Request) -> httpx.Response:
        call_count[0] += 1
        return _full_handler(request)

    client = _client(handler)
    client.create_token("test-code")
    initial_calls = call_count[0]

    # Simulate time passing: token is now near expiry.
    # The token was stored at time.monotonic() with obtained_at.
    # We fast-forward the clock by 9 seconds (10s TTL, 2s margin).
    original_clock = client._clock
    client._clock = lambda: original_clock() + 9

    # Next API call should trigger a refresh first.
    client.search_products("gaming chair")

    # auth (1) + refresh (1) + search (1) = 3 calls
    assert call_count[0] == initial_calls + 2  # refresh + search
    token = client._store.load()
    assert token.access_token == "new-refreshed-token"


# ---------------------------------------------------------------------------
# Translator: parsing
# ---------------------------------------------------------------------------


def test_translator_search_by_keyword():
    client = _authed_client()
    translator = AlibabaTranslator(client)
    products = translator.search_by_keyword("gaming chair")

    assert len(products) == 2
    p = products[0]
    assert isinstance(p, AlibabaProduct)
    assert p.product_id == "123456"
    assert p.title == "Gaming Chair Ergonomic Reclining"
    assert p.cost_cents == to_cents(45.90)
    assert p.stock is None  # dropship: the supplier ships, stock unknown


# The REAL payload captured from aliexpress.ds.text.search (2026-10):
# salePrice is CNY, targetSalePrice is the BRL cost we actually pay.
LIVE_SEARCH_RESPONSE = {
    "code": 0,
    "data": {
        "pageIndex": 1, "pageSize": 2, "totalCount": 2518,
        "products": [{
            "itemId": 1005005209533452,
            "title": "Water Beak Pouring Kettle Tool",
            "salePrice": "13.68",
            "salePriceCurrency": "CNY",
            "originalPrice": "36.98",
            "originalPriceCurrency": "CNY",
            "targetSalePrice": "11.48",
            "targetOriginalPriceCurrency": "BRL",
            "salePriceFormat": "R$11,48",
            "itemMainPic": "https://ae-pic-a1.aliexpress-media.com/kf/x.jpg",
            "orders": "5,000+",
            "score": "4.9",
            "evaluateRate": "97.1",
            "type": "search",
            "cateId": "15,125,100001813",
        }],
    },
}


def test_image_urls_string_is_not_sliced_into_chars():
    """Doc types image_urls as String("url;url") — [:6] would cut 6 chars."""
    from mape.translator.alibaba import image_tuple

    one = "https://ae01.aliexpress.com/very-long-image-name.jpg"
    assert image_tuple(one) == (one,)
    many = f"{one};https://b/2.jpg;https://c/3.jpg"
    assert image_tuple(many) == (one, "https://b/2.jpg", "https://c/3.jpg")
    assert image_tuple(["https://a/1.jpg", "https://b/2.jpg"]) == (
        "https://a/1.jpg", "https://b/2.jpg")
    assert image_tuple("") == ()


def test_live_text_search_payload_is_parsed():
    """Regression against the real API answer (not the doc's example)."""
    def handler(request):
        if "auth/token/create" in str(request.url):
            return httpx.Response(200, json=AUTH_RESPONSE)
        return httpx.Response(200, json=LIVE_SEARCH_RESPONSE)

    client = _client(handler)
    client.create_token("code")
    products = AlibabaTranslator(client).search_by_keyword("caneca")

    assert len(products) == 1
    p = products[0]
    assert p.product_id == "1005005209533452"
    assert p.cost_cents == 1148            # targetSalePrice = R$11,48
    assert p.currency == "BRL"             # NOT the CNY salePriceCurrency
    assert p.orders_count == 5000           # "5,000+" → 5000
    assert p.rating == 4.9
    assert p.images and p.images[0].startswith("https://")


def test_translator_handles_empty_response():
    # A valid token, but an empty product list: no crash, no products.
    token_body = {
        "access_token": "at", "refresh_token": "rt",
        "account_id": "1", "expires_in": "3600",
    }
    empty_client = _client(
        lambda r: httpx.Response(200, json=token_body)
    )
    empty_client.create_token("code")
    empty_translator = AlibabaTranslator(empty_client)
    products = empty_translator.search_by_keyword("nonexistent")
    assert products == []


# ---------------------------------------------------------------------------
# Supplier: SupplierCatalogPort
# ---------------------------------------------------------------------------


def test_supplier_search_and_cost():
    client = _authed_client()
    translator = AlibabaTranslator(client)
    supplier = AlibabaSupplier(translator)

    entries = supplier.search_by_keyword("gaming chair")
    assert len(entries) == 2
    assert entries[0].sku == "123456"
    assert entries[0].cost_cents == to_cents(45.90)
    assert supplier.unit_cost_cents("123456") == to_cents(45.90)
    # Dropship: stock is unknown — None means the stock law does not apply
    assert supplier.available_units("123456") is None
    assert supplier.unit_cost_cents("NONEXISTENT") == 0
    assert supplier.available_units("NONEXISTENT") is None


def test_supplier_caches_search():
    call_count = [0]

    def handler(request: httpx.Request) -> httpx.Response:
        call_count[0] += 1
        return _full_handler(request)

    client = _client(handler)
    client.create_token("test-code")
    translator = AlibabaTranslator(client)
    supplier = AlibabaSupplier(translator)

    # First search: hits the API (1 auth call + 1 search call)
    initial = call_count[0]
    supplier.search_by_keyword("gaming chair")
    assert call_count[0] == initial + 1

    # Same keyword again: served from cache (no new API call)
    supplier.search_by_keyword("gaming chair")
    assert call_count[0] == initial + 1  # no change

    # Different keyword: hits the API
    supplier.search_by_keyword("caneca")
    assert call_count[0] == initial + 2


def test_supplier_interchangeable_with_csv():
    """Both suppliers implement the same interface (SupplierCatalogPort)."""
    from mape.supplier import AlibabaSupplier

    client = _authed_client()
    translator = AlibabaTranslator(client)
    alibaba = AlibabaSupplier(translator)

    assert hasattr(alibaba, "unit_cost_cents")
    assert hasattr(alibaba, "available_units")
    assert hasattr(alibaba, "search_by_keyword")


class TestTokenGuards:
    """The protocol answers HTTP 200 even when the code is bad."""

    def _client(self, transport):
        return AlibabaClient("key", "secret", transport=transport)

    def test_empty_token_body_raises(self):
        import httpx

        client = self._client(httpx.MockTransport(
            lambda request: httpx.Response(200, json={})
        ))
        with pytest.raises(PermissionError):
            client.create_token("bad-code")

    def test_string_expires_in_parsed(self):
        """The real API returns strings: '10' (test) — we parse ints."""
        import httpx

        body = {
            "access_token": "at", "refresh_token": "rt",
            "account_id": "7063844",
            "user_info": {"seller_id": "1001", "loginId": "aliqatest11"},
            "expires_in": "10", "refresh_expires_in": "60",
        }
        client = self._client(httpx.MockTransport(
            lambda request: httpx.Response(200, json=body)
        ))
        token = client.create_token("good-code")
        assert token.expires_in_seconds == 10
        assert token.refresh_expires_in_seconds == 60
        assert token.seller_id == "1001"
        assert token.account_id == "7063844"


class TestPopularityParsing:
    """The market's vote: orders + rating from the live search."""

    def test_orders_thousands_plus_parsed(self):
        translator = AlibabaTranslator(_authed_client())
        products = translator.search_by_keyword("gaming chair")
        # The GOP mock carries "orders": "1,000+" → 1000 (live-proven)
        assert products[0].orders_count == 1000
        assert products[0].rating == 4.8

    def test_orders_string_parsed(self):
        from mape.translator.alibaba import AlibabaTranslator as T
        # Direct parse: "3,000+" → 3000, score "4.9" → 4.9
        tr = T(_authed_client())
        product = tr._parse_one(
            {"itemId": 1, "title": "X", "targetSalePrice": "10.00",
             "orders": "3,000+", "score": "4.9"},
            ("kw",),
        )
        assert product.orders_count == 3000
        assert product.rating == 4.9

    def test_product_get_full_details(self):
        """The FULL detail: stock per SKU, dims, delivery days."""

        def handler(request: httpx.Request) -> httpx.Response:
            url = str(request.url)
            if "auth/token/create" in url:
                return httpx.Response(200, json=AUTH_RESPONSE)
            return httpx.Response(200, json=PRODUCT_GET_RESPONSE)

        client = _client(handler)
        client.create_token("code")  # the session must exist first
        translator = AlibabaTranslator(client)
        product = translator.get_product_details("100")
        assert product.cost_cents == 2224  # cheapest SKU: 22.24
        assert product.stock == 1          # the WEAKEST SKU stock
        assert product.dimensions == "20x15x10,100"
        assert product.shipping_days_min == 5
        assert product.shipping_days_max == 5


PRODUCT_GET_RESPONSE = {
    "result": {
        "ae_item_sku_info_dtos": [
            {"offer_sale_price": "25.99", "sku_available_stock": 5,
             "currency_code": "BRL"},
            {"offer_sale_price": "22.24", "sku_available_stock": 1,
             "currency_code": "BRL"},
        ],
        "package_info_dto": {"package_length": 20, "package_width": 15,
                            "package_height": 10, "gross_weight": "0.100"},
        "logistics_info_dto": {"delivery_time": 5, "ship_to_country": "BR"},
        "product_id_converter_result": {"main_product_id": 1005004600528047},
        "ae_item_base_info_dto": {"subject": "Smart Watch X"},
        "ae_multimedia_info_dto": {"image_urls": ["https://a/1.jpg"]},
    }
}


class TestBuildDsOrder:
    """The PROVEN DTO — field names validated against the live API."""

    def test_full_br_order(self):
        client = _client(lambda r: httpx.Response(200, json=AUTH_RESPONSE))
        dto = client.build_ds_order(
            out_order_id="MAPE-001",
            product_id=1005010588781328,
            sku_attr="14:1052",
            quantity=1,
            customer_name="Daniel da Silva Nonato",
            country="BR",
            province="Minas Gerais",
            city="Belo Horizonte",
            address="Av. Afonso Pena 100",
            zip_code="30130-000",
            mobile_no="31999999999",
            phone_country="55",
            cpf="03105468188",
            order_memo="SEM INVOICE — brand MAPE",
        )
        # Structure (the API's exact field names — never rename these)
        assert dto["out_order_id"] == "MAPE-001"
        addr = dto["logistics_address"]
        assert addr["mobile_no"] == "31999999999"  # NOT phone
        assert addr["province"] == "Minas Gerais"  # full name
        assert addr["cpf"] == "03105468188"
        items = dto["product_items"]
        assert items[0]["product_id"] == 1005010588781328
        assert items[0]["order_memo"] == "SEM INVOICE — brand MAPE"
        # Doc: the DTO is ONLY out_order_id / logistics_address /
        # product_items — `payment` lives in ds_extend_request.
        assert set(dto) == {"out_order_id", "logistics_address", "product_items"}
        assert "payment" not in dto

    def test_payment_rides_ds_extend_request(self):
        """currency is sent as the SEPARATE ds_extend_request param."""
        captured = {}

        def capture(request):
            captured.update(
                {k: v for k, v in request.url.params.items()}
            )
            from urllib.parse import parse_qs
            captured["body"] = {
                k: v[0] for k, v in parse_qs(request.content.decode()).items()
            }
            return httpx.Response(200, json={"code": "0", "result": {"is_success": True}})

        store = AlibabaTokenStore()
        store.save(AlibabaToken(
            access_token="tok", refresh_token="ref", expires_in_seconds=3600,
        ))
        client = AlibabaClient(
            app_key=APP_KEY, app_secret=APP_SECRET, store=store,
            transport=httpx.MockTransport(capture),
        )
        client.place_order({"out_order_id": "P-1"}, currency="BRL")

        import json
        dto = json.loads(captured["body"]["param_place_order_request4_open_api_d_t_o"])
        extend = json.loads(captured["body"]["ds_extend_request"])
        assert dto["out_order_id"] == "P-1"
        assert extend == {"payment": {"pay_currency": "BRL"}}

    def test_us_order_no_cpf(self):
        client = _client(lambda r: httpx.Response(200, json=AUTH_RESPONSE))
        dto = client.build_ds_order(
            out_order_id="US-001",
            product_id=1005010588781328,
            sku_attr="14:1052",
            customer_name="John Test",
            country="US",
            province="California",
            city="San Francisco",
            address="123 Market St",
            zip_code="94105",
            mobile_no="4155551234",
            phone_country="1",
        )
        assert "cpf" not in dto["logistics_address"]


class TestWebhookSignature:
    """Message Push signature: hex_lowercase(HMAC-SHA256(app_key+body))."""

    BODY = b'{"seller_id":"2060","message_type":1,"timestamp":1650435537}'

    @staticmethod
    def _sign(app_key: str, secret: str, body: bytes) -> str:
        import hashlib
        import hmac
        return hmac.new(secret.encode(), app_key.encode() + body,
                        hashlib.sha256).hexdigest()

    def test_valid_signature_accepted(self):
        sig = self._sign("k", "s3cret", self.BODY)
        assert AliExpressWebhookVerifier("k", "s3cret").verify(self.BODY, sig)

    def test_case_insensitive_hex(self):
        sig = self._sign("k", "s3cret", self.BODY)
        assert AliExpressWebhookVerifier("k", "s3cret").verify(self.BODY, sig.upper())

    def test_tampered_body_rejected(self):
        sig = self._sign("k", "s3cret", self.BODY)
        verifier = AliExpressWebhookVerifier("k", "s3cret")
        assert not verifier.verify(self.BODY + b" ", sig)
        assert not verifier.verify(b'{"message_type":2}', sig)

    def test_wrong_secret_rejected(self):
        sig = self._sign("k", "s3cret", self.BODY)
        assert not AliExpressWebhookVerifier("k", "other").verify(self.BODY, sig)

    def test_wrong_app_key_rejected(self):
        sig = self._sign("k", "s3cret", self.BODY)
        assert not AliExpressWebhookVerifier("other", "s3cret").verify(self.BODY, sig)

    def test_missing_or_blank_header_rejected(self):
        verifier = AliExpressWebhookVerifier("k", "s3cret")
        assert not verifier.verify(self.BODY, "")
        assert not verifier.verify(self.BODY, "   ")
        assert not verifier.verify(self.BODY, None)

    def test_header_is_whitespace_tolerant(self):
        sig = self._sign("k", "s3cret", self.BODY)
        verifier = AliExpressWebhookVerifier("k", "s3cret")
        assert verifier.verify(self.BODY, f"  {sig}\n")

    def test_requires_credentials(self):
        import pytest
        with pytest.raises(ValueError):
            AliExpressWebhookVerifier("", "s")
        with pytest.raises(ValueError):
            AliExpressWebhookVerifier("k", "")
