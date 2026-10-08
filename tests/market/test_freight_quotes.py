"""Freight tests — the doc-shaped quote, the free-shipping decision
tree, the choice rule, the market quoter, and the ROUTER decisions
that depend on deliverability.

Doc (aliexpress.ds.freight.query) — the fee's honesty, pinned on the
doc's OWN sample:

    "shipping_fee_format": "US $172.71"
    "shipping_fee_cent":    "172.71"

shipping_fee_cent is a misnamed DECIMAL AMOUNT — reading "172.71" as
172 cents (the old code) understated freight by 100x.
"""

import pytest

from mape.market.context import market_of
from mape.market.freight import (
    choose_delivery_option, freight_quoter_for, parse_freight_options,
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
        "shipping_fee_format": f"US $ {fee}",
        "min_delivery_days": 5, "max_delivery_days": 12,
        "tracking": "true", "free_shipping": "false",
        "ship_from_country": "CN",
        **extra,
    }


# ── parse ──────────────────────────────────────────────────────────────

def test_parse_reads_the_doc_literal_sample_as_money():
    """The doc's own numbers: format "US $172.71" == cent "172.71"."""
    (quote,) = parse_freight_options(_options(
        _option(code="CAINIAO_STANDARD", fee="172.71",
                available_stock="182", guaranteed_delivery_days="75",
                shipping_fee_format="US $172.71"),
    ))
    assert quote.code == "CAINIAO_STANDARD"   # the order's key
    assert quote.freight_cents == 17271       # decimal → cents (×100)
    assert quote.currency == "USD"
    assert (quote.min_delivery_days, quote.max_delivery_days) == (5, 12)
    assert quote.ship_from_country == "CN"    # origin ≠ destination
    assert quote.tracking is True
    assert quote.available_stock == 182


def test_parse_bare_fee_without_format_is_money_not_cents():
    """No format string: the bare value is still the decimal amount."""
    raw_option = _option(fee="3.94")
    del raw_option["shipping_fee_format"]
    (quote,) = parse_freight_options(_options(raw_option))
    assert quote.freight_cents == 394  # $3.94, not 3 cents


def test_parse_tolerant_of_the_nested_envelope():
    raw = {"data": {"result": {"delivery_options": [_option()]}}}
    (quote,) = parse_freight_options(raw)
    assert quote.code == "CAINIAO_STD"


def test_no_options_raises_the_honest_error():
    with pytest.raises(RuntimeError, match="no delivery options"):
        parse_freight_options({"result": {"code": "204", "msg": "none"}})


# ── the free-shipping decision tree (doc Common errors) ────────────────

def test_free_shipping_true_is_free():
    (quote,) = parse_freight_options(_options(
        _option(fee="172.71", free_shipping="true"),
    ))
    assert quote.is_free()
    assert quote.effective_freight_cents() == 0


def test_may_have_pfs_with_zero_threshold_is_free():
    (quote,) = parse_freight_options(_options(
        _option(fee="12.00", mayHavePFS="true",
                free_shipping_threshold="0"),
    ))
    assert quote.may_have_pfs is True
    assert quote.free_shipping_threshold_cents == 0
    assert quote.is_free()


def test_may_have_pfs_threshold_is_met_by_the_order_total():
    (quote,) = parse_freight_options(_options(
        _option(fee="12.00", mayHavePFS="true",
                free_shipping_threshold="50.00"),
    ))
    assert quote.free_shipping_threshold_cents == 5000
    assert not quote.is_free(4000)                 # below the bar
    assert quote.is_free(5000)                     # meets the bar
    assert not quote.is_free()                     # total unknown
    assert quote.effective_freight_cents(5000) == 0
    assert quote.effective_freight_cents(4000) == 1200


def test_no_pfs_no_free_flag_is_never_free():
    (quote,) = parse_freight_options(_options(_option(fee="9.90")))
    assert not quote.is_free()
    assert quote.effective_freight_cents() == 990


# ── choice ─────────────────────────────────────────────────────────────

def test_tracked_beats_untracked_even_when_pricier():
    quotes = parse_freight_options(_options(
        _option(code="CHEAP_NO_TRACK", fee="1.00", tracking="false"),
        _option(code="TRACKED", fee="2.50", tracking="true"),
    ))
    assert choose_delivery_option(quotes).code == "TRACKED"


def test_cheapest_wins_among_tracked():
    quotes = parse_freight_options(_options(
        _option(code="A", fee="9.00"),
        _option(code="B", fee="3.00"),
    ))
    assert choose_delivery_option(quotes).code == "B"


def test_conditionally_free_tracked_option_wins_on_effective_cost():
    """mayHavePFS + met threshold costs 0 — the doc's free tree in the
    choice: it beats a cheaper-looking paid option."""
    quotes = parse_freight_options(_options(
        _option(code="PAID_CHEAP", fee="2.00"),
        _option(code="PFS_TRACKED", fee="15.00", mayHavePFS="true",
                free_shipping_threshold="0"),
    ))
    chosen = choose_delivery_option(quotes, order_total_cents=10000)
    assert chosen.code == "PFS_TRACKED"
    assert chosen.effective_freight_cents(10000) == 0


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
        return _options(_option(fee="4.50"))


def test_quoter_quotes_in_the_market_language_and_currency():
    client = _FreightClient()
    quoter = freight_quoter_for(client, market_of("DE"))
    quote = quoter("1001", 2, "Bayern", sku_id="55")
    assert quote["code"] == "CAINIAO_STD"
    assert quote["freight_cents"] == 450  # $4.50 in cents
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
