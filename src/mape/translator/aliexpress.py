"""Aliexpress translator — AliExpress API JSON → core DTOs.

Mirrors the ML translator: raw JSON in, normalized data out.
The AliExpress Dropshipping API returns products in a nested structure
that we flatten into the core's SupplierEntry format.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..core.money import to_cents
from ..gateway.aliexpress import AliexpressClient


@dataclass(frozen=True)
class AliexpressProduct:
    """One product from the AliExpress catalog, normalized."""

    product_id: str
    title: str
    cost_cents: int
    """The supplier's price (dropship cost) in integer cents."""
    currency: str
    stock: int | None
    images: tuple[str, ...] = ()
    keywords: tuple[str, ...] = ()
    dimensions: str = ""
    """ML format: HxWxL,weight_grams (empty until we get details)."""
    moq: int = 1
    """Minimum order quantity."""
    shipping_days_min: int = 0
    shipping_days_max: int = 0
    orders_count: int | None = None
    """How many buyers already chose this ("3,000+" → 3000) — the
    best-seller signal, straight from the market."""
    rating: float | None = None
    """The product score (0-5) — quality signal."""
    min_sku_stock: int | None = None
    """The WEAKEST SKU stock (the binding constraint on a sale)."""
    sku_id: str = ""
    """The CHOSEN variant's sku_id — survives the whole flow
    (quote → order → payment → fulfillment). Empty for search
    results (no variant chosen yet)."""
    sku_stock: int | None = None
    """THE chosen variant's own stock — what an order for THIS sku can
    actually ship (min_sku_stock is the binding constraint ACROSS
    variants; a dead sibling variant must never block a healthy pin
    from being counted)."""
    sku_attr: str = ""
    """The chosen variant's sku_attr ("14:1052") — what ds.order.create
    expects to identify the exact SKU."""
    sku_count: int = 0
    """How many variants exist — 0/1 = single-variant (no ambiguity)."""
    variants: tuple = ()
    """The FULL variant census (detail views only): each entry
    {sku_id, sku_attr, price_cents, stock, currency} — the
    AliExpress-style selector reads it. Empty for search results."""
    store_name: str = ""
    """The seller's store (ae_store_info) — detail views."""
    store_rating: float | None = None
    """The store's aggregate score when the platform reports one."""


def image_tuple(raw) -> tuple[str, ...]:
    """Normalize the doc's `image_urls` — typed String OR String[].

    The doc declares a String ("List of main images"), the SDK answers
    an array. Slicing a raw string would cut 6 CHARACTERS off it.
    """
    if not raw:
        return ()
    if isinstance(raw, str):
        parts = [p.strip() for p in raw.replace(";", ",").split(",")]
        return tuple(p for p in parts if p)[:6]
    return tuple(str(u) for u in list(raw)[:6])


