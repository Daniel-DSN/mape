"""Simulations — the core proven against real-world scenarios.

Every scenario here is grounded in the marketplace API research:
real order structures, real freight types, real locations, real
campaign mechanics. This is the "simulate everything" suite.

Scenarios covered:
  - The REAL order from the ML docs (the t-shirt example)
  - Counter vs marketplace: the same product, different economics
  - Multiple Brazilian locations (origin changes shipping cost)
  - Freight types: drop_off, Flex (self_service), custom, counter
  - Below vs above the free-shipping threshold (TH)
  - Seller-funded campaign discounts (co-participation)
  - Fraud, duplicates, cost changes, stock, price mismatches
  - The full pricing decision: minimum viable price per scenario
"""

from decimal import Decimal

from mape.core.checkpoint import Verdict, evaluate_checkpoint
from mape.core.formula import (
    PricingInputs,
    SaleSnapshot,
    compute_margin,
    minimum_viable_price,
)
from mape.core.laws import MarginFloors
from mape.core.money import format_brl, to_cents


FLOORS = MarginFloors()
"""The agreed defaults: R$ 2.00 absolute; 15% mkt, 10% counter."""


def _marketplace_snapshot(**overrides) -> SaleSnapshot:
    """A healthy mug sale on the marketplace (drop_off, São Paulo)."""
    base = dict(
        sku="MUG-01", channel="marketplace",
        external_order_id="ORDER-1",
        unit_price_cents=4500, registered_price_cents=4500,
        quantity=1, unit_cost_cents=1200,
        commission_cents=630,       # sale_fee from the real order
        shipping_cost_cents=1990,  # base_cost from the real shipment
        shipping_paid_cents=0,     # mandatory free shipping
        mandatory_free_shipping=True,
        stock_available=None,      # dropship: supplier holds the goods
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.marketplace_percent,
    )
    base.update(overrides)
    return SaleSnapshot(**base)


# ============================================================================
# SCENARIO 1 — the REAL order from the Mercado Livre docs
# ============================================================================
def test_the_real_order_from_the_docs_tshirt():
    """The ML orders doc example: t-shirt at 50 BRL, sale_fee 12 BRL,
    account_money payment, no shipping. The connector reads these exact
    values into the snapshot; the core must judge them correctly."""
    snapshot = SaleSnapshot(
        sku="TSHIRT-BASIC", channel="marketplace",
        external_order_id="2000003508897196",
        unit_price_cents=to_cents(50),       # order_items[].unit_price
        registered_price_cents=to_cents(50),
        quantity=1,
        unit_cost_cents=to_cents(25),         # supplier cost (suppose)
        commission_cents=to_cents(12),        # order_items[].sale_fee — REAL
        # payments[].shipping_cost = 0 (no_shipping tag in the doc example)
        stock_available=None,
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.marketplace_percent,
    )
    checkpoint = evaluate_checkpoint(snapshot)
    assert checkpoint.verdict == Verdict.PROCEED
    assert checkpoint.breakdown.commission_cents == 1200
    # 5000 - 2500 - 1200 = 1300 cents = 26% of revenue
    assert checkpoint.breakdown.real_margin_cents == 1300
    assert checkpoint.breakdown.real_margin_percent == Decimal("26.00")


# ============================================================================
# SCENARIO 2 — the same product, three channels, three fates
# ============================================================================
def test_the_mug_across_channels():
    """Cost R$ 12.00. Same product, three economics:
    - counter (balcão): no fees, no shipping → 52% margin, PROCEED
    - marketplace with honest price 45.00: 15.11% → PROCEED
    - marketplace at 25.00 with mandatory free shipping: LOSS → QUARANTINE
    """
    counter = evaluate_checkpoint(SaleSnapshot(
        sku="MUG-01", channel="counter",
        unit_price_cents=2500, registered_price_cents=2500,
        unit_cost_cents=1200,
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.counter_percent,
    ))
    assert counter.verdict == Verdict.PROCEED
    assert counter.breakdown.real_margin_cents == 1300

    honest_mkt = evaluate_checkpoint(_marketplace_snapshot())
    assert honest_mkt.verdict == Verdict.PROCEED
    assert honest_mkt.breakdown.real_margin_cents == 680

    disguised_loss = evaluate_checkpoint(_marketplace_snapshot(
        unit_price_cents=2500, registered_price_cents=2500,
        commission_cents=350,
    ))
    assert disguised_loss.verdict == Verdict.QUARANTINE
    assert disguised_loss.breakdown.real_margin_cents == -1040


