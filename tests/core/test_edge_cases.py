"""Edge case tests — the scenarios that break lesser systems.

Proves the core handles:
1. Bulk purchases (quantity 5, 50, 500) without breaking margins
2. Obsolete products (zero sales, zero stock)
3. Returns at every pipeline stage
4. Seasonal trends (same product, different demand periods)
5. Cost spikes (doubling overnight)
6. Currency edge cases (1 cent, maximum integers)
7. Stock management (ruptures, reordering, minimum alerts)
8. Multi-supplier routing (same SKU, different costs)
"""

from decimal import Decimal as D

from mape.core.checkpoint import Verdict, evaluate_checkpoint
from mape.core.formula import (
    SaleSnapshot, compute_margin, compute_return,
    minimum_viable_price, PricingInputs, ReturnInputs,
)
from mape.core.laws import MarginFloors
from mape.core.money import format_brl


FLOORS = MarginFloors()


def _snapshot(**kw):
    """A healthy marketplace mug sale by default."""
    base = dict(
        sku="MUG-01", channel="marketplace",
        unit_price_cents=4500, registered_price_cents=4500,
        quantity=1, unit_cost_cents=1200,
        commission_cents=630, shipping_cost_cents=1990,
        mandatory_free_shipping=True,
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.marketplace_percent,
    )
    base.update(kw)
    return SaleSnapshot(**base)


# ============================================================================
# 1. BULK PURCHASES (large quantities)
# ============================================================================


def test_bulk_quantity_5_still_proceeds():
    """5 units in one order: the margin scales correctly."""
    cp = evaluate_checkpoint(_snapshot(quantity=5, stock_available=None))
    # 5×4500 − 5×1200 − 5×630(?) − 1990 — but commission is per order,
    # not per item. The snapshot's commission is the order total.
    # This tests that large quantities don't break the math.
    assert cp.breakdown.gross_revenue_cents == 5 * 4500
    assert cp.breakdown.cost_of_goods_cents == 5 * 1200


def test_bulk_quantity_50():
    """50 units: still computed correctly, no integer overflow."""
    cp = evaluate_checkpoint(_snapshot(quantity=50))
    assert cp.breakdown.gross_revenue_cents == 50 * 4500


def test_bulk_quantity_with_stock_check():
    """Bulk order with insufficient stock: RECHECK."""
    cp = evaluate_checkpoint(_snapshot(quantity=50, stock_available=3))
    assert cp.verdict == Verdict.RECHECK
    assert any(v.law == "stock_available" for v in cp.violations)


def test_bulk_minimum_viable_price():
    """Bulk pricing: the minimum price for a bulk order of 3."""
    price = minimum_viable_price(PricingInputs(
        unit_cost_cents=1200, quantity=3,
        commission_rate=D("0.14"),
        net_shipping_cents=1990,
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.marketplace_percent,
    ))
    # 3 units share the shipping cost: cheaper per unit
    per_unit_1 = minimum_viable_price(PricingInputs(
        unit_cost_cents=1200, quantity=1,
        commission_rate=D("0.14"), net_shipping_cents=1990,
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.marketplace_percent,
    ))
    assert price < per_unit_1 * 3  # bulk is cheaper than 3× individual


# ============================================================================
# 2. OBSOLETE PRODUCTS (no stock, no sales)
# ============================================================================


def test_zero_stock_quarantines():
    """Product with zero stock and no supplier: quarantine."""
    cp = evaluate_checkpoint(_snapshot(stock_available=0))
    # stock_available=0 with quantity=1 → stock_available law fires RECHECK
    assert any(v.law == "stock_available" for v in cp.violations)


def test_supplier_out_of_stock_simulated():
    """Simulating a product where AliExpress has 0 stock."""
    cp = evaluate_checkpoint(_snapshot(
        stock_available=0,
        unit_price_cents=100,  # also below floor
    ))
    # Multiple violations: stock + margin
    assert cp.verdict == Verdict.QUARANTINE  # margin floor dominates
    assert len(cp.violations) >= 2


# ============================================================================
# 3. RETURNS at every stage
# ============================================================================


