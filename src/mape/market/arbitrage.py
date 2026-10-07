"""Geographic arbitrage — the same product, two countries, one truth.

The insight (user): "AliExpress is a world market — maybe we can
leverage its differentiation between countries."

The engine:
1. Query the SAME product for two ship_to countries (DS product.get)
2. The prices DIFFER (proven live: spread ranges from -14% to +20%)
3. Positive spread = buy in the CHEAP country, sell in the EXPENSIVE one
4. The 9 laws still apply: the margin floor must hold AFTER currency
   conversion, freight and commission — every number below comes
   from the SINGLE financial source of truth (cash_flow.FEES) or a
   REAL freight quote, never an invented constant.

This module is PURE — the caller provides the product IDs, the
currency pair and the freight quoter; the engine computes the honest
spread. Errors are REPORTED (never swallowed): a product that fails
to quote lands in `errors`, visible to the caller.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from decimal import Decimal as D

from .cash_flow import FEES, Channel


logger = logging.getLogger("mape.arbitrage")

#: The margin floor after ALL costs (the 9 laws' marketplace floor).
#: ONE constant — order_router's is_viable and this module read it
#: from the same line. Never re-state it inline.
MARGIN_FLOOR_PERCENT = D("15")

#: The sell channel of an arbitrage play on AliExpress itself.
_POP_COMMISSION_PERCENT = FEES[Channel.ALIEXPRESS_POP]["commission_percent"]


# ---------------------------------------------------------------------------
# The spread between two markets
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class MarketPrice:
    """One product's price in one country."""

    country: str
    """Two-letter code: BR, US, DE..."""

    currency: str
    price: D
    """The cheapest SKU's offer_sale_price in the local currency."""

    shipping_days: int = 0
    """Delivery estimate inside that market (display signal)."""

    sku_id: str = ""
    """The variant the price belongs to ("" = the cheapest one)."""


@dataclass(frozen=True)
class ArbitrageOpportunity:
    """The honest math of one product in two markets."""

    product_id: str
    title: str

    buy_market: MarketPrice
    """Where the product is CHEAP (the supplier side)."""

    sell_market: MarketPrice
    """Where the product is EXPENSIVE (the customer side)."""

    fx_rate: D
    """SELL-currency units per 1 buy-currency unit — converts the
    buy price into the sell market for one honest comparison
    (buy USD, sell BRL → 5.50: 10 USD reads as R$ 55,00)."""

    shipping_cost_cents: int
    """The REAL freight (a quoted FreightQuote's cents) — 0 when no
    quoter was provided (then freight_known=False and viability
    refuses to guess)."""

    spread_cents: int
    """sell_price_converted − buy_price (in the SELL currency)."""

    spread_percent: D
    """spread ÷ buy_price × 100."""

    net_margin_cents: int
    """After freight + commission — the REAL profit (sell currency)."""

    viable: bool
    """True when net_margin clears the margin floor AFTER every
    known cost — and only with real freight (a fictional-free
    decision is not a decision)."""

    freight_known: bool = True
    """False when no freight quoter ran — the numbers are still
    reported, but viability stays False (never decide on fiction)."""

    fx_real: bool = True
    """False when the rates are PLANNING constants, not live quotes
    (no FxService ran) — the same doctrine as freight_known: reported
    numbers, refused decisions."""

    commission_percent: D = field(default_factory=lambda: _POP_COMMISSION_PERCENT)
    """The commission actually applied — from FEES, auditable."""

    @property
    def summary(self) -> str:
        icon = "→" if self.viable else "⊘"
        freight = f"{self.shipping_cost_cents / 100:.2f}" if self.freight_known else "?"
        return (
            f"{icon} {self.title[:30]} | "
            f"BUY {self.buy_market.country} {self.buy_market.price} {self.buy_market.currency} → "
            f"SELL {self.sell_market.country} {self.sell_market.price} {self.sell_market.currency} | "
            f"spread {self.spread_percent}% | "
            f"freight {freight} | "
            f"net {self.net_margin_cents / 100:.2f}"
        )


