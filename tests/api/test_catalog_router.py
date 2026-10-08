"""The catalog router over HTTP — the whole browse experience proven
with doc-shaped fakes, zero network.

Proves the consultation doctrine end to end:
- browse prices read the MARKET'S currency (US shows USD), the call
  carries the market's language/currency/country, and the page is
  write-through cached per (product, country) — never the products
  table;
- badges mark LOCAL suppliers (ship_from == destination) without
  hiding the international ones; one dead quote doesn't kill the
  batch;
- suppliers sort local-first;
- the detail answers the AliExpress-style census (variants with
  price/stock, store) honoring the SKU pin.
"""

from mape.api.hub import ApiConnection
from tests.api.test_api_hub import save_keys_directly


def _search_payload(products):
    return {"code": "0", "data": {"products": products}}


def _freight_payload(options):
    return {"result": {
        "code": "200", "success": True, "msg": "ok",
        "delivery_options": options,
    }}


def _freight_option(code, ship_from, fee="3.40", currency="BRL", **extra):
    return {
        "code": code, "company": code.title(),
        "shipping_fee_cent": fee, "shipping_fee_currency": currency,
        "min_delivery_days": 5, "max_delivery_days": 12,
        "tracking": "true", "free_shipping": "false",
        "ship_from_country": ship_from,
        **extra,
    }


class CatalogPlatform:
    """doc-shaped answers at every seam the router dials."""

    def __init__(self):
        self.search_calls = []
        self.freight_calls = []
        self.product_calls = []

    def search_products(self, keywords, page_size=20, sort="orders,desc",
                        page_index=1, ship_to="BR", language="pt_BR",
                        currency="BRL"):
        self.search_calls.append({
            "kw": keywords, "page": page_index, "size": page_size,
            "sort": sort, "country": ship_to,
            "language": language, "currency": currency,
        })
        items = [
            {
                "itemId": f"100{page_index}{i}",
                "subject": "Caneca do mercado",
                "targetSalePrice": "25.90",
                "orders": "3000", "score": "4.9",
                "image_urls": ["http://img/1.jpg"],
            }
            for i in range(page_size)
        ]
        return _search_payload(items)

    def freight_query(self, product_id, quantity, *, ship_to_country,
                      sku_id="", province="", language="", locale="",
                      currency=""):
        self.freight_calls.append({
            "pid": product_id, "country": ship_to_country, "sku_id": sku_id,
        })
        # one local (domestic) + one international origin per product
        return _freight_payload([
            _freight_option("intl_air", "CN", fee="18.00"),
            _freight_option("local_post", ship_to_country, fee="3.40",
                            currency=currency, available_stock="12"),
        ])

    def get_product(self, product_id, *, ship_to_country="BR",
                    target_currency="BRL", target_language="pt_BR"):
        self.product_calls.append({
            "pid": product_id, "country": ship_to_country,
            "currency": target_currency, "language": target_language,
        })
        return {"result": {
            "ae_item_base_info_dto": {
                "subject": "Caneca Ceramica", "product_id": product_id,
            },
            "ae_item_sku_info_dtos": [
                {"sku_id": "111", "sku_attr": "14:100#A",
                 "offer_sale_price": "31.00", "sku_available_stock": 40,
                 "currency_code": target_currency},
                {"sku_id": "222", "sku_attr": "14:100#AZUL",
                 "offer_sale_price": "25.90", "sku_available_stock": 250,
                 "currency_code": target_currency},
            ],
            "ae_store_info": {"store_name": "Canecas do Zé",
                              "item_as_described_rating": "4.8"},
            "logistics_info_dto": {"delivery_time": 18},
            "package_info_dto": {},
        }}


def _wire(admin_client, monkeypatch, platform):
    save_keys_directly(admin_client)
    monkeypatch.setattr(
        "mape.api.routers.ae_catalog.aliexpress_client_for",
        lambda user, store, data_dir: ApiConnection(platform, "user"),
    )


