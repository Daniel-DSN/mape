"""AliExpress search router — live search through the USER's connection.

Multi-filter, four views (all per-user clients — /v1/apis/hub rules):

    GET /v1/aliexpress/countries    the selectable ship-to markets
    GET /v1/aliexpress/search       products: keyword + country + price
                                    + orders + rating + ship days + sort
    GET /v1/aliexpress/suppliers    suppliers aggregated from the search
                                    (every store behind the results,
                                    in the selected market)
    GET /v1/aliexpress/compare      GLOBAL: one keyword, N countries —
                                    the same product priced per market
    GET /v1/aliexpress/categories   the seller's category tree (POP)

Filters compose: `?keyword=caneca&country=US&max_price_cents=5000`
Prices always come back in BRL (one honest comparable unit — the
compare grid never juggles FX). Searches in the HOME market (BR) are
also persisted (AeProductStore cache, 24h TTL); other markets stay
live-only so the cache keeps meaning "what BR pays".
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

# The selectable markets — ISO-2 → name (pt-BR). The platform accepts
# the full ISO list; these are the ones a BR store actually serves.
SHIP_TO_COUNTRIES: dict[str, str] = {
    "BR": "Brasil",
    "US": "Estados Unidos",
    "PT": "Portugal",
    "ES": "Espanha",
    "DE": "Alemanha",
    "FR": "França",
    "IT": "Itália",
    "GB": "Reino Unido",
    "CA": "Canadá",
    "MX": "México",
    "AR": "Argentina",
    "CL": "Chile",
    "CO": "Colômbia",
    "PE": "Peru",
    "AU": "Austrália",
    "JP": "Japão",
    "NL": "Holanda",
    "BE": "Bélgica",
    "CH": "Suíça",
    "SE": "Suécia",
}
HOME_MARKET = "BR"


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
# The markets menu + shared helpers
# ----------------------------------------------------------------------

def _country_or_422(country: str) -> str:
    code = (country or HOME_MARKET).upper().strip()
    if code not in SHIP_TO_COUNTRIES:
        raise HTTPException(
            status_code=422,
            detail=f"mercado desconhecido: {code} — "
                   f"conhecidos: {', '.join(sorted(SHIP_TO_COUNTRIES))}",
        )
    return code


@router.get("/countries")
def countries(
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
) -> list[dict]:
    """The selectable ship-to markets — drives the dropdown."""
    return [
        {"code": code, "name": name, "home": code == HOME_MARKET}
        for code, name in sorted(SHIP_TO_COUNTRIES.items())
    ]


# ----------------------------------------------------------------------
# Live search with filters
# ----------------------------------------------------------------------

def _fetch(
    state: AppState, client, keyword: str, limit: int,
    ship_to: str = HOME_MARKET,
) -> list:
    """Live search → parsed products; cached ONLY for the home market.

    The AeProductStore is keyed by product_id — a US price written as
    if it were THE price would lie to the BR catalog. So: BR writes
    the cache (the catalog's truth), every other market stays
    live-only.
    """
    from ...translator.aliexpress import AliexpressTranslator

    raw = _call_platform(
        lambda: client.search_products(keyword, page_size=limit, ship_to=ship_to)
    )
    products = AliexpressTranslator(client)._parse_product_list(raw, keyword)
    if products and ship_to == HOME_MARKET:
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
            keyword=keyword,
        )
    return products


@router.get("/search", response_model=SearchResponse)
def search(
    keyword: str = Query(min_length=2, max_length=64),
    country: str = Query(HOME_MARKET, max_length=2),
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
    """Products by keyword in the SELECTED market + every filter."""
    market = _country_or_422(country)
    connection = _client(user, state)
    products = _fetch(state, connection.client, keyword, page_size, ship_to=market)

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
    country: str = Query(HOME_MARKET, max_length=2),
    page_size: int = Query(40, ge=1, le=50),
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> list[dict]:
    """Every supplier behind a keyword, in the SELECTED market.

    The raw search carries store identity when the platform sends it
    (store/storeId/seller key spellings); when it doesn't, each
    product still maps to its supplier by id. Aggregated: how many
    products, how many orders, best rating, cheapest cost.
    """
    market = _country_or_422(country)
    connection = _client(user, state)
    raw = _call_platform(
        lambda: connection.client.search_products(
            keyword, page_size=page_size, ship_to=market,
        )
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
        pid = str(
            item.get("product_id") or item.get("productId")
            or item.get("itemId") or ""
        )
        if not pid:
            continue
        if not sid:
            # No store identity in the payload: the PRODUCT is the
            # supplier unit (the old fallback sat AFTER `continue` —
            # dead code that silently dropped every anonymous item).
            sid = f"p:{pid}"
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
# Compare — one keyword, N countries, the same product everywhere
# ----------------------------------------------------------------------

class CompareOffer(BaseModel):
    cost_cents: int
    shipping_days_max: int = 0
    available: bool = True


class CompareRow(BaseModel):
    product_id: str
    title: str
    image: str = ""
    offers: dict[str, CompareOffer]
    countries_found: int
    cheapest_country: str
    cheapest_cents: int
    priciest_cents: int
    spread_percent: float = 0.0


class CompareResponse(BaseModel):
    keyword: str
    countries: list[str]
    rows: list[CompareRow]


@router.get("/compare", response_model=CompareResponse)
def compare(
    keyword: str = Query(min_length=2, max_length=64),
    countries: str = Query(
        f"{HOME_MARKET},US,DE", max_length=40,
        description="comma-separated ISO-2 codes, e.g. BR,US,DE",
    ),
    page_size: int = Query(10, ge=1, le=20),
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> dict:
    """The GLOBAL view: the same product priced in every market.

    One keyword, up to five selected countries, one live search per
    market (throttled by the client's own pacing). Joined by
    product_id: each row is a product with its price/delivery per
    country, the cheapest market highlighted and the spread — the
    seed of every arbitrage decision.
    """
    codes = [c.strip().upper() for c in countries.split(",") if c.strip()]
    codes = [c for c in codes if c][:5]
    if not codes:
        raise HTTPException(status_code=422, detail="nenhum país selecionado")
    for code in codes:
        _country_or_422(code)

    connection = _client(user, state)
    from ...translator.aliexpress import AliexpressTranslator

    translator = AliexpressTranslator(connection.client)
    by_product: dict[str, dict] = {}
    for code in codes:
        raw = _call_platform(
            lambda c=code: connection.client.search_products(
                keyword, page_size=page_size, ship_to=c,
            )
        )
        products = translator._parse_product_list(raw, keyword)
        for p in products:
            row = by_product.setdefault(p.product_id, {
                "product_id": p.product_id,
                "title": p.title,
                "image": next(iter(p.images), ""),
                "offers": {},
            })
            row["offers"][code] = CompareOffer(
                cost_cents=p.cost_cents,
                shipping_days_max=p.shipping_days_max,
            )

    rows = []
    for row in by_product.values():
        offers = row["offers"]
        if len(offers) < 2:
            continue  # one market alone is not a comparison
        prices = {c: o.cost_cents for c, o in offers.items()}
        cheapest = min(prices, key=prices.get)
        priciest = max(prices.values())
        cheapest_cents = prices[cheapest]
        spread = (
            round((priciest - cheapest_cents) / cheapest_cents * 100, 1)
            if cheapest_cents else 0.0
        )
        rows.append(CompareRow(
            product_id=row["product_id"],
            title=row["title"],
            image=row["image"],
            offers=offers,
            countries_found=len(offers),
            cheapest_country=cheapest,
            cheapest_cents=cheapest_cents,
            priciest_cents=priciest,
            spread_percent=spread,
        ))

    rows.sort(key=lambda r: (-r.countries_found, -r.spread_percent))
    return {
        "keyword": keyword,
        "countries": codes,
        "rows": [r.model_dump() for r in rows],
    }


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
