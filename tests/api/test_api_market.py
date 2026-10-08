"""API market tests — the four market endpoints the panel calls.

Every AliExpress seam is faked: the panel is proven over HTTP
without spending a single real request. The shapes asserted here are
the ones frontend/src/api/types.ts promises.
"""

from decimal import Decimal as D
from decimal import Decimal as _D

FAKE_CHEAPEST_OFFER = {
    "itemId": "1001",
    "subject": "Garrafa Termica 750ml Inox",
    "targetSalePrice": "59.90",
    "orders": "1200",
    "score": "4.7",
    "evaluateRate": "97%",
}

FAKE_CHEAPEST_CHEAPER = {
    "itemId": "1002",
    "subject": "Garrafa Termica 750ml de Inox",
    "targetSalePrice": "49.90",
    "orders": "3000",
    "score": "4.6",
    "evaluateRate": "98%",
}

FAKE_SEARCH = {
    "code": "0",
    "data": {"products": [FAKE_CHEAPEST_OFFER, FAKE_CHEAPEST_CHEAPER]},
}


class FakeAliExpress:
    """AliexpressClient stand-in at both seams the panel uses."""

    def __init__(self, products=None, product_get=None):
        self.products = products if products is not None else []
        self.product_get = product_get or {}
        self.calls = []

    def search_products(self, keywords, page_size=20, **_ignored):
        self.calls.append(("search", keywords, page_size))
        return {"code": "0", "data": {"products": self.products}}

    def freight_query(
        self, product_id, quantity=1, *, ship_to_country="BR",
        sku_id="", province="", language="pt_BR", locale="pt_BR",
        currency="BRL",
    ):
        # The real client's contract: builds queryDeliveryReq and
        # posts aliexpress.ds.freight.query.
        return self._post("aliexpress.ds.freight.query", {
            "queryDeliveryReq": __import__("json").dumps({
                "quantity": str(quantity),
                "shipToCountry": ship_to_country,
                "productId": str(product_id),
                "selectedSkuId": str(sku_id),
                "language": language, "locale": locale,
                "currency": currency,
                **({"province": province} if province else {}),
            }),
        })

    def _post(self, method, params):
        self.calls.append(("post", method, params))
        if method == "aliexpress.ds.product.get":
            raw = self.product_get.get(params.get("ship_to_country", ""))
            if raw is None:
                raise RuntimeError(f"no price for {params.get('ship_to_country')}")
            return raw
        if method == "aliexpress.ds.text.search":
            return {"code": "0", "data": {"products": self.products}}
        if method == "aliexpress.ds.freight.query":
            # Doc shape (1579): delivery_options with the code the
            # order needs + the fee in the QUOTED currency.
            return {"code": "0", "result": {
                "code": "200", "success": True, "msg": "ok",
                "delivery_options": [{
                    "code": "CAINIAO_STD", "company": "CAINIAO",
                    "shipping_fee_cent": "3.00",
                    "shipping_fee_currency": "USD",
                    "min_delivery_days": 5, "max_delivery_days": 12,
                    "tracking": "true", "free_shipping": "false",
                    "ship_from_country": "CN",
                }],
            }}
        return {"code": "0"}



class _Conn:
    """The hub's ApiConnection shape for tests."""

    def __init__(self, client):
        self.client = client


def _fake_cheapest() -> FakeAliExpress:
    return FakeAliExpress(
        products=[FAKE_CHEAPEST_OFFER, FAKE_CHEAPEST_CHEAPER]
    )


def _two_market_prices() -> dict:
    """Cheap in BR, expensive in US — a real arbitrage."""
    return {
        "BR": {
            "code": "0",
            "result": {
                "ae_item_sku_info_dtos": [{"offer_sale_price": "50.00"}],
                "logistics_info_dto": {"delivery_time": 5},
            },
        },
        "US": {
            "code": "0",
            "result": {
                "ae_item_sku_info_dtos": [{"offer_sale_price": "20.00"}],
                "logistics_info_dto": {"delivery_time": 12},
            },
        },
    }