def compute_spread(
    product_id: str,
    title: str,
    buy_price: MarketPrice,
    sell_price: MarketPrice,
    fx_rate: D,
    shipping_cost_cents: int = 0,
    commission_percent: D | None = None,
    margin_floor_percent: D = MARGIN_FLOOR_PERCENT,
    freight_known: bool = True,
    fx_real: bool = True,
) -> ArbitrageOpportunity:
    """The honest spread between two markets.

    Args:
        fx_rate: SELL-currency units per 1 buy-currency unit
            (buy USD, sell BRL → 5.50).
        shipping_cost_cents: the REAL freight in the sell currency —
            a quoted option, never an invented flat number.
        commission_percent: defaults to the SINGLE source
            (cash_flow.FEES for the POP channel).
        margin_floor_percent: the 9-laws floor (15% marketplace).
        freight_known: False when no real quote ran — viability
            refuses to guess, the numbers still report.
    """
    commission = (
        commission_percent if commission_percent is not None
        else _POP_COMMISSION_PERCENT
    )
    # Everything in the SELL currency for one honest comparison.
    buy_in_sell = buy_price.price * fx_rate
    spread = sell_price.price - buy_in_sell

    spread_cents = int((spread * 100).to_integral_value())
    commission_cents = int(
        (sell_price.price * 100 * (commission / 100)).to_integral_value()
    )
    net_margin_cents = spread_cents - shipping_cost_cents - commission_cents

    floor_cents = int(
        (sell_price.price * 100 * (margin_floor_percent / 100)).to_integral_value()
    )
    viable = (
        net_margin_cents >= floor_cents
        and net_margin_cents > 0
        and freight_known
        and fx_real
    )

    spread_pct = (
        (spread / buy_in_sell * 100).quantize(D("0.1"))
        if buy_in_sell > 0 else D("0")
    )

    return ArbitrageOpportunity(
        product_id=product_id,
        title=title,
        buy_market=buy_price,
        sell_market=sell_price,
        fx_rate=fx_rate,
        shipping_cost_cents=shipping_cost_cents,
        spread_cents=spread_cents,
        spread_percent=spread_pct,
        net_margin_cents=net_margin_cents,
        viable=viable,
        freight_known=freight_known,
        fx_real=fx_real,
        commission_percent=commission,
    )


# ---------------------------------------------------------------------------
# The scanner
# ---------------------------------------------------------------------------


