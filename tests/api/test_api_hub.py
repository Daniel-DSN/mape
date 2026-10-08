"""API hub tests — per-user keys, resolution chain, probe, OAuth
callback, and the multi-filter search. Everything hermetic: probes and
searches run on mocked transports, the suite never dials the network.

Proves:
1. Secrets are SEALED at rest (raw DB row carries no clear text)
2. The resolution chain: personal keys > admin system-fallback > 403
3. The probe classifies the platform's answers (bad key / bad sign /
   valid-but-unauthorized / unreachable)
4. The OAuth callback seals tokens in the authorizing user's row
5. Status NEVER echoes the secret — only a fingerprint
6. Search filters compose; suppliers aggregate; categories wrap
"""

import json

import httpx
import pytest

from mape.api.hub import (
    ApiNotConfigured,
    ProbeResult,
    aliexpress_client_for,
    test_keys as _probe,
)
from mape.gateway.aliexpress import AliexpressToken
from mape.persistence import UserApiStore


# ---------------------------------------------------------------- helpers

GOOD_KEYS = {"app_key": "123456", "app_secret": "a1b2c3d4e5f67890"}


def store_of(client) -> UserApiStore:
    return client.app.state.mape.user_apis


def save_keys_directly(client, user_id=1, tenant="default", **keys):
    body = {**GOOD_KEYS, **keys}
    return store_of(client).save_keys(
        user_id, tenant, "aliexpress",
        body["app_key"], body["app_secret"],
    )


def raw_row(client, user_id=1):
    from sqlalchemy import text

    engine = client.app.state.mape.engine
    with engine.connect() as conn:
        return conn.execute(text(
            "SELECT * FROM user_apis WHERE user_id = :u"
        ), {"u": user_id}).mappings().first()


def fake_search_response(products):
    return {"code": "0", "data": {"products": products}}


class FakeConnection:
    """The hub's ApiConnection shape, canned."""

    def __init__(self, client):
        self.client = client


class FakeSearchClient:
    def __init__(self, payload=None, error=None, by_country=None):
        self.payload = payload or fake_search_response([
            {"product_id": "100", "subject": "Caneca Preta",
             "targetSalePrice": "25.90", "orders": "3,000+", "score": 4.9,
             "image_urls": ["http://img/1.jpg"]},
            {"product_id": "101", "subject": "Caneca Branca",
             "targetSalePrice": "12.00", "orders": "12", "score": 4.0},
            {"product_id": "102", "subject": "Caneca Lenta",
             "targetSalePrice": "18.00", "orders": "500", "score": 4.5,
             "delivery_days_max": 40},
        ])
        # ship_to → payload: the compare tests give each market its
        # own price truth.
        self.by_country = by_country or {}
        self.error = error
        self.calls = []

    def search_products(self, keywords, page_size=20, ship_to="BR", **kw):
        self.calls.append((keywords, ship_to))
        if self.error:
            raise self.error
        return self.by_country.get(ship_to, self.payload)

    def query_seller_categories(self, category_id=0, **kw):
        return [{"category_id": 3, "name": "Casa & Jardim"}]


# ------------------------------------------------------------ store layer