TS_CLUSTER_KEYS = {
    "offers", "cheapest", "best_offer", "savings_cents", "savings_percent",
}
TS_OFFER_KEYS = {
    "product_id", "title", "price_cents", "rating", "orders_count",
    "health", "store_name", "shipping_days",
}
TS_OPPORTUNITY_KEYS = {
    "product_id", "title", "buy_market", "sell_market",
    "spread_percent", "shipping_cost_cents", "net_margin_cents",
    "commission_percent", "freight_known", "fx_real", "viable",
}
TS_BENCHMARK_KEYS = {
    "sku", "supplier", "cost_cents", "minimum_viable_price_cents",
    "market_price_cents", "verdict", "margin_at_market_cents", "headroom_cents",
}
TS_CASH_FLOW_KEYS = {
    "sale_price_cents", "channel", "marketplace_commission_cents",
    "payment_processing_cents", "supplier_cost_cents",
    "freight_cents", "landed_cost_cents",
    "supplier_payment_fee_cents", "gross_margin_cents", "net_margin_cents",
    "net_margin_percent", "pay_supplier_day", "receive_payment_day_min",
    "receive_payment_day_max", "capital_gap_days", "working_capital_cents",
    "return_provision_cents", "withdrawal_fee_cents", "final_pocket_cents",
}


class TestCheapestSearch:
    def test_groups_the_same_product(self, admin_client, monkeypatch):
        monkeypatch.setattr(
            "mape.api.hub.aliexpress_client_for",
            lambda u, s, d: _Conn(_fake_cheapest()),
        )
        response = admin_client.post(
            "/v1/catalog/search", json={"keyword": "garrafa termica"}
        )

        assert response.status_code == 200, response.text
        groups = response.json()
        assert len(groups) == 1
        group = groups[0]
        assert set(group) == TS_CLUSTER_KEYS
        assert len(group["offers"]) == 2
        assert set(group["offers"][0]) == TS_OFFER_KEYS
        assert group["cheapest"]["price_cents"] == 4990
        assert group["savings_cents"] == 1000
        assert group["savings_percent"] > 0
        assert group["offers"][0]["health"]["status"] in (
            "alive", "warning", "dead",
        )

    def test_403_without_any_api_connected(self, admin_client, monkeypatch):
        monkeypatch.setattr("mape.api.hub.load_env", lambda: {})
        response = admin_client.post(
            "/v1/catalog/search", json={"keyword": "garrafa termica"}
        )

        assert response.status_code == 403
        assert "configure" in response.json()["detail"]

    def test_operator_is_forbidden(self, operator_client):
        response = operator_client.post(
            "/v1/catalog/search", json={"keyword": "garrafa termica"}
        )
        assert response.status_code == 403

    def test_keyword_longer_than_128_is_422(self, admin_client):
        # the panel slices to 128 — this pins the backend contract it relies on
        response = admin_client.post(
            "/v1/catalog/search", json={"keyword": "x" * 129}
        )
        assert response.status_code == 422

    def test_session_is_required(self, client):
        response = client.post(
            "/v1/catalog/search", json={"keyword": "garrafa termica"}
        )
        assert response.status_code == 401

    def test_search_is_audited(self, admin_client, monkeypatch):
        monkeypatch.setattr(
            "mape.api.hub.aliexpress_client_for",
            lambda u, s, d: _Conn(_fake_cheapest()),
        )
        admin_client.post("/v1/catalog/search", json={"keyword": "garrafa"})

        events = admin_client.get("/v1/audit").json()["events"]
        search = [e for e in events if e["operation"] == "cheapest_search"]
        assert search, "the search left no audit trail"
        assert search[-1]["user"] == "owner@loja.com"
        assert search[-1]["detail"]["keyword"] == "garrafa"