# ============================================================================
# SCENARIO 3 — locations: origin changes the shipping cost
# ============================================================================
def test_origin_location_changes_shipping_economics():
    """The shipping calculator varies by origin zip code. Simulating a
    bulky 2kg item shipped from three different states:
    - São Paulo (capital, hub): cheap delivery
    - Rio Grande do Sul (far south): medium
    - Amazonas (far north, remote): expensive — can kill the margin."""
    shipping_by_origin = {
        "SP-01": 1990,   # from the doc example dimensions
        "RS-01": 2490,   # further south
        "AM-01": 3990,   # remote north
    }
    margins = {}
    for origin, shipping in shipping_by_origin.items():
        snapshot = _marketplace_snapshot(shipping_cost_cents=shipping)
        margins[origin] = evaluate_checkpoint(snapshot)

    # From SP the mug survives; from AM the shipping eats the margin.
    assert margins["SP-01"].verdict == Verdict.PROCEED
    assert margins["AM-01"].verdict == Verdict.QUARANTINE
    # The RS case is the interesting middle: 4500-1200-630-2490 = 180
    # 180 < 200 (absolute floor): quarantine by the cheap-item protection.
    assert margins["RS-01"].verdict == Verdict.QUARANTINE


# ============================================================================
# SCENARIO 4 — freight/logistics types change the economics
# ============================================================================
def test_logistics_types_ml_brazil_rules():
    """From the ML research, Brazil's fixed-fee rules:
    - price < TH + ME2: only Flex (self_service) charges fixed fee
    - ME1/custom: always charges fixed fee below TH
    - price >= TH: no fixed fee at all.
    Simulating the same sale under three logistics types."""
    below_th_price = 2990  # below the free-shipping threshold
    commission_14pct = to_cents(Decimal("0.14") * below_th_price)

    # Flex (self_service): charges the fixed fee below TH
    flex = evaluate_checkpoint(_marketplace_snapshot(
        unit_price_cents=below_th_price, registered_price_cents=below_th_price,
        commission_cents=commission_14pct,
        flat_fee_cents=675,  # flex fixed fee (research: varies by logistics)
        mandatory_free_shipping=False,
        shipping_paid_cents=1200,  # buyer pays below TH
    ))
    assert flex.breakdown.flat_fee_cents == 675

    # drop_off below TH with ME2: NO fixed fee (research rule)
    drop_off = evaluate_checkpoint(_marketplace_snapshot(
        unit_price_cents=below_th_price, registered_price_cents=below_th_price,
        commission_cents=commission_14pct,
        flat_fee_cents=0,  # drop_off + ME2 below TH: no fixed fee
        mandatory_free_shipping=False,
        shipping_paid_cents=1200,
    ))
    assert drop_off.breakdown.flat_fee_cents == 0

    # ME1 (own logistics): ALWAYS charges fixed fee below TH
    me1 = evaluate_checkpoint(_marketplace_snapshot(
        unit_price_cents=below_th_price, registered_price_cents=below_th_price,
        commission_cents=commission_14pct,
        flat_fee_cents=590,
        mandatory_free_shipping=False,
        shipping_paid_cents=1200,
    ))
    assert me1.breakdown.flat_fee_cents == 590


# ============================================================================
# SCENARIO 5 — the free-shipping threshold (TH)
# ============================================================================
def test_above_threshold_the_seller_absorbs_shipping():
    """Above TH, free shipping is MANDATORY (tag mandatory_free_shipping):
    shipping_paid drops to 0 and the seller absorbs the full cost."""
    below = _marketplace_snapshot(
        unit_price_cents=2990, registered_price_cents=2990,
        commission_cents=419,
        mandatory_free_shipping=False,
        shipping_paid_cents=1200,  # buyer pays their part below TH
    )
    above = _marketplace_snapshot(
        mandatory_free_shipping=True,
        shipping_paid_cents=0,      # free: the seller absorbs 1990
    )

    below_breakdown = compute_margin(below)
    above_breakdown = compute_margin(above)
    assert below_breakdown.net_shipping_cents == 1990 - 1200
    assert above_breakdown.net_shipping_cents == 1990


# ============================================================================
# SCENARIO 6 — seller-funded campaign discounts (co-participation)
# ============================================================================
def test_seller_funded_discount_eats_the_margin():
    """Research: GET /orders/$ID/discounts -> amounts.seller is the
    seller's share of a campaign. A R$ 45.00 sale with R$ 5.00 of
    seller-funded discount still pays commission on the full price."""
    snapshot = _marketplace_snapshot(seller_discount_cents=500)
    breakdown = compute_margin(snapshot)
    # 4500 - 1200 - 630 - 1990 - 500 = 180: below the R$ 2.00 floor
    assert breakdown.real_margin_cents == 180
    checkpoint = evaluate_checkpoint(snapshot)
    assert checkpoint.verdict == Verdict.QUARANTINE  # cheap-item floor


