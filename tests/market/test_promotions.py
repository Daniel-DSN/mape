"""Promotions — the discount semantics and the margin gate.

Two things here are worth more than the code they test:

1. `discount` is the percent the BUYER PAYS (the doc's example says 90),
   the inverse of `bulk_discount` in offer.product.post (the doc says
   "打68折则存32"). Getting this backwards is a 90% price cut, so it is
   pinned from both sides.

2. The gate is asked by `cash_flow.calculate_cash_flow`, the same
   function that prices every other sale. A promotion therefore cannot
   disagree with the books. A promo decision made without freight is a
   decision on fiction.
"""

from decimal import Decimal

import pytest

from mape.market.arbitrage import MARGIN_FLOOR_PERCENT
from mape.market.cash_flow import Channel, calculate_cash_flow
from mape.market.promotions import (
    DISCOUNT_TERMINALS, PROMOTION_TYPES, Promotion, PromotionWrite,
    discounted_price_cents, evaluate_discount, max_safe_discount_percent,
    off_percent, parse_promotions, pay_percent, promotion_object,
)


# ── 1. the semantics the whole margin depends on ────────────────────────

def test_discount_is_what_the_buyer_pays_not_what_they_save():
    """The doc's own example: product_discount_list [{"discount": 90}].
    打9折 = paying 90% = 10% off."""
    assert pay_percent(90) == 90
    assert off_percent(90) == 10
    assert discounted_price_cents(10000, 90) == 9000


def test_the_direction_is_the_opposite_of_bulk_discount():
    """offer.product.post says "打68折则存32" — bulk_discount stores
    100−68. If marketing.discount worked that way, sending 90 would cut
    the price 90%. This test exists so nobody 'fixes' the helpers."""
    assert off_percent(90) == 10          # NOT 90
    assert discounted_price_cents(10000, 10) == 1000   # 10% of price, not 90% off


def test_price_rounds_down_so_a_discount_never_eats_the_margin():
    # 999 * 90% = 899.1 → 899, never 900 (which would overpay the buyer)
    assert discounted_price_cents(999, 90) == 899


def test_discount_bounds_are_enforced():
    assert pay_percent(100) == 100
    with pytest.raises(ValueError):
        promotion_object(1, 0)          # buyer pays nothing
    with pytest.raises(ValueError):
        promotion_object(1, 101)        # buyer pays more than list
    with pytest.raises(ValueError):
        promotion_object(1, 90, terminal="WEB")   # doc allows only these
    assert DISCOUNT_TERMINALS == ("MOBILE", "ALL")


def test_promotion_object_matches_the_doc_shape():
    """Doc: product_objects[].product_discount_list[].{discount, terminal}"""
    entry = promotion_object(
        111, 90, terminal="MOBILE", buy_max_num=10,
        sku_inventory=[{"sku_attr": "14:29", "quantity": 0}],
    )
    assert entry == {
        "product_id": 111,
        "product_discount_list": [{"discount": 90, "terminal": "MOBILE"}],
        "buy_max_num": 10,
        "sku_inventory_list": [{"sku_attr": "14:29", "quantity": 0}],
    }


def test_quantity_zero_excludes_a_sku_and_is_not_the_same_as_omitting():
    """The doc: quantity 0 means this SKU does not join the promotion
    (shared inventory) — so a partial promotion is expressible."""
    partial = promotion_object(
        1, 90, sku_inventory=[{"sku_attr": "14:29", "quantity": 0}],
    )
    whole = promotion_object(1, 90)
    assert partial != whole


# ── 2. the gate ─────────────────────────────────────────────────────────

def test_a_cheap_enough_discount_is_allowed():
    v = evaluate_discount(
        list_price="100.00", supplier_cost_cents=2000, freight_cents=500,
        discount_percent=90,
    )
    assert v.allowed
    assert v.list_price_cents == 10000
    assert v.sale_price_cents == 9000
    assert v.discount_cents == 1000
    assert v.net_margin_cents > 0


def test_the_gate_uses_the_very_same_cash_flow_as_the_books():
    """A promo decision that disagreed with the books would be a second
    financial truth. Asserted, not assumed."""
    v = evaluate_discount(
        list_price="100.00", supplier_cost_cents=2000, freight_cents=500,
        discount_percent=90,
    )
    expected = calculate_cash_flow(
        9000, 2000, Channel.ALIEXPRESS_POP, freight_cents=500,
    )
    assert v.net_margin_cents == expected.final_pocket_cents
    assert v.margin_percent == expected.net_margin_percent


def test_freight_is_part_of_the_decision_not_an_afterthought():
    """Same product, same discount, real freight quoted vs not: the
    freightless variant passes where the real one fails. That is why a
    promo decided without freight is a decision on fiction."""
    without = evaluate_discount(
        list_price="100.00", supplier_cost_cents=4000, discount_percent=70,
    )
    with_freight = evaluate_discount(
        list_price="100.00", supplier_cost_cents=4000, freight_cents=2000,
        discount_percent=70,
    )
    assert without.allowed
    assert not with_freight.allowed
    assert "piso" in with_freight.reason


def test_the_floor_is_enforced_with_the_gap_reported():
    v = evaluate_discount(
        list_price="100.00", supplier_cost_cents=7000, freight_cents=1000,
        discount_percent=100,
    )
    assert not v.allowed
    # the gap is named, so the operator knows how far off it is
    assert "abaixo do piso" in v.reason
    assert v.floor_cents == int(Decimal(v.sale_price_cents) * MARGIN_FLOOR_PERCENT / 100)
    assert v.net_margin_cents < v.floor_cents