class TestSealedAtRest:
    def test_secret_never_lands_in_clear_text(self, admin_client):
        save_keys_directly(admin_client)
        row = raw_row(admin_client)
        assert GOOD_KEYS["app_secret"] not in row["app_secret_enc"]
        assert row["app_key"] == GOOD_KEYS["app_key"]  # key isn't secret

    def test_tokens_seal_and_reload(self, admin_client):
        store = store_of(admin_client)
        save_keys_directly(admin_client)
        token_store = store.token_store(1, "aliexpress")
        token_store.save(AliexpressToken(
            access_token="acc-1", refresh_token="ref-1",
            account_id="acct-9", seller_id="seller-7",
            expires_in_seconds=86400, refresh_expires_in_seconds=172800,
        ))
        row = raw_row(admin_client)
        assert "acc-1" not in row["tokens_enc"]  # sealed
        loaded = token_store.load()
        assert loaded.access_token == "acc-1"
        assert loaded.seller_id == "seller-7"
        assert loaded.expires_in_seconds == 86400

    def test_token_persists_and_reloads_in_wall_clock(self, admin_client):
        """Stored in wall clock, loaded AS wall clock — any process,
        any instance: the gateway's default clock is ``time.time``,
        so the stamp needs no domain shift to survive restarts."""
        store = store_of(admin_client)
        save_keys_directly(admin_client)
        store.token_store(1, "aliexpress").save(AliexpressToken(
            access_token="acc", refresh_token="ref",
            expires_in_seconds=3600,
        ))
        sealed = json.loads(
            store._crypto.open(raw_row(admin_client)["tokens_enc"])
        )
        # wall stamp is ~now (not a monotonic-from-boot value)
        import time as _t
        assert abs(_t.time() - sealed["obtained_at_wall"]) < 10
        token = store.token_store(1, "aliexpress").load()
        elapsed = _t.time() - token.obtained_at
        assert 0 <= elapsed < 10

    def test_status_hint_only_never_the_secret(self, admin_client, monkeypatch):
        monkeypatch.setattr(
            "mape.api.routers.apis.test_keys",
            lambda k, s, transport=None: ProbeResult(True, "ok"),
        )
        admin_client.put("/v1/apis/aliexpress/keys", json=GOOD_KEYS)
        body = admin_client.get("/v1/apis/aliexpress/status").json()
        assert GOOD_KEYS["app_secret"] not in json.dumps(body)
        assert body["app_secret_hint"].startswith("a1b")


# ------------------------------------------------------ resolution chain

class TestResolutionChain:
    def test_personal_keys_win_over_everything(self, admin_client, monkeypatch):
        monkeypatch.setattr(
            "mape.api.hub.load_env",
            lambda: {"MAPE_AE_APP_KEY": "system-key",
                     "MAPE_AE_APP_SECRET": "system-secret"},
        )
        save_keys_directly(admin_client)
        state = admin_client.app.state.mape

        me = state.users.find_by_google_sub("admin-sub")
        conn = aliexpress_client_for(me, state.user_apis, state.data_dir)
        assert conn.source == "user"
        assert conn.client._app_key == GOOD_KEYS["app_key"]

    def test_admin_without_keys_uses_system_fallback(
        self, admin_client, monkeypatch,
    ):
        monkeypatch.setattr(
            "mape.api.hub.load_env",
            lambda: {"MAPE_AE_APP_KEY": "system-key",
                     "MAPE_AE_APP_SECRET": "system-secret"},
        )
        state = admin_client.app.state.mape

        me = state.users.find_by_google_sub("admin-sub")
        conn = aliexpress_client_for(me, state.user_apis, state.data_dir)
        assert conn.source == "system-fallback"
        assert conn.client._app_key == "system-key"

    def test_operator_without_keys_is_not_configured(
        self, operator_client, monkeypatch,
    ):
        monkeypatch.setattr(
            "mape.api.hub.load_env",
            lambda: {"MAPE_AE_APP_KEY": "system-key",
                     "MAPE_AE_APP_SECRET": "system-secret"},
        )
        state = operator_client.app.state.mape

        me = state.users.find_by_google_sub("op-sub")
        with pytest.raises(ApiNotConfigured):
            aliexpress_client_for(me, state.user_apis, state.data_dir)

    def test_operator_with_own_keys_is_connected(self, operator_client):
        # the operator saves THEIR keys → they get THEIR client
        me = operator_client.app.state.mape.users.find_by_google_sub("op-sub")
        operator_client.app.state.mape.user_apis.save_keys(
            me.id, "default", "aliexpress", "op-key-111", "op-secret-999",
        )
        conn = aliexpress_client_for(
            me, operator_client.app.state.mape.user_apis,
            operator_client.app.state.mape.data_dir,
        )
        assert conn.source == "user"
        assert conn.client._app_key == "op-key-111"


