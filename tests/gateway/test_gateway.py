"""Gateway tests — OAuth flow and HTTP client, zero network.

Every HTTP call is mocked with httpx.MockTransport. The tests prove
the gateway handles: successful exchange, refresh, 401 auto-retry,
429 backoff, and error mapping.
"""

import httpx
import pytest

from mape.gateway.http import GatewayClient, GatewayError
from mape.gateway.oauth import OAuthCredentials, OAuthFlow, TokenPair
from mape.security import Vault


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


class MemoryStore:
    """In-memory token store for tests."""

    def __init__(self):
        self._tokens = None

    def save_tokens(self, tokens):
        self._tokens = tokens

    def load_tokens(self):
        return self._tokens

    def clear_tokens(self):
        self._tokens = None


CREDENTIALS = OAuthCredentials(
    client_id="123456789",
    client_secret="secret-key-for-tests",
    redirect_uri="https://tunnel.example.com/callback",
)


# ---------------------------------------------------------------------------
# OAuth tests
# ---------------------------------------------------------------------------


def test_authorization_url_contains_credentials():
    store = MemoryStore()
    flow = OAuthFlow(CREDENTIALS, store)
    url = flow.authorization_url()

    assert "auth.mercadolivre.com.br/authorization" in url
    assert "client_id=123456789" in url
    assert "response_type=code" in url


def test_exchange_code_stores_tokens():
    """The flow exchanges the code and the store receives the tokens."""
    store = MemoryStore()

    def handler(request: httpx.Request) -> httpx.Response:
        assert "authorization_code" in request.content.decode()
        return httpx.Response(200, json={
            "access_token": "APP_USR-abc",
            "refresh_token": "TG-def-123",
            "user_id": 42,
            "expires_in": 21600,
        })

    flow = OAuthFlow(CREDENTIALS, store, transport=httpx.MockTransport(handler))
    tokens = flow.exchange_code("TG-authorization-code")

    assert tokens.access_token == "APP_USR-abc"
    assert tokens.user_id == 42
    assert store.load_tokens() == tokens


def test_refresh_stores_new_tokens():
    store = MemoryStore()

    def handler(request: httpx.Request) -> httpx.Response:
        body = request.content.decode()
        assert "refresh_token" in body
        return httpx.Response(200, json={
            "access_token": "NEW-token",
            "refresh_token": "TG-new-refresh",
            "user_id": 42,
        })

    flow = OAuthFlow(CREDENTIALS, store, transport=httpx.MockTransport(handler))
    tokens = flow.refresh("old-refresh-token")

    assert tokens.access_token == "NEW-token"
    assert store.load_tokens().access_token == "NEW-token"


def test_oauth_error_raises_permission_error():
    store = MemoryStore()

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, json={"error": "invalid_grant"})

    flow = OAuthFlow(CREDENTIALS, store, transport=httpx.MockTransport(handler))
    with pytest.raises(PermissionError, match="400"):
        flow.exchange_code("bad-code")


# ---------------------------------------------------------------------------
# Gateway client tests
# ---------------------------------------------------------------------------


def _make_client(store, handler, sleep=lambda s: None, **kwargs):
    refresh_fn = lambda rt: store.save_tokens(TokenPair("refreshed-token", rt))
    return GatewayClient(store, refresh_fn, transport=httpx.MockTransport(handler), sleep=sleep, **kwargs)


def test_client_get_with_auth_header():
    store = MemoryStore()
    store.save_tokens(TokenPair(access_token="test-token", refresh_token="rt"))

    captured_headers = {}

    def handler(request: httpx.Request) -> httpx.Response:
        captured_headers.update(request.headers)
        return httpx.Response(200, json={"id": 42})

    client = _make_client(store, handler)
    result = client.get("/users/me")

    assert result == {"id": 42}
    assert captured_headers["authorization"] == "Bearer test-token"


def test_client_no_tokens_raises():
    store = MemoryStore()  # empty

    def handler(request):
        return httpx.Response(200)

    client = _make_client(store, handler)
    with pytest.raises(GatewayError, match="no tokens"):
        client.get("/anything")


def test_client_401_auto_refreshes_and_retries():
    store = MemoryStore()
    store.save_tokens(TokenPair(access_token="expired", refresh_token="rt"))

    call_count = [0]

    def handler(request: httpx.Request) -> httpx.Response:
        call_count[0] += 1
        auth = request.headers.get("authorization", "")
        if "expired" in auth:
            return httpx.Response(401, json={"message": "token expired"})
        return httpx.Response(200, json={"refreshed": True})

    client = _make_client(store, handler)
    result = client.get("/orders")

    assert result == {"refreshed": True}
    assert call_count[0] == 2  # first failed, second succeeded
    assert store.load_tokens().access_token == "refreshed-token"


def test_client_429_waits_and_retries():
    store = MemoryStore()
    store.save_tokens(TokenPair(access_token="ok", refresh_token="rt"))

    sleeps = []

    def handler(request: httpx.Request) -> httpx.Response:
        if "retry-count" not in str(sleeps):
            sleeps.append("retry-count")
            return httpx.Response(429, headers={"Retry-After": "0.01"})
        return httpx.Response(200, json={"done": True})

    client = _make_client(store, handler, sleep=sleeps.append)
    result = client.get("/items")

    assert result == {"done": True}
    assert len(sleeps) == 2  # the sleep was called


def test_client_error_maps_to_gateway_error():
    store = MemoryStore()
    store.save_tokens(TokenPair(access_token="ok", refresh_token="rt"))

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"message": "not found"})

    client = _make_client(store, handler)
    with pytest.raises(GatewayError) as exc_info:
        client.get("/nonexistent")
    assert exc_info.value.status_code == 404


# ---------------------------------------------------------------------------
# Vault tests
# ---------------------------------------------------------------------------


def test_vault_roundtrip(tmp_path):
    vault = Vault(tmp_path / "tokens.json")

    tokens = TokenPair(access_token="abc", refresh_token="rt", user_id=42)
    vault.save_tokens(tokens)

    loaded = vault.load_tokens()
    assert loaded == tokens

    vault.clear_tokens()
    assert vault.load_tokens() is None


def test_vault_corrupt_file_returns_none(tmp_path):
    vault = Vault(tmp_path / "tokens.json")
    vault._path.parent.mkdir(parents=True, exist_ok=True)
    vault._path.write_text("not json at all")

    assert vault.load_tokens() is None


def test_vault_status_never_shows_token(tmp_path):
    vault = Vault(tmp_path / "tokens.json")
    vault.save_tokens(TokenPair(access_token="SECRET-TOKEN", refresh_token="rt"))

    status = vault.status()
    assert "SECRET-TOKEN" not in str(status)
    assert status["connected"] is True
    assert status["has_refresh_token"] is True
