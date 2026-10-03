"""Alibaba/AliExpress gateway — GOP protocol (HMAC-SHA256 REST).

Mirrors the ML gateway pattern: the ONLY code that talks to AliExpress.
Implements the GOP protocol of the AliExpress Open Platform (research:
the official Java SDK, 2026 release):

    URL:     {BASE}/rest{method}  e.g. /rest/auth/token/create
    Query:   app_key, timestamp (ms), sign_method=sha256, partner_id,
             access_token (when present), sign
    Body:    the API parameters (form-encoded)
    Sign:    HMAC-SHA256(app_secret, method + sorted(non-empty params))
             → UPPERCASE hex  (confirmed by the official example:
             sign_method=sha256, sign = 64 uppercase hex chars — NOT
             the legacy MD5 IOP protocol)

Token flow: /auth/token/create with the OAuth code (uuid MUST be the
same value used in the authorization URL — omit it in both places).
Access tokens last 24h (sandbox and production); auto-refresh runs
BEFORE every call when near expiry.

The AliExpress Dropshipping API endpoints used by Mape:
- /auth/token/create               — exchange auth code for tokens
- /auth/token/refresh              — renew the access token
- aliexpress.ds.text.search        — search products by keyword
- aliexpress.ds.product.get        — product details (cost, stock, dims)
- aliexpress.ds.order.create       — place dropship order (ships to customer)
"""

from __future__ import annotations

import hashlib
import hmac
import time
from dataclasses import dataclass
from typing import Callable

import httpx


@dataclass(frozen=True)
class AlibabaToken:
    """The AliExpress token set (short-lived)."""

    access_token: str
    refresh_token: str
    account_id: str = ""
    seller_id: str = ""
    expires_in_seconds: int = 0
    refresh_expires_in_seconds: int = 0
    obtained_at: float = 0.0  # time.monotonic()


class AlibabaTokenStore:
    """Simple token cache (same injection pattern as the Vault)."""

    def __init__(self) -> None:
        self._token: AlibabaToken | None = None

    def save(self, token: AlibabaToken) -> None:
        self._token = AlibabaToken(
            **{**token.__dict__, "obtained_at": time.monotonic()}
        )

    def load(self) -> AlibabaToken | None:
        return self._token

    def clear(self) -> None:
        self._token = None


class FileAlibabaTokenStore(AlibabaTokenStore):
    """Persistent token store — 0600 JSON, survives restarts.

    Same interface as the in-memory store; the tokens land on disk
    so the scheduler and the CLI share the same session. NEVER store
    tokens anywhere else (no .env, no logs — the Redactor watches).
    """

    def __init__(self, path) -> None:
        super().__init__()
        import json
        from pathlib import Path

        self._path = Path(path)
        self._json = json
        if self._path.exists():
            try:
                data = self._json.loads(self._path.read_text(encoding="utf-8"))
                self._token = AlibabaToken(**data)
            except (ValueError, OSError, TypeError):
                self._token = None  # corrupted file = re-login, never crash

    def save(self, token: AlibabaToken) -> None:
        super().save(token)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "access_token": self._token.access_token,
            "refresh_token": self._token.refresh_token,
            "account_id": self._token.account_id,
            "seller_id": self._token.seller_id,
            "expires_in_seconds": self._token.expires_in_seconds,
            "refresh_expires_in_seconds": self._token.refresh_expires_in_seconds,
            "obtained_at": self._token.obtained_at,
        }
        self._path.write_text(
            self._json.dumps(payload, indent=2), encoding="utf-8"
        )
        import os

        os.chmod(self._path, 0o600)

    def clear(self) -> None:
        super().clear()
        if self._path.exists():
            self._path.unlink()


