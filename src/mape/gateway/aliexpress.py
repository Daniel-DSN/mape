"""Aliexpress/AliExpress gateway — GOP protocol (HMAC-SHA256 REST).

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
- aliexpress.ds.freight.query      — delivery options BEFORE ordering (doc flow)
- aliexpress.ds.address.get        — valid province/city names per country
- aliexpress.ds.order.create       — place dropship order (ships to customer)
- aliexpress.trade.ds.order.get    — poll order status (~10s after create)
- aliexpress.ds.order.tracking.get — tracking events of a DS order
- aliexpress.photobank.redefining.uploadimageforsdk — image upload (POP)
- aliexpress.solution.seller.category.tree.query — categories (POP step 1)
- aliexpress.category.redefining.getchildattributes... — attributes (step 2)
- aliexpress.freight.redefining.listfreighttemplate — freight template ids
- aliexpress.solution.product.post — post a product (POP listing)
- aliexpress.postproduct.redefining.online/offlineaeproduct — steps 6/9
- aliexpress.solution.batch.product.price/inventory.update — steps 7/8
- aliexpress.solution.product.edit / batch.product.delete — step 10

Doc mechanics honored here (guides 1366/1367/1368/1687 + api reference):
- error envelope carries a CATEGORY (SYSTEM | ISV | ISP) + request_id
- throttle → "sleep 1-2 seconds and request again" (QPS doc 1687)
- refresh the access token 30 minutes BEFORE expiry; refresh only while
  refresh_expires_in > 0 (= 0 means re-authorization, doc 1590)
"""

from __future__ import annotations

import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from typing import Callable

import httpx


def _int(value, default: int = 0) -> int:
    """Parse the API's stringly-typed numbers ('10', 10, None, '')."""
    try:
        if value in (None, ""):
            return default
        return int(value)
    except (TypeError, ValueError):
        return default


def _unwrap_envelope(raw: dict, method: str) -> dict:
    """The TOP-style envelope: payload under {method}_response.

    Some endpoints drop the ``_response`` suffix (the doc's
    member.benefit sample answers ``aliexpress_ds_member_benefit_get``
    — no suffix). Tolerant of both; the raw dict comes back when the
    envelope isn't where the samples say it is.
    """
    key = method.replace(".", "_")
    for candidate in (f"{key}_response", key):
        payload = raw.get(candidate)
        if isinstance(payload, dict):
            return payload
    return raw


