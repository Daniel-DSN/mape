"""The formula — the single source of economic truth for every product.

The heart of Mape. A pure function turns a snapshot of business variables
into the line-by-line account of a sale. No I/O, no state, no memory: the
same snapshot in always produces the same truth out.

Why it exists
-------------
"Screen margin" (price minus cost) is a lie. A R$ 25.00 mug that costs
R$ 12.00 looks like 52% margin — until the marketplace takes its
commission, the free shipping you were forced to offer eats R$ 19.90,
and the campaign discount was partially funded by YOU. The formula does
not opine; it reveals the real margin, cent by cent.

Two directions
-------------
``compute_margin(snapshot)``       — forward: given all variables, the truth.
``minimum_viable_price(inputs)``   — inverse: given costs, rates and floors,
                                     the lowest price that survives.

All values are INTEGER CENTS (see ``money.py``). Rates are ``Decimal``.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .laws import MarginFloors


def _to_cents(amount: Decimal) -> int:
    """Quantize a Decimal amount to whole cents, half-up (commerce rule)."""
    return int(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


@dataclass(frozen=True)
class SaleSnapshot:
    """Every variable that determines the economics of one sale.

    This is a CHECKPOINT snapshot: all values must be the CURRENT ones.
    The core never trusts a previous snapshot — every checkpoint collects
    fresh values and recomputes from scratch.

    Two provenance rules (from the marketplace API research):
    - At PRICING time the connector fills this from quotes
      (listing_prices API, shipping calculator).
    - At SALE time the connector fills this from the REAL order
      (``sale_fee``, ``payments.shipping_cost``, ``discounts.seller``).
      Real beats estimated, always.

    All ``*_cents`` fields are integer cents; rates are ``Decimal``.
    """

    # --- identity ------------------------------------------------------
    sku: str
    channel: str
    external_order_id: str | None = None

    # --- the good ------------------------------------------------------
    unit_price_cents: int = 0
    """Price actually charged per unit (from the order when real)."""
    registered_price_cents: int = 0
    """The price WE published on the listing (our registered truth)."""
    quantity: int = 1
    unit_cost_cents: int = 0
    """What the supplier charges you per unit — the floor of the formula."""

    # --- channel costs (absolute cents; read from the order at sale) ---
    commission_cents: int = 0
    """The marketplace's total cut. At sale time this is
    ``order_items[].sale_fee`` — the REAL charge, never an estimate."""
    flat_fee_cents: int = 0
    """Fixed fee per sale — depends on the LOGISTICS TYPE (research:
    flex/self_service charges it below the threshold; ME1 always does)."""

    # --- shipping -------------------------------------------------------
    shipping_cost_cents: int = 0
    """What delivery really costs (``shipment.base_cost`` / calculator)."""
    shipping_paid_cents: int = 0
    """What the buyer paid for shipping (``payments.shipping_cost``).
    Free shipping means 0 here — and then the seller absorbs the cost."""
    mandatory_free_shipping: bool = False
    """True when price >= the channel's threshold: free shipping is
    OBLIGATORY and the seller absorbs ``shipping_cost_cents`` entirely."""

    # --- discounts -------------------------------------------------------
    seller_discount_cents: int = 0
    """The seller-funded share of a campaign discount
    (``GET /orders/$ID/discounts -> amounts.seller``). Money you gave
    away to participate in someone else's promotion."""

    # --- money handlers, the state, and risk ------------------------------
    payment_fee_cents: int = 0
    """Processor fee — counter (PDV) sales only; on marketplaces the
    payment fee is already inside the commission."""
    tax_cents: int = 0
    """The state's share. 0 while there is no CNPJ; the PLACE is born
    now so the formula never changes shape — only values arrive."""
    return_provision_cents: int = 0
    """Statistical cost of the 7-day remorse returns (CDC). Starts at 0
    and grows with the product's return history."""

    # --- change detection (fed by the pipeline runtime) -------------------
    previous_unit_cost_cents: int | None = None
    """Cost seen at the LAST checkpoint. Different from the current one
    means the supplier changed the price — stop the world and recheck."""

    # --- guards -----------------------------------------------------------
    duplicate_order: bool = False
    """The same external order arrived twice (webhook replay, double
    click). Multibuy protection."""
    fraud_flagged: bool = False
    """The channel flagged the order (tag ``fraud_risk_detected``).
    Per the docs, the order must be cancelled — quarantine immediately."""
    stock_available: int | None = None
    """Units in local stock, or None when the check does not apply
    (e.g. dropshipping from the supplier)."""

    # --- margin floors (policy; see laws.MarginFloors) --------------------
    minimum_margin_cents: int = 0
    """Absolute floor per sale (default R$ 2.00 — protects cheap items)."""
    minimum_margin_percent: Decimal = Decimal("0")
    """Percent floor of revenue (marketplace 15%, counter 10%)."""

    def __post_init__(self) -> None:
        """Corrupted data refuses to exist: negatives are rejected.

        A negative cost/price/fee is data corruption or a rebate —
        either way the snapshot must never carry it silently. The
        checkpoint judges reality; it cannot judge garbage.
        """
        for field_name in (
            "unit_price_cents", "registered_price_cents",
            "unit_cost_cents", "commission_cents", "flat_fee_cents",
            "shipping_cost_cents", "shipping_paid_cents",
            "seller_discount_cents", "payment_fee_cents", "tax_cents",
            "return_provision_cents",
        ):
            value = getattr(self, field_name)
            if value < 0:
                raise ValueError(
                    f"SaleSnapshot.{field_name} cannot be negative "
                    f"(got {value}) — corrupted data is rejected at birth"
                )
        if self.quantity < 1:
            raise ValueError(
                f"SaleSnapshot.quantity must be >= 1 (got {self.quantity})"
            )