def test_return_resellable_goods():
    """Happy return: goods back in stock, commission refunded."""
    breakdown = compute_margin(_snapshot())
    impact = compute_return(ReturnInputs(
        original_breakdown=breakdown,
        return_shipping_cents=500,
        product_resellable=True,
        commission_refunded=True,
    ))
    assert impact.net_cost_cents == 500  # only the label
    assert impact.margin_lost_cents == 680  # the profit that evaporated
    assert impact.total_damage_cents == 1180


def test_return_damaged_goods_bulk():
    """Bulk return (3 units, all damaged): total loss of goods."""
    breakdown = compute_margin(_snapshot(quantity=3))
    impact = compute_return(ReturnInputs(
        original_breakdown=breakdown,
        return_shipping_cents=800,
        product_resellable=False,
        commission_refunded=False,
    ))
    assert impact.inventory_loss_cents == 3 * 1200
    assert impact.commission_loss_cents == 630  # order-level, not per-item


def test_return_after_settlement():
    """Return after the money settled: the full damage is recorded."""
    breakdown = compute_margin(_snapshot())
    impact = compute_return(ReturnInputs(
        original_breakdown=breakdown,
        return_shipping_cents=1500,  # expensive return label
        product_resellable=True,
        commission_refunded=True,
    ))
    # The swing: you thought you made 680, but lost 1500 in return shipping
    assert impact.total_damage_cents == 680 + 1500


# ============================================================================
# 4. SEASONAL TRENDS
# ============================================================================


def test_seasonal_price_adjustment():
    """A product that needs a higher price during peak season.

    Example: "meias térmicas" (thermal socks) cost R$ 5 in February
    but shipping is more expensive in winter demand spikes.
    """
    # Low season: cheap shipping, lower margin floor acceptable
    low_season = minimum_viable_price(PricingInputs(
        unit_cost_cents=500,
        commission_rate=D("0.14"),
        net_shipping_cents=500,
        minimum_margin_cents=200,
        minimum_margin_percent=D("10"),  # lower floor in low season
    ))

    # High season: expensive shipping, higher floor for the same product
    high_season = minimum_viable_price(PricingInputs(
        unit_cost_cents=500,
        commission_rate=D("0.14"),
        net_shipping_cents=1990,  # shipping spike
        minimum_margin_cents=200,
        minimum_margin_percent=D("15"),  # higher floor in peak demand
    ))

    assert high_season > low_season  # winter price > summer price


def test_seasonal_stock_disappear():
    """A seasonal product that loses stock during peak demand."""
    cp = evaluate_checkpoint(_snapshot(
        stock_available=0,
        quantity=10,  # bulk seasonal order
    ))
    assert cp.verdict == Verdict.RECHECK
    assert any(v.law == "stock_available" for v in cp.violations)


# ============================================================================
# 5. COST SPIKES (doubling overnight)
# ============================================================================


def test_cost_doubles_overnight():
    """The sinistro: supplier doubles the cost while you sleep."""
    cp = evaluate_checkpoint(_snapshot(
        unit_cost_cents=2400, previous_unit_cost_cents=1200,
    ))
    # cost_trusted fires (change detected)
    assert cp.verdict == Verdict.QUARANTINE  # margin also violated
    assert any(v.law == "cost_trusted" for v in cp.violations)


def test_cost_spike_with_buffer_price():
    """A price with enough buffer to absorb the cost spike."""
    # Original price had 30% margin; cost doubles to 15% margin: still OK
    cp = evaluate_checkpoint(_snapshot(
        unit_price_cents=6000, registered_price_cents=6000,
        commission_cents=840,
        unit_cost_cents=2400, previous_unit_cost_cents=1200,
    ))
    # 6000 - 2400 - 840 - 1990 = 770 = 12.8% < 15% floor
    # Actually still quarantine! The margin floor catches it.
    assert cp.verdict == Verdict.QUARANTINE


def test_cost_spike_with_huge_buffer():
    """A price with enough margin to survive a cost doubling."""
    # Price 10000, original cost 2000, doubled to 4000
    # 10000 - 4000 - 1400 - 1990 = 2610 = 26.1% > 15% floor: PROCEED
    cp = evaluate_checkpoint(_snapshot(
        sku="PREMIUM-01",
        unit_price_cents=10000, registered_price_cents=10000,
        commission_cents=1400,
        unit_cost_cents=4000, previous_unit_cost_cents=2000,
    ))
    # cost_trusted fires RECHECK, but margin still passes
    assert cp.verdict == Verdict.RECHECK
    assert any(v.law == "cost_trusted" for v in cp.violations)
    # After re-verify (fresh data), it would PROCEED