class TestBrowse:
    def test_market_truth_flows_to_the_platform(self, admin_client, monkeypatch):
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        r = admin_client.get("/v1/aliexpress/catalog", params={
            "keyword": "caneca", "country": "US", "page": 1,
        })
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["country"] == "US"
        assert body["currency"] == "USD"       # the market's own money
        assert body["has_more"] is True         # full page → more below
        call = platform.search_calls[0]
        assert call["country"] == "US"
        assert call["currency"] == "USD"
        assert call["language"] == "en_US"      # the market's language
        assert call["page"] == 1

    def test_scroll_walks_the_page_index(self, admin_client, monkeypatch):
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        admin_client.get("/v1/aliexpress/catalog",
                         params={"keyword": "caneca", "page": 1})
        admin_client.get("/v1/aliexpress/catalog",
                         params={"keyword": "caneca", "page": 2})
        assert [c["page"] for c in platform.search_calls] == [1, 2]

    def test_write_through_cache_per_market(self, admin_client, monkeypatch):
        """The page caches (product, country) — the second call of the
        SAME page can read ours; a US page never pollutes BR's."""
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        admin_client.get("/v1/aliexpress/catalog",
                         params={"keyword": "caneca", "country": "US"})
        from mape.persistence import AeProductStore

        engine = admin_client.app.state.mape.engine
        cached = AeProductStore(engine).get("10010", ship_to="US")
        assert cached is not None
        assert cached["ship_to_country"] == "US"
        assert AeProductStore(engine).get("10010", ship_to="BR") is None

    def test_keyword_or_category_required(self, admin_client):
        r = admin_client.get("/v1/aliexpress/catalog")
        assert r.status_code == 422
        assert "keyword" in r.json()["detail"]

    def test_unknown_market_rejected(self, admin_client):
        r = admin_client.get("/v1/aliexpress/catalog", params={
            "keyword": "x", "country": "XX",
        })
        assert r.status_code == 422

    def test_nothing_touches_the_products_table(self, admin_client, monkeypatch):
        """Consultation ONLY: browsing never stages a product."""
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        admin_client.get("/v1/aliexpress/catalog",
                         params={"keyword": "caneca"})
        repos = admin_client.app.state.mape.repos_for("default")
        assert repos.products.find_by_sku("AE-10010") is None


class TestBadges:
    def test_local_and_intl_marks(self, admin_client, monkeypatch):
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        r = admin_client.post("/v1/aliexpress/catalog/badges", json={
            "country": "BR", "product_ids": ["1001"],
        })
        assert r.status_code == 200
        badge = r.json()["badges"][0]
        assert badge["has_local"] is True          # ship_from == BR
        assert badge["local_freight_cents"] == 340
        assert badge["intl_freight_cents"] == 1800
        assert badge["stock"] is not None

    def test_second_view_hits_the_freight_cache(self, admin_client, monkeypatch):
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        first = admin_client.post("/v1/aliexpress/catalog/badges", json={
            "country": "BR", "product_ids": ["1001"],
        })
        assert first.status_code == 200
        calls_after_first = len(platform.freight_calls)
        second = admin_client.post("/v1/aliexpress/catalog/badges", json={
            "country": "BR", "product_ids": ["1001"],
        })
        assert second.status_code == 200
        assert len(platform.freight_calls) == calls_after_first  # cache

    def test_dead_quote_does_not_kill_the_batch(self, admin_client, monkeypatch):
        platform = CatalogPlatform()
        platform.freight_query = _boom_freight
        _wire(admin_client, monkeypatch, platform)
        r = admin_client.post("/v1/aliexpress/catalog/badges", json={
            "country": "BR", "product_ids": ["1001", "1002"],
        })
        assert r.status_code == 200                      # the batch lives
        badges = {b["product_id"]: b for b in r.json()["badges"]}
        assert all(not b["quotable"] for b in badges.values())  # honest mark


def _boom_freight(*a, **k):
    raise RuntimeError("DELIVERY_NOT_AVAILABLE")


class TestSuppliers:
    def test_local_first_ordering(self, admin_client, monkeypatch):
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        r = admin_client.get("/v1/aliexpress/catalog/suppliers", params={
            "product_id": "1001", "country": "BR",
        })
        assert r.status_code == 200
        suppliers = r.json()["suppliers"]
        assert suppliers[0]["is_local"] is True
        assert suppliers[0]["ship_from_country"] == "BR"
        assert suppliers[0]["freight_cents"] == 340
        assert suppliers[1]["is_local"] is False

    def test_sku_pin_travels_to_the_quote(self, admin_client, monkeypatch):
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        admin_client.get("/v1/aliexpress/catalog/suppliers", params={
            "product_id": "1001", "country": "BR", "sku_id": "222",
        })
        assert platform.freight_calls[0]["sku_id"] == "222"


class TestDetail:
    def test_the_aliexpress_style_census(self, admin_client, monkeypatch):
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        r = admin_client.get("/v1/aliexpress/catalog/product/1001", params={
            "country": "US", "sku_id": "222",
        })
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["store_name"] == "Canecas do Zé"
        assert body["store_rating"] == 4.8
        assert len(body["variants"]) == 2                 # the census
        azul = next(v for v in body["variants"] if v["sku_id"] == "222")
        assert azul["price_cents"] == 2590
        assert azul["stock"] == 250
        assert body["sku_id"] == "222"                    # the pin honored
        assert body["sku_attr"] == "14:100#AZUL"
        assert body["currency"] == "USD"                  # market truth
        assert platform.product_calls[0]["currency"] == "USD"

    def test_missing_pinned_sku_is_404(self, admin_client, monkeypatch):
        platform = CatalogPlatform()
        _wire(admin_client, monkeypatch, platform)
        r = admin_client.get("/v1/aliexpress/catalog/product/1001", params={
            "country": "BR", "sku_id": "999",
        })
        assert r.status_code == 404