@dataclass(frozen=True)
class MarginBreakdown:
    """Line-by-line account of one sale — the formula's output.

    Immutable evidence: every checkpoint that judges a sale carries one
    of these, so any verdict can be audited cent by cent.
    """

    gross_revenue_cents: int
    cost_of_goods_cents: int
    commission_cents: int
    flat_fee_cents: int
    net_shipping_cents: int
    """Positive: you subsidize delivery. Negative: buyer overpaid."""
    seller_discount_cents: int
    payment_fee_cents: int
    tax_cents: int
    return_provision_cents: int
    operating_margin_cents: int
    """Revenue − goods − channel − discount − payment fee."""
    real_margin_cents: int
    """Operating margin − tax − return provision. THE number the laws
    judge and the books record."""
    real_margin_percent: Decimal
    """Real margin over gross revenue, two decimals."""


def compute_margin(snapshot: SaleSnapshot) -> MarginBreakdown:
    """The master formula. Pure: same snapshot in, same truth out.

    real_margin = gross_revenue
                − cost_of_goods
                − (commission + flat_fee + net_shipping)   ← channel
                − seller_discount
                − payment_fee
                − tax
                − return_provision
    """
    if snapshot.quantity < 1:
        raise ValueError(
            f"quantity must be >= 1 for sku {snapshot.sku!r}, "
            f"got {snapshot.quantity}"
        )

    quantity = snapshot.quantity
    revenue = snapshot.unit_price_cents * quantity
    cost_of_goods = snapshot.unit_cost_cents * quantity
    net_shipping = snapshot.shipping_cost_cents - snapshot.shipping_paid_cents

    operating_margin = (
        revenue
        - cost_of_goods
        - snapshot.commission_cents
        - snapshot.flat_fee_cents
        - net_shipping
        - snapshot.seller_discount_cents
        - snapshot.payment_fee_cents
    )
    real_margin = (
        operating_margin - snapshot.tax_cents - snapshot.return_provision_cents
    )
    percent = (
        (Decimal(real_margin) / Decimal(revenue) * 100).quantize(Decimal("0.01"))
        if revenue > 0
        else Decimal("0")
    )

    return MarginBreakdown(
        gross_revenue_cents=revenue,
        cost_of_goods_cents=cost_of_goods,
        commission_cents=snapshot.commission_cents,
        flat_fee_cents=snapshot.flat_fee_cents,
        net_shipping_cents=net_shipping,
        seller_discount_cents=snapshot.seller_discount_cents,
        payment_fee_cents=snapshot.payment_fee_cents,
        tax_cents=snapshot.tax_cents,
        return_provision_cents=snapshot.return_provision_cents,
        operating_margin_cents=operating_margin,
        real_margin_cents=real_margin,
        real_margin_percent=percent,
    )


@dataclass(frozen=True)
class PricingInputs:
    """Everything needed to SOLVE for the minimum viable price.

    Used before listing: the connector collects rates and fixed costs
    (listing_prices API + shipping calculator), and the formula inverts
    itself to answer "what is the cheapest price that survives?".
    """

    unit_cost_cents: int
    quantity: int = 1
    commission_rate: Decimal = Decimal("0")
    """e.g. Decimal("0.14") — percentage of price (category-dependent)."""
    flat_fee_cents: int = 0
    net_shipping_cents: int = 0
    """Shipping you will absorb (full cost when free shipping is mandatory)."""
    seller_discount_cents: int = 0
    payment_fee_rate: Decimal = Decimal("0")
    tax_rate: Decimal = Decimal("0")
    return_provision_rate: Decimal = Decimal("0")
    minimum_margin_cents: int = 0
    """Absolute floor per sale."""
    minimum_margin_percent: Decimal = Decimal("0")
    """Percent floor of revenue."""


