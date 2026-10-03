"""The formula — the canonical examples of the whole system.

Every number here is a real scenario from the business and from the
marketplace API research. If any of these tests break, the core is
lying about money.
"""

from decimal import Decimal

import pytest

from mape.core.formula import (
    PricingInputs,
    SaleSnapshot,
    compute_margin,
    minimum_viable_price,
)


def _snapshot(**overrides) -> SaleSnapshot:
    """A canonical mug sale at the counter: R$ 25.00, cost R$ 12.00."""
    base = dict(
        sku="MUG-01",
        channel="counter",
        unit_price_cents=2500,
        registered_price_cents=2500,
        quantity=1,
        unit_cost_cents=1200,
    )
    base.update(overrides)
    return SaleSnapshot(**base)


# ---------------------------------------------------------------- forwards
def test_counter_sale_is_the_honest_baseline():
    """The mug at the counter: no channel takes a cut."""
    breakdown = compute_margin(_snapshot())
    assert breakdown.gross_revenue_cents == 2500
    assert breakdown.cost_of_goods_cents == 1200
    assert breakdown.commission_cents == 0
    assert breakdown.net_shipping_cents == 0
    assert breakdown.real_margin_cents == 1300
    assert breakdown.real_margin_percent == Decimal("52.00")


def test_marketplace_commission_comes_from_the_order():
    """The research finding: sale_fee arrives INSIDE the order — the
    connector reads it; the formula subtracts it. Never estimate."""
    breakdown = compute_margin(_snapshot(
        channel="marketplace",
        commission_cents=350,  # order_items[].sale_fee (real)
    ))
    assert breakdown.real_margin_cents == 2500 - 1200 - 350
    assert breakdown.real_margin_percent == Decimal("38.00")


def test_mandatory_free_shipping_is_the_hidden_loss():
    """The DESIGN.md example: R$ 25.00 with mandatory free shipping and
    a real delivery cost of R$ 19.90 is a DISGUISED LOSS."""
    breakdown = compute_margin(_snapshot(
        channel="marketplace",
        commission_cents=350,
        shipping_cost_cents=1990,   # what delivery costs
        shipping_paid_cents=0,     # free shipping: buyer pays nothing
        mandatory_free_shipping=True,
    ))
    assert breakdown.net_shipping_cents == 1990
    assert breakdown.real_margin_cents == 2500 - 1200 - 350 - 1990
    assert breakdown.real_margin_cents == -1040  # the disguised loss


def test_honest_marketplace_price_survives():
    """Same mug at R$ 45.00 with free shipping: margin survives."""
    breakdown = compute_margin(_snapshot(
        channel="marketplace",
        unit_price_cents=4500,
        registered_price_cents=4500,
        commission_cents=630,      # 14% of 4500
        shipping_cost_cents=1990,
        shipping_paid_cents=0,
        mandatory_free_shipping=True,
    ))
    assert breakdown.real_margin_cents == 680
    assert breakdown.real_margin_percent == Decimal("15.11")


def test_quantity_scales_everything():
    breakdown = compute_margin(_snapshot(quantity=3))
    assert breakdown.gross_revenue_cents == 7500
    assert breakdown.cost_of_goods_cents == 3600
    assert breakdown.real_margin_cents == 3900


def test_buyer_paying_shipping_reduces_the_subsidy():
    """Buyer pays R$ 10.00 of a R$ 19.90 delivery: you subsidize 9.90."""
    breakdown = compute_margin(_snapshot(
        shipping_cost_cents=1990,
        shipping_paid_cents=1000,
    ))
    assert breakdown.net_shipping_cents == 990
    assert breakdown.real_margin_cents == 2500 - 1200 - 990


def test_seller_funded_discount_comes_out_of_margin():
    """Research: GET /orders/$ID/discounts returns amounts.seller — the
    seller's share of a campaign. It is YOUR money given away."""
    breakdown = compute_margin(_snapshot(seller_discount_cents=200))
    assert breakdown.real_margin_cents == 2500 - 1200 - 200
    assert breakdown.seller_discount_cents == 200


def test_tax_and_return_provision_make_margin_real():
    """The full chain: operating margin minus tax minus provision."""
    breakdown = compute_margin(_snapshot(
        tax_cents=100,               # Simples (future)
        return_provision_cents=125,  # 5% of revenue (statistical CDC cost)
    ))
    assert breakdown.operating_margin_cents == 1300
    assert breakdown.real_margin_cents == 1300 - 100 - 125
    assert breakdown.real_margin_percent == Decimal("43.00")


def test_counter_payment_fee_only_applies_off_marketplace():
    """On marketplaces the payment fee is already inside the commission;
    the counter charges its own (card machine)."""
    breakdown = compute_margin(_snapshot(payment_fee_cents=75))  # 3% card
    assert breakdown.real_margin_cents == 2500 - 1200 - 75


def test_zero_revenue_has_zero_percent_not_a_crash():
    breakdown = compute_margin(_snapshot(unit_price_cents=0))
    assert breakdown.real_margin_percent == Decimal("0")
    assert breakdown.real_margin_cents == -1200


def test_quantity_must_be_positive():
    with pytest.raises(ValueError, match="quantity"):
        compute_margin(_snapshot(quantity=0))


