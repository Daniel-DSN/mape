"""AliExpress catalog router — the BROWSE experience, per country.

The consultation catalog (the user's spec): browse like AliExpress,
infinite scroll (the doc's own pageIndex), every product a card,
click → the AliExpress-style detail (gallery, variants, store,
suppliers). ALWAYS separated by country — a US price never poses as
the BR truth — and CACHE-ONLY: nothing here writes the products or
orders tables; the per-market cache answers the second visit.

    GET  /v1/aliexpress/catalog               browse (page-indexed)
    POST /v1/aliexpress/catalog/badges        local/stock marks per card
    GET  /v1/aliexpress/catalog/suppliers     one product's origins
    GET  /v1/aliexpress/catalog/product/{id}  the clickable detail

The supplier dimension: ds.freight.query answers delivery_options[]
with ship_from_country — the ORIGIN. An origin that equals the
destination is a LOCAL supplier (domestic freight — the whole point:
avoid international shipping when the country can supply itself);
everything else is international. One quote per card is the
expensive call, so it lives 1h in the freight cache.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from ...gateway.aliexpress import AliexpressApiError
from ...market.context import market_of
from ...market.freight import parse_freight_options
from ...security.auth import User
from ...security.rbac import Action
from ..deps import action_user, get_state
from ..hub import ApiNotConfigured, aliexpress_client_for
from ..state import AppState
from .ae_search import HOME_MARKET, _country_or_422

router = APIRouter(prefix="/v1/aliexpress/catalog", tags=["aliexpress-catalog"])

#: The browse sort menu → the platform's sortBy values.
CATALOG_SORTS = {
    "orders": "orders,desc",
    "price_asc": "min_price,asc",
    "price_desc": "min_price,desc",
    "rating": "comments,desc",
}

MAX_PAGE_SIZE = 20


def _client(user: User, state: AppState):
    try:
        return aliexpress_client_for(user, state.user_apis, state.data_dir)
    except ApiNotConfigured:
        raise HTTPException(
            status_code=403,
            detail="configure sua API AliExpress primeiro: "
                   "PUT /v1/apis/aliexpress/keys",
        )


def _quote_suppliers(
    connection, product_id: str, country: str, sku_id: str,
) -> list[dict]:
    """One product's delivery options as supplier rows (doc-shaped
    parse), sorted: LOCAL origins first, then cheapest.

    Raises whatever the platform said (caller decides how loud)."""
    raw = connection.client.freight_query(
        product_id, 1,
        ship_to_country=country, sku_id=sku_id,
    )
    quotes = parse_freight_options(raw)
    rows = []
    for q in quotes:
        rows.append({
            "code": q.code,
            "company": q.company,
            "ship_from_country": q.ship_from_country,
            "is_local": q.ship_from_country == country,
            "freight_cents": q.freight_cents,
            "currency": q.currency,
            "min_days": q.min_delivery_days,
            "max_days": q.max_delivery_days,
            "tracking": q.tracking,
            "available_stock": q.available_stock,
        })
    rows.sort(key=lambda r: (not r["is_local"], r["freight_cents"]))
    return rows


# ----------------------------------------------------------------------
# Browse — the infinite-scroll page
# ----------------------------------------------------------------------

@router.get("")
def browse(
    keyword: str = Query("", max_length=64),
    country: str = Query(HOME_MARKET, max_length=2),
    category_id: int = Query(0, ge=0),
    sort: str = Query("orders", pattern="^(orders|price_asc|price_desc|rating)$"),
    page: int = Query(1, ge=1, le=100),
    page_size: int = Query(MAX_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE),
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> dict:
    """One page of the market's catalog — `page` is the scroll cursor.

    keyword OR category_id (the doc marks keyWord optional when the
    browse is categorical); prices come in the MARKET's currency —
    the honest "custo por país", never a blended BRL. The page is
    write-through cached per (product, country): consultation only.
    """
    market = _country_or_422(country)
    if not keyword.strip() and not category_id:
        raise HTTPException(
            status_code=422,
            detail="keyword (≥2 chars) or category_id required",
        )

    connection = _client(user, state)
    market_ctx = market_of(market)

    raw = _call_platform_catalog(
        lambda: connection.client.search_products(
            keyword.strip(), page_size=page_size,
            sort=CATALOG_SORTS[sort], page_index=page,
            ship_to=market_ctx.country,
            language=market_ctx.language,
            currency=market_ctx.currency,
        ),
    )
    from ...translator.aliexpress import AliexpressTranslator

    products = AliexpressTranslator(
        connection.client,
    )._parse_product_list(raw, keyword)

    # Write-through per-market cache — never the products table.
    if products:
        from ...persistence import AeProductStore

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
            keyword=keyword.strip(), ship_to=market,
        )

    items = [{
        "product_id": p.product_id,
        "title": p.title,
        "cost_cents": p.cost_cents,
        "currency": p.currency or market_ctx.currency,
        "images": list(p.images)[:3],
        "orders_count": p.orders_count,
        "rating": p.rating,
        "stock": p.stock,
        "moq": p.moq,
        "shipping_days_max": p.shipping_days_max,
    } for p in products]

    return {
        "country": market_ctx.country,
        "currency": market_ctx.currency,
        "sort": sort,
        "page": page,
        "page_size": page_size,
        # the platform pages full-size until exhausted: a full page
        # means there is (probably) more to scroll
        "has_more": len(items) == page_size,
        "products": items,
    }


def _call_platform_catalog(fn):
    """Dial the platform — its refusal surfaces as 502 with the code,
    never as a silent empty page."""
    try:
        return fn()
    except AliexpressApiError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"AliExpress {exc.code or 'error'}: {exc}"[:300],
        )


# ----------------------------------------------------------------------
# Badges — the availability marks on the cards
# ----------------------------------------------------------------------

class BadgeRequest(BaseModel):
    country: str = Field(max_length=2)
    product_ids: list[str] = Field(min_length=1, max_length=MAX_PAGE_SIZE)


@router.post("/badges")
def badges(
    body: BadgeRequest,
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> dict:
    """Local-supplier and stock marks for the VISIBLE cards.

    One freight quote per product is the expensive call of a browse
    grid — the 1h freight cache answers every view after the first.
    A product that fails to quote gets an honest badge
    (quotable: false), never a fake "no local" and never a broken
    batch: one dead quote must not hide the other nineteen.
    """
    market = _country_or_422(body.country)
    connection = _client(user, state)
    from ...persistence import AeFreightStore

    cache = AeFreightStore(state.engine)
    badges = []
    for product_id in body.product_ids:
        cached = cache.get_fresh(product_id, ship_to=market, sku_id="")
        if cached is None:
            try:
                rows = _quote_suppliers(connection, product_id, market, "")
                cache.put(product_id, rows, ship_to=market, sku_id="")
            except Exception:
                rows = None  # the badge says "não cotável" — a dead quote
                # must not hide the other nineteen
        else:
            rows = cached

        if not rows:
            badges.append({
                "product_id": product_id,
                "quotable": False, "has_local": False,
                "local_freight_cents": None, "local_min_days": None,
                "intl_freight_cents": None, "stock": None,
                "currency": "",
            })
            continue

        local_rows = [r for r in rows if r["is_local"]]
        intl_rows = [r for r in rows if not r["is_local"]]
        stocks = [
            r["available_stock"] for r in rows
            if r["available_stock"] is not None
        ]
        badges.append({
            "product_id": product_id,
            "quotable": True,
            "has_local": bool(local_rows),
            "local_freight_cents": (
                min(r["freight_cents"] for r in local_rows)
                if local_rows else None
            ),
            "local_min_days": (
                min(r["min_days"] for r in local_rows if r["min_days"])
                if any(r["min_days"] for r in local_rows) else None
            ),
            "intl_freight_cents": (
                min(r["freight_cents"] for r in intl_rows)
                if intl_rows else None
            ),
            "stock": min(stocks) if stocks else None,
            "currency": rows[0]["currency"] if rows else "",
        })
    return {"country": market, "badges": badges}


# ----------------------------------------------------------------------
# Suppliers — one product's delivery origins
# ----------------------------------------------------------------------

@router.get("/suppliers")
def suppliers(
    product_id: str = Query(min_length=4, max_length=32),
    country: str = Query(HOME_MARKET, max_length=2),
    sku_id: str = Query("", max_length=32),
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> dict:
    """The card's supplier list: company, ORIGIN (with the local
    badge), freight, days, tracking. Local (ship_from == destination)
    sorts first — the domestic option is the point of the catalog."""
    market = _country_or_422(country)
    connection = _client(user, state)
    from ...persistence import AeFreightStore

    cache = AeFreightStore(state.engine)
    rows = cache.get_fresh(product_id, ship_to=market, sku_id=sku_id)
    if rows is None:
        rows = _quote_suppliers(connection, product_id, market, sku_id)
        cache.put(product_id, rows, ship_to=market, sku_id=sku_id)
    return {
        "product_id": product_id,
        "country": market,
        "sku_id": sku_id,
        "suppliers": rows,
    }


# ----------------------------------------------------------------------
# Detail — the clickable card, AliExpress-style
# ----------------------------------------------------------------------

@router.get("/product/{product_id}")
def product_detail(
    product_id: str,
    country: str = Query(HOME_MARKET, max_length=2),
    sku_id: str = Query("", max_length=32),
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> dict:
    """The card's full page: gallery, price, the variant census
    (each SKU's price/stock/attr — the selector), the store, the
    delivery estimate. A click is rare — the call is live, per
    market, honoring the sku pin when given."""
    market = _country_or_422(country)
    connection = _client(user, state)
    market_ctx = market_of(market)

    raw = _call_platform_catalog(
        lambda: connection.client.get_product(
            product_id,
            ship_to_country=market_ctx.country,
            target_currency=market_ctx.currency,
            target_language=market_ctx.language,
        ),
    )
    from ...translator.aliexpress import AliexpressTranslator

    product = AliexpressTranslator(
        connection.client,
    )._parse_product_detail(raw, sku_id=sku_id)
    if product is None:
        raise HTTPException(
            status_code=404,
            detail="product not found on the platform "
                   f"(market {market_ctx.country}, sku {sku_id or 'unpinned'})",
        )

    return {
        "product_id": product.product_id,
        "country": market_ctx.country,
        "title": product.title,
        "cost_cents": product.cost_cents,
        "currency": product.currency or market_ctx.currency,
        "images": list(product.images),
        "variants": [dict(v) for v in product.variants],
        "sku_id": product.sku_id,
        "sku_attr": product.sku_attr,
        "sku_stock": product.sku_stock,
        "min_sku_stock": product.min_sku_stock,
        "store_name": product.store_name,
        "store_rating": product.store_rating,
        "shipping_days_min": product.shipping_days_min,
        "shipping_days_max": product.shipping_days_max,
        "dimensions": product.dimensions,
        "orders_count": product.orders_count,
        "rating": product.rating,
    }