class AliexpressTranslator:
    """Normalizes AliExpress API responses to core-compatible DTOs.

    Used by the AliexpressSupplier (which implements SupplierCatalogPort)
    and by the orchestrator's sourcing step.
    """

    def __init__(self, client: AliexpressClient) -> None:
        self._client = client

    # ------------------------------------------------------------------
    # Product search (for the sourcing step)
    # ------------------------------------------------------------------

    def search_by_keyword(
        self, keywords: str, page_size: int = 20, market=None,
    ) -> list[AliexpressProduct]:
        """Search AliExpress for products matching keywords.

        Returns a list of normalized products with costs in the
        ship-to currency. Without a `market` the home defaults apply
        (BR/BRL/pt_BR); with a MarketContext (country/language/
        currency) the hunt is localized to THAT destination — the
        same keyword, another market, honest prices there.
        """
        if market is not None:
            raw = self._client.search_products(
                keywords, page_size=page_size,
                ship_to=market.country, language=market.language,
                currency=market.currency,
            )
        else:
            raw = self._client.search_products(keywords, page_size=page_size)
        return self._parse_product_list(raw, keywords)

    def get_product_details(
        self, product_id: str, sku_id: str = "", market=None,
    ) -> AliexpressProduct | None:
        """Full product details (dimensions, stock, images, THE SKU).

        `sku_id` pins the variant: when given, only that SKU's
        price/attr/stock populate the result — a sale for that SKU
        must never ship another variant. Absent → cheapest (the
        display default for single-variant browsing).

        `market` (MarketContext) localizes the truth: price, stock and
        availability are per ship-to country. Without it the home
        defaults apply (BR/BRL/pt_BR).
        """
        if market is not None:
            raw = self._client.get_product(
                product_id,
                ship_to_country=market.country,
                target_currency=market.currency,
                target_language=market.language,
            )
        else:
            raw = self._client.get_product(product_id)
        return self._parse_product_detail(raw, sku_id=sku_id)

    # ------------------------------------------------------------------
    # Parsing (raw JSON → AliexpressProduct)
    # ------------------------------------------------------------------

    def _parse_product_list(self, raw: dict, search_keywords: str) -> list[AliexpressProduct]:
        """Flatten the AliExpress product list response.

        The GOP text.search answers:
            {"code": "0", "data": {"products": [{...}], "totalCount": N}}
        Products carry targetSalePrice in the ship-to currency (BRL)
        — that is our dropship cost.
        """
        result = self._extract_result(raw, "aliexpress.ds.text.search")
        if result is None:
            return []

        products_raw = result.get("products") or result.get("product_list") or []
        # Legacy envelope shape: {"products": {"product": [...]}}
        if isinstance(products_raw, dict):
            products_raw = (
                products_raw.get("product")
                or products_raw.get("products")
                or []
            )
        keywords = tuple(search_keywords.lower().split(","))

        out: list[AliexpressProduct] = []
        for p in products_raw:
            product = self._parse_one(p, keywords)
            if product is not None:
                out.append(product)
        return out

    def _parse_product_detail(
        self, raw: dict, sku_id: str = "",
    ) -> AliexpressProduct | None:
        """Parse the FULL aliexpress.ds.product.get response.

        Extracts the listing truth: the CHOSEN SKU (when `sku_id` is
        given, THAT variant — never a substitute; empty string means
        no variant chosen → cheapest is the display default), the
        weakest SKU stock, package dimensions (HxWxL,weight_g),
        delivery days, store rating — everything the ML listing and
        the freight quote need.
        """
        result = self._extract_result(raw, "aliexpress.ds.product.get")
        if result is None:
            return None
        if isinstance(result, dict) and "ae_item_sku_info_dtos" not in result:
            # Some envelopes nest one level deeper
            for value in result.values():
                if isinstance(value, dict) and "ae_item_sku_info_dtos" in value:
                    result = value
                    break
            else:
                return None

        skus = result.get("ae_item_sku_info_dtos") or []
        if not skus:
            return None

        chosen = None
        if sku_id:
            # The variant identity is a CONTRACT: when the customer
            # picked a SKU, only THAT SKU may ship. Out of stock →
            # available_stock carries 0 and the flow decides — never
            # a silent substitute.
            chosen = next(
                (s for s in skus if str(s.get("sku_id")) == str(sku_id)),
                None,
            )
            if chosen is None:
                return None  # requested variant doesn't exist: the
                # caller reports it; inventing a fallback would ship
                # the wrong product to a paying customer.
        else:
            chosen = min(
                skus,
                key=lambda sku: to_cents(
                    str(sku.get("offer_sale_price") or "0")
                ),
            )
        stocks = [
            int(sku.get("sku_available_stock") or 0) for sku in skus
        ]
        min_stock = min(stocks) if stocks else None

        package = result.get("package_info_dto") or {}
        length = package.get("package_length") or 0
        width = package.get("package_width") or 0
        height = package.get("package_height") or 0
        weight_g = int(
            round(float(package.get("gross_weight") or 0) * 1000)
        )
        dimensions = f"{length}x{width}x{height},{weight_g}"

        logistics = result.get("logistics_info_dto") or {}
        delivery_days = int(logistics.get("delivery_time") or 0)

        base = result.get("ae_item_base_info_dto") or {}
        images_raw = result.get("ae_multimedia_info_dto") or {}
        images = image_tuple(images_raw.get("image_urls"))

        # product_id lives in ae_item_base_info_dto; the converter result
        # (main_product_id) wins when AliExpress relisted the item.
        resolved_id = (
            (result.get("product_id_converter_result") or {}).get("main_product_id")
            or skus[0].get("product_id")
            or base.get("product_id")
            or ""
        )
        # The variant census — the AliExpress-style selector reads it.
        variants = tuple(sorted(
            (
                {
                    "sku_id": str(s.get("sku_id") or ""),
                    "sku_attr": str(s.get("sku_attr") or ""),
                    "price_cents": to_cents(
                        str(s.get("offer_sale_price") or "0")
                    ),
                    "stock": (
                        int(s.get("sku_available_stock"))
                        if str(
                            s.get("sku_available_stock") or ""
                        ).lstrip("-").isdigit() else None
                    ),
                    "currency": str(s.get("currency_code") or ""),
                }
                for s in skus
            ),
            key=lambda v: v["sku_id"],
        ))

        store = result.get("ae_store_info") or {}
        store_rating = store.get("item_as_described_rating")
        try:
            store_rating = float(store_rating) if store_rating else None
        except (TypeError, ValueError):
            store_rating = None

        return AliexpressProduct(
            product_id=str(resolved_id),
            title=base.get("subject") or base.get("title") or "",
            cost_cents=to_cents(str(chosen.get("offer_sale_price") or "0")),
            currency=str(chosen.get("currency_code") or ""),
            stock=min_stock,
            images=images,
            keywords=(),
            dimensions=dimensions,
            shipping_days_min=delivery_days,
            shipping_days_max=delivery_days,
            min_sku_stock=min_stock,
            sku_id=str(chosen.get("sku_id") or ""),
            sku_attr=str(chosen.get("sku_attr") or ""),
            sku_stock=(
                int(chosen.get("sku_available_stock"))
                if str(chosen.get("sku_available_stock") or "").lstrip("-").isdigit()
                else None
            ),
            sku_count=len(skus),
            variants=variants,
            store_name=str(store.get("store_name") or ""),
            store_rating=store_rating,
        )

    def _parse_one(self, p: dict, keywords: tuple) -> AliexpressProduct | None:
        """Normalize one raw product dict to an AliexpressProduct."""
        product_id = str(
            p.get("product_id")
            or p.get("productId")
            or p.get("itemId")
            or ""
        )
        if not product_id:
            return None

        title = (
            p.get("subject")
            or p.get("product_title")
            or p.get("title")
            or ""
        )
        # Live payload (2026-10): targetSalePrice is the honest cost in
        # the ship-to currency; salePrice/originalPrice are the CNY
        # values. Legacy shapes use snake_case.
        price_raw = (
            p.get("targetSalePrice")
            or p.get("salePrice")
            or p.get("offer_sale_price")
            or p.get("sale_price")
            or p.get("originalPrice")
            or p.get("product_price")
            or "0"
        )
        cost_cents = to_cents(price_raw)

        # Dropship search: stock is unknown (the supplier ships direct);
        # legacy/local catalogs may still report numbers.
        stock_raw = p.get("stock") or p.get("saled_count")
        stock = int(stock_raw) if stock_raw is not None else None

        images_raw = (
            p.get("image_urls")
            or ([p.get("itemMainPic")] if p.get("itemMainPic") else [])
            or ([p.get("image_url")] if p.get("image_url") else [])
            or p.get("product_images")
            or []
        )
        if isinstance(images_raw, str):
            images_raw = [images_raw]

        moq = int(p.get("min_order_quantity") or p.get("moq") or 1)
        days_min = int(p.get("delivery_days_min") or p.get("shipping_days_min") or 0)
        days_max = int(p.get("delivery_days_max") or p.get("shipping_days_max") or 0)

        # Popularity: "3,000+" orders → 3000; "4.9" score → 4.9
        orders_count = None
        orders_raw = p.get("orders") or p.get("saledCount") or ""
        digits = "".join(ch for ch in str(orders_raw) if ch.isdigit())
        if digits:
            orders_count = int(digits)

        rating = None
        try:
            rating = float(p.get("score") or 0) or None
        except (TypeError, ValueError):
            rating = None

        return AliexpressProduct(
            product_id=product_id,
            title=title,
            cost_cents=cost_cents,
            currency=(
                # Live payload answers targetOriginalPriceCurrency (BRL)
                # while salePriceCurrency stays CNY — the TARGET is ours.
                p.get("targetSalePriceCurrency")
                or p.get("targetOriginalPriceCurrency")
                or p.get("currency")
                or p.get("salePriceCurrency")
                or p.get("target_currency")
                or "BRL"
            ),
            stock=stock,
            images=tuple(str(u) for u in images_raw[:6]),
            keywords=keywords,
            moq=moq,
            shipping_days_min=days_min,
            shipping_days_max=days_max,
            orders_count=orders_count,
            rating=rating,
        )

    @staticmethod
    def _extract_result(raw: dict, method: str) -> dict | None:
        """Extract the payload from an AliExpress response envelope.

        Two shapes exist:
        1. GOP (current): {"code": "0", "data": {...}}
        2. Legacy IOP: {"aliexpress_ds_product_list_query_response":
                          {"result": {...}}}
        Errors arrive as {"code": "Something", "message": "..."} — the
        gateway raises before we get here; an unknown shape is None.
        """
        # GOP shape — success is "0" (text.search) or "200" (other
        # endpoints); anything else is an error the gateway already
        # raised, so an unexpected code simply means "no payload".
        if raw.get("code") in ("0", 0, "200", 200) and isinstance(raw.get("data"), dict):
            return raw["data"]
        # Legacy envelope
        method_name = method.lstrip("/").replace(".", "_")
        key = f"{method_name}_response"
        for candidate in [key, "result"]:
            if candidate in raw:
                inner = raw[candidate]
                if isinstance(inner, dict):
                    return inner.get("result") or inner
        return None
