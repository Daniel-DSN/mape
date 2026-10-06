"""API hardening tests — the walls nobody sees until they break.

1. Rate limit: bursts get 429 with Retry-After (auth path is stricter)
2. Security headers on every response (nosniff, DENY, no-referrer)
3. OpenAPI documents the cookie scheme (docs are the contract)
4. Sessions never leak: no token in any response body
"""



class TestRateLimit:
    def test_burst_gets_429(self, client):
        """General endpoints: 120/min — a scripted burst hits the wall."""
        # First burst: 130 rapid requests — the tail of the burst
        # must be refused. The bucket starts FULL, so we drain it.
        statuses = []
        for _ in range(130):
            statuses.append(client.get("/health").status_code)
        assert 429 in statuses, "a burst must trip the limiter"
        assert statuses[0] == 200  # the first ones pass

    def test_429_carries_retry_after(self, client):
        for _ in range(150):
            response = client.get("/health")
        if response.status_code == 429:
            assert "retry-after" in {h.lower() for h in response.headers}
            assert response.json()["detail"] == "too many requests — slow down"

    def test_auth_path_is_stricter(self, client):
        """Login floods are refused after 10/minute — brute force wall."""
        statuses = []
        for _ in range(15):
            statuses.append(client.post(
                "/v1/auth/google", json={"credential": "test:x"}
            ).status_code)
        # The limiter kicks in BEFORE auth processing: 429s appear
        assert 429 in statuses


class TestSecurityHeaders:
    def test_headers_on_every_response(self, client):
        response = client.get("/health")
        headers = {k.lower(): v for k, v in response.headers.items()}
        assert headers["x-content-type-options"] == "nosniff"
        assert headers["x-frame-options"] == "DENY"
        assert headers["referrer-policy"] == "no-referrer"

    def test_headers_on_denied_too(self, client):
        """Even the refusals carry the armor."""
        response = client.get("/v1/products")
        headers = {k.lower(): v for k, v in response.headers.items()}
        assert headers["x-content-type-options"] == "nosniff"
        assert response.status_code == 401


class TestOpenApiContract:
    def test_openapi_documents_all_groups(self, admin_client):
        """The docs ARE the API contract for the future panel."""
        spec = admin_client.get("/openapi.json").json()
        paths = spec["paths"]
        for expected in (
            "/v1/auth/google", "/v1/auth/me", "/v1/users",
            "/v1/products", "/v1/products/source",
            "/v1/quarantine/{sku}/release", "/v1/orders",
            "/v1/orders/{order_id}/return", "/v1/reports/dre",
            "/v1/reports/trial-balance", "/v1/reports/control",
            "/v1/pdv/cart", "/v1/pdv/pay", "/v1/pdv/session",
            "/v1/pdv/session/open", "/v1/pdv/session/sangria",
            "/v1/pdv/session/close", "/v1/pdv/stock/{sku}",
            "/v1/scheduler/run-once", "/v1/audit", "/health",
        ):
            assert expected in paths, f"missing endpoint in docs: {expected}"

    def test_endpoint_count(self, admin_client):
        spec = admin_client.get("/openapi.json").json()
        assert len(spec["paths"]) >= 30


class TestTokenHygiene:
    def test_token_never_in_response_body(self, admin_client, verifier):
        """The session token lives ONLY in the Set-Cookie header."""
        verifier.add("fresh-sub", "fresh@loja.com")
        response = admin_client.post(
            "/v1/auth/google", json={"credential": "test:admin-sub"}
        )
        body_text = response.text
        cookie_value = admin_client.cookies.get("mape_session", "")
        assert cookie_value
        assert cookie_value not in body_text

    def test_audit_never_carries_tokens(self, admin_client, operator_client):
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "unit_price_cents": 2500},
        )
        operator_client.post("/v1/pdv/pay", json={"method": "pix"})
        events = admin_client.get("/v1/audit").json()["events"]
        raw = str(events)
        cookie_value = operator_client.cookies.get("mape_session", "")
        assert cookie_value not in raw


class TestDocsBehindTheAdminWall:
    """The API's own map — /docs, /redoc, /openapi.json — is nobody's
    map: 401 without an ADMIN session, invisible to whoever probes.
    (The test suite walks the schema headlessly via MAPE_TEST_MODE;
    these tests disarm that guard to prove the wall is real.)"""

    def test_docs_401_without_session(self, client, monkeypatch):
        monkeypatch.delenv("MAPE_TEST_MODE", raising=False)
        assert client.get("/openapi.json").status_code == 401
        assert client.get("/docs").status_code == 401
        assert client.get("/redoc").status_code == 401

    def test_docs_200_for_the_admin(self, admin_client, monkeypatch):
        monkeypatch.delenv("MAPE_TEST_MODE", raising=False)
        assert admin_client.get("/openapi.json").status_code == 200

    def test_docs_401_for_operator(self, operator_client, monkeypatch):
        monkeypatch.delenv("MAPE_TEST_MODE", raising=False)
        assert operator_client.get("/openapi.json").status_code == 401