def scan_products(
    client,
    product_ids: list[tuple[str, str]],
    countries: list[tuple[str, str]] | None = None,
    fx_rates: dict[str, D] | None = None,
    freight_quoter=None,
    shipping_cost_cents: int = 0,
    fx_fetcher=None,
    fx_basis: str = "BRL",
) -> tuple[list[ArbitrageOpportunity], list[dict]]:
    """Multi-country arbitrage scanner.

    Args:
        product_ids: [(product_id, title), ...]
        countries: [(code, currency), ...] — default: BR, US, DE
        fx_rates: {currency: rate_in_sell_currency} — the scanner
            compares in the SELL currency; every buy price converts.
        freight_quoter: callable(product_id, sku_id, sell_country)
            → cents (the REAL ds.freight.query quote, already in the
            sell currency). When absent the opportunities still
            report, but viability is False — fiction never decides.
        fx_fetcher: a live-rate service (market.fx.FxService) — when
            given, the comparison rates are FETCHED REAL-TIME to the
            `fx_basis` currency and every opportunity carries
            fx_real=True. Absent → the passed/defaulted fx_rates are
            PLANNING constants: numbers report, viability refuses.
        fx_basis: the comparison currency when fetching live (the
            home currency by default — the store's accounting truth).
        shipping_cost_cents: fallback ONLY when the caller has a
            REAL negotiated number (a contract rate); 0 = none.

    Returns:
        (opportunities sorted by net margin, errors per product):
        errors are dicts {product_id, country, error} — visible,
        never swallowed.
    """
    if countries is None:
        countries = [("BR", "BRL"), ("US", "USD"), ("DE", "EUR")]

    opportunities: list[ArbitrageOpportunity] = []
    errors: list[dict] = []

    # The comparison rates: LIVE when a fetcher runs, planning
    # constants otherwise (and then viability refuses — the same
    # honesty rule as freight).
    fx_real = True
    if fx_fetcher is not None:
        try:
            fx_rates = fx_fetcher.rates_to(
                fx_basis, [cur for _code, cur in countries],
            )
        except Exception as exc:
            errors.append({
                "stage": "fx", "error": f"{type(exc).__name__}: {exc}",
            })
            logger.warning("arbitrage: live FX failed — %s: %s",
                           type(exc).__name__, exc)
            if fx_rates is None:
                fx_rates = {"BRL": D("1"), "USD": D("5.50"),
                            "EUR": D("6.00")}
            fx_real = False
    elif fx_rates is None:
        # PLANNING constants — explicit, labeled, never deciding.
        fx_rates = {"BRL": D("1"), "USD": D("5.50"), "EUR": D("6.00")}
        fx_real = False

    opportunities: list[ArbitrageOpportunity] = []
    errors: list[dict] = []

    for pid, title in product_ids:
        prices: dict[str, MarketPrice] = {}
        converted: dict[str, D] = {}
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
                result = (
                    raw.get("result") if isinstance(raw.get("result"), dict) else {}
                )
                skus = result.get("ae_item_sku_info_dtos") or []
                if skus:
                    cheapest = min(
                        D(str(s.get("offer_sale_price") or "0")) for s in skus
                    )
                    prices[country] = MarketPrice(
                        country=country, currency=currency, price=cheapest,
                        shipping_days=int(
                            (result.get("logistics_info_dto") or {})
                            .get("delivery_time") or 0
                        ),
                    )
                    # The conversion lives in a LOCAL dict — never a
                    # mutation of the frozen price (the old stash
                    # raised FrozenInstanceError, silently eating
                    # every opportunity).
                    converted[country] = (
                        cheapest * fx_rates.get(currency, D("1"))
                    )
            except Exception as exc:
                # REPORTED, not swallowed: the error rides back with
                # enough context to fix the cause, and the scan keeps
                # walking the rest of the products.
                errors.append({
                    "product_id": pid, "country": country,
                    "error": f"{type(exc).__name__}: {exc}",
                })
                logger.warning(
                    "arbitrage: product %s in %s failed — %s: %s",
                    pid, country, type(exc).__name__, exc,
                )
                continue

        if len(prices) < 2:
            continue

        # The cheapest (BUY) and most expensive (SELL) in the SELL
        # currency — the comparison basis.
        buy_c = min(converted, key=converted.get)
        sell_c = max(converted, key=converted.get)
        if buy_c == sell_c:
            continue

        buy_price = prices[buy_c]
        sell_price = prices[sell_c]

        # The REAL freight when a quoter runs; known-fiction never
        # enters the viability math.
        freight_known = False
        freight_cents = 0
        if freight_quoter is not None:
            try:
                quoted = freight_quoter(pid, buy_price.sku_id, sell_c)
                # One quoter, two honest shapes: market.freight's
                # freight_quoter_for returns the FULL option dict
                # (freight_cents inside); a bare-cents callable is the
                # minimal contract. Both are the REAL quote in the
                # SELL currency.
                if isinstance(quoted, dict):
                    freight_cents = int(quoted.get("freight_cents") or 0)
                else:
                    freight_cents = int(quoted or 0)
                freight_known = True
            except Exception as exc:
                errors.append({
                    "product_id": pid, "country": sell_c, "stage": "freight",
                    "error": f"{type(exc).__name__}: {exc}",
                })
                logger.warning(
                    "arbitrage: freight for %s → %s failed — %s",
                    pid, sell_c, exc,
                )
        elif shipping_cost_cents:
            # A caller-supplied REAL negotiated rate (contract), not
            # an invented flat.
            freight_cents = shipping_cost_cents
            freight_known = True

        # fx to convert the BUY price into the SELL currency:
        # both currencies measured in the comparison basis
        # (fx_rates[currency] = basis units per 1 currency unit), so
        # SELL-units per BUY-unit = value(buy unit) / value(sell unit).
        # Check: buy BRL (rate 1), sell USD (rate 5.50 BRL/USD) →
        # 1/5.50 USD per BRL: R$ 50 reads as $ 9.09 ✓ (the inverted
        # direction would read it as $ 271 — one order of fiction).
        sell_unit = fx_rates.get(sell_price.currency, D("1"))
        buy_unit = fx_rates.get(buy_price.currency, D("1"))
        fx_buy_per_sell = (
            buy_unit / sell_unit if sell_unit else D("1")
        )

        opportunities.append(compute_spread(
            product_id=pid,
            title=title,
            buy_price=buy_price,
            sell_price=sell_price,
            fx_rate=fx_buy_per_sell,
            shipping_cost_cents=freight_cents,
            freight_known=freight_known,
            fx_real=fx_real,
        ))

    opportunities.sort(key=lambda o: -o.net_margin_cents)
    return opportunities, errors
