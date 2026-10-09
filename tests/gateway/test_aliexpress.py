"""Aliexpress gateway + translator + supplier tests — zero network."""

import httpx
import pytest

from mape.core.money import to_cents
from mape.gateway.aliexpress import (
    AliexpressApiError, AliexpressClient, AliexpressToken,
    AliexpressTokenStore, AliexpressWebhookVerifier,
)
from mape.supplier.aliexpress_supplier import AliexpressSupplier
from mape.translator.aliexpress import AliexpressTranslator, AliexpressProduct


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


def _client(transport_handler) -> AliexpressClient:
    return AliexpressClient(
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


def _authed_client() -> AliexpressClient:
    """A client with a valid token already stored."""
    client = _client(_full_handler)
    client.create_token("test-code")
    return client


# ---------------------------------------------------------------------------
# Gateway: signing
# ---------------------------------------------------------------------------


def test_signing_is_correct_hmac_sha256():
    store = AliexpressTokenStore()
    client = AliexpressClient(
        app_key=APP_KEY, app_secret=APP_SECRET, store=store,
        transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})),
    )
    captured = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured["url"] = str(request.url)
        captured["body"] = request.content.decode()
        return httpx.Response(200, json=AUTH_RESPONSE)

    client = AliexpressClient(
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
    translator = AliexpressTranslator(client)
    products = translator.search_by_keyword("gaming chair")

    assert len(products) == 2
    p = products[0]
    assert isinstance(p, AliexpressProduct)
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
    from mape.translator.aliexpress import image_tuple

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
    products = AliexpressTranslator(client).search_by_keyword("caneca")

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
    empty_translator = AliexpressTranslator(empty_client)
    products = empty_translator.search_by_keyword("nonexistent")
    assert products == []


# ---------------------------------------------------------------------------
# Supplier: SupplierCatalogPort
# ---------------------------------------------------------------------------


def test_supplier_search_and_cost():
    client = _authed_client()
    translator = AliexpressTranslator(client)
    supplier = AliexpressSupplier(translator)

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
    translator = AliexpressTranslator(client)
    supplier = AliexpressSupplier(translator)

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
    from mape.supplier import AliexpressSupplier

    client = _authed_client()
    translator = AliexpressTranslator(client)
    aliexpress = AliexpressSupplier(translator)

    assert hasattr(aliexpress, "unit_cost_cents")
    assert hasattr(aliexpress, "available_units")
    assert hasattr(aliexpress, "search_by_keyword")


class TestTokenGuards:
    """The protocol answers HTTP 200 even when the code is bad."""

    def _client(self, transport):
        return AliexpressClient("key", "secret", transport=transport)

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
        translator = AliexpressTranslator(_authed_client())
        products = translator.search_by_keyword("gaming chair")
        # The GOP mock carries "orders": "1,000+" → 1000 (live-proven)
        assert products[0].orders_count == 1000
        assert products[0].rating == 4.8

    def test_orders_string_parsed(self):
        from mape.translator.aliexpress import AliexpressTranslator as T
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
        translator = AliexpressTranslator(client)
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

        store = AliexpressTokenStore()
        store.save(AliexpressToken(
            access_token="tok", refresh_token="ref", expires_in_seconds=3600,
        ))
        client = AliexpressClient(
            app_key=APP_KEY, app_secret=APP_SECRET, store=store,
            transport=httpx.MockTransport(capture),
        )
        client.place_order({"out_order_id": "P-1"}, currency="BRL")

        import json
        dto = json.loads(captured["body"]["param_place_order_request4_open_api_d_t_o"])
        extend = json.loads(captured["body"]["ds_extend_request"])
        assert dto["out_order_id"] == "P-1"
        # Doc (ds.order.create): payment carries pay_currency AND the
        # STRING try_to_pay — payment never rides the DTO.
        assert extend == {"payment": {"pay_currency": "BRL", "try_to_pay": "false"}}
        assert "payment" not in dto

    def test_try_to_pay_and_birthday_ride_ds_extend_request(self):
        """try_to_pay=true (DS account) + BR birthday: doc mechanics."""
        captured = {}

        def capture(request):
            from urllib.parse import parse_qs
            captured.update({
                k: v[0] for k, v in parse_qs(request.content.decode()).items()
            })
            return httpx.Response(200, json={"code": "0"})

        store = AliexpressTokenStore()
        store.save(AliexpressToken(
            access_token="tok", refresh_token="ref", expires_in_seconds=3600,
        ))
        client = AliexpressClient(
            app_key=APP_KEY, app_secret=APP_SECRET, store=store,
            transport=httpx.MockTransport(capture),
        )
        client.place_order(
            {"out_order_id": "P-2"}, currency="USD",
            try_to_pay=True, birthday="01022026",
        )

        import json
        extend = json.loads(captured["ds_extend_request"])
        assert extend["payment"] == {"pay_currency": "USD", "try_to_pay": "true"}
        # Doc: birthday (ddMMyyyy) is MANDATORY for BR destinations
        assert extend["trade_extra_param"]["birthday"] == "01022026"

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
        assert AliexpressWebhookVerifier("k", "s3cret").verify(self.BODY, sig)

    def test_case_insensitive_hex(self):
        sig = self._sign("k", "s3cret", self.BODY)
        assert AliexpressWebhookVerifier("k", "s3cret").verify(self.BODY, sig.upper())

    def test_tampered_body_rejected(self):
        sig = self._sign("k", "s3cret", self.BODY)
        verifier = AliexpressWebhookVerifier("k", "s3cret")
        assert not verifier.verify(self.BODY + b" ", sig)
        assert not verifier.verify(b'{"message_type":2}', sig)

    def test_wrong_secret_rejected(self):
        sig = self._sign("k", "s3cret", self.BODY)
        assert not AliexpressWebhookVerifier("k", "other").verify(self.BODY, sig)

    def test_wrong_app_key_rejected(self):
        sig = self._sign("k", "s3cret", self.BODY)
        assert not AliexpressWebhookVerifier("other", "s3cret").verify(self.BODY, sig)

    def test_missing_or_blank_header_rejected(self):
        verifier = AliexpressWebhookVerifier("k", "s3cret")
        assert not verifier.verify(self.BODY, "")
        assert not verifier.verify(self.BODY, "   ")
        assert not verifier.verify(self.BODY, None)

    def test_header_is_whitespace_tolerant(self):
        sig = self._sign("k", "s3cret", self.BODY)
        verifier = AliexpressWebhookVerifier("k", "s3cret")
        assert verifier.verify(self.BODY, f"  {sig}\n")

    def test_requires_credentials(self):
        import pytest
        with pytest.raises(ValueError):
            AliexpressWebhookVerifier("", "s")
        with pytest.raises(ValueError):
            AliexpressWebhookVerifier("k", "")


# ---------------------------------------------------------------------------
# Gateway: doc mechanics — errors, throttle, refresh, new endpoints
# ---------------------------------------------------------------------------


def _authed(handler) -> AliexpressClient:
    """A client whose auth always works; `handler` answers the API calls."""
    def route(request: httpx.Request) -> httpx.Response:
        if "auth/token/create" in str(request.url):
            return httpx.Response(200, json=AUTH_RESPONSE)
        return handler(request)

    client = _client(route)
    client.create_token("code")
    return client


class TestErrorTaxonomy:
    """Doc 1366: the envelope carries SYSTEM | ISV | ISP + request_id."""

    @staticmethod
    def _client_envelope(envelope: dict) -> AliexpressClient:
        return _authed(lambda r: httpx.Response(200, json=envelope))

    def test_isv_error_is_classified_and_not_retryable(self):
        from mape.gateway.aliexpress import AliexpressApiError

        client = self._client_envelope({
            "code": "isv.invalid-parameter", "type": "ISV",
            "message": "product_id is missing",
            "request_id": "req-42",
        })
        with pytest.raises(AliexpressApiError) as exc:
            client.search_products("chair")
        assert exc.value.category == "ISV"
        assert exc.value.code == "isv.invalid-parameter"
        assert exc.value.request_id == "req-42"   # support asks for it
        assert exc.value.retryable is False

    def test_isp_error_with_legacy_error_response(self):
        from mape.gateway.aliexpress import AliexpressApiError

        client = self._client_envelope({
            "error_response": {"code": "isp.service-unavailable",
                               "msg": "Service timed out"},
        })
        with pytest.raises(AliexpressApiError) as exc:
            client.search_products("chair")
        assert exc.value.category == "ISP"
        assert exc.value.retryable is True   # transient → sleep & retry

    def test_isv_prefix_without_type_field(self):
        from mape.gateway.aliexpress import AliexpressApiError

        client = self._client_envelope({
            "code": "isv.insufficient-permission", "message": "no access",
        })
        with pytest.raises(AliexpressApiError) as exc:
            client.get_order("123")
        assert exc.value.category == "ISV"

    def test_biz_error_inside_result_is_not_raised_by_post(self):
        """ds.order.create reports business errors inside `result` —
        the CALLER decides (REPEATED_ORDER_ERROR is a success there)."""
        client = _authed(lambda r: httpx.Response(200, json={
            "code": "0",
            "result": {"is_success": False, "error_code": "INVENTORY_HOLD_ERROR",
                       "error_msg": "Inventory is insufficient"},
        }))
        raw = client.place_order({"out_order_id": "X"})
        assert raw["result"]["error_code"] == "INVENTORY_HOLD_ERROR"


class TestThrottleRetry:
    """QPS doc 1687: throttle → sleep 1-2s → request again."""

    def test_throttled_call_retries_after_sleep(self):
        attempts = []
        sleeps = []

        def handler(request):
            attempts.append(1)
            if len(attempts) < 3:
                return httpx.Response(200, json={
                    "code": "isp.system-throttling", "type": "ISP",
                    "message": "Api access frequency exceeds the limit",
                })
            return httpx.Response(200, json=PRODUCT_LIST_RESPONSE)

        client = _authed(handler)
        client._sleep = sleeps.append
        raw = client.search_products("chair")

        assert raw["code"] == "0"
        assert len(attempts) == 3                 # 1 try + 2 retries
        assert sleeps == [1.0, 1.5]               # doc: sleep 1-2 seconds

    def test_isv_error_is_never_retried(self):
        from mape.gateway.aliexpress import AliexpressApiError

        attempts = []
        sleeps = []

        def handler(request):
            attempts.append(1)
            return httpx.Response(200, json={
                "code": "isv.invalid-parameter", "message": "bad param",
            })

        client = _authed(handler)
        client._sleep = sleeps.append
        with pytest.raises(AliexpressApiError):
            client.search_products("chair")
        assert len(attempts) == 1
        assert sleeps == []

    def test_http_429_retries_then_gives_up(self):
        from mape.gateway.aliexpress import AliexpressApiError

        attempts = []
        client = _authed(lambda r: (
            attempts.append(1), httpx.Response(429, text="slow down"),
        )[1])
        client._sleep = lambda s: None
        with pytest.raises(AliexpressApiError) as exc:
            client.search_products("chair")
        assert len(attempts) == 3            # 1 try + 2 retries, then raise
        assert exc.value.retryable is True


class TestRefreshPolicy:
    """Doc 1590/1593: refresh 30min early; refresh_expires_in=0 = dead."""

    def test_refresh_only_while_refresh_token_is_valid(self):
        calls = []

        def handler(request):
            calls.append(str(request.url))
            if "token/refresh" in str(request.url):
                return httpx.Response(200, json={
                    "access_token": "refreshed", "refresh_token": "r2",
                    "expires_in": "3600", "refresh_expires_in": "0",
                })
            return httpx.Response(200, json={
                "access_token": "at", "refresh_token": "rt",
                "expires_in": "3600", "refresh_expires_in": "0",
            })

        client = _client(handler)
        client.create_token("code")
        # Force expiry: the refresh token itself is dead (== 0)
        client._clock = lambda: client._store.load().obtained_at + 4000
        with pytest.raises(PermissionError) as exc:
            client.search_products("chair")
        assert "auth-aliexpress" in str(exc.value)
        assert not any("token/refresh" in url for url in calls)  # never called

    def test_long_lived_token_refreshes_30_minutes_early(self):
        """24h token: refresh at T+23h30, not at T+23h59:59."""
        refreshes = []

        def handler(request):
            url = str(request.url)
            if "token/refresh" in url:
                refreshes.append(1)
            if "auth/token/create" in url:
                return httpx.Response(200, json={
                    "access_token": "at", "refresh_token": "rt",
                    "expires_in": "86400", "refresh_expires_in": "5183988",
                })
            if "token/refresh" in url:
                return httpx.Response(200, json={
                    "access_token": "at2", "refresh_token": "rt",
                    "expires_in": "86400", "refresh_expires_in": "5183988",
                })
            return httpx.Response(200, json=PRODUCT_LIST_RESPONSE)

        client = _client(handler)
        client.create_token("code")
        real_clock = client._clock

        # T+23h: still valid (margin is 30min → 23h30 cutoff)
        client._clock = lambda: real_clock() + 82800
        client.search_products("chair")
        assert refreshes == []

        # T+23h40: inside the 30min window → refresh first
        client._clock = lambda: real_clock() + 85200
        client.search_products("chair")
        assert refreshes == [1]

    def test_missing_refresh_fields_keep_current_values(self):
        """A refresh answer without refresh_expires_in must not zero it
        (that would lock us out of the NEXT refresh — doc note)."""
        def handler(request):
            url = str(request.url)
            if "auth/token/create" in url:
                return httpx.Response(200, json={
                    "access_token": "at", "refresh_token": "rt",
                    "expires_in": "10", "refresh_expires_in": "60",
                })
            if "token/refresh" in url:
                return httpx.Response(200, json={"access_token": "at2"})
            return httpx.Response(200, json=PRODUCT_LIST_RESPONSE)

        client = _client(handler)
        client.create_token("code")
        client._clock = lambda: client._store.load().obtained_at + 9
        client.search_products("chair")

        token = client._store.load()
        assert token.access_token == "at2"
        assert token.refresh_expires_in_seconds == 60   # preserved
        assert token.expires_in_seconds == 10           # preserved

    def test_doc_sample_null_tokens_do_not_wipe_the_session(self):
        """The doc's OWN /auth/token/refresh sample answers

            "access_token": null, "refresh_token": null

        A null is NOT a replacement — the stored session must survive
        (only the reported TTLs are adopted). Regression guard for
        the .get(key, default) trap: None is a PRESENT value.
        """
        def handler(request):
            url = str(request.url)
            if "auth/token/create" in url:
                return httpx.Response(200, json={
                    "access_token": "at", "refresh_token": "rt",
                    "expires_in": "86400", "refresh_expires_in": "5183988",
                })
            if "token/refresh" in url:
                return httpx.Response(200, json={
                    "refresh_token_valid_time": 1716784148000,
                    "havana_id": "3000021188814",
                    "expire_time": 1714192160000,
                    "access_token": None,
                    "refresh_token": None,
                    "expires_in": 2592000,
                    "refresh_expires_in": 5183988,
                    "code": "0",
                })
            return httpx.Response(200, json=PRODUCT_LIST_RESPONSE)

        client = _client(handler)
        client.create_token("code")
        real_clock = client._clock
        client._clock = lambda: real_clock() + 86400 - 60  # inside the margin
        client.search_products("chair")

        token = client._store.load()
        assert token.access_token == "at"        # survived the null
        assert token.refresh_token == "rt"      # survived the null
        assert token.expires_in_seconds == 2592000        # adopted (30d)
        assert token.refresh_expires_in_seconds == 5183988  # adopted


class TestDocEndpoints:
    """The doc order flow: freight → order → status → tracking."""

    @staticmethod
    def _capturing_client(response: dict):
        captured = {}

        def handler(request):
            from urllib.parse import parse_qs
            captured["url"] = str(request.url)
            captured["body"] = {
                k: v[0] for k, v in parse_qs(request.content.decode()).items()
            }
            return httpx.Response(200, json=response)

        store = AliexpressTokenStore()
        store.save(AliexpressToken(
            access_token="tok", refresh_token="ref", expires_in_seconds=3600,
        ))
        client = AliexpressClient(
            app_key=APP_KEY, app_secret=APP_SECRET, store=store,
            transport=httpx.MockTransport(handler),
        )
        return client, captured

    def test_freight_query_sends_query_delivery_req(self):
        import json
        client, captured = self._capturing_client({"code": "0", "result": {}})
        client.freight_query(
            "1005003784285827", quantity=2,
            sku_id="12000023999200390", province="Minas Gerais",
            city_code="Belo Horizonte",
        )
        assert "aliexpress.ds.freight.query" in captured["url"]
        req = json.loads(captured["body"]["queryDeliveryReq"])
        assert req["productId"] == "1005003784285827"
        assert req["quantity"] == "2"
        assert req["shipToCountry"] == "BR"
        assert req["selectedSkuId"] == "12000023999200390"
        # Doc request struct: provinceCode/cityCode — not `province`
        assert req["provinceCode"] == "Minas Gerais"
        assert req["cityCode"] == "Belo Horizonte"
        assert "province" not in req
        assert req["currency"] == "BRL"

    def test_order_get_sends_single_order_query(self):
        import json
        client, captured = self._capturing_client({"code": "0", "result": {}})
        client.get_order("500123456789")
        assert "aliexpress.trade.ds.order.get" in captured["url"]
        assert json.loads(captured["body"]["single_order_query"]) == {
            "order_id": "500123456789"}

    def test_tracking_get_sends_ae_order_id(self):
        client, captured = self._capturing_client({"code": "0", "result": {}})
        client.get_order_tracking("500123456789")
        assert "aliexpress.ds.order.tracking.get" in captured["url"]
        assert captured["body"]["ae_order_id"] == "500123456789"
        assert captured["body"]["language"] == "pt_BR"

    def test_address_get_sends_country_code(self):
        client, captured = self._capturing_client({"code": "0", "result": {}})
        client.get_address_tree("BR")
        assert "aliexpress.ds.address.get" in captured["url"]
        assert captured["body"]["countryCode"] == "BR"
        assert captured["body"]["isMultiLanguage"] == "false"

    def test_address_get_multi_language_flag_rides_along(self):
        client, captured = self._capturing_client({"code": "0", "result": {}})
        client.get_address_tree("JP", language="JA", multi_language=True)
        assert captured["body"]["isMultiLanguage"] == "true"
        assert captured["body"]["language"] == "JA"

    def test_product_get_carries_remove_personal_benefit(self):
        client, captured = self._capturing_client({"code": "0", "result": {}})
        client.get_product("1005003784285827", remove_personal_benefit=True)
        assert captured["body"]["remove_personal_benefit"] == "true"
        client.get_product("1005003784285827")
        assert captured["body"]["remove_personal_benefit"] == "false"

    def test_feednames_parses_the_doc_literal_sample(self):
        client, _ = self._capturing_client({
            "aliexpress_ds_feedname_get_response": {"resp_result": {
                "code": 200, "rsp_msg": "Call succeeds",
                "result": {"current_record_count": 176, "promos": {"promo": [
                    {"promo_name": "AEB_ ComputerAccessories_EG",
                     "promo_desc": "AEB_ ComputerAccessories_EG",
                     "product_num": 35018},
                    {"promo_name": "toys_ZA topsellers_ 20240423",
                     "promo_desc": "toys_ZA topsellers_ 20240423",
                     "product_num": 50955},
                ]}},
            }},
        })
        names = client.get_feednames()
        assert [n["promo_name"] for n in names] == [
            "AEB_ ComputerAccessories_EG", "toys_ZA topsellers_ 20240423",
        ]
        assert names[0]["product_num"] == 35018

    def test_feednames_parses_the_live_root_envelope(self):
        """LIVE (2026-10-09): resp_result at the ROOT (no method
        wrapper) and promos as a DIRECT LIST — the doc sample's
        twin shape, both must parse."""
        client, _ = self._capturing_client({
            "resp_result": {"result": {
                "current_record_count": 124,
                "promos": [
                    {"promo_name": "AEB_BR_ShipFromBR_20241114",
                     "promo_desc": "AEB_BR_ShipFromBR_20241114",
                     "product_num": 122014},
                ],
            }},
        })
        names = client.get_feednames()
        assert names[0]["promo_name"] == "AEB_BR_ShipFromBR_20241114"
        assert names[0]["product_num"] == 122014

    def test_feed_item_ids_parses_the_doc_literal_sample(self):
        client, captured = self._capturing_client({
            "aliexpress_ds_feed_itemids_get_response": {
                "ret": True, "rsp_msg": "",
                "result": {"total": 4549,
                           "products": {"number": [
                               1005007821712176, 1005007610894533,
                           ]},
                           "search_id": "eJw1j8FOxCAQhp8..."},
            },
        })
        page = client.get_feed_item_ids("DS bestseller", page_size=250,
                                        search_id="prev")
        assert page["item_ids"] == [1005007821712176, 1005007610894533]
        assert page["total"] == 4549
        assert page["search_id"] == "eJw1j8FOxCAQhp8..."
        # page_size clamps to the doc's 0-200 window
        assert captured["body"]["page_size"] == "200"
        assert captured["body"]["feed_name"] == "DS bestseller"
        assert captured["body"]["search_id"] == "prev"

    def test_feed_item_ids_parses_the_live_root_envelope(self):
        """LIVE (2026-10-09): result at the ROOT and products as a
        direct LIST of ID STRINGS — the doc sample's twin shape."""
        client, _ = self._capturing_client({
            "code": "0", "ret": True,
            "result": {"total": 7673,
                       "products": [
                           "1005007791938477", "1005010144095871",
                       ],
                       "search_id": "eJw1j8FywyAMRL8..."},
        })
        page = client.get_feed_item_ids("AEB_ ComputerAccessories_EG",
                                        page_size=5)
        assert page["item_ids"] == [1005007791938477, 1005010144095871]
        assert page["total"] == 7673

    def test_feed_item_ids_tolerates_the_doc_empty_products_shape(self):
        """The doc's FAILED sample still answers ret=true with
        products={} — an empty page, not a crash."""
        client, _ = self._capturing_client({
            "aliexpress_ds_feed_itemids_get_response": {
                "ret": True, "rsp_msg": "",
                "result": {"total": 0, "products": {},
                           "search_id": "eJw1j9Fuwz..."},
            },
        })
        page = client.get_feed_item_ids("empty feed")
        assert page["item_ids"] == []
        assert page["total"] == 0

    def test_member_benefits_parses_the_doc_literal_sample(self):
        """The member.benefit doc sample answers under a key WITHOUT
        the _response suffix — the unwrap tolerates both spellings."""
        client, _ = self._capturing_client({
            "aliexpress_ds_member_benefit_get": {
                "code": "0",
                "result": [{"canApply": "true", "code": "auto-pay",
                           "title": "auto-pay", "canBenefit": "true"}],
            },
        })
        benefits = client.get_member_benefits()
        assert benefits == [{"canApply": "true", "code": "auto-pay",
                             "title": "auto-pay", "canBenefit": "true"}]

    def test_member_benefits_tolerates_the_response_suffix_too(self):
        client, _ = self._capturing_client({
            "aliexpress_ds_member_benefit_get_response": {
                "code": "0",
                "result": [{"canApply": "false", "code": "auto-pay",
                            "title": "auto-pay", "canBenefit": "false"}],
            },
        })
        benefits = client.get_member_benefits()
        assert benefits[0]["canBenefit"] == "false"


    def test_search_carries_page_index(self):
        client, captured = self._capturing_client(PRODUCT_LIST_RESPONSE)
        client.search_products("caneca", page_index=3)
        assert "aliexpress.ds.text.search" in captured["url"]
        assert captured["body"]["pageIndex"] == "3"

    def test_search_localizes_for_the_requested_market(self):
        """The destination's context reaches the search: country AND
        language AND currency — the old call always sent pt_BR/BRL.
        The contract (corpus: aliexpress.ds.text.search) names the
        field `countryCode` — no shipToCountry alias here."""
        client, captured = self._capturing_client(PRODUCT_LIST_RESPONSE)
        client.search_products(
            "mug", ship_to="us", language="en_US", currency="USD",
        )
        assert captured["body"]["countryCode"] == "US"
        assert "shipToCountry" not in captured["body"]
        assert captured["body"]["local"] == "en_US"
        assert captured["body"]["currency"] == "USD"

    def test_get_product_localizes_for_the_destination(self):
        client, captured = self._capturing_client({"code": "0", "result": {}})
        client.get_product(
            "1005005169097710",
            ship_to_country="de", target_currency="EUR",
            target_language="de_DE",
        )
        assert captured["body"]["product_id"] == "1005005169097710"
        assert captured["body"]["ship_to_country"] == "DE"
        assert captured["body"]["target_currency"] == "EUR"
        assert captured["body"]["target_language"] == "de_DE"

    def test_get_product_defaults_stay_the_home_market(self):
        """Backward compatibility: no context = BR/pt_BR/BRL, exactly
        as before — every existing caller keeps its contract."""
        client, captured = self._capturing_client({"code": "0", "result": {}})
        client.get_product("100500")
        assert captured["body"]["ship_to_country"] == "BR"
        assert captured["body"]["target_currency"] == "BRL"
        assert captured["body"]["target_language"] == "pt_BR"


class TestPopListingApis:
    """solution.product.post flow: photobank → freight template → post."""

    @staticmethod
    def _client(response: dict, capture: dict | None = None) -> AliexpressClient:
        from urllib.parse import parse_qs

        def handler(request: httpx.Request) -> httpx.Response:
            if capture is not None:
                capture["url"] = str(request.url)
                capture["content"] = request.content
                content_type = request.headers.get("content-type", "")
                capture["content_type"] = content_type
                capture["body"] = (
                    {k: v[0] for k, v in parse_qs(request.content.decode()).items()}
                    if content_type.startswith("application/x-www-form-urlencoded")
                    else {}
                )
            return httpx.Response(200, json=response)

        store = AliexpressTokenStore()
        store.save(AliexpressToken(
            access_token="tok", refresh_token="ref", expires_in_seconds=3600,
        ))
        return AliexpressClient(
            app_key=APP_KEY, app_secret=APP_SECRET, store=store,
            transport=httpx.MockTransport(handler),
        )

    def test_post_product_sends_request_as_json_string(self):
        import json

        capture = {}
        client = self._client({
            "code": "0", "request_id": "rid-1",
            "result": {"product_id": "1000005237852"},
        }, capture)
        payload = {
            "subject": "Thermal Bottle 500ml", "language": "en",
            "freight_template_id": 703476858,
        }
        raw = client.post_product(payload)

        assert raw["result"]["product_id"] == "1000005237852"
        assert "aliexpress.solution.product.post" in capture["url"]
        assert json.loads(capture["body"]["post_product_request"]) == payload

    def test_post_product_signature_covers_query_and_body(self):
        import hashlib
        import hmac
        from urllib.parse import parse_qs, urlparse

        capture = {}
        client = self._client({"code": "0", "result": {"product_id": "1"}}, capture)
        client.post_product({"subject": "X", "language": "en"})

        query = parse_qs(urlparse(capture["url"]).query)
        sign = query["sign"][0]
        params = {k: v[0] for k, v in query.items() if k != "sign"}
        params.update(capture["body"])
        plain = "aliexpress.solution.product.post" + "".join(
            f"{k}{v}"
            for k, v in sorted((k, str(v)) for k, v in params.items())
            if str(v) != ""
        )
        expected = hmac.new(
            APP_SECRET.encode(), plain.encode(), hashlib.sha256
        ).hexdigest().upper()
        assert sign == expected

    def test_upload_photobank_sends_multipart_file(self):
        capture = {}
        client = self._client({
            "code": "0", "request_id": "rid-2",
            "result": {
                "is_success": "true",
                "photobank_url": "http://g02.a.alicdn.com/kf/HTB1.jpg",
            },
        }, capture)
        url = client.upload_photobank(b"\x89PNG-data", "bottle.png")

        assert url == "http://g02.a.alicdn.com/kf/HTB1.jpg"
        assert "aliexpress.photobank.redefining.uploadimageforsdk" in capture["url"]
        assert capture["content_type"].startswith("multipart/form-data")
        assert b'name="image_bytes"' in capture["content"]
        assert b"\x89PNG-data" in capture["content"]
        assert capture["body"] == {}

    def test_upload_photobank_without_url_raises(self):
        from mape.gateway.aliexpress import AliexpressApiError

        client = self._client({
            "code": "0", "request_id": "rid-3",
            "result": {
                "is_success": "false", "error_code": "16009999",
                "error_message": "system error",
            },
        })
        with pytest.raises(AliexpressApiError) as exc:
            client.upload_photobank(b"x", "a.jpg")
        assert exc.value.code == "16009999"
        assert "photobank" in str(exc.value).lower()

    def test_list_freight_templates_returns_ids(self):
        client = self._client({"code": "0", "aeop_freight_template_d_t_o_list": [
            {"template_id": "1000", "is_default": "true"},
            {"template_id": "703476858", "is_default": "false"},
        ]})
        templates = client.list_freight_templates()
        assert [t["template_id"] for t in templates] == ["1000", "703476858"]

    def test_list_freight_templates_handles_single_dict(self):
        client = self._client({
            "code": "0",
            "aeop_freight_template_d_t_o_list": {"template_id": "703476858"},
        })
        assert client.list_freight_templates() == [{"template_id": "703476858"}]

    def test_list_freight_templates_empty(self):
        client = self._client({"code": "0"})
        assert client.list_freight_templates() == []

    def test_query_seller_categories_sends_parent_and_filter(self):
        capture = {}
        client = self._client({"code": "0", "is_success": "true",
                               "children_category_list": [
            {"children_category_id": 100, "is_leaf_category": "false"},
            {"children_category_id": 200, "is_leaf_category": "true"},
        ]}, capture)
        children = client.query_seller_categories(0)

        assert "aliexpress.solution.seller.category.tree.query" in capture["url"]
        assert capture["body"]["category_id"] == "0"
        assert capture["body"]["filter_no_permission"] == "true"
        assert [c["children_category_id"] for c in children] == [100, 200]

    def test_get_category_attributes_returns_attribute_list(self):
        capture = {}
        client = self._client({"code": "0", "result": {"attributes": [
            {"id": 14, "names": "Color", "required": "true", "sku": "true",
             "values": [{"id": 593, "names": "Red"}]},
        ]}}, capture)
        attributes = client.get_category_attributes(200105144)

        assert "getchildattributesresultbypostcateidandpath" in capture["url"]
        assert capture["body"]["param1"] == "200105144"
        assert attributes[0]["required"] == "true"
        assert attributes[0]["values"][0]["id"] == 593

    def test_online_products_joins_ids_with_semicolon(self):
        capture = {}
        client = self._client({"code": "0", "result": {
            "success": "true", "modify_count": 2,
        }}, capture)
        raw = client.online_products(["109827", "109828"])

        assert "aliexpress.postproduct.redefining.onlineaeproduct" in capture["url"]
        assert capture["body"]["product_ids"] == "109827;109828"
        assert raw["result"]["modify_count"] == 2

    def test_offline_products_sends_edit_reason(self):
        capture = {}
        client = self._client({"code": "0", "result": {}}, capture)
        client.offline_products("109827", edit_reason="product_diagnosis")

        assert "aliexpress.postproduct.redefining.offlineaeproduct" in capture["url"]
        assert capture["body"]["product_ids"] == "109827"
        assert capture["body"]["edit_reason"] == "product_diagnosis"

    def test_batch_price_update_sends_json_list(self):
        import json

        capture = {}
        client = self._client({
            "code": "0", "update_success": "true",
            "update_successful_list": [{"product_id": "1000005237852"}],
        }, capture)
        entry = {
            "product_id": "1000005237852",
            "multiple_sku_update_list": [
                {"sku_code": "MAPE-37852", "price": "19.99"},
            ],
        }
        answer = client.batch_update_prices([entry])

        assert "aliexpress.solution.batch.product.price.update" in capture["url"]
        sent = json.loads(capture["body"]["mutiple_product_update_list"])
        assert sent == [entry]
        assert answer["update_success"] is True
        assert answer["update_successful_list"][0]["product_id"] == "1000005237852"

    def test_batch_inventory_update_sends_json_list(self):
        import json

        capture = {}
        client = self._client({"code": "0", "update_success": "true"}, capture)
        entry = {
            "product_id": "1000005237852",
            "multiple_sku_update_list": [
                {"sku_code": "MAPE-37852", "inventory": 999},
            ],
        }
        client.batch_update_inventory([entry])

        assert "aliexpress.solution.batch.product.inventory.update" in capture["url"]
        assert json.loads(capture["body"]["mutiple_product_update_list"]) == [entry]

    def test_batch_update_chunks_at_twenty_products(self):
        """Doc: max 20 products per call — the gateway splits them."""
        import json
        from urllib.parse import parse_qs

        bodies = []

        def handler(request):
            bodies.append({
                k: v[0] for k, v in parse_qs(request.content.decode()).items()
            })
            return httpx.Response(200, json={
                "code": "0", "update_success": "true",
                "update_successful_list": [{"product_id": "x"}],
            })

        client = _authed(handler)
        products = [
            {"product_id": str(i),
             "multiple_sku_update_list": [{"sku_code": "s", "inventory": 1}]}
            for i in range(21)
        ]
        answer = client.batch_update_inventory(products)

        assert len(bodies) == 2
        assert len(json.loads(bodies[0]["mutiple_product_update_list"])) == 20
        assert len(json.loads(bodies[1]["mutiple_product_update_list"])) == 1
        assert answer["update_success"] is True
        assert len(answer["update_successful_list"]) == 2

    def test_batch_update_merges_failures(self):
        """update_success is true only when EVERY chunk succeeded."""
        attempt = {"n": 0}

        def handler(request):
            attempt["n"] += 1
            if attempt["n"] == 1:
                return httpx.Response(200, json={
                    "code": "0", "update_success": "true",
                    "update_successful_list": [{"product_id": "1"}],
                })
            return httpx.Response(200, json={
                "code": "0", "update_success": "false",
                "update_error_code": "200018",
                "update_error_message": "SKU code conflict",
                "update_failed_list": [{"product_id": "21",
                                        "error_code": "200018"}],
            })

        client = _authed(handler)
        products = [
            {"product_id": str(i),
             "multiple_sku_update_list": [{"sku_code": "s", "price": "1.00"}]}
            for i in range(21)
        ]
        answer = client.batch_update_prices(products)

        assert answer["update_success"] is False
        assert len(answer["update_successful_list"]) == 1
        assert answer["update_failed_list"][0]["product_id"] == "21"
        assert answer["update_error_code"] == "200018"

    def test_batch_update_empty_list_makes_no_call(self):
        calls = []

        def handler(request):
            calls.append(request)
            return httpx.Response(200, json={"code": "0"})

        client = _authed(handler)
        answer = client.batch_update_prices([])

        assert calls == []
        assert answer["update_success"] is True
        assert answer["update_successful_list"] == []

    def test_edit_product_sends_partial_json_request(self):
        import json

        capture = {}
        client = self._client({
            "code": "0", "result": {"product_id": "1000005237852"},
        }, capture)
        answer = client.edit_product({
            "product_id": "1000005237852",
            "multi_language_subject_list": [
                {"language": "en", "subject": "Thermal Bottle 750ml"},
            ],
        })

        assert "aliexpress.solution.product.edit" in capture["url"]
        sent = json.loads(capture["body"]["edit_product_request"])
        assert sent["product_id"] == "1000005237852"
        assert sent["multi_language_subject_list"][0]["subject"] == \
            "Thermal Bottle 750ml"
        assert "sku_info_list" not in sent   # only the fields we changed
        assert answer["result"]["product_id"] == "1000005237852"

    def test_delete_products_sends_comma_separated_ids(self):
        capture = {}
        client = self._client({"code": "0", "success": "true"}, capture)
        answer = client.delete_products(["4000403362451", "4000403362452"])

        assert "aliexpress.solution.batch.product.delete" in capture["url"]
        assert capture["body"]["product_ids"] == "4000403362451,4000403362452"
        assert answer["success"] is True

    def test_delete_products_chunks_at_hundred(self):
        """Doc: max 100 product_ids per call."""
        from urllib.parse import parse_qs

        bodies = []

        def handler(request):
            bodies.append({
                k: v[0] for k, v in parse_qs(request.content.decode()).items()
            })
            return httpx.Response(200, json={"code": "0", "success": "true"})

        client = _authed(handler)
        answer = client.delete_products([str(i) for i in range(101)])

        assert len(bodies) == 2
        assert len(bodies[0]["product_ids"].split(",")) == 100
        assert len(bodies[1]["product_ids"].split(",")) == 1
        assert answer["success"] is True

    def test_delete_products_empty_makes_no_call(self):
        calls = []

        def handler(request):
            calls.append(request)
            return httpx.Response(200, json={"code": "0", "success": "true"})

        client = _authed(handler)
        assert client.delete_products([]) == {"success": True}
        assert calls == []


class TestPopListingReadApis:
    """Read side + groups: info.get / list.get / groups / qualifications."""

    @staticmethod
    def _client(response: dict, capture: dict | None = None) -> AliexpressClient:
        from urllib.parse import parse_qs

        def handler(request: httpx.Request) -> httpx.Response:
            if capture is not None:
                capture["url"] = str(request.url)
                capture["body"] = {
                    k: v[0] for k, v in parse_qs(request.content.decode()).items()
                }
            return httpx.Response(200, json=response)

        store = AliexpressTokenStore()
        store.save(AliexpressToken(
            access_token="tok", refresh_token="ref", expires_in_seconds=3600,
        ))
        return AliexpressClient(
            app_key=APP_KEY, app_secret=APP_SECRET, store=store,
            transport=httpx.MockTransport(handler),
        )

    def test_get_product_info_returns_result(self):
        capture = {}
        client = self._client({
            "code": "0",
            "result": {"product_id": "1000005237852",
                       "product_status_type": "onSelling",
                       "subject": "Thermal Bottle 750ml"},
        }, capture)
        info = client.get_product_info("1000005237852")

        assert "aliexpress.solution.product.info.get" in capture["url"]
        assert capture["body"]["product_id"] == "1000005237852"
        assert info["product_status_type"] == "onSelling"

    def test_get_product_info_requires_id(self):
        client = self._client({})
        try:
            client.get_product_info("")
        except ValueError as exc:
            assert "product_id" in str(exc)
        else:
            raise AssertionError("empty product_id accepted")

    def test_list_products_sends_query_as_json_string(self):
        import json

        capture = {}
        client = self._client({"code": "0", "result": {}}, capture)
        client.list_products(status="offline", page=2, page_size=50,
                             product_id="1000005237852", subject="Bottle")

        query = json.loads(capture["body"]["aeop_a_e_product_list_query"])
        assert query["product_status_type"] == "offline"   # doc: required
        assert query["current_page"] == 2
        assert query["page_size"] == 50
        assert query["product_id"] == "1000005237852"
        assert query["subject"] == "Bottle"

    def test_list_products_rejects_unknown_status(self):
        client = self._client({})
        try:
            client.list_products(status="selling")
        except ValueError as exc:
            assert "onSelling" in str(exc)   # lists the 4 allowed values
        else:
            raise AssertionError("bad status accepted")

    def test_list_products_rejects_page_size_at_100(self):
        client = self._client({})
        try:
            client.list_products(page_size=100)
        except ValueError as exc:
            assert "100" in str(exc)
        else:
            raise AssertionError("page_size 100 accepted (doc: < 100)")

    def test_get_product_groups_flattens_dict_answer(self):
        client = self._client({"code": "0", "result": {"target_list": {
            "group_id": 1, "group_name": "Bottles",
            "child_group_list": [{"group_id": 11, "group_name": "750ml"}],
        }}})
        groups = client.get_product_groups()

        assert len(groups) == 1
        assert groups[0]["child_group_list"][0]["group_id"] == 11

    def test_assign_product_groups_joins_with_comma(self):
        capture = {}
        client = self._client({
            "code": "0",
            "result": {"success": True, "target_list": [1, 2]},
        }, capture)
        answer = client.assign_product_groups("1000005237852", [1, 2])

        assert "aliexpress.postproduct.redefining.setgroups" in capture["url"]
        assert capture["body"]["group_ids"] == "1,2"
        assert capture["body"]["product_id"] == "1000005237852"
        assert answer["target_list"] == [1, 2]

    def test_assign_product_groups_caps_at_three(self):
        calls = []

        def handler(request):
            calls.append(request)
            return httpx.Response(200, json={"code": "0"})

        client = _authed(handler)
        try:
            client.assign_product_groups("1000005237852", [1, 2, 3, 4])
        except ValueError as exc:
            assert "3 groups" in str(exc)
        else:
            raise AssertionError("4 groups accepted (doc: max 3)")
        assert calls == []

    def test_qualifications_require_category_and_pass_property_json(self):
        import json
        from urllib.parse import parse_qs, urlparse

        capture = {}
        client = self._client({
            "code": "0",
            "support": True,
            "qualification_module_list": [
                {"key": "CE_CERTIFICATE", "required": True, "type": "image"},
            ],
        }, capture)
        answer = client.list_category_qualifications(
            201007448, product_id="1000005237852",
            custom_property={"business_type": "pop"},
        )

        assert "aliexpress.category.qualifications.list" in capture["url"]
        # The contract declares this API as `get`, and the platform
        # answers a POST with UnsupportedHTTPMethod (verified live) — so
        # the params ride the QUERY string, and there is no body.
        assert capture["body"] == {}
        query = {
            k: v[0]
            for k, v in parse_qs(urlparse(capture["url"]).query).items()
        }
        assert query["category_id"] == "201007448"
        assert query["product_id"] == "1000005237852"
        assert json.loads(query["custom_property"]) == {
            "business_type": "pop"
        }
        assert answer["support"] is True
        assert answer["qualification_module_list"][0]["required"] is True

    def test_qualifications_need_category_id(self):
        client = self._client({})
        try:
            client.list_category_qualifications(0)
        except ValueError as exc:
            assert "category_id" in str(exc)
        else:
            raise AssertionError("category_id=0 accepted")

    def test_item_qualifications_use_the_product_endpoint(self):
        from urllib.parse import parse_qs, urlparse

        capture = {}
        client = self._client({
            "code": "0", "success": True, "support": True,
            "qualification_module_list": [
                {"key": "GPSR", "required": True, "type": "text"},
            ],
        }, capture)
        answer = client.list_item_qualifications(
            201007448, product_id="1000005237852"
        )

        assert "aliexpress.category.itemQualification.list" in capture["url"]
        # `get` API: the params are in the query string, not the body.
        query = {
            k: v[0]
            for k, v in parse_qs(urlparse(capture["url"]).query).items()
        }
        assert query["category_id"] == "201007448"
        assert query["product_id"] == "1000005237852"
        assert answer["success"] is True
        assert answer["support"] is True
        assert answer["qualification_module_list"][0]["key"] == "GPSR"

    def test_item_qualifications_need_category_id(self):
        client = self._client({})
        try:
            client.list_item_qualifications(0)
        except ValueError as exc:
            assert "category_id" in str(exc)
        else:
            raise AssertionError("category_id=0 accepted")


class TestSwallowedEnvelopeHole:
    """A platform refusal riding HTTP 200 with an EMPTY 'data' must
    raise — swallowing it turned refusals into '0 results' lies."""

    def test_error_code_with_empty_data_raises(self):
        client = _authed(lambda r: httpx.Response(200, json={
            "code": "isv.session-expired",
            "message": "access token expired",
            "data": None,
        }))
        with pytest.raises(AliexpressApiError) as exc:
            client.search_products("copo")
        assert "session-expired" in str(exc.value)

    def test_success_code_zero_with_data_still_passes(self):
        client = _authed(lambda r: httpx.Response(200, json={
            "code": "0",
            "data": {"products": [{"itemId": "7", "subject": "ok"}]},
        }))
        raw = client.search_products("copo")
        assert raw["data"]["products"][0]["itemId"] == "7"