class AlibabaClient:
    """Signed HTTP client for the AliExpress Open Platform.

    GOP signing (sha256 — the platform's current protocol):
        1. Collect ALL params (system + API, excluding 'sign')
        2. Sort by key alphabetically, drop empty values
        3. Concatenate: method + key1value1key2value2...
        4. HMAC-SHA256(app_secret, that string) → UPPERCASE hex
    """

    BASE_URL = "https://api-sg.aliexpress.com"
    """The GOP REST gateway (Singapore — global default)."""

    def __init__(
        self,
        app_key: str,
        app_secret: str,
        store: AlibabaTokenStore | None = None,
        transport: httpx.BaseTransport | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._app_key = app_key
        self._app_secret = app_secret
        self._store = store or AlibabaTokenStore()
        self._transport = transport
        self._clock = clock

    # ------------------------------------------------------------------
    # Auth
    # ------------------------------------------------------------------

    def create_token(self, code: str, uuid: str = "") -> AlibabaToken:
        """Exchange an auth code for tokens (POST /auth/token/create).

        The uuid is optional and MUST equal the one used when
        generating the authorization URL — omit it in both places
        (the mismatch is the classic InvalidCode trap).
        """
        params = {"code": code}
        if uuid:
            params["uuid"] = uuid
        raw = self._post(
            method="/auth/token/create",
            api_params=params,
        )
        # Doc (authtokencreate): seller_id/account_id are TOP-LEVEL
        # fields of the token response — some builds nest them under
        # user_info, so accept both (the old shape silently lost the id).
        user_info = raw.get("user_info") or {}
        token = AlibabaToken(
            access_token=raw.get("access_token", ""),
            refresh_token=raw.get("refresh_token", ""),
            account_id=raw.get("account_id") or user_info.get("account_id", ""),
            seller_id=raw.get("seller_id") or user_info.get("seller_id", ""),
            expires_in_seconds=int(raw.get("expires_in", 0) or 0),
            refresh_expires_in_seconds=int(raw.get("refresh_expires_in", 0) or 0),
        )
        if not token.access_token:
            # The protocol answers HTTP 200 even on failure — an empty
            # token means the code was invalid/expired/consumed.
            raise PermissionError(
                "AliExpress refused the code (invalid, expired or "
                "already used) — generate a new one and try fast"
            )
        self._store.save(token)
        return token

    def refresh(self) -> AlibabaToken:
        """Refresh the access token (must happen before every expiry)."""
        current = self._store.load()
        if current is None:
            raise RuntimeError("no AliExpress token stored — call create_token first")
        raw = self._post(
            method="/auth/token/refresh",
            api_params={"refresh_token": current.refresh_token},
        )
        token = AlibabaToken(
            access_token=raw.get("access_token", ""),
            refresh_token=raw.get("refresh_token", current.refresh_token),
            account_id=current.account_id,
            seller_id=current.seller_id,
            expires_in_seconds=int(raw.get("expires_in", 0)),
            refresh_expires_in_seconds=int(raw.get("refresh_expires_in", 0)),
        )
        self._store.save(token)
        return token

    # ------------------------------------------------------------------
    # Dropshipping API
    # ------------------------------------------------------------------

    def search_products(
        self,
        keywords: str,
        page_size: int = 20,
        sort: str = "orders,desc",
    ) -> dict:
        """Search AliExpress products (aliexpress.ds.text.search).

        The GOP-era dropship search. `sort=orders,desc` ranks by REAL
        SALES — the best-sellers list ("campeões de vendas"): the
        products thousands of buyers already chose. Other options:
        min_price,asc | min_price,desc | comments,desc.

        local=pt_BR makes PT keywords search natively (research:
        en_US translated "caneca" into watering cans).
        """
        return self._post(
            method="aliexpress.ds.text.search",
            api_params={
                "keyWord": keywords,
                "local": "pt_BR",
                "countryCode": "BR",
                "currency": "BRL",
                "pageSize": str(page_size),
                "sortBy": sort,
            },
        )

    def get_product(self, product_id: str) -> dict:
        """Get product details (aliexpress.ds.product.get).

        Returns the FULL truth: per-SKU stock and prices, package
        dimensions (feeds the ML shipping quote), delivery time to
        Brazil, store ratings — everything the listing needs.

        Doc: ship_to_country and product_id are REQUIRED; the response
        language/currency ride `target_language`/`target_currency`
        (there is no `local` parameter on this endpoint).
        """
        return self._post(
            method="aliexpress.ds.product.get",
            api_params={
                "product_id": product_id,
                "ship_to_country": "BR",
                "target_currency": "BRL",
                "target_language": "pt_BR",
            },
        )


    def build_ds_order(
        self,
        out_order_id: str,
        product_id: int,
        sku_attr: str,
        quantity: int = 1,
        customer_name: str = "",
        country: str = "BR",
        province: str = "",
        city: str = "",
        address: str = "",
        zip_code: str = "",
        mobile_no: str = "",
        phone_country: str = "55",
        cpf: str = "",
        order_memo: str = "",
    ) -> dict:
        """Build the PROVEN DS order DTO (validated against live API 2026-10).

        Field names are EXACT — the API rejects anything else:
        - mobile_no (NOT phone)
        - province (full name: "California" not "CA"; "Minas Gerais" not "MG")
        - cpf (no dots: "03105468188" not "031.054.681-88")
        - param_place_order_request4_open_api_d_t_o (the underscores ARE real)

        The DTO holds ONLY out_order_id / logistics_address /
        product_items. `payment` and the other DS extras live in the
        SEPARATE `ds_extend_request` parameter (see place_order) —
        sending them inside the DTO is rejected as unknown fields.
        """
        logistics = {
            "contact_person": customer_name,
            "full_name": customer_name,
            "country": country,
            "province": province,
            "city": city,
            "address": address,
            "zip": zip_code,
            "mobile_no": mobile_no,
            "phone_country": phone_country,
        }
        if cpf:
            logistics["cpf"] = cpf
        return {
            "out_order_id": out_order_id,
            "logistics_address": logistics,
            "product_items": [{
                "product_id": product_id,
                "product_count": quantity,
                "sku_attr": sku_attr,
                "order_memo": order_memo,
            }],
        }

    def place_order(self, order_params: dict, currency: str = "") -> dict:
        """Place a dropship order — ships directly to the end customer.

        Two form parameters travel together:
        - param_place_order_request4_open_api_d_t_o — the order DTO
          (out_order_id, logistics_address, product_items)
        - ds_extend_request — DS extras; `payment.pay_currency` goes
          HERE (doc: ds_extend_request.payment), never in the DTO.

        out_order_id is the idempotency key: retries of the same order
        MUST reuse it or AE will double-charge.
        """
        # ensure_ascii=True: escaped accentuation survives composed JSON
        # (the DTO goes inside a form param — non-ASCII breaks the
        # server-side JSON decode → "missing parameter" lies)
        import json

        api_params = {
            "param_place_order_request4_open_api_d_t_o":
                json.dumps(order_params),  # ASCII only = safe
        }
        if currency:
            api_params["ds_extend_request"] = json.dumps(
                {"payment": {"pay_currency": currency}}
            )
        return self._post(
            method="aliexpress.ds.order.create",
            api_params=api_params,
        )

    # ------------------------------------------------------------------
    # GOP protocol (sha256)
    # ------------------------------------------------------------------

    def _sign(self, api_name: str, params: dict) -> str:
        """GOP: HMAC-SHA256 over method + sorted(non-empty params).

        No secret wrapping (that was the OLD IOP MD5 protocol) — the
        secret is the HMAC KEY now. Result: UPPERCASE hex.
        """
        items = sorted(
            (key, str(value)) for key, value in params.items() if str(value) != ""
        )
        plain = api_name + "".join(f"{key}{value}" for key, value in items)
        digest = hmac.new(
            self._app_secret.encode("utf-8"), plain.encode("utf-8"),
            hashlib.sha256,
        )
        return digest.hexdigest().upper()

    def _post(self, method: str, api_params: dict) -> dict:
        """Build a signed GOP REST request; return the parsed response.

        The system params ride the QUERY STRING; the API params go in
        the POST body — but BOTH are covered by the signature.
        """
        from urllib.parse import urlencode

        query: dict[str, str] = {
            "app_key": self._app_key,
            "timestamp": str(int(time.time() * 1000)),
            "sign_method": "sha256",
            "partner_id": "iop-sdk-java",
        }
        token = ""
        if not method.startswith("/auth/"):
            token = self._ensure_valid_token()
        if token:
            query["access_token"] = token

        merged = {**query, **{k: str(v) for k, v in api_params.items()}}
        sign = self._sign(method, merged)

        url = (
            f"{self.BASE_URL}/rest{method}?"
            + urlencode(query) + "&sign=" + sign
        )
        with httpx.Client(
            transport=self._transport, timeout=30.0,
        ) as client:
            response = client.post(url, data=api_params)

        if response.status_code >= 400:
            raise RuntimeError(
                f"AliExpress HTTP {response.status_code}: {response.text[:300]}"
            )

        raw = response.json()

        # Error envelope: {"code": "...", "type": "ISP", "message": "..."}
        # (GOP errors ride HTTP 200 — same honesty as the old protocol)
        if raw.get("code") not in (None, "", "0") and "error_response" in raw:
            err = raw["error_response"]
            raise RuntimeError(
                f"AliExpress API error: {err.get('msg', 'unknown')} "
                f"(code {err.get('code', '?')})"
            )
        if raw.get("code") and raw.get("type") == "ISP" and "access_token" not in raw:
            # A business error the endpoint reports in the body
            raise RuntimeError(
                f"AliExpress API error {raw.get('code')}: "
                f"{raw.get('message', 'unknown')}"
            )
        return raw

    def _ensure_valid_token(self) -> str:
        """Return a valid access token; auto-refresh when near expiry."""
        token = self._store.load()
        if token is None:
            raise RuntimeError("no AliExpress token — call create_token first")

        elapsed = self._clock() - token.obtained_at
        margin = 2  # refresh 2s before expiry (test tokens last 10s)
        if token.expires_in_seconds > 0 and elapsed >= token.expires_in_seconds - margin:
            self.refresh()
            token = self._store.load()
        return token.access_token if token else ""

    def token_status(self) -> dict:
        """Human-safe status: shows presence, never the secret."""
        token = self._store.load()
        if token is None:
            return {"connected": False}
        elapsed = self._clock() - token.obtained_at
        remaining = max(token.expires_in_seconds - elapsed, 0)
        return {
            "connected": True,
            "account_id": token.account_id,
            "expires_in_seconds_remaining": round(remaining, 1),
        }

# ---------------------------------------------------------------------------
# Webhook (Message Push) — the OPPOSITE direction: AE calls US
# ---------------------------------------------------------------------------


class AliExpressWebhookVerifier:
    """Verify callback signatures from the AE Message Push service.

    The doc (MESSAGE_PUSH.md): the Authorization header carries
        hex_lower(HMAC-SHA256("{app_key}{raw_body}", app_secret))

    NEVER verify against a re-serialized body — JSON key order kills
    the match. Always the raw bytes as received.
    """

    def __init__(self, app_key: str, app_secret: str) -> None:
        if not app_key or not app_secret:
            raise ValueError("app_key and app_secret are required")
        self._app_key = app_key.encode()
        self._app_secret = app_secret.encode()

    def verify(self, raw_body: bytes, authorization_header: str) -> bool:
        """True if the signature matches (constant-time, no leaks).

        The header is hex LOWERCASE — the opposite of the API signature
        (which is UPPERCASE). Compare the RAW BYTES as received: any
        re-serialization changes key order and kills the match.
        """
        if not authorization_header or not authorization_header.strip():
            return False
        expected = hmac.new(
            self._app_secret,
            self._app_key + raw_body,
            hashlib.sha256,
        ).hexdigest()
        given = authorization_header.strip().lower()
        return hmac.compare_digest(expected, given)