def minimum_viable_price(inputs: PricingInputs) -> int:
    """The lowest price (in cents) that clears BOTH margin floors.

    Solves the master formula for ``price``:

        price·q·k − D ≥ floor,  k = 1 − Σ(price-dependent rates)
                               D = cost·q + flat + shipping + discount

    Two floors produce two candidate prices; the MAXIMUM wins (the most
    restrictive floor rules). The result is rounded UP to whole cents —
    a rounded-down price would violate the floor by a fraction.
    """
    quantity = max(inputs.quantity, 1)
    rate_sum = (
        inputs.commission_rate
        + inputs.payment_fee_rate
        + inputs.tax_rate
        + inputs.return_provision_rate
    )
    kept_coefficient = Decimal(1) - rate_sum
    if kept_coefficient <= 0:
        raise ValueError(
            "price-dependent rates consume 100% of revenue: "
            f"sum={rate_sum}. No price can survive."
        )

    fixed_costs = (
        inputs.unit_cost_cents * quantity
        + inputs.flat_fee_cents
        + inputs.net_shipping_cents
        + inputs.seller_discount_cents
    )

    # Candidate 1: absolute floor (cents per sale).
    # price·q·k − D ≥ floor_cents
    candidate_absolute = (
        Decimal(fixed_costs + inputs.minimum_margin_cents)
        / (Decimal(quantity) * kept_coefficient)
    )

    # Candidate 2: percent floor.
    # price·q·k − D ≥ pct/100 · price·q  →  price·q·(k − pct) ≥ D
    floor_rate = inputs.minimum_margin_percent / Decimal(100)
    if kept_coefficient - floor_rate <= 0:
        # The percent floor exceeds the kept share of revenue: unreachable
        # at ANY price — the absolute candidate is the only hope.
        candidate_percent = Decimal(0)
    else:
        candidate_percent = Decimal(fixed_costs) / (
            Decimal(quantity) * (kept_coefficient - floor_rate)
        )

    price = max(candidate_absolute, candidate_percent)
    return _to_cents(price) if price > 0 else 0


# ---------------------------------------------------------------------------
# RETURNS — the economic truth of a CDC 7-day remorse return
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ReturnInputs:
    """Everything needed to judge one return (CDC 7-day remorse).

    The return is a FACT, not a decision: the core computes the impact
    and the books record it. No law judges a return — the damage is.
    """

    original_breakdown: MarginBreakdown
    """The breakdown of the sale being returned."""
    return_shipping_cents: int = 0
    """The cost of shipping the goods BACK (the return label)."""
    product_resellable: bool = True
    """Can the goods go back to sellable inventory?"""
    commission_refunded: bool = True
    """Does the channel refund the sale_fee? (ML usually does on returns.)"""


@dataclass(frozen=True)
class ReturnImpact:
    """The full economic damage of one return, in integer cents."""

    return_shipping_cents: int
    """New cost: the return label."""
    inventory_loss_cents: int
    """Goods written off (0 when resellable — they go back to stock)."""
    commission_loss_cents: int
    """Channel fees not refunded (0 when the channel reverses them)."""
    net_cost_cents: int
    """What the return DIRECTLY costs on top of zero revenue:
    return_shipping + inventory_loss + commission_loss."""
    margin_lost_cents: int
    """The profit that evaporated (the original real margin)."""
    total_damage_cents: int
    """net_cost + margin_lost — the full swing from 'I was up' to
    'I am down'. This is the number the seller feels."""


def compute_return(inputs: ReturnInputs) -> ReturnImpact:
    """Compute the economic damage of a CDC return.

    The model (honest, line by line):
    - Revenue reverses to zero (the buyer gets a refund).
    - Goods come back to inventory at cost — UNLESS damaged:
      then the cost is written off as a pure loss.
    - Channel fees (commission + flat fee) reverse — UNLESS the channel
      keeps them: then they are a pure loss.
    - The return shipping is a NEW expense (someone has to pay the label).
    - The original shipping subsidy already paid is NOT recovered — but
      it is already reflected in the margin_lost (it was an expense that
      reduced the margin in the first place).

    The margin_lost is the profit that evaporated. The net_cost is the
    NEW out-of-pocket. The total_damage is the swing: how much worse off
    the seller is compared to not having made the sale at all.
    """
    breakdown = inputs.original_breakdown

    inventory_loss = 0 if inputs.product_resellable else breakdown.cost_of_goods_cents
    commission_loss = (
        0 if inputs.commission_refunded
        else breakdown.commission_cents + breakdown.flat_fee_cents
    )
    net_cost = (
        inputs.return_shipping_cents + inventory_loss + commission_loss
    )
    margin_lost = breakdown.real_margin_cents
    total_damage = net_cost + margin_lost

    return ReturnImpact(
        return_shipping_cents=inputs.return_shipping_cents,
        inventory_loss_cents=inventory_loss,
        commission_loss_cents=commission_loss,
        net_cost_cents=net_cost,
        margin_lost_cents=margin_lost,
        total_damage_cents=total_damage,
    )