# ============================================================================
# SCENARIO 7 — the sinisters: fraud, duplicate, cost change
# ============================================================================
def test_fraud_alert_forces_immediate_quarantine():
    """Tag fraud_risk_detected: the channel requires cancellation."""
    checkpoint = evaluate_checkpoint(
        _marketplace_snapshot(fraud_flagged=True)
    )
    assert checkpoint.verdict == Verdict.QUARANTINE
    assert any(v.law == "fraud_free" for v in checkpoint.violations)


def test_webhook_replay_is_discarded_not_quarantined():
    """The same order arrives twice (integration retry). The repeat is
    DISCARDED — not an error, the system being correct."""
    checkpoint = evaluate_checkpoint(_marketplace_snapshot(
        duplicate_order=True,
    ))
    assert checkpoint.verdict == Verdict.DISCARD


def test_supplier_price_change_stops_the_world():
    """Cost was 1200 at the last checkpoint; the supplier now charges
    1205 (a small bump). The checkpoint demands a recheck — the margin
    survives at EXACTLY the floor (675 = 15.00% of 4500)."""
    checkpoint = evaluate_checkpoint(_marketplace_snapshot(
        unit_cost_cents=1205, previous_unit_cost_cents=1200,
    ))
    assert checkpoint.verdict == Verdict.RECHECK
    assert any(v.law == "cost_trusted" for v in checkpoint.violations)
    # after the recheck (fresh snapshot with the same 1205):
    fresh = evaluate_checkpoint(_marketplace_snapshot(
        unit_cost_cents=1205, previous_unit_cost_cents=None,
    ))
    assert fresh.verdict == Verdict.PROCEED  # 4500-1205-630-1990 = 675 = 15.00%


def test_supplier_price_spike_is_the_full_sinistro():
    """The DOCTRINE case: the supplier DOUBLED the cost mid-flight
    (1200 -> 3000). The recheck fires — and the margin is now deeply
    negative: QUARANTINE. The product is isolated until the human
    resolves it (renegotiate, raise the price, or drop the product)."""
    recheck = evaluate_checkpoint(_marketplace_snapshot(
        unit_cost_cents=3000, previous_unit_cost_cents=1200,
    ))
    assert any(v.law == "cost_trusted" for v in recheck.violations)
    # after the recheck with the REAL new cost: quarantine
    fresh = evaluate_checkpoint(_marketplace_snapshot(
        unit_cost_cents=3000, previous_unit_cost_cents=None,
    ))
    assert fresh.verdict == Verdict.QUARANTINE
    assert any(v.law == "margin_floor" for v in fresh.violations)


def test_price_mismatch_demands_recheck():
    """The order charged 4600 but we registered 4500 (a manual edit, a
    shadow campaign — the data diverged). The economics of the DECISION
    no longer apply to this sale — stop and recheck. The margin happens
    to survive (16.65%), but the mismatch alone demands the pause."""
    checkpoint = evaluate_checkpoint(_marketplace_snapshot(
        unit_price_cents=4600,
        commission_cents=644,  # 14% of the actual 4600
    ))
    assert checkpoint.verdict == Verdict.RECHECK
    assert any(v.law == "price_matches" for v in checkpoint.violations)


def test_price_below_registered_is_economic_quarantine():
    """The order charged 3990 but we registered 4500: the sale happened
    BELOW our decision. The margin (170 cents, 4.26%) is dead — this is
    not a data mismatch, it is an economic quarantine."""
    checkpoint = evaluate_checkpoint(_marketplace_snapshot(
        unit_price_cents=3990,
        commission_cents=559,  # 14% of the actual 3990
    ))
    assert checkpoint.verdict == Verdict.QUARANTINE
    assert {v.law for v in checkpoint.violations} >= {
        "price_matches", "margin_floor",
    }


def test_stock_shortage_on_local_sale():
    """Local fulfillment with 0 stock: recheck (may free up), not
    quarantine (the margin is fine)."""
    checkpoint = evaluate_checkpoint(_marketplace_snapshot(
        channel="marketplace",
        stock_available=0,
        shipping_cost_cents=0, mandatory_free_shipping=False,
    ))
    assert checkpoint.verdict == Verdict.RECHECK
    assert any(v.law == "stock_available" for v in checkpoint.violations)


