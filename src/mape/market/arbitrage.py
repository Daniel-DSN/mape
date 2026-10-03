"""Geographic arbitrage — the same product, two countries, one truth.

The insight (user): "AliExpress is a world market — maybe we can
leverage its differentiation between countries."

The engine:
1. Query the SAME product for two ship_to countries (DS product.get)
2. The prices DIFFER (proven live: spread ranges from -14% to +20%)
3. Positive spread = buy in the CHEAP country, sell in the EXPENSIVE one
4. The 9 laws still apply: the margin floor must hold AFTER currency
   conversion and shipping costs

This module is PURE — the caller provides the product IDs and the
currency pair, the engine computes the honest spread.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal as D, Decimal


# ---------------------------------------------------------------------------
# The spread between two markets
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class MarketPrice:
    """One product's price in one country."""

    country: str
    """Two-letter code: BR, US, DE..."""

    currency: str
    price: Decimal
    """The cheapest SKU's offer_sale_price in the local currency."""

    shipping_days: int = 0


@dataclass(frozen=True)
class ArbitrageOpportunity:
    """The honest math of one product in two markets."""

    product_id: str
    title: str

    buy_market: MarketPrice
    """Where the product is CHEAP (the supplier side)."""

    sell_market: MarketPrice
    """Where the product is EXPENSIVE (the customer side)."""

    fx_rate: Decimal
    """How many buy_currency per 1 sell_currency (5.50 BRL per 1 USD)."""

    shipping_cost_cents: int
    """International shipping from buy to sell country."""

    spread_cents: int
    """sell_price_converted − buy_price (in the SELL currency)."""

    spread_percent: Decimal
    """spread ÷ buy_price × 100."""

    net_margin_cents: int
    """After shipping + the formula's floor — the REAL profit."""

    viable: bool
    """True when net_margin clears the margin floor (15%)."""

    @property
    def summary(self) -> str:
        icon = "→" if self.viable else "⊘"
        return (
            f"{icon} {self.title[:30]} | "
            f"BUY {self.buy_market.country} {self.buy_market.price} {self.buy_market.currency} → "
            f"SELL {self.sell_market.country} {self.sell_market.price} {self.sell_market.currency} | "
            f"spread {self.spread_percent}% | "
            f"net R$ {self.net_margin_cents / 100:.2f}"
        )


def compute_spread(
    product_id: str,
    title: str,
    buy_price: MarketPrice,
    sell_price: MarketPrice,
    fx_rate: Decimal,
    shipping_cost_cents: int = 0,
    commission_rate: Decimal = Decimal("0.14"),
    margin_floor_percent: Decimal = Decimal("15"),
) -> ArbitrageOpportunity:
    """The honest math: is this product worth arbitraging?

    The spread is converted to the SELL currency:
        spread = sell_price − (buy_price × fx_rate) − shipping
    The margin floor applies AFTER all costs.
    """
    # Convert the buy price to the sell currency.
    # fx_rate = how many buy_currency per 1 sell_currency (e.g., 5.50 BRL per USD)
    # So: buy_in_sell = buy_price / fx_rate (BRL / 5.50 = USD)
    buy_in_sell_currency = buy_price.price / fx_rate

    # The spread (can be negative — no opportunity)
    spread = sell_price.price - buy_in_sell_currency
    spread_cents = int((spread * 100).to_integral_value())

    # The real margin: spread − shipping − commission
    gross_cents = spread_cents - shipping_cost_cents
    commission_cents = int(
        (sell_price.price * 100 * commission_rate).to_integral_value()
    )
    net_margin = gross_cents - commission_cents

    # The floor: 15% of the sell price must survive
    floor_cents = int(
        (sell_price.price * 100 * margin_floor_percent / 100).to_integral_value()
    )
    viable = net_margin >= floor_cents and net_margin > 0

    # Spread percentage
    if buy_in_sell_currency > 0:
        spread_pct = (spread / buy_in_sell_currency * 100).quantize(Decimal("0.1"))
    else:
        spread_pct = Decimal("0")

    return ArbitrageOpportunity(
        product_id=product_id,
        title=title,
        buy_market=buy_price,
        sell_market=sell_price,
        fx_rate=fx_rate,
        shipping_cost_cents=shipping_cost_cents,
        spread_cents=spread_cents,
        spread_percent=spread_pct,
        net_margin_cents=net_margin,
        viable=viable,
    )