# ----------------------------------------------------------- the probe

def transport_with(payload):
    return httpx.MockTransport(lambda request: httpx.Response(200, json=payload))


class TestProbeClassifier:
    def test_unknown_app_key(self):
        probe = _probe(
            "999", "secret-123",
            transport=transport_with({
                "code": "isv.app-key-not-exist",
                "message": "Invalid app key",
            }),
        )
        assert probe.keys_valid is False
        assert "app key" in probe.verdict

    def test_wrong_secret_signature(self):
        probe = _probe(
            "123456", "wrong-secret",
            transport=transport_with({
                "code": "isv.sign-mismatch",
                "message": "Sign does not match",
            }),
        )
        assert probe.keys_valid is False
        assert "secret" in probe.verdict

    def test_valid_keys_token_complaint(self):
        # The probe's fake code is REFUSED (after the sign was
        # accepted) — the empty-token answer is the platform saying
        # "keys fine, code bad": that is a VALID verdict.
        probe = _probe(
            "123456", "good-secret",
            transport=transport_with({"access_token": ""}),
        )
        assert probe.keys_valid is True
        assert "autorize" in probe.verdict

    def test_platform_unreachable(self):
        def boom(request):
            raise httpx.ConnectError("no route to host")

        probe = _probe(
            "123456", "good-secret", transport=httpx.MockTransport(boom),
        )
        assert probe.keys_valid is False
        assert probe.reachable is False


# ------------------------------------------------------------- endpoints