class TestArbitrageSearch:
    @staticmethod
    def _fake() -> FakeAliExpress:
        return FakeAliExpress(
            products=[{
                "itemId": "2001",
                "subject": "Fone Bluetooth Pro",
                "targetSalePrice": "9.90",
                "orders": "5000",
                "score": "4.8",
            }],
            product_get=_two_market_prices(),
        )

    @staticmethod
    def _fx_stub():
        """A live-FX stand-in: deterministic, hermetic (the real
        FxService dials the network — unit tests never do)."""

        class FakeFx:
            def rates_to(self, quote, bases):
                table = {"BRL": D("1"), "USD": D("5.50"), "EUR": D("6.00")}
                return {b: table.get(b, D("1")) for b in bases}

            def rate(self, base, quote):
                table = {"BRL": D("1"), "USD": D("5.50"), "EUR": D("6.00")}
                from mape.market.fx import FxQuote
                return FxQuote(base, quote, table.get(base, D("1")),
                               __import__("time").time(), "stub")

        return FakeFx()

    def test_finds_the_spread(self, admin_client, monkeypatch):
        monkeypatch.setattr(
            "mape.api.hub.aliexpress_client_for",
            lambda u, s, d: _Conn(self._fake()),
        )
        admin_client.app.state.mape.fx = self._fx_stub()
        response = admin_client.post(
            "/v1/arbitrage/search",
            json={"keyword": "fone bluetooth", "buy": "BR", "sell": "US"},
        )

        assert response.status_code == 200, response.text
        rows = response.json()
        assert len(rows) == 1
        assert set(rows[0]) == TS_OPPORTUNITY_KEYS
        assert rows[0]["buy_market"]["country"] == "BR"
        assert rows[0]["sell_market"]["country"] == "US"
        assert rows[0]["buy_market"]["price"] == "50.00"
        # The honest math with LIVE fx (5.50), REAL freight (300¢ USD)
        # and the SINGLE commission source (8%):
        #   buy R$ 50 → $ 9.09 · sell $ 20 · spread 1091¢
        #   net = 1091 − 300 − 160 (8% of 2000) = 631¢ ≥ floor 300¢
        assert rows[0]["viable"] is True
        assert rows[0]["freight_known"] is True
        assert rows[0]["fx_real"] is True
        assert rows[0]["net_margin_cents"] == 631
        assert rows[0]["shipping_cost_cents"] == 300
        assert rows[0]["commission_percent"] == "8"

    def test_same_market_is_rejected(self, admin_client):
        response = admin_client.post(
            "/v1/arbitrage/search", json={"keyword": "fone", "buy": "US", "sell": "US"}
        )
        assert response.status_code == 422
        assert "differ" in response.json()["detail"]

    def test_unknown_market_is_rejected(self, admin_client):
        response = admin_client.post(
            "/v1/arbitrage/search", json={"keyword": "fone", "buy": "BR", "sell": "XX"}
        )
        assert response.status_code == 422
        assert "XX" in response.json()["detail"]

    def test_operator_is_forbidden(self, operator_client):
        response = operator_client.post(
            "/v1/arbitrage/search", json={"keyword": "fone bluetooth"}
        )
        assert response.status_code == 403


class TestBenchmark:
    def test_unknown_market_without_a_price(self, admin_client):
        response = admin_client.post(
            "/v1/benchmark", json={"keyword": "caneca"}
        )

        assert response.status_code == 200, response.text
        rows = response.json()
        assert rows, "the catalog keyword matched nothing"
        assert set(rows[0]) == TS_BENCHMARK_KEYS
        assert rows[0]["sku"] == "MUG-01"
        assert rows[0]["verdict"] == "unknown_market"
        assert rows[0]["market_price_cents"] is None
        assert rows[0]["minimum_viable_price_cents"] > 0

    def test_wins_against_a_generous_market(self, admin_client):
        response = admin_client.post(
            "/v1/benchmark", json={"keyword": "caneca", "market_price": "999,00"}
        )

        assert response.status_code == 200
        assert response.json()[0]["verdict"] == "can_win"

    def test_cannot_compete_below_the_floor(self, admin_client):
        response = admin_client.post(
            "/v1/benchmark", json={"keyword": "caneca", "market_price": "5,00"}
        )

        assert response.status_code == 200
        row = response.json()[0]
        assert row["verdict"] == "cannot_compete"
        assert row["headroom_cents"] < 0

    def test_invalid_price_is_422(self, admin_client):
        response = admin_client.post(
            "/v1/benchmark", json={"keyword": "caneca", "market_price": "free"}
        )
        assert response.status_code == 422

    def test_empty_keyword_is_422(self, admin_client):
        response = admin_client.post("/v1/benchmark", json={"keyword": ""})
        assert response.status_code == 422

    def test_operator_is_forbidden(self, operator_client):
        response = operator_client.post("/v1/benchmark", json={"keyword": "caneca"})
        assert response.status_code == 403


