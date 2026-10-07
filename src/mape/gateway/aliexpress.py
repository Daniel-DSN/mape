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
    obtained_at: float = 0.0  # time.monotonic()


class AliexpressTokenStore:
    """Simple token cache (same injection pattern as the Vault)."""

    def __init__(self) -> None:
        self._token: AliexpressToken | None = None

    def save(self, token: AliexpressToken) -> None:
        self._token = AliexpressToken(
            **{**token.__dict__, "obtained_at": time.monotonic()}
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
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._app_key = app_key
        self._app_secret = app_secret
        self._store = store or AliexpressTokenStore()
        self._transport = transport
        self._clock = clock
        self._sleep = sleep  # injected: the throttle retry must be testable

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
        refresh_expires_in again; a missing field keeps the CURRENT
        value — resetting it to 0 would lock us out of the next refresh.
        """
        current = self._store.load()
        if current is None:
            raise RuntimeError("no AliExpress token stored — call create_token first")
        raw = self._post(
            method="/auth/token/refresh",
            api_params={"refresh_token": current.refresh_token},
        )
        token = AliexpressToken(
            access_token=raw.get("access_token", ""),
            refresh_token=raw.get("refresh_token", current.refresh_token),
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
        estimates and availability for THAT market. The ds family
        spells it `shipToCountry` (see get_product) while this call
        has always sent `countryCode` — we send both, the platform
        honors the one it knows. `currency` defaults to BRL: ONE
        honest comparable unit for the panel (the compare grid never
        juggles FX); a caller pricing another market passes that
        market's currency explicitly.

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
                "shipToCountry": market,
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
    ) -> dict:
        """Get product details (aliexpress.ds.product.get).

        Returns the FULL truth: per-SKU stock and prices, package
        dimensions (feeds the ML shipping quote), delivery time to the
        destination, store ratings — everything the listing needs.

        Doc: ship_to_country and product_id are REQUIRED; the response
        language/currency ride `target_language`/`target_currency`
        (there is no `local` parameter on this endpoint). The defaults
        are the home market (BR/pt_BR/BRL); a destination-aware caller
        passes the destination's MarketContext values — prices, stock
        and availability are per ship-to country.
        """
        return self._post(
            method="aliexpress.ds.product.get",
            api_params={
                "product_id": product_id,
                "ship_to_country": (ship_to_country or "BR").upper()[:2],
                "target_currency": target_currency or "BRL",
                "target_language": target_language or "pt_BR",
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
        raw = self._post(api_method, api_params)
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

        queryDeliveryReq is a JSON object; province XOR provinceCode.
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
            request["province"] = province
        return self._post(
            method="aliexpress.ds.freight.query",
            api_params={"queryDeliveryReq": json.dumps(request)},
        )

    def get_address_tree(
        self, country_code: str = "BR", language: str = "pt_BR"
    ) -> dict:
        """Valid province/city names for a country (ds.address.get).

        The FAQ (place-order-error) points here when AE answers
        B_DROPSHIPPER_DELIVERY_ADDRESS_VALIDATE_FAIL: the province/city
        must be the EXACT names AE knows for that country.
        """
        return self._post(
            method="aliexpress.ds.address.get",
            api_params={"countryCode": country_code, "language": language},
        )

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

    def _post(self, method: str, api_params: dict) -> dict:
        """Signed GOP request with the doc's throttle policy.

        Doc (api QPS 1687 / ds.product.get FAQ): the connection allows
        ~500 QPS and 1-2% of calls come back throttled — "sleep for 1-2
        seconds and request again". Only throttle/service-unavailable
        failures retry (ISV = our bug, retrying repeats the bug).
        """
        return self._retry(lambda: self._send(method, api_params))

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
        if not method.startswith("/auth/"):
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
        with httpx.Client(
            transport=self._transport, timeout=timeout,
        ) as client:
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
