"""Freight tests — the doc-shaped quote, the choice rule, the market
quoter, and the ROUTER decisions that depend on deliverability.

doc 1579 (ds.freight.query): shipping_fee_cent is ALREADY in cents
("300" = $ 3.00) — the unit bug that read it as R$ 300 lives behind
a regression test here.
"""

import pytest

from mape.market.context import market_of
from mape.market.freight import (
    FreightQuote, choose_delivery_option, freight_quoter_for,
    parse_freight_options,
)


def _options(*opts):
    return {"code": "0", "result": {
        "code": "200", "success": True, "msg": "ok",
        "delivery_options": list(opts),
    }}


def _option(code="CAINIAO_STD", fee="300", **extra):
    return {
        "code": code, "company": "CAINIAO",
        "shipping_fee_cent": fee, "shipping_fee_currency": "USD",
        "min_delivery_days": 5, "max_delivery_days": 12,
        "tracking": "true", "free_shipping": "false",
        "ship_from_country": "CN",
        **extra,
    }


# ── parse ──────────────────────────────────────────────────────────────

def test_parse_preserves_every_doc_field():
    (quote,) = parse_freight_options(_options(_option(
        code="EMS_PRO", fee="1250",
        available_stock="7", guaranteed_delivery_days="9",
    )))
    assert quote.code == "EMS_PRO"           # the order's key
    assert quote.freight_cents == 1250        # ALREADY cents (doc)
    assert quote.currency == "USD"
    assert (quote.min_delivery_days, quote.max_delivery_days) == (5, 12)
    assert quote.ship_from_country == "CN"    # origin ≠ destination
    assert quote.tracking is True
    assert quote.available_stock == 7


def test_parse_tolerant_of_the_nested_envelope():
    raw = {"data": {"result": {"delivery_options": [_option()]}}}
    (quote,) = parse_freight_options(raw)
    assert quote.code == "CAINIAO_STD"


def test_no_options_raises_the_honest_error():
    with pytest.raises(RuntimeError, match="no delivery options"):
        parse_freight_options({"result": {"code": "204", "msg": "none"}})


# ── choice ─────────────────────────────────────────────────────────────

def test_tracked_beats_untracked_even_when_pricier():
    quotes = parse_freight_options(_options(
        _option(code="CHEAP_NO_TRACK", fee="100", tracking="false"),
        _option(code="TRACKED", fee="250", tracking="true"),
    ))
    assert choose_delivery_option(quotes).code == "TRACKED"


def test_cheapest_wins_among_tracked():
    quotes = parse_freight_options(_options(
        _option(code="A", fee="900"),
        _option(code="B", fee="300"),
    ))
    assert choose_delivery_option(quotes).code == "B"


# ── the market quoter ─────────────────────────────────────────────────

class _FreightClient:
    """Records the call and answers a doc-shaped payload."""
    def __init__(self):
        self.calls = []

    def freight_query(self, product_id, quantity, *, ship_to_country,
                      sku_id="", province="", language="", locale="",
                      currency=""):
        self.calls.append({
            "product_id": product_id, "quantity": quantity,
            "country": ship_to_country, "sku_id": sku_id,
            "province": province, "language": language,
            "currency": currency,
        })
        return _options(_option(fee="450"))


def test_quoter_quotes_in_the_market_language_and_currency():
    client = _FreightClient()
    quoter = freight_quoter_for(client, market_of("DE"))
    quote = quoter("1001", 2, "Bayern", sku_id="55")
    assert quote["code"] == "CAINIAO_STD"
    assert quote["freight_cents"] == 450
    # the call carried the MARKET's truth — no hardcoded BRL/pt_BR
    call = client.calls[0]
    assert call["country"] == "DE"
    assert call["currency"] == "EUR"
    assert call["language"] == "de_DE"
    assert call["sku_id"] == "55"
    assert call["quantity"] == 2


def test_quoter_raises_when_no_delivery_exists():
    class _None:
        def freight_query(self, *a, **k):
            return {"result": {"code": "204", "msg": "DELIVERY_NOT_AVAILABLE"}}

    quoter = freight_quoter_for(_None(), market_of("US"))
    with pytest.raises(RuntimeError, match="DELIVERY_NOT_AVAILABLE"):
        quoter("1001", 1, "")