# ---------------------------------------------------------------------------
# PACKS — multi-item orders (shipping cost shared across items)
# ---------------------------------------------------------------------------


def allocate_pack_shipping(
    total_shipping_cents: int,
    item_revenues: list[int],
) -> list[int]:
    """Split a pack's shipping cost across items, proportional to revenue.

    Research: ML orders can carry multiple items in one PACK with a
    SINGLE shipment. The shipping cost belongs to the pack, not to any
    individual item — but the checkpoint judges per item.

    This allocation is proportional to each item's revenue (the fairest
    split: an expensive item carries more of the freight than a cheap
    one). The shares ALWAYS sum exactly to the total — no cent is lost
    to rounding: the last item absorbs the remainder.
    """
    if not item_revenues:
        return []
    total_revenue = sum(item_revenues)
    if total_revenue <= 0:
        # Degenerate: equal split (all items free? split evenly).
        share = total_shipping_cents // len(item_revenues)
        shares = [share] * len(item_revenues)
        shares[-1] += total_shipping_cents - sum(shares)
        return shares

    shares = []
    remaining = total_shipping_cents
    for i, revenue in enumerate(item_revenues):
        if i == len(item_revenues) - 1:
            shares.append(remaining)
        else:
            share = int(
                (Decimal(total_shipping_cents) * Decimal(revenue)
                 / Decimal(total_revenue)).quantize(
                    Decimal("1"), rounding=ROUND_HALF_UP
                )
            )
            shares.append(share)
            remaining -= share
    return shares


# ---------------------------------------------------------------------------
# PRICING STRATEGY — below vs above the free-shipping threshold
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class PricingScenario:
    """One pricing strategy with its economics, for comparison."""

    name: str
    minimum_price_cents: int
    net_shipping_cents: int
    """What the seller absorbs at this price."""
    buyer_sees_free_shipping: bool
    viable: bool = True
    """False when the minimum price for this strategy lands ABOVE the
    threshold — the strategy contradicts itself."""


def compare_pricing_strategies(
    unit_cost_cents: int,
    commission_rate: Decimal,
    free_shipping_threshold_cents: int,
    full_shipping_cost_cents: int,
    floors: "MarginFloors",
    quantity: int = 1,
) -> list[PricingScenario]:
    """Compare: price below the threshold (buyer pays shipping) vs
    above it (mandatory free shipping — the seller absorbs).

    The research: below the threshold the buyer sees a shipping cost at
    checkout; above it, free shipping is OBLIGATORY and the seller
    pays. Two different economics; the core computes both minimum
    prices and flags which strategy is self-consistent.

    Returns both scenarios; the CALLER decides (conversion strategy,
    competitor pricing, business preference — not the core's business).
    """
    # Scenario A: below the threshold — the buyer pays shipping.
    below_min = minimum_viable_price(PricingInputs(
        unit_cost_cents=unit_cost_cents,
        quantity=quantity,
        commission_rate=commission_rate,
        net_shipping_cents=0,  # buyer pays: seller absorbs nothing
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.marketplace_percent,
    ))
    below_viable = below_min < free_shipping_threshold_cents
    # If the minimum price for "below" is >= TH, the strategy
    # contradicts itself: at that price you are ABOVE the threshold.

    # Scenario B: above the threshold — the seller absorbs shipping.
    above_min = minimum_viable_price(PricingInputs(
        unit_cost_cents=unit_cost_cents,
        quantity=quantity,
        commission_rate=commission_rate,
        net_shipping_cents=full_shipping_cost_cents,  # seller absorbs
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.marketplace_percent,
    ))

    return [
        PricingScenario(
            name="below_threshold",
            minimum_price_cents=below_min,
            net_shipping_cents=0,
            buyer_sees_free_shipping=False,
            viable=below_viable,
        ),
        PricingScenario(
            name="above_threshold",
            minimum_price_cents=above_min,
            net_shipping_cents=full_shipping_cost_cents,
            buyer_sees_free_shipping=True,
            viable=above_min >= free_shipping_threshold_cents,
        ),
    ]
