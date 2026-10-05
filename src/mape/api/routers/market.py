"""Market endpoints — arbitrage, benchmark and the cash-flow X-ray.

POST /v1/arbitrage/search    same product, two countries
POST /v1/benchmark           our floor against a measured market price
POST /v1/market/cash-flow    every cent of ONE sale, itemized

The panel's data layer calls exactly these paths; the CLI runs the
same market/* functions with printed output.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ...security.auth import User
from ...security.rbac import Action
from ..deps import action_user, get_state
from ..state import AppState

router = APIRouter(prefix="/v1", tags=["market"])

CURRENCIES = {"BR": "BRL", "US": "USD", "DE": "EUR"}
"""Markets the scanner knows — code → currency."""

RATE_TO_BRL = {
    "BRL": Decimal("1"),
    "USD": Decimal("5.50"),
    "EUR": Decimal("6.00"),
}
"""Planning rates: every price converts to BRL for the comparison."""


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
        "net_margin_cents": int(opportunity.net_margin_cents),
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
    opportunities = scan_products(
        client,
        candidates,
        countries=[(buy, buy_currency), (sell, sell_currency)],
        fx_rates={
            currency: RATE_TO_BRL[currency]
            for currency in (buy_currency, sell_currency)
        },
        shipping_cost_cents=1500,
    )
    state.audit.record(
        "arbitrage_search",
        {
            "keyword": body.keyword,
            "buy": buy,
            "sell": sell,
            "found": len(opportunities),
        },
        user=user.email, tenant=user.tenant_id,
    )
    return [_opportunity_out(o) for o in opportunities[:20]]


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
        minimum = minimum_viable_price(PricingInputs(
            unit_cost_cents=quote.unit_cost_cents,
            commission_rate=Decimal("0.14"),
            net_shipping_cents=1990,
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
        body.sale_price_cents, body.supplier_cost_cents, channel
    )
    state.audit.record(
        "cash_flow",
        {
            "sale_price_cents": body.sale_price_cents,
            "supplier_cost_cents": body.supplier_cost_cents,
            "channel": channel.value,
        },
        user=user.email, tenant=user.tenant_id,
    )
    return _cash_flow_out(result)