def test_formula_is_deterministic():
    """Purity proof: same snapshot, same truth — always."""
    snapshot = _snapshot(commission_cents=350)
    assert compute_margin(snapshot) == compute_margin(snapshot)


# ---------------------------------------------------------------- inverse
def test_minimum_viable_price_counter():
    """Cost 12.00, absolute floor 2.00, no rates: price >= 14.00."""
    price = minimum_viable_price(PricingInputs(
        unit_cost_cents=1200,
        minimum_margin_cents=200,
    ))
    assert price == 1400


def test_minimum_viable_price_with_commission_rate():
    """Cost 12.00, 14% commission, floor 2.00:
    price·(1−0.14) − 1200 >= 200 → price >= 1627.91 → 1628 cents."""
    price = minimum_viable_price(PricingInputs(
        unit_cost_cents=1200,
        commission_rate=Decimal("0.14"),
        minimum_margin_cents=200,
    ))
    assert price == 1628


def test_minimum_viable_price_absorbing_shipping():
    """Cost 12.00, 14% commission, free shipping of 19.90, floor 2.00:
    price·0.86 >= 1200 + 1990 + 200 = 3390 → price >= 3941.86 → 3942."""
    price = minimum_viable_price(PricingInputs(
        unit_cost_cents=1200,
        commission_rate=Decimal("0.14"),
        net_shipping_cents=1990,
        minimum_margin_cents=200,
    ))
    assert price == 3942


def test_cheap_item_the_absolute_floor_rules():
    """Cheap product (cost R$ 5.00): the ABSOLUTE floor (R$ 2.00) demands
    MORE than 15% — this is exactly why the absolute floor exists.
    - absolute candidate: (500+200)/0.86 = 813.95 -> 814
    - percent candidate:  500/(0.86-0.15) = 704.23 -> 705
    The most restrictive wins: 814."""
    price = minimum_viable_price(PricingInputs(
        unit_cost_cents=500,
        commission_rate=Decimal("0.14"),
        minimum_margin_cents=200,
        minimum_margin_percent=Decimal("15"),
    ))
    assert price == 814


def test_minimum_viable_price_never_breaks_the_floors():
    """Round-trip property: the solved price, fed back through the
    forward formula, clears BOTH floors. This is the proof the inverse
    matches the forward — the two ends of the same instrument."""
    cases = [
        PricingInputs(unit_cost_cents=1200, minimum_margin_cents=200),
        PricingInputs(unit_cost_cents=1200, commission_rate=Decimal("0.14"),
                     minimum_margin_cents=200),
        PricingInputs(unit_cost_cents=500, commission_rate=Decimal("0.14"),
                     net_shipping_cents=1990,
                     minimum_margin_cents=200,
                     minimum_margin_percent=Decimal("15")),
        PricingInputs(unit_cost_cents=8900, commission_rate=Decimal("0.19"),
                     flat_fee_cents=675, seller_discount_cents=300,
                     tax_rate=Decimal("0.04"),
                     minimum_margin_cents=200,
                     minimum_margin_percent=Decimal("15")),
    ]
    for inputs in cases:
        price = minimum_viable_price(inputs)
        snapshot = SaleSnapshot(
            sku="CHECK", channel="marketplace",
            unit_price_cents=price,
            quantity=inputs.quantity,
            unit_cost_cents=inputs.unit_cost_cents,
            commission_cents=_apply_rate(price, inputs.commission_rate),
            flat_fee_cents=inputs.flat_fee_cents,
            shipping_cost_cents=inputs.net_shipping_cents,
            seller_discount_cents=inputs.seller_discount_cents,
            tax_cents=_apply_rate(price, inputs.tax_rate),
            return_provision_cents=_apply_rate(
                price, inputs.return_provision_rate),
            payment_fee_cents=_apply_rate(
                price, inputs.payment_fee_rate),
            minimum_margin_cents=inputs.minimum_margin_cents,
            minimum_margin_percent=inputs.minimum_margin_percent,
        )
        breakdown = compute_margin(snapshot)
        assert breakdown.real_margin_cents >= inputs.minimum_margin_cents
        assert (
            breakdown.real_margin_percent >= inputs.minimum_margin_percent
            or breakdown.real_margin_percent == 0
        )


def _apply_rate(price_cents: int, rate: Decimal) -> int:
    """Helper: how the real world converts a rate to cents (half-up)."""
    from mape.core.money import to_cents

    if rate == 0:
        return 0
    return to_cents(Decimal(price_cents) * rate / 100 / 100 * 100) \
        if False else int(
            (Decimal(price_cents) * rate).quantize(
                Decimal("1"), rounding="ROUND_HALF_UP"
            )
        )


def test_full_rate_chain_survives_at_the_minimum():
    """The DESIGN.md example, inverse direction: mug cost 12.00,
    commission 14%, free shipping 19.90, floors 2.00/15% — what is
    the cheapest HONEST price on the marketplace?"""
    price = minimum_viable_price(PricingInputs(
        unit_cost_cents=1200,
        commission_rate=Decimal("0.14"),
        net_shipping_cents=1990,
        minimum_margin_cents=200,
        minimum_margin_percent=Decimal("15"),
    ))
    # price·(0.86 − 0.15) >= 1200 + 1990 = 3190 → price >= 4492.96 → 4493
    assert price == 4493