def test_missing_cost_refuses_instead_of_guessing():
    """No cost, nothing to protect — any 'viable' would be invented."""
    v = evaluate_discount(
        list_price="100.00", supplier_cost_cents=0, discount_percent=90,
    )
    assert not v.allowed
    assert "custo" in v.reason


def test_missing_list_price_refuses():
    v = evaluate_discount(
        list_price="", supplier_cost_cents=2000, discount_percent=90,
    )
    assert not v.allowed
    assert "preço de lista" in v.reason


def test_a_discount_that_zeroes_the_price_is_refused():
    v = evaluate_discount(
        list_price="100.00", supplier_cost_cents=10, discount_percent=0,
    )
    assert not v.allowed


def test_max_safe_discount_is_bounded_and_reports_the_unsellable():
    """The answer is the deepest discount the floor allows. A fat margin
    can be cut deep (small `discount` = buyer keeps little); a thin one
    barely at all; and a product that fails at full price has NO
    promotion — the only honest answer."""
    fat = max_safe_discount_percent(
        list_price="100.00", supplier_cost_cents=1000, freight_cents=100,
    )
    assert fat is not None and 1 < fat < 100   # deep cut is affordable

    thin = max_safe_discount_percent(
        list_price="100.00", supplier_cost_cents=6000, freight_cents=0,
    )
    assert thin is not None and fat < thin      # less room, shallower cut

    unsellable = max_safe_discount_percent(
        list_price="100.00", supplier_cost_cents=7000, freight_cents=400,
    )
    assert unsellable is None

    for result in (fat, thin):
        assert 1 <= result <= 100


def test_max_safe_matches_the_last_allowed_value():
    """The lower bound must be EXACT: that `discount` passes, and one point
    deeper does not. Any slack and the answer is either unsafe (shipping
    under water) or needlessly conservative (leaving margin on the table)."""
    kwargs = dict(
        list_price="100.00", supplier_cost_cents=3500, freight_cents=400,
    )
    best = max_safe_discount_percent(**kwargs)
    assert best is not None
    assert evaluate_discount(discount_percent=best, **kwargs).allowed
    if best > 1:
        assert not evaluate_discount(
            discount_percent=best - 1, **kwargs
        ).allowed


def test_max_safe_really_is_monotonic_in_the_landed_cost():
    """Every extra cent of cost must make the allowed cut shallower —
    otherwise the gate is not actually protecting the margin."""
    previous = 0
    for landed in (1500, 3000, 4500, 6000):
        best = max_safe_discount_percent(
            list_price="100.00", supplier_cost_cents=landed,
        )
        assert best is not None
        assert best > previous, f"landed={landed} deu {best}, anterior {previous}"
        previous = best


def test_discount_never_makes_a_losing_product_look_good():
    """Repricing downward cannot raise the margin. If it ever reports a
    discount that improves net margin, the inputs are misordered."""
    base = evaluate_discount(
        list_price="100.00", supplier_cost_cents=3000, discount_percent=100,
    )
    worse = evaluate_discount(
        list_price="100.00", supplier_cost_cents=3000, discount_percent=80,
    )
    assert worse.net_margin_cents < base.net_margin_cents


# ── 3. reading what is already running ──────────────────────────────────

def test_only_an_ongoing_promotion_counts_as_discounted():
    """`Invalid` (paused) and `Finished` are not discounts a buyer gets.
    A reprice routine reading those would price against a discount
    nobody receives."""
    for status, active in (("Ongoing", True), ("NotStarted", False),
                           ("Invalid", False), ("Finished", False)):
        assert Promotion("1", status=status).is_active is active


def test_parse_reads_every_envelope_the_platform_ships():
    row = {"promotion_id": 7, "promotion_name": "Outono", "status": "Ongoing",
           "start_time": "2026-10-01 00:00:00", "end_time": "2026-10-31 00:00:00"}
    for raw in (
        {"data_list": [row]},                       # list endpoint
        {"promotion_list": [row]},                  # per-product endpoint
        {"result": {"data_list": [row]}},           # nested
        row,                                        # a lone object
        {"data_list": row},                         # not a list
    ):
        parsed = parse_promotions(raw)
        assert len(parsed) == 1, raw
        assert parsed[0].promotion_id == "7"
        assert parsed[0].name == "Outono"
        assert parsed[0].is_active


def test_parse_ignores_rows_without_an_id():
    assert parse_promotions({"data_list": [{"promotion_name": "sem id"}]}) == []
    assert parse_promotions({}) == []
    assert parse_promotions(None) == []


def test_the_doc_promotion_types_are_known():
    assert "ProductDiscount" in PROMOTION_TYPES
    assert "FreeShipping" in PROMOTION_TYPES


# ── 4. the conflict that must never be silent ──────────────────────────

def test_a_conflicted_product_is_not_reported_as_applied():
    """The doc returns `target.conflict_products` in the SAME envelope
    as success. A product left out of the promotion while the call says
    success is margin given away unwatched."""
    outcome = PromotionWrite.from_raw({
        "is_success": True,
        "target": {"conflict_products": "12345,67890"},
    })
    assert outcome.conflicted
    assert outcome.applied is False
    assert "12345" in outcome.reason


def test_a_clean_write_is_applied():
    outcome = PromotionWrite.from_raw({
        "is_success": True, "target": {"conflict_products": ""},
    })
    assert outcome.applied
    assert not outcome.conflicted


def test_an_error_is_an_outcome_not_a_crash():
    class _Err(Exception):
        code = "40031"
        request_id = "req-9"

    outcome = PromotionWrite.from_error(_Err("no permission"))
    assert outcome.applied is False
    assert outcome.error_code == "40031"
    assert outcome.request_id == "req-9"