def scan_products(
    client,
    product_ids: list[tuple[str, str]],
    countries: list[tuple[str, str]] = None,
    fx_rates: dict[str, Decimal] = None,
    shipping_cost_cents: int = 1500,
    local_currency: str = "BRL",
) -> list[ArbitrageOpportunity]:
    """Multi-country arbitrage scanner.

    Args:
        product_ids: [(product_id, title), ...]
        countries: [(code, currency), ...] — default: BR, US, DE
        fx_rates: {currency: rate_in_local_currency} — e.g., {"USD": 5.50, "EUR": 6.00}
        shipping_cost_cents: international shipping cost

    Returns opportunities sorted by net margin (best first).
    """
    if countries is None:
        countries = [("BR", "BRL"), ("US", "USD"), ("DE", "EUR")]
    if fx_rates is None:
        fx_rates = {"BRL": Decimal("1"), "USD": Decimal("5.50"), "EUR": Decimal("6.00")}

    opportunities = []
    for pid, title in product_ids:
        prices = {}
        for country, currency in countries:
            try:
                raw = client._post("aliexpress.ds.product.get", {
                    "product_id": pid,
                    "ship_to_country": country,
                    "target_currency": currency,
                    # Doc: product.get takes target_language, not `local`
                    # (verified live: pt_BR returns a translated subject).
                    "target_language": "pt_BR" if country == "BR" else "en_US",
                })
                skus = raw.get("result", {}).get("ae_item_sku_info_dtos", [])
                if skus:
                    cheapest = min(
                        Decimal(str(s.get("offer_sale_price") or "0"))
                        for s in skus
                    )
                    # Convert to local_currency for comparison
                    in_local = cheapest * fx_rates.get(currency, Decimal("1"))
                    prices[country] = MarketPrice(
                        country=country, currency=currency,
                        price=cheapest,  # keep local for display
                        shipping_days=int(
                            (raw.get("result", {}).get("logistics_info_dto") or {})
                            .get("delivery_time") or 0
                        ),
                    )
                    prices[country]._in_local = in_local  # stashed for comparison
            except Exception:
                continue

        if len(prices) < 2:
            continue

        # Find the cheapest (BUY) and most expensive (SELL) in local currency
        by_cost = {c: getattr(p, '_in_local', p.price * fx_rates.get(p.currency, D("1")))
                   for c, p in prices.items()}
        buy_c = min(by_cost, key=by_cost.get)
        sell_c = max(by_cost, key=by_cost.get)

        if buy_c == sell_c:
            continue

        buy_price = prices[buy_c]
        sell_price = prices[sell_c]

        # The spread in the SELL currency
        sell_in_local = by_cost[sell_c]
        buy_in_local = by_cost[buy_c]
        spread_local = sell_in_local - buy_in_local

        # Net margin after shipping (in local currency cents)
        net_cents = int((spread_local * 100).to_integral_value()) - shipping_cost_cents

        # Commission on the sell price
        commission = int(
            (sell_in_local * 100 * Decimal("0.05")).to_integral_value()
        )
        net_cents -= commission

        # Viable if clears 15% of the sell price
        floor = int((sell_in_local * 100 * Decimal("0.15")).to_integral_value())
        viable = net_cents >= floor and net_cents > 0

        # Spread percentage
        if buy_in_local > 0:
            spread_pct = (spread_local / buy_in_local * 100).quantize(Decimal("0.1"))
        else:
            spread_pct = Decimal("0")

        opportunities.append(ArbitrageOpportunity(
            product_id=pid,
            title=title,
            buy_market=buy_price,
            sell_market=sell_price,
            fx_rate=fx_rates.get(sell_price.currency, Decimal("1")),
            shipping_cost_cents=shipping_cost_cents,
            spread_cents=int((spread_local * 100).to_integral_value()),
            spread_percent=spread_pct,
            net_margin_cents=net_cents,
            viable=viable,
        ))

    opportunities.sort(key=lambda o: -o.net_margin_cents)
    return opportunities