def _money(value) -> str:
    """A price as the SKU endpoints want it: a STRING with 2 decimals.

    The doc is explicit ("2位小数如果是整数请补0比如2.00"): an integer is
    not accepted as-is, so 20 must travel as "20.00". Floats are
    rounded, never truncated — a price is not a rounding opportunity.
    """
    from decimal import Decimal, ROUND_HALF_UP

    try:
        amount = Decimal(str(value))
    except Exception:
        return "0.00"
    return str(amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def _join_ids(product_ids) -> str:
    """docId 506/507: the id list rides as a ';'-separated string."""
    if isinstance(product_ids, str):
        return product_ids
    return ";".join(str(pid) for pid in product_ids)


def _category(code: str, kind: str) -> str:
    """Doc 1366 taxonomy: SYSTEM (platform) | ISV (us) | ISP (them)."""
    kind = (kind or "").upper()
    if kind in ("SYSTEM", "ISV", "ISP"):
        return kind
    code = (code or "").lower()
    if code.startswith("isp."):
        return "ISP"
    if code.startswith("isv."):
        return "ISV"
    return "SYSTEM"


def _is_throttle(code: str, message: str) -> bool:
    """True for the transient 'ask again in 1-2s' failures (QPS 1687)."""
    haystack = f"{code} {message}".lower()
    return any(
        marker in haystack
        for marker in (
            "throttl", "qps", "frequency", "too many", "rate limit",
            "rate-limit", "over-flow", "overflow", "service-unavailable",
            "system busy",
        )
    )


#: The documented refusals of the SKU price/stock endpoints
#: (postproduct.editsinglesku*, offer.product.skuprices.edit). The value
#: of the unit-SKU APIs over the batch is precisely this list: the batch
#: answers a boolean and throws the reason away.
SKU_WRITE_ERRORS: dict[str, tuple[str, str]] = {
    "1307001032": ("PERMISSION", "o seller não tem permissão de envio"),
    "13656018": ("PERMISSION", "permissão de edição da conta SUSPENSA"),
    "13080013": ("PRICE", "falta o preço de varejo do SKU"),
    "13080044": ("PRICE", "o preço promo precisa ser 50% maior que o de varejo"),
}


def _classify_sku_refusal(message: str, code: str = "") -> tuple[str, str]:
    """A refusal → (kind, human reason). `kind` says what to DO about it.

    The three kinds are not interchangeable:
      PRICE      — the ask was wrong (margin). Business decision.
      PERMISSION — the account cannot do this. Operations.
      STALE      — our view is old (attributes changed). Retry after refresh.
    """
    text = f"{code} {message}".lower()
    for known_code, (kind, reason) in SKU_WRITE_ERRORS.items():
        if known_code in text:
            return kind, reason
    if "sku_logistic_attr_empty" in text or "logistic" in text:
        return "STALE", "atributos logísticos do SKU mudaram — recarregar"
    # The doc writes this one in prose, not code.
    if "isp error" in text or "低于货值" in text or "锁价" in text \
            or "审核中" in text or "below the goods value" in text:
        return "PRICE", (
            "preço rejeitado pelo serviço de produto (abaixo do valor de "
            "custo, em auditoria ou travado)"
        )
    if "permission" in text or "权限" in text:
        return "PERMISSION", "sem permissão para editar este produto"
    return "REJECTED", message[:160] or "recusado sem motivo declarado"


@dataclass(frozen=True)
class SkuWriteOutcome:
    """The result of ONE SKU price/stock write — never a bare boolean.

    `applied` false with `kind=PRICE` is information (your price is
    under water); `kind=PERMISSION` is an operational alarm; `kind=STALE`
    is a retry. Collapsing those into False loses the difference, which
    is how a pricing mistake stays invisible for months.
    """

    applied: bool
    kind: str = "APPLIED"          # APPLIED|PPRICE|PERMISSION|STALE|REJECTED
    reason: str = ""
    modify_count: int = 0
    error_code: str = ""
    error_message: str = ""
    method: str = ""
    request_id: str = ""
    product_id: str = ""
    retryable: bool = False

    @property
    def is_business_problem(self) -> bool:
        """True when the platform refused our PRICE, not our account."""
        return self.kind == "PRICE"

    @classmethod
    def from_result(cls, method: str, result: dict) -> "SkuWriteOutcome":
        """Read the doc envelope: result.success + result.modify_count."""
        modified = result.get("modify_count")
        try:
            modify_count = int(modified) if modified is not None else 0
        except (TypeError, ValueError):
            modify_count = 0
        success = result.get("success")
        code = str(result.get("error_code") or "")
        message = str(result.get("error_message") or "")

        # success missing → fall back to the count, the doc's other signal.
        applied = bool(success) if success is not None else modify_count > 0
        if applied:
            return cls(applied=True, kind="APPLIED", modify_count=modify_count,
                       method=method, product_id=str(result.get("product_id") or ""))
        kind, reason = _classify_sku_refusal(message, code)
        return cls(
            applied=False, kind=kind, reason=reason, modify_count=modify_count,
            error_code=code, error_message=message, method=method,
            product_id=str(result.get("product_id") or ""),
            retryable=(kind == "STALE"),
        )

    @classmethod
    def from_error(cls, method: str, exc: Exception) -> "SkuWriteOutcome":
        """A raised error is also a refusal — classify it the same way."""
        code = str(getattr(exc, "code", "") or "")
        message = str(exc)
        category = str(getattr(exc, "category", "") or "")
        request_id = str(getattr(exc, "request_id", "") or "")
        kind, reason = _classify_sku_refusal(message, code)
        # A platform fault is not a refusal — it says nothing about the ask.
        if kind == "REJECTED" and category in ("SYSTEM", "ISP"):
            return cls(applied=False, kind="UNAVAILABLE",
                       reason="falha da plataforma — repetir", method=method,
                       error_code=code, error_message=message,
                       request_id=request_id, retryable=True)
        return cls(applied=False, kind=kind, reason=reason, method=method,
                   error_code=code, error_message=message,
                   request_id=request_id,
                   retryable=(kind in ("STALE", "UNAVAILABLE")))


class AliexpressApiError(RuntimeError):
    """Classified AliExpress API failure (doc 1366 error taxonomy).

    The envelope reports a category next to the code:
      SYSTEM — platform fault (support); ISP — THEIR service (throttle/
               timeout: sleep and retry); ISV — OUR bug (params/permission:
               never retry).
    `request_id` is what AliExpress support asks for.
    """

    def __init__(
        self,
        message: str,
        *,
        code: str = "",
        category: str = "SYSTEM",
        request_id: str = "",
        retryable: bool = False,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.category = category
        self.request_id = request_id
        self.retryable = retryable


@dataclass(frozen=True)
class AliexpressToken:
    """The AliExpress token set (short-lived)."""

    access_token: str
    refresh_token: str
    account_id: str = ""
    seller_id: str = ""
    expires_in_seconds: int = 0
    refresh_expires_in_seconds: int = 0
    obtained_at: float = 0.0  # time.time() — wall clock, survives restarts


class AliexpressTokenStore:
    """Simple token cache (same injection pattern as the Vault)."""

    def __init__(self) -> None:
        self._token: AliexpressToken | None = None

    def save(self, token: AliexpressToken) -> None:
        self._token = AliexpressToken(
            **{**token.__dict__, "obtained_at": time.time()}
        )

    def load(self) -> AliexpressToken | None:
        return self._token

    def clear(self) -> None:
        self._token = None


class FileAliexpressTokenStore(AliexpressTokenStore):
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
                self._token = AliexpressToken(**data)
                # Legacy files stored time.monotonic() (small number,
                # meaningless after a reboot). Zero it so the next call
                # treats the token as expired and refreshes instead of
                # trusting a bogus timestamp.
                if 0 < self._token.obtained_at < 1_000_000_000:
                    self._token = AliexpressToken(
                        **{**self._token.__dict__, "obtained_at": 0.0}
                    )
            except (ValueError, OSError, TypeError):
                self._token = None  # corrupted file = re-login, never crash

    def save(self, token: AliexpressToken) -> None:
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


class AliexpressClient:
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
        store: AliexpressTokenStore | None = None,
        transport: httpx.BaseTransport | None = None,
        clock: Callable[[], float] = time.time,
        sleep: Callable[[float], None] = time.sleep,
        proxy: str = "",
    ) -> None:
        self._app_key = app_key
        self._app_secret = app_secret
        self._store = store or AliexpressTokenStore()
        self._transport = transport
        self._clock = clock
        self._sleep = sleep  # injected: the throttle retry must be testable
        # Egress proxy (MAPE_AE_PROXY_URL): the AEOP IP whitelist rejects
        # datacenter ranges with InvalidAppKey — a serverless panel
        # (Vercel: DYNAMIC egress pool) needs a FIXED allowed IP.
        self._proxy = proxy or ""

    # ------------------------------------------------------------------
    # Auth
    # ------------------------------------------------------------------

    def create_token(self, code: str, uuid: str = "") -> AliexpressToken:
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
        token = AliexpressToken(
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

    def refresh(self) -> AliexpressToken:
        """Refresh the access token (must happen before every expiry).

        Doc (authtokenrefresh): the answer carries expires_in /
        refresh_expires_in again; a missing OR EXPLICITLY NULL field
        keeps the CURRENT value — the doc's own response sample ships
        ``"access_token": null, "refresh_token": null`` and resetting
        to it would wipe the stored session. Never trust a null: only
        a NON-EMPTY answer replaces what we have.
        """
        current = self._store.load()
        if current is None:
            raise RuntimeError("no AliExpress token stored — call create_token first")
        raw = self._post(
            method="/auth/token/refresh",
            api_params={"refresh_token": current.refresh_token},
        )
        token = AliexpressToken(
            access_token=raw.get("access_token") or current.access_token,
            refresh_token=raw.get("refresh_token") or current.refresh_token,
            account_id=current.account_id,
            seller_id=current.seller_id,
            expires_in_seconds=_int(raw.get("expires_in"), current.expires_in_seconds),
            refresh_expires_in_seconds=_int(
                raw.get("refresh_expires_in"), current.refresh_expires_in_seconds
            ),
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
        page_index: int = 1,
        ship_to: str = "BR",
        language: str = "pt_BR",
        currency: str = "BRL",
    ) -> dict:
        """Search AliExpress products (aliexpress.ds.text.search).

        The GOP-era dropship search. `sort=orders,desc` ranks by REAL
        SALES — the best-sellers list ("campeões de vendas"): the
        products thousands of buyers already chose. Other options:
        min_price,asc | min_price,desc | comments,desc.

        `language` (default pt_BR) makes PT keywords search natively
        (research: en_US translated "caneca" into watering cans); a
        multi-market caller passes the MARKET's language.

        `ship_to` (ISO-2) localizes the hunt: prices, delivery
        estimates and availability for THAT market. The contract
        (corpus: aliexpress.ds.text.search) spells it `countryCode`
        — the lint enforces the doc's exact name; the `shipToCountry`
        alias belongs to the product/freight endpoints, not this one.
        `currency` defaults to BRL: ONE honest comparable unit for
        the panel (the compare grid never juggles FX); a caller
        pricing another market passes that market's currency
        explicitly.

        Doc (text search for ds): the answer carries data.totalCount /
        data.pageIndex / data.pageSize — `page_index` walks it.
        """
        market = (ship_to or "BR").upper().strip()[:2]
        return self._post(
            method="aliexpress.ds.text.search",
            api_params={
                "keyWord": keywords,
                "local": language or "pt_BR",
                "countryCode": market,
                "currency": currency or "BRL",
                "pageSize": str(page_size),
                "pageIndex": str(page_index),
                "sortBy": sort,
            },
        )

    def get_product(
        self,
        product_id: str,
        *,
        ship_to_country: str = "BR",
        target_currency: str = "BRL",
        target_language: str = "pt_BR",
        remove_personal_benefit: bool = False,
    ) -> dict:
        """Get product details (aliexpress.ds.product.get).

        Returns the FULL truth: per-SKU stock and prices, package
        dimensions (feeds the ML shipping quote), delivery time to the
        destination, store ratings — everything the listing needs.

        Doc: ship_to_country and product_id are REQUIRED; the response
        language/currency ride `target_language`/`target_currency`.
        `remove_personal_benefit=true` strips crowd-type promotions —
        the CLEAN base price; the default (false) keeps the prices the
        account actually pays (price consistency requires the access
        token — the doc says so).

        Doc notes kept here so nobody re-learns them:
        - single-SKU products answer sku_attr "" — ds.order.create
          MUST then receive "" (the empty string is the contract);
        - wholesale_price_tiers[] carries the tier price (its value
          arrives double-encoded, "\"5.78\"") — quantity-aware cost
          for bulk sales;
        - US market: product_id_converter_result.sub_product_id is the
          id to use (privacy compliance);
        - errors: 602 not-for-sale in that country, 605 item gone,
          404 platform error.
        """
        return self._post(
            method="aliexpress.ds.product.get",
            api_params={
                "product_id": product_id,
                "ship_to_country": (ship_to_country or "BR").upper()[:2],
                "target_currency": target_currency or "BRL",
                "target_language": target_language or "pt_BR",
                "remove_personal_benefit":
                    "true" if remove_personal_benefit else "false",
            },
        )

    # ------------------------------------------------------------------
    # POP listing: category → attributes → photobank → freight → post
    # ------------------------------------------------------------------

    def query_seller_categories(
        self, category_id: int = 0, filter_no_permission: bool = True
    ) -> list[dict]:
        """Children of a category this seller may post under (docId 760).

        POP guide Step 1: category_id=0 returns the level-1
        categories; recurse until is_leaf_category=true (products only
        post under leaves). filter_no_permission=true keeps only the
        categories the seller is authorized to use.
        """
        raw = self._post(
            "aliexpress.solution.seller.category.tree.query",
            {
                "category_id": str(category_id),
                "filter_no_permission": "true" if filter_no_permission else "false",
            },
        )
        children = raw.get("children_category_list") or []
        if isinstance(children, dict):
            children = [children]
        return [c for c in children if isinstance(c, dict)]

    def get_category_attributes(
        self, category_id: int, path: str = "", locale: str = "en_US"
    ) -> list[dict]:
        """Attributes of a leaf category (docId 678).

        POP guide Step 2: sku=true attributes go into
        sku_attributes_list, sku=false into attribute_list;
        required=true ones MUST be filled (error isv.707010019),
        with values taken from the same response (isv.7010025).
        param1 = leaf category id, param2 = sub-attribute path.
        """
        api_params: dict = {"param1": str(category_id), "locale": locale}
        if path:
            api_params["param2"] = path
        raw = self._post(
            "aliexpress.category.redefining.getchildattributesresultbypostcateidandpath",
            api_params,
        )
        result = raw.get("result") if isinstance(raw.get("result"), dict) else {}
        attributes = result.get("attributes") or []
        if isinstance(attributes, dict):
            attributes = [attributes]
        return [a for a in attributes if isinstance(a, dict)]

    def upload_photobank(
        self, image_bytes: bytes, file_name: str, group_id: str = ""
    ) -> str:
        """Upload one image to the Photobank (uploadimageforsdk, docId 617).

        Doc: the binary rides the multipart field `image_bytes` (max
        3MB, 5000x5000) while file_name/group_id stay form fields and
        join the signature. The answer's `result.photobank_url` is the
        ONLY image url solution.product.post accepts (error
        F00-00-10006 rejects third-party CDN links).
        """
        api_params: dict = {"file_name": file_name}
        if group_id:
            api_params["group_id"] = group_id
        raw = self._retry(
            lambda: self._send(
                "aliexpress.photobank.redefining.uploadimageforsdk",
                api_params,
                files={
                    "image_bytes": (
                        file_name, image_bytes, "application/octet-stream",
                    )
                },
                timeout=60.0,
            )
        )
        result = raw.get("result") if isinstance(raw.get("result"), dict) else {}
        url = str(result.get("photobank_url") or "")
        if not url:
            raise AliexpressApiError(
                "AliExpress photobank upload failed: "
                + str(result.get("error_message") or "no photobank_url"),
                code=str(result.get("error_code") or ""),
                category="ISV",
                request_id=str(raw.get("request_id", "")),
                retryable=False,
            )
        return url

    def list_freight_templates(self) -> list[dict]:
        """This seller's freight templates (listfreighttemplate, docId 686).

        Doc (solution.product.post): `freight_template_id` is REQUIRED
        and the default template id 1000 does not work for oversea
        sellers — the real id comes from the seller center or from
        this API.
        """
        raw = self._post("aliexpress.freight.redefining.listfreighttemplate", {})
        templates = raw.get("aeop_freight_template_d_t_o_list") or []
        if isinstance(templates, dict):
            templates = [templates]
        return [t for t in templates if isinstance(t, dict)]

    def post_product(self, payload: dict) -> dict:
        """Post a product (aliexpress.solution.product.post).

        Doc: the whole listing rides ONE form field —
        `post_product_request` = JSON string. The answer carries
        `result.product_id` when the listing is accepted.
        """
        return self._post(
            "aliexpress.solution.product.post",
            {"post_product_request": json.dumps(payload, ensure_ascii=False)},
        )

    def online_products(self, product_ids) -> dict:
        """Bring products online (docId 506) — POP guide Step 6.

        input: one id or a list; the API joins them with ';' (max 50
        per call).
        """
        return self._post(
            "aliexpress.postproduct.redefining.onlineaeproduct",
            {"product_ids": _join_ids(product_ids)},
        )

    def offline_products(self, product_ids, edit_reason: str = "") -> dict:
        """Take products offline (docId 507) — POP guide Step 9."""
        api_params = {"product_ids": _join_ids(product_ids)}
        if edit_reason:
            api_params["edit_reason"] = edit_reason
        return self._post(
            "aliexpress.postproduct.redefining.offlineaeproduct", api_params
        )

    def batch_update_prices(self, products: list[dict]) -> dict:
        """Batch SKU price update (docId 768) — POP guide Step 7.

        `products` = mutiple_product_update_list entries:
        [{"product_id": ..., "multiple_sku_update_list":
          [{"sku_code": ..., "price": "19.99", "discount_price": ...}],
          "multi_country_price_configuration": {...}  (optional)}]
        Doc: max 20 products per call (this method chunks) and the
        answer carries update_success + update_successful_list /
        update_failed_list.
        """
        return self._batch_update(
            "aliexpress.solution.batch.product.price.update", products
        )

    def batch_update_inventory(self, products: list[dict]) -> dict:
        """Batch SKU inventory update (docId 769) — POP guide Step 8.

        entries: [{"product_id": ..., "multiple_sku_update_list":
          [{"sku_code": ..., "inventory": 999}]}]
        Doc: max 20 products (chunked here) and 200 skus per product.
        """
        return self._batch_update(
            "aliexpress.solution.batch.product.inventory.update", products
        )

    # ── seller-side freight diagnosis (2026-03-06) ─────────────────────
    # The freshest APIs in the whole corpus, and they replace our NAMED
    # shipping ESTIMATE with the platform's own per-SKU model. The flow
    # the doc describes is task → detail → finish, and the detail
    # returns an md5hash that must be passed back verbatim.

    def product_tasks(
        self, task_type: str = "", product_id: str = "", page_no: int = 1,
        page_size: int = 20, lang: str = "pt_BR",
    ) -> dict:
        """The product task queue (product.task.product.list).

        Answers carry `task_id` — the handle the detail/finish calls
        require. Asking with no `task_type` lists everything, which is
        how you discover the vocabulary (product.task.type.query).
        """
        params: dict = {
            "page_no": str(int(page_no)),
            "page_size": str(int(page_size)),
            "lang": lang,
        }
        if task_type:
            params["task_type"] = task_type
        if product_id:
            params["product_id"] = str(product_id)
        return self._post("aliexpress.product.task.product.list", params)

    def product_task_types(self, lang: str = "pt_BR") -> dict:
        """The task_type vocabulary (product.task.type.query)."""
        return self._post("aliexpress.product.task.type.query",
                          {"lang": lang})

    def price_task_detail(
        self, item_id, task_id
    ) -> dict:
        """The price diagnosis (product.price.task.detail).

        The interesting fields: `md5hash` (pass back VERBATIM to
        finish), `suggestion_list[]`, `percent` (how much the suggested
        change would improve), `price_diagnosis_problem_desc[]`,
        `new_logistics_template` (the old/new template shapes are
        completely different, per the doc).

        The doc declares exactly two params here — `item_id` and
        `task_id`. An earlier version also sent `currency`, which the
        contract does not list (the contract lint caught it).
        """
        return self._post("aliexpress.product.price.task.detail", {
            "item_id": str(item_id),
            "task_id": str(task_id),
        })

    def finish_price_task(
        self, item_id, task_id, md5hash, product_price_diagnosis_task_id,
        sku_list: list, currency: str = "USD", postage_id: str = "",
    ) -> dict:
        """ADOPT the price task (product.price.task.finish).

        `md5hash` is the doc's "原封不动" — the hash the detail call
        returned, passed back unaltered. Sending anything else means
        adopting a diagnosis for a state that no longer exists.

        `sku_list` has no default: the doc marks it REQUIRED, and an
        earlier version defaulted it to None — which builds a call the
        platform refuses, after we already have a diagnosis in hand.
        """
        params: dict = {
            "item_id": str(item_id),
            "task_id": str(task_id),
            "product_price_diagnosis_task_id": str(
                product_price_diagnosis_task_id),
            "md5hash": str(md5hash),
            "currency": currency,
            "sku_list": json.dumps(list(sku_list or []), ensure_ascii=False),
        }
        if postage_id:
            params["postage_id"] = str(postage_id)
        return self._post("aliexpress.product.price.task.finish", params)

    def freight_price_detail(
        self, item_id, sku_list: list, cat_id_list: list, postage_id,
        currency: str = "USD", task_id: str = "",
        is_edit: bool = False,
    ) -> dict:
        """The FREIGHT diagnosis, per SKU (product.freight.price.detail).

        `sku_list` entries carry the SKU's own `postage_id`, its
        `global_price`, and optionally `suggest_country_list` (the
        per-country prices), `special_type` (pure-electric, weak-magnetic
        — goods that travel differently), and the dimensions.

        Answer: `suggestion_list[]`, `percent` (improvement),
        `error_message` (why it failed), `new_logistics_template`.

        `cat_id_list` (the category tree, IN ORDER) and `postage_id` are
        both REQUIRED by the doc and have no default here: a partial
        call is refused at the platform, after the round trip.
        """
        params: dict = {
            "item_id": str(item_id),
            "currency": currency,
            "sku_list": json.dumps(list(sku_list or []), ensure_ascii=False),
            "cat_id_list": json.dumps(
                list(cat_id_list or []), ensure_ascii=False),
            "postage_id": str(postage_id),
        }
        if task_id:
            params["task_id"] = str(task_id)
        if is_edit:
            params["is_edit"] = "true"
        return self._post("aliexpress.product.freight.price.detail", params)

    def save_freight_price(
        self, item_id, sku_list: list, postage_id, currency: str = "USD",
    ) -> dict:
        """APPLY the suggested freight (product.freight.price.save).

        `sku_list[].suggest_country_list` is the answer being written
        back. Answer: `sku_freight_mapping_list[]`.

        `postage_id` is REQUIRED by the doc and has no default here.
        """
        return self._post("aliexpress.product.freight.price.save", {
            "item_id": str(item_id),
            "currency": currency,
            "sku_list": json.dumps(list(sku_list or []), ensure_ascii=False),
            "postage_id": str(postage_id),
        })

    def recommend_freight_template(
        self, compressed_data: str, compress_flag: str = "true"
    ) -> dict:
        """AI freight-template recommendation (recommendFreightTemplate).

        Both params are doc-fixed (`compressFlag` "写死传true") and the
        payload arrives compressed, so this is a thin wrapper on purpose.

        Known gate: ISV_GRAY_CHECK_FAILED — the seller id must pass the
        gray list, so this can be unavailable for an account that is
        otherwise perfectly valid. That is an account decision, not a
        bug in the call.
        """
        return self._post("aliexpress.freight.redefining.recommendFreightTemplate",
                          {"compressFlag": str(compress_flag),
                           "compressedData": str(compressed_data)})

    def calculate_freight(
        self, *, country: str, weight, height, width, length, count: int,
        freight_template_id, is_custom_pack_weight: bool = False,
        product_price=None, pack_base_unit=None, pack_add_unit=None,
        pack_add_weight=None,
    ) -> dict:
        """Simulate freight by weight/size (freight.redefining.calculatefreight).

        Every dimension is REQUIRED by the doc — there is no "ask
        without knowing the package", which is exactly why the dropship
        flow quotes via `ds.freight.query` instead (it takes the SKU and
        reads the dimensions itself).

        Answer: `service_name`, `freight` and `standard_freight`.
        """
        params: dict = {
            "country": str(country),
            "weight": str(weight),
            "height": str(height),
            "width": str(width),
            "length": str(length),
            "count": str(int(count)),
            "freight_template_id": str(freight_template_id),
            "is_custom_pack_weight": "Y" if is_custom_pack_weight else "N",
        }
        if product_price is not None:
            params["product_price"] = json.dumps(
                product_price if isinstance(product_price, dict)
                else {"amount": str(product_price), "currency_code": "USD"},
                ensure_ascii=False,
            )
        if pack_base_unit is not None:
            params["pack_base_unit"] = str(pack_base_unit)
        if pack_add_unit is not None:
            params["pack_add_unit"] = str(pack_add_unit)
        if pack_add_weight is not None:
            params["pack_add_weight"] = str(pack_add_weight)
        return self._post("aliexpress.freight.redefining.calculatefreight",
                          params)

    def freight_template(self, template_id) -> dict:
        """One freight template's contents
        (getfreightsettingbytemplatequery).

        The seller-side twin of what `ds.freight.query` reports for a
        dropship order: what WE charge, per template.
        """
        return self._post(
            "aliexpress.freight.redefining.getfreightsettingbytemplatequery",
            {"template_id": str(template_id)},
        )

    # ── seller-side order risk + cancellation ──────────────────────────
    # The DS endpoints answer "did we ship it". These answer whether the
    # money is actually there — and whether a dispute can take it back.

    def order_base_info(self, order_id, seller_channel_id: str = "") -> dict:
        """One order's books (trade.redefining.findorderbaseinfo).

        The three fields that move money, all in one call:
          fund_status   NOT_PAY | PAY_SUCCESS | WAIT_SELLER_CHECK
          issue_status  NO_ISSUE | IN_ISSUE | END_ISSUE
          frozen_status NO_FROZEN | IN_FROZEN   (plus loan_status)

        A dispute in IN_ISSUE means the platform may take the money
        back — a fact the margin Mape recorded does not contain.
        """
        params: dict = {
            "param1": json.dumps(
                {"order_id": str(order_id)}, ensure_ascii=False)
        }
        if seller_channel_id:
            params["seller_channel_id"] = str(seller_channel_id)
        return self._post("aliexpress.trade.redefining.findorderbaseinfo",
                          params)

    def order_list(
        self, page: int = 1, page_size: int = 50,
        order_status: str = "", create_date_start: str = "",
        create_date_end: str = "", seller_channel_id: str = "",
    ) -> dict:
        """Orders in a window (trade.redefining.findorderlistsimplequery).

        Doc: max 50 per page; the date strings are `yyyy-MM-dd HH:mm:ss`
        in US PACIFIC time, and a range that is not precise to the
        second does not filter — worth knowing before trusting a filter
        that looks like it applied.
        """
        query: dict = {"page": str(int(page)),
                      "page_size": str(int(page_size))}
        if order_status:
            # The doc declares the filter INSIDE param1, next to the
            # dates — not at the top level. The contract lint caught
            # this riding outside the DTO where the platform would
            # never read it.
            query["order_status"] = order_status
        if create_date_start:
            query["create_date_start"] = create_date_start
        if create_date_end:
            query["create_date_end"] = create_date_end
        params: dict = {"param1": json.dumps(query, ensure_ascii=False)}
        if seller_channel_id:
            params["seller_channel_id"] = str(seller_channel_id)
        return self._post("aliexpress.trade.redefining.findorderlistsimplequery",
                          params)

    def accept_order_cancel(self, order_id, buyer_login_id: str = "") -> dict:
        """Accept the buyer's cancellation (trade.seller.order.acceptcancel).

        Returns result.target. Accepting hands the money back, so the
        recorded margin on that order is void — the caller must decide
        what to do about the stock it was holding.
        """
        params: dict = {
            "param_order_cancel_request": json.dumps(
                {"order_id": str(order_id),
                 "buyer_login_id": str(buyer_login_id or "")},
                ensure_ascii=False),
        }
        return self._post("aliexpress.trade.seller.order.acceptcancel",
                          params)

    def refuse_order_cancel(
        self, order_id, buyer_login_id: str, memo: str
    ) -> dict:
        """Refuse the buyer's cancellation (…refusecancel).

        All three fields are REQUIRED by the doc — `memo` is the reason
        shown to the buyer, so an empty string is a refusal the buyer
        cannot answer.
        """
        if not memo:
            raise ValueError(
                "memo é obrigatório (doc: REQ) — é o motivo mostrado ao "
                "comprador; recusar sem motivo é recusar sem justificativa"
            )
        return self._post(
            "aliexpress.trade.seller.order.refusecancel",
            {"param_order_cancel_request": json.dumps({
                "order_id": str(order_id),
                "buyer_login_id": str(buyer_login_id or ""),
                "memo": str(memo),
            }, ensure_ascii=False)},
        )

    # ── quality (aliexpress.product.diagnosis.*) ─────────────────────────
    # The one input whose author is the marketplace itself: not "is
    # this buyable" but "does AliExpress think THIS listing is good",
    # with an optimization_suggestion attached.

    def quality_problem_types(self) -> dict:
        """The catalogue of problem kinds (diagnosis.queryProblem).

        The input for problem_type_list: the platform's own vocabulary
        of what can be wrong with a listing.
        """
        return self._post("aliexpress.product.diagnosis.queryProblem", {})

    def products_needing_optimization(
        self,
        operate_status: int = 0,
        problem_types: list[str] | None = None,
        page_size: int = 20,
        current_page: int = 1,
    ) -> dict:
        """Listings the platform flagged (diagnosis.pageQueryProblem).

        `operate_status` 0 = pending optimization (the doc's default
        queue); 1 = being checked. Answer carries
        `optimization_suggestion` per product — the actionable text.
        """
        params: dict = {
            "operate_status": str(int(operate_status)),
            "page_size": str(int(page_size)),
            "current_page": str(int(current_page)),
        }
        if problem_types:
            params["problem_type_list"] = json.dumps(
                list(problem_types), ensure_ascii=False
            )
        return self._post(
            "aliexpress.product.diagnosis.pageQueryProblem", params
        )

    def optimized_products(
        self, current: int = 1, page_size: int = 20
    ) -> dict:
        """Listings already optimized (diagnosis.result.list).

        Useful as a regression check: a product that was fixed should
        stop appearing in the pending queue and appear here.
        """
        return self._post(
            "aliexpress.product.diagnosis.result.list",
            {"current": str(int(current)), "page_size": str(int(page_size))},
        )

    # ── promotions (aliexpress.marketing.*) ────────────────────────────
    #
    # The doc's own example is the only definition of `discount`:
    #   product_discount_list: [{"discount": 90, "terminal": "MOBILE"}]
    # `discount` is the PERCENT OF THE LISTED PRICE THE BUYER PAYS
    # (90 = 打9折 = 10% off). That is the OPPOSITE of `bulk_discount` in
    # offer.product.post, which the doc spells out as "打68折则存32"
    # (stores 100−68). Sending 10 where 90 belongs is a 90% price cut,
    # so the conversion lives in ONE named helper below and nowhere else.

    def list_promotions(
        self,
        promotion_type: str,
        page_no: int = 1,
        page_size: int = 50,
        status: str = "",
        promotion_name: str = "",
    ) -> dict:
        """List the seller's promotions of one type (storepromotions.list).

        `promotion_type` is REQUIRED and one of the doc's names:
        ProductDiscount, BundleDeals, GroupBuy, OrderQuantityDiscount,
        OrderPriceDiscount, FreeShipping.
        """
        query: dict = {
            "promotion_type": promotion_type,
            "current_page": str(int(page_no)),
            "page_size": str(int(page_size)),
        }
        if status:
            query["status"] = status
        if promotion_name:
            query["promotion_name"] = promotion_name
        return self._post(
            "aliexpress.marketing.storepromotions.list",
            {"promotion_query_dto": json.dumps(query, ensure_ascii=False)},
        )

    def product_promotions(self, product_id) -> dict:
        """The promotions ONE product takes part in (querybyproduct).

        The cheap read: knowing a product is already discounted is
        pricing information, so this is what a reprice routine calls
        before it decides a new price.
        """
        return self._post(
            "aliexpress.marketing.storepromotions.querybyproduct",
            {"product_id": str(product_id)},
        )

    def promotion_products(
        self, promotion_id, page_no: int = 1, page_size: int = 50
    ) -> dict:
        """The products inside one promotion (storepromotion.products.query)."""
        return self._post(
            "aliexpress.marketing.storepromotion.products.query",
            {"promotion_product_query_dto": json.dumps({
                "promotion_id": str(promotion_id),
                "page_no": str(int(page_no)),
                "page_size": str(int(page_size)),
            }, ensure_ascii=False)},
        )

    def create_promotion(
        self, name: str, start_time: str, end_time: str,
        has_promo: bool = False,
    ) -> dict:
        """Create a limited-time promotion (limitdiscountpromotion.create).

        `start_time`/`end_time` in the doc's format "yyyy-MM-dd HH:mm:ss".
        Documented refusals, all business, none retryable:
          40031         no permission for promotions
          GMP-F-0010    the period must be shorter than N days
          GMP-F-0005    the start time is in the past
          GMP-B-0400    no qualifying investment campaign
        Answer: result.target = the promotion id.
        """
        return self._post(
            "aliexpress.marketing.limitdiscountpromotion.create",
            {"param_limited_disc_input_dto": json.dumps({
                "promotion_name": name,
                "promotion_start_time": start_time,
                "promotion_end_time": end_time,
                "has_promo": bool(has_promo),
            }, ensure_ascii=False)},
        )

    def add_promotion_products(
        self, promotion_id, product_objects: list[dict],
        store_club_discount_rate=None,
    ) -> dict:
        """Add products to a promotion (limiteddiscountpromotion.addpromotionproduct).

        `product_objects` entries, per the doc:
          {"product_id": 111,
           "product_discount_list": [{"discount": 90, "terminal": "ALL"}],
           "buy_max_num": 10,
           "sku_inventory_list": [{"sku_attr": "14:29", "quantity": 12}]}
        `sku_inventory_list[].quantity` = 0 excludes that SKU (shared
        inventory: only some SKUs join).
        `store_club_discount_rate` (fans' discount) is only written when
        it DIFFERS from `exist_store_fans_discount`.

        The answer carries `target.conflict_products` — the products
        that did NOT join. That is the field that must never be
        dropped: a silent conflict is margin you gave away unwatched.
        """
        payload: dict = {
            "promotion_id": str(promotion_id),
            "product_objects": json.dumps(
                product_objects, ensure_ascii=False
            ),
        }
        if store_club_discount_rate is not None:
            payload["store_club_discount_rate"] = str(
                store_club_discount_rate
            )
        return self._post(
            "aliexpress.marketing.limiteddiscountpromotion."
            "addpromotionproduct",
            {"limited_disc_product_input_dto": json.dumps(
                payload, ensure_ascii=False)},
        )

    def edit_promotion_products(
        self, promotion_id, product_objects: list[dict],
        store_club_discount_rate,
    ) -> dict:
        """Replace the product set of a promotion (…product.edit).

        Same `product_objects` shape as add; here `buy_max_num` and
        `store_club_discount_rate` are REQUIRED by the doc.
        """
        return self._post(
            "aliexpress.marketing.limitdiscountpromotionproduct.edit",
            {"param_limited_disc_product_input_dto": json.dumps({
                "promotion_id": str(promotion_id),
                "product_objects": product_objects,
                "store_club_discount_rate": str(store_club_discount_rate),
            }, ensure_ascii=False)},
        )

    def delete_promotion_products(self, promotion_id, product_ids) -> dict:
        """Remove products from a promotion (…product.del).

        The body field is NOT `param_limited_disc_product_input_dto`
        like its two siblings: the doc names it
        `param_aeop_limited_disc_product_id_d_t_o`, and inside it the
        fields are `promotion_id` + `product_id_list` (a LIST).
        The contract lint caught the copy-paste from the add/edit calls.
        """
        return self._post(
            "aliexpress.marketing.limitdiscountpromotionproduct.del",
            {"param_aeop_limited_disc_product_id_d_t_o": json.dumps({
                "promotion_id": int(promotion_id),
                "product_id_list": [
                    int(p) for p in (
                        [product_ids] if isinstance(product_ids, (str, int))
                        else product_ids
                    )
                ],
            }, ensure_ascii=False)},
        )

    def coupon_activities(self, status: str = "", page_no: int = 1,
                          page_size: int = 50) -> dict:
        """The seller's coupon activities (marketing.redefining.getactlist).

        `status` per the doc: not_started, releasing, release_end, closed.
        """
        query: dict = {
            "current_page": str(int(page_no)),
            "page_size": str(int(page_size)),
        }
        if status:
            query["status"] = status
        return self._post(
            "aliexpress.marketing.redefining.getactlist",
            {"param_seller_coupon_activity_api_query": json.dumps(
                query, ensure_ascii=False)},
        )

    def edit_sku_price(
        self,
        product_id,
        sku_id: str,
        sku_price,
        sale_price=None,
    ) -> SkuWriteOutcome:
        """Set ONE SKU's price (postproduct.redefining.editsingleskuprice).

        Why this and not the batch: the batch answers a boolean and
        swallows the reason. This one answers per-SKU, and the doc
        names the refusals we would otherwise never see —

            1307001032  the merchant cannot ship
            13080013    a retail price is required
            13080044    the promo price must clear 50% ...
            ISP ERROR   SKU retail price below the goods value, or the
                        product is under review / price-locked
            13656018    the seller account's edit rights are SUSPENDED

        Two prices, doc-named: `sku_price` is the price; `sale_price`
        is the PROMOTIONAL price. The batch carries one value, so a
        promotion could not be expressed at all.

        `sku_price` arrives as a string with 2 decimals ("19.99").
        """
        params: dict = {
            "product_id": str(product_id),
            "sku_id": str(sku_id),
            "sku_price": _money(sku_price),
        }
        if sale_price is not None:
            params["sale_price"] = _money(sale_price)
        return self._sku_write(
            "aliexpress.postproduct.redefining.editsingleskuprice", params
        )

    def edit_sku_prices(
        self, product_id, price_map: dict
    ) -> SkuWriteOutcome:
        """Set MANY SKU prices of one product (offer.product.skuprices.edit).

        `price_map` = {sku_id: "19.99"} — doc format {"id1":price1,...}.
        One call for one product beats N single-SKU calls.
        """
        return self._sku_write(
            "aliexpress.offer.product.skuprices.edit",
            {
                "product_id": str(product_id),
                "sku_id_price_map": json.dumps(
                    {str(k): _money(v) for k, v in price_map.items()},
                    ensure_ascii=False,
                ),
            },
        )

    def edit_sku_stock(self, product_id, sku_id: str, stock: int) -> SkuWriteOutcome:
        """Set ONE SKU's sellable stock (postproduct.editsingleskustock).

        The doc bounds it: 0~999999, and a product with SKUs must keep
        at least ONE in stock or it goes unavailable.
        """
        return self._sku_write(
            "aliexpress.postproduct.redefining.editsingleskustock",
            {
                "product_id": str(product_id),
                "sku_id": str(sku_id),
                "ipm_sku_stock": str(int(stock)),
            },
        )

    def edit_sku_stocks(self, product_id, stock_map: dict) -> SkuWriteOutcome:
        """Set MANY SKU stocks of one product (editmutilpleskustocks).

        `stock_map` = {sku_id: 42} — doc format {"id":number}. The doc
        calls out that after this write the SKU's logistics attributes
        change and the caller must refresh (isv.13CHK_SKU_LOGISTIC_ATTR_EMPTY).
        """
        return self._sku_write(
            "aliexpress.postproduct.redefining.editmutilpleskustocks",
            {
                "product_id": str(product_id),
                "sku_stocks": json.dumps(
                    {str(k): int(v) for k, v in stock_map.items()},
                    ensure_ascii=False,
                ),
            },
        )

    def _sku_write(self, method: str, params: dict) -> SkuWriteOutcome:
        """One SKU-price/stock write, answered as an OUTCOME.

        The point of this wrapper: a refusal must never look like a
        success. It reads `result.success` / `result.modify_count` from
        the doc envelope and classifies the refusal by the documented
        error taxonomy, so the caller can tell "your price is below
        the goods value" (a margin problem) from "your rights are
        suspended" (an account problem).
        """
        try:
            raw = self._post(method, params)
        except AliexpressApiError as exc:
            return SkuWriteOutcome.from_error(method, exc)

        result = raw.get("result")
        if not isinstance(result, dict):
            # Some builds answer at the root; accept both envelopes
            # rather than calling a success a failure.
            result = {
                k: raw.get(k)
                for k in ("success", "modify_count", "error_code",
                          "error_message")
                if k in raw
            }
        return SkuWriteOutcome.from_result(method, result)

    def edit_product(self, payload: dict) -> dict:
        """Edit a product (docId 754) — POP guide Step 10.

        Doc: fill ONLY the fields you want to change (the rest keeps
        its current value) and `product_id` is REQUIRED inside the
        payload; rides one form field: edit_product_request = JSON.
        Answer: result.product_id.
        """
        return self._post(
            "aliexpress.solution.product.edit",
            {"edit_product_request": json.dumps(payload, ensure_ascii=False)},
        )

    def delete_products(self, product_ids) -> dict:
        """Delete products FOREVER (docId 770) — POP guide Step 10.

        Doc: `product_ids` is a COMMA-separated list (max 100 per
        call, chunked here) and there is no way to get a deleted
        product back. Answer: success (string).
        """
        ids = (
            [product_ids] if isinstance(product_ids, str)
            else [str(pid) for pid in product_ids]
        )
        merged: dict = {"success": True}
        if not ids:
            return merged
        for start in range(0, len(ids), 100):
            raw = self._post(
                "aliexpress.solution.batch.product.delete",
                {"product_ids": ",".join(ids[start:start + 100])},
            )
            success = raw.get("success")
            merged["success"] = merged["success"] and (
                success is True or str(success).lower() == "true"
            )
        return merged

    def get_product_info(self, product_id: str) -> dict:
        """One listing as the seller sees it (docId 772).

        Answer: result.product_status_type = onSelling | offline |
        auditing | editingRequired, plus subject, gmt_create,
        ws_offline_date, detail — the truth after post/edit.
        """
        if not product_id:
            raise ValueError("product_id is required")
        raw = self._post(
            "aliexpress.solution.product.info.get",
            {"product_id": str(product_id)},
        )
        result = raw.get("result")
        return result if isinstance(result, dict) else {}

    PRODUCT_STATUSES = ("onSelling", "offline", "auditing", "editingRequired")

    def list_products(
        self,
        status: str = "onSelling",
        page: int = 1,
        page_size: int = 20,
        product_id: str = "",
        subject: str = "",
    ) -> dict:
        """Seller's own product list (docId 773).

        `aeop_a_e_product_list_query` rides ONE form field as a JSON
        string and `product_status_type` is REQUIRED inside it (the 4
        values above); page_size must stay under 100. Answer:
        result.aeop_a_e_product_display_d_t_o_list + product_count.
        """
        if status not in self.PRODUCT_STATUSES:
            raise ValueError(
                f"status must be one of {', '.join(self.PRODUCT_STATUSES)}"
            )
        if not 1 <= int(page_size) < 100:
            raise ValueError("page_size must be between 1 and 99 (doc: < 100)")
        query: dict = {
            "product_status_type": status,
            "current_page": int(page),
            "page_size": int(page_size),
        }
        if product_id:
            query["product_id"] = str(product_id)
        if subject:
            query["subject"] = subject
        return self._post(
            "aliexpress.solution.product.list.get",
            {"aeop_a_e_product_list_query": json.dumps(query)},
        )

    def get_product_groups(self) -> list[dict]:
        """Product groups of this store (productgroups.get).

        Answer: result.target_list = groups, each with
        child_group_list (subgroups: group_id + group_name).
        """
        raw = self._post("aliexpress.product.productgroups.get", {})
        result = raw.get("result")
        groups = result.get("target_list") if isinstance(result, dict) else None
        if not groups:
            groups = raw.get("target_list")
        if isinstance(groups, dict):
            groups = [groups]
        return [g for g in (groups or []) if isinstance(g, dict)]

    def assign_product_groups(self, product_id: str, group_ids) -> dict:
        """Bind a product to groups (setgroups, docId 689).

        Doc: `group_ids` is a COMMA-separated string and a product
        belongs to AT MOST 3 groups — enforced here before the call.
        Answer: result.target_list = groups actually bound.
        """
        if not product_id:
            raise ValueError("product_id is required")
        ids = (
            [group_ids] if isinstance(group_ids, str)
            else [str(g) for g in group_ids]
        )
        ids = [g.strip() for g in ids if str(g).strip()]
        if len(ids) > 3:
            raise ValueError("doc: a product belongs to at most 3 groups")
        raw = self._post(
            "aliexpress.postproduct.redefining.setgroups",
            {"product_id": str(product_id), "group_ids": ",".join(ids)},
        )
        result = raw.get("result")
        return result if isinstance(result, dict) else {}

    def list_category_qualifications(
        self,
        category_id: int,
        product_id: str = "",
        custom_property: dict | None = None,
        local: str = "",
    ) -> dict:
        """Qualifications this category demands (docId 1017).

        Doc: category_id is REQUIRED; pass product_id or
        custom_property to get the full country-aware answer.
        Answer: support (does the category require any at all) +
        qualification_module_list (label/type/key/tips/required).
        """
        return self._query_qualifications(
            "aliexpress.category.qualifications.list",
            category_id,
            product_id=product_id,
            custom_property=custom_property,
            local=local,
        )

    def list_item_qualifications(
        self,
        category_id: int,
        product_id: str = "",
        custom_property: dict | None = None,
        local: str = "",
    ) -> dict:
        """Product qualification information (docId 1747).

        Same contract as 1017, but the PRODUCT-facing variant: the
        answer's keys are the ones info.get echoes back inside
        result.item_qualifications. Root-level support +
        qualification_module_list (success/timeStamp ride along).
        """
        return self._query_qualifications(
            "aliexpress.category.itemQualification.list",
            category_id,
            product_id=product_id,
            custom_property=custom_property,
            local=local,
        )

    def _query_qualifications(
        self,
        api_method: str,
        category_id: int,
        product_id: str = "",
        custom_property: dict | None = None,
        local: str = "",
    ) -> dict:
        """Shared mechanics of the two qualification queries (1017/1747)."""
        if not category_id:
            raise ValueError("category_id is required")
        api_params: dict = {"category_id": str(category_id)}
        if local:
            api_params["local"] = local
        if product_id:
            api_params["product_id"] = str(product_id)
        if custom_property:
            api_params["custom_property"] = json.dumps(
                custom_property, ensure_ascii=False
            )
        # The contract declares these two as `get` (docId 1017/1747); a
        # POST here is refused with UnsupportedHTTPMethod.
        raw = self._get(api_method, api_params)
        answer: dict = {}
        result = raw.get("result")
        if isinstance(result, dict):
            answer.update(result)
        for key in ("support", "qualification_module_list", "success"):
            if key in raw:
                answer[key] = raw[key]
        return answer

    def _batch_update(self, method: str, products: list[dict]) -> dict:
        """One batch call per 20 products (doc limit), merged answer."""
        merged: dict = {
            "update_success": True,
            "update_successful_list": [],
            "update_failed_list": [],
        }
        if not products:
            return merged
        for start in range(0, len(products), 20):
            raw = self._post(method, {
                "mutiple_product_update_list": json.dumps(
                    products[start:start + 20], ensure_ascii=False
                ),
            })
            for key in ("update_successful_list", "update_failed_list"):
                value = raw.get(key)
                if isinstance(value, dict):
                    value = [value]
                merged[key].extend(
                    v for v in (value or []) if isinstance(v, dict)
                )
            success = raw.get("update_success")
            if success is None:
                success = not raw.get("update_failed_list")
            merged["update_success"] = merged["update_success"] and (
                success is True or str(success).lower() == "true"
            )
            for key in ("update_error_code", "update_error_message"):
                if raw.get(key) and not merged.get(key):
                    merged[key] = raw[key]
        return merged

    # ------------------------------------------------------------------
    # Doc order flow: freight → address → order → status → tracking
    # ------------------------------------------------------------------

    def freight_query(
        self,
        product_id: str,
        quantity: int = 1,
        *,
        ship_to_country: str = "BR",
        sku_id: str = "",
        province: str = "",
        city_code: str = "",
        language: str = "pt_BR",
        locale: str = "pt_BR",
        currency: str = "BRL",
    ) -> dict:
        """Delivery options BEFORE placing the order (ds.freight.query).

        The doc flow: query freight first — the answer's
        `delivery_options[].code` is the `logistics_service_name` that
        ds.order.create expects (without it AE answers
        DELIVERY_METHOD_NOT_EXIST). Also tells price/ETA/stock so a
        non-deliverable address fails HERE, not after the money moves.

        queryDeliveryReq is a JSON object; the doc's request struct
        names the fields provinceCode/cityCode — `province` is our
        kwarg, sent as provinceCode.
        """
        request = {
            "quantity": str(quantity),
            "shipToCountry": ship_to_country,
            "productId": str(product_id),
            "selectedSkuId": str(sku_id),
            "language": language,
            "locale": locale,
            "currency": currency,
        }
        if province:
            # Doc (ds.freight.query request struct): the fields are
            # provinceCode/cityCode — the EXACT names AE validates
            # against the address form.
            request["provinceCode"] = province
        if city_code:
            request["cityCode"] = city_code
        return self._post(
            method="aliexpress.ds.freight.query",
            api_params={"queryDeliveryReq": json.dumps(request)},
        )

    def get_address_tree(
        self, country_code: str = "BR", language: str = "pt_BR",
        multi_language: bool = False,
    ) -> dict:
        """Valid province/city names for a country (ds.address.get).

        The FAQ (place-order-error) points here when AE answers
        B_DROPSHIPPER_DELIVERY_ADDRESS_VALIDATE_FAIL: the province/city
        must be the EXACT names AE knows for that country.

        Doc: `children` rides as a JSON STRING (json format children
        address data) — decode before use; isMultiLanguage=true
        answers the multi-language name set.
        """
        return self._post(
            method="aliexpress.ds.address.get",
            api_params={
                "countryCode": country_code,
                "language": language,
                "isMultiLanguage": "true" if multi_language else "false",
            },
        )

    # ------------------------------------------------------------------
    # DS discovery: feeds (trend pools) + member benefits
    # ------------------------------------------------------------------

    def get_feednames(self) -> list[dict]:
        """DS feed names (aliexpress.ds.feedname.get) — pools of item ids.

        The doc: promos[] carry promo_name (the feed_name to pass to
        aliexpress.ds.feed.itemids.get), promo_desc and product_num
        (pool size). Business team customizes pools on request.

        LIVE envelope (2026-10-09): ``resp_result`` sits at the ROOT
        (no method-named wrapper) and ``promos`` is a direct LIST —
        the doc sample shows the wrapper + ``promos.promo``. Both
        shapes are tolerated.
        """
        raw = self._post("aliexpress.ds.feedname.get", {})
        payload = _unwrap_envelope(raw, "aliexpress.ds.feedname.get")
        result = ((payload.get("resp_result") or {}).get("result")) or {}
        promos = result.get("promos") or []
        if isinstance(promos, dict):
            promos = promos.get("promo") or []
        if isinstance(promos, dict):
            promos = [promos]
        return [p for p in promos if isinstance(p, dict)]

    def get_feed_item_ids(
        self, feed_name: str, page_size: int = 200, search_id: str = "",
    ) -> dict:
        """Item id list by feed (aliexpress.ds.feed.itemids.get).

        Page turning: the answer's search_id goes into the NEXT call
        and only lives 1 minute (doc) — walk pages back-to-back.
        page_size: 0-200; anything else is overridden to 200 by the
        platform.

        LIVE envelope (2026-10-09): ``result`` at the ROOT (no
        method wrapper) and ``products`` a direct LIST of ID STRINGS
        — the doc sample wraps them in ``products.number``. Both
        shapes are tolerated; the doc's FAILED sample answers
        ``products: {}`` (empty page, ret still true).

        Returns {"item_ids": [...], "search_id": str, "total": int}.
        """
        params: dict = {"feed_name": feed_name}
        if page_size:
            params["page_size"] = str(max(0, min(200, int(page_size))))
        if search_id:
            params["search_id"] = search_id
        raw = self._post("aliexpress.ds.feed.itemids.get", params)
        payload = _unwrap_envelope(raw, "aliexpress.ds.feed.itemids.get")
        result = payload.get("result") or {}
        products = result.get("products")
        if isinstance(products, dict):
            # doc sample: {"products": {"number": [...]}}
            products = products.get("number") or []
        if not isinstance(products, list):
            products = []
        return {
            "item_ids": [_int(i) for i in products if _int(i) > 0],
            "search_id": str(result.get("search_id") or ""),
            "total": _int(result.get("total")),
        }

    def get_member_benefits(self) -> list[dict]:
        """The dropship account's benefits (aliexpress.ds.member.benefit.get).

        Each benefit carries code (e.g. 'auto-pay' — the one that
        lets DS orders flow without manual payment friction), title,
        canApply and canBenefit (the doc's flags, stringly-typed).
        """
        raw = self._post("aliexpress.ds.member.benefit.get", {})
        payload = _unwrap_envelope(raw, "aliexpress.ds.member.benefit.get")
        result = payload.get("result") or []
        if isinstance(result, dict):
            result = [result]
        return [b for b in result if isinstance(b, dict)]

    def get_order(self, ae_order_id: str) -> dict:
        """Poll a DS order's status (trade.ds.order.get).

        Doc: the answer carries order_status, logistics_status,
        logistics_info_list[].logistics_no (tracking) and the amounts —
        the source of truth ~10s after ds.order.create.
        """
        return self._post(
            method="aliexpress.trade.ds.order.get",
            api_params={
                "single_order_query": json.dumps({"order_id": str(ae_order_id)})
            },
        )

    def get_order_tracking(self, ae_order_id: str, language: str = "pt_BR") -> dict:
        """Tracking events of a DS order (ds.order.tracking.get)."""
        return self._post(
            method="aliexpress.ds.order.tracking.get",
            api_params={"ae_order_id": str(ae_order_id), "language": language},
        )

    def order_afterpay(self, ae_order_id: str) -> dict:
        """Pay an already-CREATED DS order (aliexpress.ds.order.afterpay).

        The money step, SEPARATE from creation (doc: ds.order.create
        with try_to_pay=false → the order sits awaiting payment until
        this call). Doc contract: the only parameter is `req` — a
        JSON object with `order_id`.

        Idempotency: paying a paid order answers success again (the
        platform's own reconciliation); our side persists payment
        state and a retry READS it before calling.
        """
        return self._post(
            method="aliexpress.ds.order.afterpay",
            api_params={"req": json.dumps({"order_id": str(ae_order_id)})},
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

    def place_order(
        self,
        order_params: dict,
        currency: str = "",
        try_to_pay: bool = False,
        birthday: str = "",
    ) -> dict:
        """Place a dropship order — ships directly to the end customer.

        Two form parameters travel together:
        - param_place_order_request4_open_api_d_t_o — the order DTO
          (out_order_id, logistics_address, product_items)
        - ds_extend_request — DS extras; `payment.pay_currency` /
          `payment.try_to_pay` and `trade_extra_param.birthday` go
          HERE (doc: ds_extend_request children), never in the DTO.

        Doc (ds.order.create): try_to_pay is a STRING in the payload;
        birthday (ddMMyyyy) is MANDATORY when the destination is BR.

        out_order_id is the idempotency key: retries of the same order
        MUST reuse it or AE will double-charge.
        """
        # ensure_ascii=True: escaped accentuation survives composed JSON
        # (the DTO goes inside a form param — non-ASCII breaks the
        # server-side JSON decode → "missing parameter" lies)
        api_params = {
            "param_place_order_request4_open_api_d_t_o":
                json.dumps(order_params),  # ASCII only = safe
        }
        extend: dict = {}
        if currency:
            extend["payment"] = {
                "pay_currency": currency,
                # doc example always sends it, as a STRING
                "try_to_pay": "true" if try_to_pay else "false",
            }
        if birthday:
            extend.setdefault("trade_extra_param", {})["birthday"] = birthday
        if extend:
            api_params["ds_extend_request"] = json.dumps(extend)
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

    def _get(self, method: str, api_params: dict,
             *, with_token: bool = True) -> dict:
        """The signed call with GET.

        Needed because several APIs are declared `method: get` in the
        contract, and the platform answers a POST to one with
        `UnsupportedHTTPMethod` — verified live, not read in a doc:

            POST → UnsupportedHTTPMethod: This http method is not support
            GET  → InsufficientPermission

        The second line is the point: the method was the ONLY thing
        wrong. Our `_query_qualifications` POSTed to
        `category.qualifications.list` (a `get` API), so that call could
        never succeed for any app, with any permission.
        """
        return self._retry(
            lambda: self._send(method, api_params, with_token=with_token,
                               http_method="GET")
        )

    def _post(self, method: str, api_params: dict,
              *, with_token: bool = True) -> dict:
        """Signed GOP request with the doc's throttle policy.

        Doc (api QPS 1687 / ds.product.get FAQ): the connection allows
        ~500 QPS and 1-2% of calls come back throttled — "sleep for 1-2
        seconds and request again". Only throttle/service-unavailable
        failures retry (ISV = our bug, retrying repeats the bug).

        `with_token=False` sends the signed request WITHOUT an access
        token, on purpose: the platform answers PERMISSION before it
        answers authorization, so an `InsufficientPermission` here is
        a scope answer and not a credential problem. That is what makes
        the access matrix measurable with no OAuth round trip.
        """
        return self._retry(
            lambda: self._send(method, api_params, with_token=with_token)
        )

    def _retry(self, op: Callable[[], dict]) -> dict:
        """Doc throttle policy: up to 2 extra attempts, sleeping 1-2s."""
        last: AliexpressApiError | None = None
        for attempt in range(3):  # 1 shot + 2 retries
            try:
                return op()
            except AliexpressApiError as exc:
                if not exc.retryable or attempt == 2:
                    raise
                last = exc
                self._sleep(1.0 + 0.5 * attempt)  # doc: 1-2 seconds
        raise last  # pragma: no cover — loop always returns or raises

    def _send(
        self,
        method: str,
        api_params: dict,
        *,
        files: dict | None = None,
        timeout: float = 30.0,
        with_token: bool = True,
        http_method: str = "POST",
    ) -> dict:
        """One signed attempt: system params in the QUERY STRING, API
        params in the POST body — BOTH covered by the signature. When
        the API takes binary data (photobank) the body becomes
        multipart: `files` carries the bytes, the rest rides `data`.
        """
        from urllib.parse import urlencode

        query: dict[str, str] = {
            "app_key": self._app_key,
            "timestamp": str(int(time.time() * 1000)),
            "sign_method": "sha256",
            "partner_id": "iop-sdk-java",
        }
        token = ""
        if with_token and not method.startswith("/auth/"):
            token = self._ensure_valid_token()
        if token:
            query["access_token"] = token

        body = {k: str(v) for k, v in api_params.items()}
        merged = {**query, **body}
        sign = self._sign(method, merged)

        url = (
            f"{self.BASE_URL}/rest{method}?"
            + urlencode(query) + "&sign=" + sign
        )
        # An injected transport (tests/probes) IS the network — the
        # proxy must not hijack it; proxy only rides REAL dialing.
        proxy = self._proxy if (self._proxy and self._transport is None) else None
        with httpx.Client(
            transport=self._transport, timeout=timeout, proxy=proxy,
        ) as client:
            if http_method.upper() == "GET":
                # GET carries the API params in the QUERY string: there
                # is no body to put them in.
                if body:
                    url = url + "&" + urlencode(body)
                response = client.get(url)
            else:
                response = client.post(url, data=body, files=files)

        try:
            raw = response.json()
        except ValueError:
            raw = None
        request_id = raw.get("request_id", "") if isinstance(raw, dict) else ""

        if response.status_code >= 400:
            # 429/5xx: transient. Everything else (401/403/404...) won't
            # fix itself — raise it as ISV-adjacent, never retry.
            transient = response.status_code in (429, 500, 502, 503, 504)
            raise AliexpressApiError(
                f"AliExpress HTTP {response.status_code}: {response.text[:300]}",
                code=str(response.status_code),
                category="ISP" if transient else "ISV",
                request_id=str(request_id),
                retryable=transient,
            )

        if not isinstance(raw, dict):
            raise AliexpressApiError(
                "AliExpress answered a non-JSON body",
                category="SYSTEM",
                retryable=False,
            )

        # Error envelope (GOP rides HTTP 200 — same honesty as the old
        # protocol): {code, type: SYSTEM|ISV|ISP, message, request_id},
        # or the legacy {"error_response": {...}} wrapper.
        # ANY non-zero code is an error — even when a (empty) "data"
        # rides along; swallowing it turns platform refusals into
        # silent "0 results" lies. The platform answers code as int 0
        # OR "0" — normalize before comparing.
        error = None
        code_str = "" if raw.get("code") is None else str(raw.get("code"))
        if isinstance(raw.get("error_response"), dict):
            error = raw["error_response"]
        elif code_str not in ("", "0"):
            error = raw
        if error is not None:
            code = str(error.get("code", ""))
            message = str(error.get("message") or error.get("msg") or "unknown")
            category = _category(code, str(error.get("type", "")))
            raise AliexpressApiError(
                f"AliExpress API error {code}: {message}",
                code=code,
                category=category,
                request_id=str(request_id),
                retryable=_is_throttle(code, message),
            )
        return raw

    def _ensure_valid_token(self) -> str:
        """Return a valid access token; auto-refresh when near expiry.

        Doc (refresh-token 1593 / authorize 1590): refresh BEFORE the
        access token dies — 30 minutes of margin for real 24h tokens
        (test tokens live 10s, they keep the 2s margin). While
        refresh_expires_in == 0 the refresh token is dead: only a new
        authorization helps, so fail loudly instead of looping.
        """
        token = self._store.load()
        if token is None:
            raise RuntimeError("no AliExpress token — call create_token first")

        elapsed = self._clock() - token.obtained_at
        margin = 1800 if token.expires_in_seconds > 3600 else 2
        if token.expires_in_seconds > 0 and elapsed >= token.expires_in_seconds - margin:
            if token.refresh_expires_in_seconds <= 0:
                raise PermissionError(
                    "AliExpress refresh token expired (refresh_expires_in=0) "
                    "— run 'mape auth-aliexpress' to authorize again"
                )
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


class AliexpressWebhookVerifier:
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
