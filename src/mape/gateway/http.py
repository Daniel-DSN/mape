"""Gateway HTTP client — authenticated, budgeted, cached requests to ML.

This is the ONLY module that makes HTTP calls to Mercado Livre.
It injects the Authorization header, enforces the request budget,
serves cached GET responses, handles rate limits (429 with backoff),
and maps HTTP errors to clear Python exceptions.

The caller (translator layer) never touches httpx directly — it calls
``get(path, params)`` and receives raw JSON.

Protection layers (in order):
1. ResponseCache: same GET within TTL → cached (no network)
2. RequestBudget: over the session cap → BudgetExhausted (no network)
3. 401 → auto-refresh and retry ONCE
4. 429 → wait Retry-After and retry ONCE
"""

from __future__ import annotations

import time
from typing import Any, Callable

import httpx

from .budget import RequestBudget
from .oauth import TokenPair, TokenStore
from .response_cache import ResponseCache


class GatewayError(Exception):
    """A clear, actionable error from the ML API."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class RateLimitError(GatewayError):
    """ML hit us with 429 — too many requests."""

    def __init__(self, retry_after_seconds: float) -> None:
        super().__init__(
            f"rate limited — retry after {retry_after_seconds}s",
            status_code=429,
        )
        self.retry_after_seconds = retry_after_seconds


class GatewayClient:
    """Authenticated, budgeted, cached HTTP client for the ML API.

    Three protections guard every request:
    - Cache: repeated GETs within TTL never touch the network
    - Budget: over the session cap → BudgetExhausted (fail loud)
    - Auto-refresh: 401 → new token → retry ONCE
    """

    BASE_URL = "https://api.mercadolibre.com"

    def __init__(
        self,
        store: TokenStore,
        refresh_fn: Callable[[str], TokenPair],
        transport: httpx.BaseTransport | None = None,
        budget: RequestBudget | None = None,
        cache: ResponseCache | None = None,
        max_retries: int = 3,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._store = store
        self._refresh_fn = refresh_fn
        self._transport = transport
        self._budget = budget or RequestBudget(max_requests=10_000)
        self._cache = cache or ResponseCache(ttl_seconds=300)
        self._max_retries = max_retries
        self._sleep = sleep

    def get(self, path: str, params: dict | None = None) -> Any:
        """GET with cache + budget + auth injection."""
        # 1. Cache: already fetched within TTL?
        cached = self._cache.get(path, params)
        if cached is not None:
            return cached

        # 2. Budget: can we afford a network call?
        self._budget.consume()

        result = self._request("GET", path, params=params)

        # 3. Cache the result for future calls.
        self._cache.put(path, params, result)
        return result

    def post(self, path: str, json_body: dict | None = None) -> Any:
        """POST with budget + auth injection (never cached — side effects)."""
        self._budget.consume()
        return self._request("POST", path, json_body=json_body)

    def put(self, path: str, json_body: dict | None = None) -> Any:
        """PUT with auth injection — status changes (closing a
        listing), stock/price edits: side effects, never cached."""
        self._budget.consume()
        return self._request("PUT", path, json_body=json_body)

    def delete(self, path: str) -> Any:
        """DELETE with auth injection — closing a listing is a side
        effect too: never cached, budget consumed."""
        self._budget.consume()
        return self._request("DELETE", path)

    def protection_status(self) -> dict:
        """How much budget is left, how many entries cached."""
        return {
            "budget": self._budget.status(),
            "cache": self._cache.stats(),
        }

    # ------------------------------------------------------------ internals

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict | None = None,
        json_body: dict | None = None,
        _is_retry: bool = False,
    ) -> Any:
        tokens = self._store.load_tokens()
        if tokens is None:
            raise GatewayError(
                "no tokens stored — run `python -m mape auth` first"
            )

        with httpx.Client(
            base_url=self.BASE_URL,
            transport=self._transport,
            timeout=30.0,
        ) as client:
            response = client.request(
                method,
                path,
                params=params,
                json=json_body,
                headers={"Authorization": f"Bearer {tokens.access_token}"},
            )

        # 401: the access token expired — refresh and retry ONCE.
        if response.status_code == 401 and not _is_retry:
            if tokens.refresh_token:
                self._refresh_fn(tokens.refresh_token)
                return self._request(
                    method, path, params=params, json_body=json_body,
                    _is_retry=True,
                )
            raise GatewayError(
                "access token expired and no refresh token stored",
                status_code=401,
            )

        # 429: rate limited — wait and retry.
        if response.status_code == 429:
            retry_after = float(response.headers.get("Retry-After", "1"))
            if not _is_retry:
                self._sleep(retry_after)
                return self._request(
                    method, path, params=params, json_body=json_body,
                    _is_retry=True,
                )
            raise RateLimitError(retry_after)

        # Other errors: raise with the ML error message.
        if response.status_code >= 400:
            raise GatewayError(
                f"ML {method} {path} → {response.status_code}: "
                f"{response.text[:300]}",
                status_code=response.status_code,
            )

        # 204 or empty body: success with no content.
        if response.status_code == 204 or not response.content:
            return None
        return response.json()