class TestKeysEndpoints:
    def test_save_probes_then_seals(self, admin_client, monkeypatch):
        monkeypatch.setattr(
            "mape.api.routers.apis.test_keys",
            lambda k, s, transport=None: ProbeResult(
                True, "chaves válidas — autorize para conectar",
            ),
        )
        r = admin_client.put("/v1/apis/aliexpress/keys", json=GOOD_KEYS)
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["configured"] is True
        assert body["keys_valid"] is True
        assert body["app_key"] == "123456"

    def test_save_refuses_invalid_keys(self, admin_client, monkeypatch):
        monkeypatch.setattr(
            "mape.api.routers.apis.test_keys",
            lambda k, s, transport=None: ProbeResult(
                False, "app secret incorreto (assinatura não bate)",
            ),
        )
        r = admin_client.put("/v1/apis/aliexpress/keys", json=GOOD_KEYS)
        assert r.status_code == 409
        assert "secret" in r.json()["detail"]
        # nothing was saved
        assert admin_client.get("/v1/apis/aliexpress/status").json()[
            "configured"
        ] is False

    def test_test_endpoint_404_without_saved_keys(self, admin_client, monkeypatch):
        monkeypatch.setattr(
            "mape.api.routers.apis.test_keys",
            lambda k, s, transport=None: ProbeResult(True, "ok"),
        )
        r = admin_client.post("/v1/apis/aliexpress/test")
        assert r.status_code == 404

    def test_test_endpoint_probes_saved_keys(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        seen = {}

        def fake_probe(k, s, transport=None):
            seen["k"], seen["s"] = k, s
            return ProbeResult(True, "ok")

        monkeypatch.setattr("mape.api.routers.apis.test_keys", fake_probe)
        r = admin_client.post("/v1/apis/aliexpress/test")
        assert r.status_code == 200
        assert r.json()["keys_valid"] is True
        assert seen["k"] == GOOD_KEYS["app_key"]
        assert seen["s"] == GOOD_KEYS["app_secret"]

    def test_authorize_url_uses_the_users_keys(self, admin_client):
        save_keys_directly(admin_client)
        r = admin_client.get("/v1/apis/aliexpress/authorize-url")
        assert r.status_code == 200
        body = r.json()
        assert "client_id=123456" in body["url"]
        assert body["redirect_uri"].endswith("/v1/apis/aliexpress/callback")

    def test_disconnect_wipes_the_row(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        r = admin_client.delete("/v1/apis/aliexpress")
        assert r.status_code == 200
        assert r.json()["disconnected"] is True
        assert raw_row(admin_client) is None


class TestOAuthCallback:
    def test_callback_exchanges_and_seals_tokens(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)

        class FakeClient:
            def __init__(self, app_key, app_secret, store=None):
                self.store = store

            def create_token(self, code, uuid=""):
                assert code == "the-code"
                token = AliexpressToken(
                    access_token="acc-new", refresh_token="ref-new",
                    account_id="acct-1", seller_id="seller-42",
                    expires_in_seconds=86400,
                    refresh_expires_in_seconds=172800,
                )
                self.store.save(token)  # the real client persists too
                return token

        monkeypatch.setattr(
            "mape.api.routers.apis.AliexpressClient", FakeClient,
        )
        r = admin_client.get(
            "/v1/apis/aliexpress/callback",
            params={"code": "the-code"},
            follow_redirects=False,
        )
        assert r.status_code in (302, 307), r.text
        assert "aliexpress=connected" in r.headers["location"]
        row = admin_client.get("/v1/apis/aliexpress/status").json()
        assert row["authorized"] is True
        assert row["seller_id"] == "seller-42"
        assert row["status"] == "connected"

    def test_callback_without_code_redirects_with_reason(self, admin_client):
        r = admin_client.get(
            "/v1/apis/aliexpress/callback",
            follow_redirects=False,
        )
        assert r.status_code in (302, 307)
        assert "reason=no-code" in r.headers["location"]


class TestLiveCheck:
    def test_check_marks_connected_on_live_answer(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        monkeypatch.setattr(
            "mape.api.routers.apis.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(FakeSearchClient()),
        )
        r = admin_client.post("/v1/apis/aliexpress/check")
        assert r.status_code == 200
        body = r.json()
        assert body["live"] is True
        assert admin_client.get("/v1/apis/aliexpress/status").json()[
            "status"
        ] == "connected"

    def test_check_reports_token_needs_authorize(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        monkeypatch.setattr(
            "mape.api.routers.apis.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(
                FakeSearchClient(error=RuntimeError("no token"))
            ),
        )
        r = admin_client.post("/v1/apis/aliexpress/check")
        assert r.status_code == 200
        body = r.json()
        assert body["live"] is False
        assert "autorize" in body["verdict"]


# ------------------------------------------------------- search & filters

class TestSearch:
    def test_search_filters_compose(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        fake = FakeSearchClient()
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(fake),
        )
        r = admin_client.get("/v1/aliexpress/search", params={
            "keyword": "caneca", "min_orders": "100", "max_ship_days": "30",
        })
        assert r.status_code == 200, r.text
        body = r.json()
        assert body["total"] == 3
        # 101 has 12 orders (cut by min_orders); 102 ships in 40 days
        assert body["filtered"] == 1
        assert body["products"][0]["sku"] == "AE-100"
        assert body["products"][0]["cost_cents"] == 2590
        assert body["products"][0]["orders_count"] == 3000

    def test_price_window(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(FakeSearchClient()),
        )
        r = admin_client.get("/v1/aliexpress/search", params={
            "keyword": "caneca", "min_price_cents": "1500",
            "max_price_cents": "2000",
        })
        body = r.json()
        assert body["filtered"] == 1
        assert body["products"][0]["product_id"] == "102"

    def test_suppliers_aggregate_from_the_raw(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        payload = fake_search_response([
            {"product_id": "1", "subject": "A", "targetSalePrice": "10.00",
             "storeId": "S1", "storeName": "Loja Boa", "orders": "2,000",
             "score": 4.8},
            {"product_id": "2", "subject": "B", "targetSalePrice": "20.00",
             "storeId": "S1", "storeName": "Loja Boa", "orders": "500",
             "score": 4.5},
            {"product_id": "3", "subject": "C", "targetSalePrice": "30.00",
             "storeId": "S2", "storeName": "Loja Nova", "orders": "80"},
        ])
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(
                FakeSearchClient(payload=payload)
            ),
        )
        r = admin_client.get("/v1/aliexpress/suppliers", params={
            "keyword": "caneca",
        })
        assert r.status_code == 200
        suppliers = r.json()
        assert len(suppliers) == 2
        top = suppliers[0]
        assert top["supplier_id"] == "S1"
        assert top["name"] == "Loja Boa"
        assert top["products_count"] == 2
        assert top["total_orders"] == 2500
        assert top["best_rating"] == 4.8
        assert top["cheapest_cents"] == 1000

    def test_suppliers_keep_anonymous_products(self, admin_client, monkeypatch):
        """No store identity in the payload → the PRODUCT is the
        supplier unit. The old fallback sat AFTER `continue` (dead
        code): every anonymous item silently vanished."""
        save_keys_directly(admin_client)
        payload = fake_search_response([
            {"product_id": "9", "subject": "Item Sem Loja",
             "targetSalePrice": "15.00", "orders": "300", "score": 4.1},
        ])
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(
                FakeSearchClient(payload=payload)
            ),
        )
        r = admin_client.get("/v1/aliexpress/suppliers",
                             params={"keyword": "caneca"})
        assert r.status_code == 200
        suppliers = r.json()
        assert len(suppliers) == 1
        assert suppliers[0]["supplier_id"] == "p:9"
        assert suppliers[0]["products_count"] == 1
        assert suppliers[0]["cheapest_cents"] == 1500

    def test_categories_wrap_the_tree(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(FakeSearchClient()),
        )
        r = admin_client.get("/v1/aliexpress/categories", params={
            "parent_id": 0,
        })
        assert r.status_code == 200
        body = r.json()
        assert body["parent_id"] == 0
        assert body["children"][0]["name"] == "Casa & Jardim"

    def test_search_without_keys_is_403(self, operator_client):
        r = operator_client.get("/v1/aliexpress/search", params={
            "keyword": "caneca",
        })
        assert r.status_code == 403
        assert "configure" in r.json()["detail"]


class TestHubHealth:
    def test_hub_lists_every_provider(self, admin_client):
        save_keys_directly(admin_client)
        r = admin_client.get("/v1/apis")
        assert r.status_code == 200
        providers = r.json()
        assert providers[0]["provider"] == "aliexpress"
        assert providers[0]["configured"] is True


# ═══════════════════════════════════════════════════════════════════
# Countries & the global compare
# ═══════════════════════════════════════════════════════════════════

class TestCountrySelection:
    def test_countries_menu_drives_the_dropdown(self, admin_client):
        r = admin_client.get("/v1/aliexpress/countries")
        assert r.status_code == 200
        menu = r.json()
        codes = {c["code"] for c in menu}
        assert {"BR", "US", "DE", "PT"} <= codes
        br = next(c for c in menu if c["code"] == "BR")
        assert br["name"] == "Brasil" and br["home"] is True

    def test_search_forwards_the_market_to_the_platform(
        self, admin_client, monkeypatch,
    ):
        save_keys_directly(admin_client)
        fake = FakeSearchClient()
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(fake),
        )
        r = admin_client.get("/v1/aliexpress/search", params={
            "keyword": "caneca", "country": "US",
        })
        assert r.status_code == 200, r.text
        # the platform saw the selected market, not a hardcoded BR
        assert fake.calls and fake.calls[0] == ("caneca", "US")

    def test_search_rejects_unknown_market(self, admin_client):
        r = admin_client.get("/v1/aliexpress/search", params={
            "keyword": "caneca", "country": "XX",
        })
        assert r.status_code == 422
        assert "mercado desconhecido" in r.json()["detail"]

    def test_suppliers_forwards_the_market(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        fake = FakeSearchClient()
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(fake),
        )
        r = admin_client.get("/v1/aliexpress/suppliers", params={
            "keyword": "caneca", "country": "DE",
        })
        assert r.status_code == 200
        assert fake.calls and fake.calls[0] == ("caneca", "DE")


class TestGlobalCompare:
    @staticmethod
    def _two_market_payloads():
        """The same product, two price truths: cheap in DE, dear in BR.
        Product 900 exists ONLY in BR — one market, no comparison."""
        def priced(price, days, only_br=False):
            products = [
                {"product_id": "100", "subject": "Caneca Global",
                 "targetSalePrice": price, "orders": "1,000",
                 "score": 4.7, "delivery_days_max": days,
                 "image_urls": ["http://img/g.jpg"]},
            ]
            if only_br:
                products.append({
                    "product_id": "900", "subject": "Só no Brasil",
                    "targetSalePrice": "30.00", "orders": "10",
                })
            return fake_search_response(products)
        return {
            "BR": priced("25.90", 20, only_br=True),
            "DE": priced("18.00", 12),
            "US": priced("32.00", 9),
        }

    def test_grid_joins_prices_per_country(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        fake = FakeSearchClient(by_country=self._two_market_payloads())
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(fake),
        )
        r = admin_client.get("/v1/aliexpress/compare", params={
            "keyword": "caneca", "countries": "BR,DE,US",
        })
        assert r.status_code == 200, r.text
        body = r.json()

        # every selected market was dialed exactly once
        assert sorted(c for _, c in fake.calls) == ["BR", "DE", "US"]
        assert body["countries"] == ["BR", "DE", "US"]

        rows = {row["product_id"]: row for row in body["rows"]}
        # the product present in ALL three markets carries the grid
        grid = rows["100"]
        assert grid["countries_found"] == 3
        assert grid["offers"]["BR"]["cost_cents"] == 2590
        assert grid["offers"]["DE"]["cost_cents"] == 1800
        assert grid["offers"]["US"]["cost_cents"] == 3200
        # the cheapest market and the honest spread
        assert grid["cheapest_country"] == "DE"
        assert grid["cheapest_cents"] == 1800
        assert grid["priciest_cents"] == 3200
        assert grid["spread_percent"] == 77.8  # (3200-1800)/1800

        # one-market products are NOT a comparison — excluded
        assert "900" not in rows

    def test_compare_sorts_by_breadth_then_spread(
        self, admin_client, monkeypatch,
    ):
        save_keys_directly(admin_client)
        fake = FakeSearchClient(by_country=self._two_market_payloads())
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(fake),
        )
        r = admin_client.get("/v1/aliexpress/compare", params={
            "keyword": "caneca", "countries": "BR,DE",
        })
        rows = r.json()["rows"]
        # only products in BOTH markets survive, sorted by spread
        assert all(row["countries_found"] >= 2 for row in rows)
        spreads = [row["spread_percent"] for row in rows]
        assert spreads == sorted(spreads, reverse=True)

    def test_compare_caps_at_five_markets(self, admin_client, monkeypatch):
        save_keys_directly(admin_client)
        fake = FakeSearchClient()
        monkeypatch.setattr(
            "mape.api.routers.ae_search.aliexpress_client_for",
            lambda user, store, data_dir: FakeConnection(fake),
        )
        r = admin_client.get("/v1/aliexpress/compare", params={
            "keyword": "caneca",
            "countries": "BR,US,DE,PT,ES,FR,IT",  # 7 sent, 5 honored
        })
        assert r.status_code == 200
        assert len(r.json()["countries"]) == 5

    def test_compare_rejects_unknown_market(self, admin_client):
        r = admin_client.get("/v1/aliexpress/compare", params={
            "keyword": "caneca", "countries": "BR,ZZ",
        })
        assert r.status_code == 422
