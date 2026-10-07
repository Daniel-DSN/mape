"""Market endpoints — arbitrage, benchmark and the cash-flow X-ray.

POST /v1/arbitrage/search    same product, two countries
POST /v1/benchmark           our floor against a measured market price
POST /v1/market/cash-flow    every cent of ONE sale, itemized

The panel's data layer calls exactly these paths; the CLI runs the
same market/* functions with printed output.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from ...security.auth import User
from ...security.rbac import Action
from ..deps import action_user, get_state
from ..state import AppState

router = APIRouter(prefix="/v1", tags=["market"])

from ...market.cash_flow import COUNTRY_CURRENCIES, ML_COMMISSION_RATE
from ...market.seller_freight import planning_shipping_cents

CURRENCIES = {code: currency for code, (currency, _lang) in COUNTRY_CURRENCIES.items()}
"""Markets the scanner knows — the CENTRAL map (cash_flow), never a
local copy. (The old planning-rate constants are GONE: live FX via
market.fx.FxService decides; dead rates must not sit around
masquerading as defaults.)"""


class ArbitrageRequest(BaseModel):
    keyword: str = Field(min_length=2, max_length=128)
    buy: str = "BR"
    sell: str = "US"


class BenchmarkRequest(BaseModel):
    keyword: str = Field(min_length=1, max_length=128)
    market_price: str | None = None
    """'55,00' or '55.00' — the panel sends the price the user typed."""


class CashFlowRequest(BaseModel):
    sale_price_cents: int = Field(gt=0)
    supplier_cost_cents: int = Field(ge=0)
    channel: str = "mercado_livre"
    freight_cents: int = Field(default=0, ge=0)
    """The REAL freight quote (ds.freight.query), when the caller has
    one — joins the supplier cost into the landed cost."""


def _parse_money(raw: str | None) -> int | None:
    """'R$ 55,00' → 5500 cents — the CLI's cleaning rule."""
    if not raw:
        return None
    cleaned = raw.replace("R$", "").replace(" ", "").replace(",", ".")
    try:
        return int((Decimal(cleaned) * 100).to_integral_value())
    except (InvalidOperation, ValueError) as error:
        raise HTTPException(
            status_code=422, detail=f"invalid price '{raw}'"
        ) from error


def _market_out(price) -> dict:
    return {
        "country": price.country,
        "currency": price.currency,
        "price": str(price.price),
        "shipping_days": int(price.shipping_days),
    }


def _opportunity_out(opportunity) -> dict:
    return {
        "product_id": opportunity.product_id,
        "title": opportunity.title,
        "buy_market": _market_out(opportunity.buy_market),
        "sell_market": _market_out(opportunity.sell_market),
        "spread_percent": str(opportunity.spread_percent),
        "shipping_cost_cents": int(opportunity.shipping_cost_cents),
        "net_margin_cents": int(opportunity.net_margin_cents),
        "commission_percent": str(opportunity.commission_percent),
        "freight_known": bool(opportunity.freight_known),
        "fx_real": bool(opportunity.fx_real),
        "viable": bool(opportunity.viable),
    }


def _benchmark_out(result) -> dict:
    return {
        "sku": result.sku,
        "supplier": result.supplier,
        "cost_cents": int(result.cost_cents),
        "minimum_viable_price_cents": int(result.minimum_viable_price_cents),
        "market_price_cents": (
            None if result.market_price_cents is None
            else int(result.market_price_cents)
        ),
        "verdict": result.verdict.value,
        "margin_at_market_cents": (
            None if result.margin_at_market_cents is None
            else int(result.margin_at_market_cents)
        ),
        "headroom_cents": (
            None if result.headroom_cents is None
            else int(result.headroom_cents)
        ),
    }