# ============================================================================
# SCENARIO 8 — the full pricing decision (inverse formula per scenario)
# ============================================================================
def test_minimum_price_varies_with_the_shipping():
    """The SAME mug needs a different minimum price depending on where
    it ships from — the formula proves it in one call."""
    common = dict(
        unit_cost_cents=1200,
        commission_rate=Decimal("0.14"),
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.marketplace_percent,
    )
    sp_price = minimum_viable_price(PricingInputs(
        net_shipping_cents=1990, **common))
    am_price = minimum_viable_price(PricingInputs(
        net_shipping_cents=3990, **common))
    assert am_price > sp_price
    # from SP: (1200+1990)/(0.86-0.15) = 4492.96 -> 4493
    assert sp_price == 4493


def test_counter_minimum_price_is_lower_than_marketplace():
    """No commission, no shipping: the counter lets the mug go cheap."""
    counter_min = minimum_viable_price(PricingInputs(
        unit_cost_cents=1200,
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.counter_percent,
    ))
    marketplace_min = minimum_viable_price(PricingInputs(
        unit_cost_cents=1200,
        commission_rate=Decimal("0.14"),
        net_shipping_cents=1990,
        minimum_margin_cents=FLOORS.minimum_margin_cents,
        minimum_margin_percent=FLOORS.marketplace_percent,
    ))
    assert counter_min < marketplace_min
    # counter: absolute candidate (1200+200)/1 = 1400 wins over the
    # percent candidate 1200/(1-0.10) = 1334 — the R$ 2.00 floor rules.
    assert counter_min == 1400


# ============================================================================
# SCENARIO 9 — the full cycle, checkpoint by checkpoint
# ============================================================================
def test_the_mugs_life_checkpoint_by_checkpoint():
    """One mug, from sourcing to settlement — every arrow of the
    DESIGN.md flowchart, verified by the core."""
    floors = FLOORS.for_channel("marketplace")

    # [SOURCING] the supplier charges 12.00
    sourcing = SaleSnapshot(
        sku="MUG-01", channel="marketplace",
        unit_price_cents=0, unit_cost_cents=1200,
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.marketplace_percent,
    )
    # no price yet: cost is known (positive), but price is not set —
    # this stage carries no sale to judge: the formula runs, the price
    # law quarantines (there is no sale without a price), which is
    # CORRECT: you cannot sell without deciding a price first.
    sourcing_checkpoint = evaluate_checkpoint(sourcing)
    assert sourcing_checkpoint.verdict == Verdict.QUARANTINE

    # [PRICING] the inverse formula solves the minimum
    price = minimum_viable_price(PricingInputs(
        unit_cost_cents=1200,
        commission_rate=Decimal("0.14"),
        net_shipping_cents=1990,
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.marketplace_percent,
    ))
    assert price == 4493

    # [SALE] the order arrives with the REAL values
    order_snapshot = SaleSnapshot(
        sku="MUG-01", channel="marketplace",
        external_order_id="ORDER-LIFE-1",
        unit_price_cents=4500, registered_price_cents=4500,
        quantity=1, unit_cost_cents=1200,
        commission_cents=630,      # sale_fee from the order
        shipping_cost_cents=1990,  # shipment base_cost
        shipping_paid_cents=0,     # mandatory free shipping
        mandatory_free_shipping=True,
        stock_available=None,       # dropship
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.marketplace_percent,
    )
    sale_checkpoint = evaluate_checkpoint(order_snapshot)
    assert sale_checkpoint.verdict == Verdict.PROCEED
    assert sale_checkpoint.breakdown.real_margin_cents == 680

    # [PERIODIC RECHECK] the supplier bumped the cost mid-flight:
    # 1200 -> 1205. The cost_trusted law fires RECHECK; the margin at
    # the new cost is EXACTLY 675 = 15.00% — the floor passes (barely).
    cost_raised = evaluate_checkpoint(SaleSnapshot(
        **{
            **order_snapshot.__dict__,
            "unit_cost_cents": 1205,
            "previous_unit_cost_cents": 1200,
        }
    ))
    assert cost_raised.verdict == Verdict.RECHECK
    assert any(v.law == "cost_trusted" for v in cost_raised.violations)

    # The recheck with fresh data: the new cost is now TRUSTED, the
    # margin clears both floors — the sale proceeds.
    fresh = evaluate_checkpoint(SaleSnapshot(
        **{
            **order_snapshot.__dict__,
            "unit_cost_cents": 1205,
            "previous_unit_cost_cents": None,
        }
    ))
    assert fresh.verdict == Verdict.PROCEED
    assert fresh.breakdown.real_margin_cents == 675

    # [SETTLEMENT] the books receive the real margin
    assert format_brl(fresh.breakdown.real_margin_cents) == "R$ 6.75"
