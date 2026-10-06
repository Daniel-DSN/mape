"""AliExpress search router — live search through the USER's connection.

Multi-filter, three views (all per-user clients — /v1/apis/hub rules):

    GET /v1/aliexpress/search       products: keyword + price + orders
                                    + rating + ship days + sort + page
    GET /v1/aliexpress/suppliers    suppliers aggregated from the search
                                    (every store behind the results)
    GET /v1/aliexpress/categories   the seller's category tree (POP)

Filters compose: `?keyword=caneca&max_price_cents=5000&min_orders=100`
Searches are ALSO persisted (AeProductStore cache, 24h TTL) so the
second user asking the same keyword reads OUR database, not the API.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from ...gateway.aliexpress import AliexpressApiError
from ...security.auth import User
from ...security.rbac import Action
from ..deps import action_user, get_state
from ..hub import ApiNotConfigured, aliexpress_client_for
from ..state import AppState

router = APIRouter(prefix="/v1/aliexpress", tags=["aliexpress"])


def _call_platform(fn):
    """Dial the platform — its refusal surfaces as 502 with the code,
    never as a silent '0 results'."""
    try:
        return fn()
    except AliexpressApiError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"AliExpress {exc.code or 'error'}: {exc}"[:300],
        )

SORTS = {
    "orders": "orders,desc",
    "price_asc": "min_price,asc",
    "price_desc": "min_price,desc",
    "rating": "comments,desc",
}


def _client(user: User, state: AppState):
    try:
        return aliexpress_client_for(user, state.user_apis, state.data_dir)
    except ApiNotConfigured:
        raise HTTPException(
            status_code=403,
            detail="configure sua API AliExpress primeiro: "
                   "PUT /v1/apis/aliexpress/keys",
        )


class ProductHit(BaseModel):
    product_id: str
    sku: str
    title: str
    cost_cents: int
    currency: str = "BRL"
    images: list[str] = []
    orders_count: int | None = None
    rating: float | None = None
    shipping_days_min: int = 0
    shipping_days_max: int = 0
    moq: int = 1
    stock: int | None = None


class SupplierHit(BaseModel):
    supplier_id: str
    name: str
    products_count: int
    total_orders: int
    best_rating: float | None = None
    cheapest_cents: int | None = None
    sample_product_ids: list[str] = []


class SearchResponse(BaseModel):
    keyword: str
    total: int
    filtered: int
    products: list[ProductHit]


# ----------------------------------------------------------------------
# Live search with filters
# ----------------------------------------------------------------------

def _fetch(state: AppState, client, keyword: str, limit: int) -> list:
    """Live search → cached rows (AeProductStore keeps 24h TTL)."""
    from ...persistence import AeProductStore

    raw = _call_platform(lambda: client.search_products(keyword, page_size=limit))
    from ...translator.aliexpress import AliexpressTranslator

    products = AliexpressTranslator(client)._parse_product_list(raw, keyword)
    if products:
        AeProductStore(state.engine).upsert_many(
            [{
                "product_id": p.product_id, "title": p.title,
                "cost_cents": p.cost_cents, "currency": p.currency,
                "stock": p.stock, "images": list(p.images),
                "dimensions": p.dimensions,
                "shipping_days_min": p.shipping_days_min,
                "shipping_days_max": p.shipping_days_max,
                "moq": p.moq, "orders_count": p.orders_count,
                "rating": p.rating, "sku": f"AE-{p.product_id}",
                "categories": [],
            } for p in products],
            keyword=keyword,
        )
    return products


@router.get("/search", response_model=SearchResponse)
def search(
    keyword: str = Query(min_length=2, max_length=64),
    sort: str = Query("orders", pattern="^(orders|price_asc|price_desc|rating)$"),
    min_price_cents: int = Query(0, ge=0),
    max_price_cents: int = Query(0, ge=0),
    min_orders: int = Query(0, ge=0),
    min_rating: float = Query(0.0, ge=0, le=5),
    max_ship_days: int = Query(0, ge=0),
    page_size: int = Query(20, ge=1, le=50),
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> dict:
    """Products by keyword + every filter composing."""
    connection = _client(user, state)
    products = _fetch(state, connection.client, keyword, page_size)

    def keep(p) -> bool:
        if min_price_cents and p.cost_cents < min_price_cents:
            return False
        if max_price_cents and p.cost_cents > max_price_cents:
            return False
        if min_orders and (p.orders_count or 0) < min_orders:
            return False
        if min_rating and (p.rating or 0) < min_rating:
            return False
        if max_ship_days and p.shipping_days_max > max_ship_days:
            return False
        return True

    hits = [p for p in products if keep(p)]
    return {
        "keyword": keyword,
        "total": len(products),
        "filtered": len(hits),
        "products": [ProductHit(
            product_id=p.product_id,
            sku=f"AE-{p.product_id}",
            title=p.title,
            cost_cents=p.cost_cents,
            currency=p.currency,
            images=list(p.images)[:3],
            orders_count=p.orders_count,
            rating=p.rating,
            shipping_days_min=p.shipping_days_min,
            shipping_days_max=p.shipping_days_max,
            moq=p.moq,
            stock=p.stock,
        ).model_dump() for p in hits],
    }


# ----------------------------------------------------------------------
# Suppliers — aggregated from the search results
# ----------------------------------------------------------------------

@router.get("/suppliers", response_model=list[SupplierHit])
def suppliers(
    keyword: str = Query(min_length=2, max_length=64),
    page_size: int = Query(40, ge=1, le=50),
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> list[dict]:
    """Every supplier behind a keyword — the API's store list.

    The raw search carries store identity when the platform sends it
    (store/storeId/seller key spellings); when it doesn't, each
    product still maps to its supplier by id. Aggregated: how many
    products, how many orders, best rating, cheapest cost.
    """
    connection = _client(user, state)
    raw = _call_platform(
        lambda: connection.client.search_products(keyword, page_size=page_size)
    )
    from ...translator.aliexpress import AliexpressTranslator

    items = AliexpressTranslator._extract_result(
        raw, "aliexpress.ds.text.search",
    )
    product_list = []
    if isinstance(items, dict):
        product_list = items.get("productList") or items.get("products") or []

    agg: dict[str, dict] = {}
    for item in product_list:
        if not isinstance(item, dict):
            continue
        sid = str(
            item.get("storeId") or item.get("store_id")
            or item.get("sellerId") or item.get("seller_id")
            or item.get("shopId") or ""
        )
        name = str(
            item.get("storeName") or item.get("store_name")
            or item.get("shopName") or item.get("seller_name") or ""
        )
        pid = str(item.get("product_id") or item.get("productId") or "")
        if not sid:
            if not pid:
                continue
            sid = f"p:{pid}"  # product-level supplier identity
            name = name or (item.get("subject") or item.get("title") or "")[:40]
        bucket = agg.setdefault(sid, {
            "supplier_id": sid, "name": name, "products_count": 0,
            "total_orders": 0, "best_rating": None,
            "cheapest_cents": None, "sample_product_ids": [],
        })
        bucket["products_count"] += 1
        if len(bucket["sample_product_ids"]) < 5:
            bucket["sample_product_ids"].append(pid)
        orders_raw = str(item.get("orders") or item.get("saledCount") or "")
        digits = "".join(c for c in orders_raw if c.isdigit())
        if digits:
            bucket["total_orders"] += int(digits)
        try:
            score = float(item.get("score") or 0)
            if score and (bucket["best_rating"] is None or score > bucket["best_rating"]):
                bucket["best_rating"] = score
        except (TypeError, ValueError):
            pass
        price_raw = str(
            item.get("targetSalePrice") or item.get("salePrice")
            or item.get("sale_price") or "0"
        ).replace(",", ".")
        try:
            from ...core.money import to_cents

            cents = to_cents(price_raw)
            if cents and (
                bucket["cheapest_cents"] is None or cents < bucket["cheapest_cents"]
            ):
                bucket["cheapest_cents"] = cents
        except (ValueError, TypeError):
            pass

    return sorted(
        agg.values(),
        key=lambda s: (-s["total_orders"], -s["products_count"]),
    )


# ----------------------------------------------------------------------
# Categories — the seller's POP tree
# ----------------------------------------------------------------------

@router.get("/categories")
def categories(
    parent_id: int = Query(0, ge=0),
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> dict:
    """The category tree this user's seller account can post under."""
    connection = _client(user, state)
    try:
        return {
            "parent_id": parent_id,
            "children": _call_platform(
                lambda: connection.client.query_seller_categories(
                    category_id=parent_id,
                )
            ),
        }
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"categorias indisponíveis: {type(exc).__name__}: {exc}"[:300],
        )