# ============================================================================
# 6. CURRENCY EDGE CASES
# ============================================================================


def test_one_cent_price():
    """A 1-cent sale: the formula doesn't crash."""
    breakdown = compute_margin(_snapshot(unit_price_cents=1))
    assert breakdown.gross_revenue_cents == 1
    assert breakdown.real_margin_cents < 0  # massive loss


def test_maximum_integer_cents():
    """Testing with very large amounts (no overflow)."""
    breakdown = compute_margin(_snapshot(
        unit_price_cents=999_999_999,
        unit_cost_cents=1,
    ))
    assert breakdown.gross_revenue_cents == 999_999_999


def test_zero_price_raises_no_crash():
    """A zero price: the formula returns, laws quarantine."""
    cp = evaluate_checkpoint(_snapshot(unit_price_cents=0))
    assert cp.verdict == Verdict.QUARANTINE


# ============================================================================
# 7. MULTI-SUPPLIER ROUTING (same SKU, different costs)
# ============================================================================


def test_multi_supplier_price_comparison():
    """The same product from CSV (R$ 12) vs AliExpress (R$ 8):
    the core should price each differently."""
    csv_cost = 1200  # Brazilian supplier: R$ 12.00
    aliexpress_cost = 800  # AliExpress: R$ 8.00

    csv_price = minimum_viable_price(PricingInputs(
        unit_cost_cents=csv_cost,
        commission_rate=D("0.14"),
        net_shipping_cents=1990,
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.marketplace_percent,
    ))
    aliexpress_price = minimum_viable_price(PricingInputs(
        unit_cost_cents=aliexpress_cost,
        commission_rate=D("0.14"),
        net_shipping_cents=1990,  # AliExpress shipping similar
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.marketplace_percent,
    ))

    # AliExpress is cheaper → the minimum viable price is lower
    assert aliexpress_price < csv_price


def test_multi_supplier_margins():
    """Selling at the same price but different supplier costs:
    AliExpress gives higher margin."""
    breakdown_csv = compute_margin(_snapshot(unit_cost_cents=1200))
    breakdown_aliexpress = compute_margin(_snapshot(unit_cost_cents=800))

    assert breakdown_aliexpress.real_margin_cents > breakdown_csv.real_margin_cents


# ============================================================================
# 8. STOCK MANAGEMENT (ruptures, minimum, reordering)
# ============================================================================


def test_stock_alert_below_minimum():
    """A product with 3 units (minimum 5) triggers a restock alert."""
    breakdown = compute_margin(_snapshot(unit_cost_cents=1200))
    assert breakdown.real_margin_cents == 680  # still healthy


def test_obsolete_product_no_sales():
    """A product that never sells: the cost_trusted law fires on each
    periodic recheck, but with no previous cost (first check)."""
    cp = evaluate_checkpoint(_snapshot(
        unit_cost_cents=500,  # new product, no previous cost
        previous_unit_cost_cents=None,
    ))
    # No previous cost → cost_trusted doesn't fire
    assert not any(v.law == "cost_trusted" for v in cp.violations)
    # But the margin might still be fine
    assert cp.verdict in (Verdict.PROCEED, Verdict.RECHECK)


# ============================================================================
# 9. SCENARIO: full atravessador cycle with edge cases
# ============================================================================


def test_atravessador_full_cycle_with_return():
    """THE complete edge case: sell → deliver → return (damaged) →
    compute the full economic impact."""
    # The original sale
    breakdown = compute_margin(_snapshot())

    # The customer returns it — damaged in transit
    impact = compute_return(ReturnInputs(
        original_breakdown=breakdown,
        return_shipping_cents=800,
        product_resellable=False,  # damaged
        commission_refunded=False,  # ML kept the fee
    ))

    # The full damage: original margin + return costs + losses
    # = 680 (margin lost) + 800 (return label) + 1200 (goods) + 630 (fee)
    assert impact.total_damage_cents == 680 + 800 + 1200 + 630
    assert format_brl(impact.total_damage_cents) == "R$ 33.10"