def _cash_flow_out(result) -> dict:
    return {
        "sale_price_cents": int(result.sale_price_cents),
        "channel": result.channel,
        "marketplace_commission_cents": int(result.marketplace_commission_cents),
        "payment_processing_cents": int(result.payment_processing_cents),
        "supplier_cost_cents": int(result.supplier_cost_cents),
        "freight_cents": int(result.freight_cents),
        "landed_cost_cents": int(result.landed_cost_cents),
        "supplier_payment_fee_cents": int(result.supplier_payment_fee_cents),
        "gross_margin_cents": int(result.gross_margin_cents),
        "net_margin_cents": int(result.net_margin_cents),
        "net_margin_percent": str(result.net_margin_percent),
        "pay_supplier_day": int(result.pay_supplier_day),
        "receive_payment_day_min": int(result.receive_payment_day_min),
        "receive_payment_day_max": int(result.receive_payment_day_max),
        "capital_gap_days": int(result.capital_gap_days),
        "working_capital_cents": int(result.working_capital_cents),
        "return_provision_cents": int(result.return_provision_cents),
        "withdrawal_fee_cents": int(result.withdrawal_fee_cents),
        "final_pocket_cents": int(result.final_pocket_cents),
    }


@router.post("/arbitrage/search")
def arbitrage_search(
    body: ArbitrageRequest,
    user: User = Depends(action_user(Action.SOURCE_PRODUCTS)),
    state: AppState = Depends(get_state),
):
    """Same product priced in two countries — the spread decides.

    Buy where it's cheap, sell where it's expensive: the scanner
    fetches both ship-to prices and the margin floor (15%) judges
    viability. Runs through the USER's own API connection — 403 when
    they haven't connected one.
    """
    from ...market.arbitrage import scan_products
    from ...translator.aliexpress import AliexpressTranslator
    from ..hub import ApiNotConfigured, aliexpress_client_for

    buy = body.buy.upper().strip()
    sell = body.sell.upper().strip()
    if buy == sell:
        raise HTTPException(
            status_code=422, detail="buy and sell markets must differ"
        )
    unknown = [code for code in (buy, sell) if code not in CURRENCIES]
    if unknown:
        raise HTTPException(
            status_code=422,
            detail=f"unknown market {', '.join(unknown)} — "
                   f"known: {', '.join(sorted(CURRENCIES))}",
        )

    try:
        connection = aliexpress_client_for(
            user, state.user_apis, state.data_dir,
        )
    except ApiNotConfigured:
        raise HTTPException(
            status_code=403,
            detail="configure sua API AliExpress primeiro: "
                   "PUT /v1/apis/aliexpress/keys",
        )
    client = connection.client
    translator = AliexpressTranslator(client)
    products = translator.search_by_keyword(body.keyword, page_size=10)
    candidates = [(p.product_id, p.title) for p in products]
    if not candidates:
        return []

    buy_currency, sell_currency = CURRENCIES[buy], CURRENCIES[sell]

    # The freight quoter quotes in the BUYER market's truth —
    # product + freight to THAT destination (ds.freight.query), the
    # same numbers a real order would pay.
    from ...market.freight import freight_quoter_for
    from ...market.context import market_of

    freight_quoter = freight_quoter_for(
        client, market_of(sell, sell_currency),
    )

    # FX: LIVE rates (AwesomeAPI → ECB), cached an hour — the old
    # 1500-cents fake shipping and 5.50/6.00 planning rates never
    # decide a real margin again. When the FX call fails, the
    # opportunities still report with fx_real=False (viable stays
    # False — reported numbers, refused decisions).
    opportunities, errors = scan_products(
        client,
        candidates,
        countries=[(buy, buy_currency), (sell, sell_currency)],
        freight_quoter=freight_quoter,
        fx_fetcher=state.fx,
    )
    state.audit.record(
        "arbitrage_search",
        {
            "keyword": body.keyword,
            "buy": buy,
            "sell": sell,
            "found": len(opportunities),
            "errors": len(errors),
        },
        user=user.email, tenant=user.tenant_id,
    )
    result = [_opportunity_out(o) for o in opportunities[:20]]
    # Errors ride back VISIBLE — a product that failed to quote is a
    # fact the operator must see, never a silently missing row.
    if errors:
        result.append({
            "kind": "scan_errors",
            "count": len(errors),
            "errors": errors[:10],
        })
    return result