class TestCashFlow:
    def test_matches_the_calculation_module(self, admin_client):
        from mape.market.cash_flow import Channel, calculate_cash_flow

        expected = calculate_cash_flow(10000, 3000, Channel.MERCADO_LIVRE)
        response = admin_client.post(
            "/v1/market/cash-flow",
            json={"sale_price_cents": 10000, "supplier_cost_cents": 3000},
        )

        assert response.status_code == 200, response.text
        body = response.json()
        assert set(body) == TS_CASH_FLOW_KEYS
        assert body["final_pocket_cents"] == expected.final_pocket_cents
        assert body["net_margin_cents"] == expected.net_margin_cents
        assert body["net_margin_percent"] == str(expected.net_margin_percent)
        assert body["channel"] == "Mercado Livre"

    def test_freight_joins_the_landed_cost(self, admin_client):
        """The panel can pass the REAL freight quote — it lands in the
        cost and every margin without hiding the product cost."""
        from mape.market.cash_flow import Channel, calculate_cash_flow

        expected = calculate_cash_flow(
            10000, 3000, Channel.MERCADO_LIVRE, freight_cents=500,
        )
        response = admin_client.post(
            "/v1/market/cash-flow",
            json={
                "sale_price_cents": 10000,
                "supplier_cost_cents": 3000,
                "freight_cents": 500,
            },
        )

        assert response.status_code == 200, response.text
        body = response.json()
        assert body["supplier_cost_cents"] == 3000    # product stays visible
        assert body["freight_cents"] == 500
        assert body["landed_cost_cents"] == 3500
        assert body["net_margin_cents"] == expected.net_margin_cents
        assert body["working_capital_cents"] == expected.working_capital_cents

    def test_own_store_has_no_marketplace_commission(self, admin_client):
        response = admin_client.post(
            "/v1/market/cash-flow",
            json={
                "sale_price_cents": 10000,
                "supplier_cost_cents": 3000,
                "channel": "own_store",
            },
        )

        assert response.status_code == 200
        body = response.json()
        assert body["marketplace_commission_cents"] == 0
        assert body["payment_processing_cents"] > 0

    def test_unknown_channel_is_422(self, admin_client):
        response = admin_client.post(
            "/v1/market/cash-flow",
            json={
                "sale_price_cents": 10000,
                "supplier_cost_cents": 3000,
                "channel": "shopee",
            },
        )
        assert response.status_code == 422
        assert "shopee" in response.json()["detail"]

    def test_free_sale_is_422(self, admin_client):
        response = admin_client.post(
            "/v1/market/cash-flow",
            json={"sale_price_cents": 0, "supplier_cost_cents": 3000},
        )
        assert response.status_code == 422

    def test_contador_may_run_it(self, contador_client):
        response = contador_client.post(
            "/v1/market/cash-flow",
            json={"sale_price_cents": 10000, "supplier_cost_cents": 3000},
        )
        assert response.status_code == 200

    def test_operator_is_forbidden(self, operator_client):
        response = operator_client.post(
            "/v1/market/cash-flow",
            json={"sale_price_cents": 10000, "supplier_cost_cents": 3000},
        )
        assert response.status_code == 403


class TestFxRate:
    """The catalog's BRL badge — live FX over HTTP (the service
    patched on state; unit tests never dial the network)."""

    def test_rate_with_source_and_age(self, admin_client):
        from mape.market.fx import FxQuote
        import time as _t

        class FakeFx:
            def rate(self, base, quote):
                return FxQuote(
                    base, quote, _D("5.4213"), _t.time(), "stub",
                )

        admin_client.app.state.mape.fx = FakeFx()
        r = admin_client.get("/v1/fx/rate", params={"base": "USD", "to": "BRL"})
        assert r.status_code == 200
        body = r.json()
        assert body["base"] == "USD" and body["quote"] == "BRL"
        assert body["rate"] == "5.4213"
        assert body["source"] == "stub"
        assert body["age_seconds"] < 5

    def test_offline_is_503_not_a_lie(self, admin_client):
        class DeadFx:
            def rate(self, base, quote):
                raise RuntimeError("sem câmbio")

        admin_client.app.state.mape.fx = DeadFx()
        r = admin_client.get("/v1/fx/rate", params={"base": "USD", "to": "BRL"})
        assert r.status_code == 503