@router.post("/benchmark")
def benchmark(
    body: BenchmarkRequest,
    user: User = Depends(action_user(Action.VIEW_OPPORTUNITIES)),
    state: AppState = Depends(get_state),
):
    """Our floor vs the market price — can we fight, honestly?

    Local supplier catalog only (no AliExpress call): the router
    quotes each matching SKU, the formula gives the minimum viable
    price, and the measured market price decides the verdict.
    """
    from ...core.formula import PricingInputs, minimum_viable_price
    from ...core.laws import MarginFloors
    from ...market.benchmark import benchmark_product

    if state.supplier_router is None:
        raise HTTPException(
            status_code=503, detail="no supplier catalog configured"
        )

    router_ = state.supplier_router
    market_cents = _parse_money(body.market_price)
    floors = MarginFloors()

    skus: set[str] = set()
    for catalog in router_._catalogs.values():  # noqa: SLF001 — same walk as the CLI
        search = getattr(catalog, "search_by_keyword", None)
        if search is not None:
            skus.update(entry.sku for entry in search(body.keyword))

    results = []
    for sku in sorted(skus):
        decision = router_.route(sku)
        if decision is None:
            continue
        quote = decision.chosen
        # A quoted freight decides the floor; without one the NAMED
        # estimate is used and stays marked as an estimate, so the
        # benchmark never presents R$ 19,90 of fiction as a quote.
        shipping = planning_shipping_cents(
            quote.freight_cents if quote.freight_cents else None,
            source="supplier_quote",
        )
        minimum = minimum_viable_price(PricingInputs(
            unit_cost_cents=quote.unit_cost_cents,
            commission_rate=ML_COMMISSION_RATE,
            net_shipping_cents=shipping.cents,
            minimum_margin_cents=floors.minimum_margin_cents,
            minimum_margin_percent=floors.marketplace_percent,
        ))
        results.append(benchmark_product(
            sku=sku,
            supplier=quote.supplier_name,
            cost_cents=quote.unit_cost_cents,
            minimum_viable_price_cents=minimum,
            market_price_cents=market_cents,
            floors=floors,
        ))

    state.audit.record(
        "benchmark",
        {
            "keyword": body.keyword,
            "market_price_cents": market_cents,
            "results": len(results),
        },
        user=user.email, tenant=user.tenant_id,
    )
    return [_benchmark_out(r) for r in results]


@router.post("/market/cash-flow")
def cash_flow(
    body: CashFlowRequest,
    user: User = Depends(action_user(Action.VIEW_REPORTS)),
    state: AppState = Depends(get_state),
):
    """Every cent of one sale: fees, timing, working capital, pocket.

    Pure math (no external call) — the same calculation the CLI
    prints as `mape cash-flow`.
    """
    from ...market.cash_flow import Channel, calculate_cash_flow

    try:
        channel = Channel(body.channel)
    except ValueError as error:
        known = ", ".join(c.value for c in Channel)
        raise HTTPException(
            status_code=422,
            detail=f"unknown channel '{body.channel}' — use one of: {known}",
        ) from error

    result = calculate_cash_flow(
        body.sale_price_cents, body.supplier_cost_cents, channel,
        freight_cents=body.freight_cents,
    )
    state.audit.record(
        "cash_flow",
        {
            "sale_price_cents": body.sale_price_cents,
            "supplier_cost_cents": body.supplier_cost_cents,
            "freight_cents": body.freight_cents,
            "channel": channel.value,
        },
        user=user.email, tenant=user.tenant_id,
    )
    return _cash_flow_out(result)


@router.get("/fx/rate")
def fx_rate(
    base: str = Query(min_length=3, max_length=3),
    to: str = Query(min_length=3, max_length=3),
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
) -> dict:
    """Live FX (AwesomeAPI → ECB, 1h cache) — the catalog's BRL badge.

    The honest conversion: the market's local price → the home
    currency, with the source and the rate's age for the UI."""
    try:
        quote = state.fx.rate(base, to)
    except Exception as exc:
        # The badge is ADVICE: any failure of the rate service is the
        # honest 503 ("câmbio indisponível"), never a crashed page.
        raise HTTPException(status_code=503, detail=str(exc))
    return {
        "base": quote.base, "quote": quote.quote,
        "rate": str(quote.rate), "source": quote.source,
        "age_seconds": round(quote.age_seconds),
    }
