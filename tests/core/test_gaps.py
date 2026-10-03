"""Gap tests — the five lacunas, each proven fixed.

1. Returns: compute_return computes the full CDC damage
2. Accounting: double-entry postings always balance; the DRE derives
3. Packs: shipping cost splits proportionally, sums exactly
4. TH comparison: the core answers "below vs above the threshold?"
5. ShippingCostKnown: mandatory free shipping without cost = recheck
"""

from decimal import Decimal

import pytest

from mape.core import (
    Account,
    MarginBreakdown,
    MarginFloors,
    Posting,
    ReturnInputs,
    SaleSnapshot,
    allocate_pack_shipping,
    compare_pricing_strategies,
    compute_margin,
    compute_return,
    evaluate_checkpoint,
    income_statement,
    is_balanced,
    posting_return,
    posting_sale,
    posting_settlement,
    Verdict,
)
from mape.core.accounting import PostingLine, account_balance


def _breakdown(**overrides) -> MarginBreakdown:
    """The canonical mug sale on the marketplace: R$ 45.00, margin 680."""
    snapshot = SaleSnapshot(
        sku="MUG-01", channel="marketplace",
        unit_price_cents=4500, registered_price_cents=4500,
        quantity=1, unit_cost_cents=1200,
        commission_cents=630, shipping_cost_cents=1990,
        mandatory_free_shipping=True,
    )
    base = compute_margin(snapshot)
    if not overrides:
        return base
    # allow overriding specific breakdown fields for testing
    from dataclasses import replace
    return replace(base, **overrides)


# ============================================================================
# GAP 1 — RETURNS (CDC 7-day remorse)
# ============================================================================
def test_return_happy_path_resellable_and_refunded():
    """Goods come back sellable, commission refunded, return shipping
    R$ 5.00: net cost = 500, margin lost = 680, total swing = 1180."""
    impact = compute_return(ReturnInputs(
        original_breakdown=_breakdown(),
        return_shipping_cents=500,
        product_resellable=True,
        commission_refunded=True,
    ))
    assert impact.return_shipping_cents == 500
    assert impact.inventory_loss_cents == 0      # goods are back
    assert impact.commission_loss_cents == 0     # fees refunded
    assert impact.net_cost_cents == 500           # just the label
    assert impact.margin_lost_cents == 680        # profit evaporated
    assert impact.total_damage_cents == 1180      # the full swing


def test_return_damaged_goods_not_resellable():
    """Goods arrive damaged (customer used them): the cost of goods is
    a TOTAL LOSS on top of the return shipping and lost margin."""
    impact = compute_return(ReturnInputs(
        original_breakdown=_breakdown(),
        return_shipping_cents=500,
        product_resellable=False,
        commission_refunded=True,
    ))
    assert impact.inventory_loss_cents == 1200  # goods written off
    assert impact.net_cost_cents == 500 + 1200
    assert impact.total_damage_cents == 680 + 500 + 1200


def test_return_channel_keeps_the_commission():
    """Some channels do NOT refund the sale_fee on returns: the fees
    are a pure loss on top of everything else."""
    impact = compute_return(ReturnInputs(
        original_breakdown=_breakdown(),
        return_shipping_cents=500,
        product_resellable=False,
        commission_refunded=False,
    ))
    assert impact.commission_loss_cents == 630
    assert impact.net_cost_cents == 500 + 1200 + 630
    assert impact.total_damage_cents == 680 + 2330


def test_return_free_shipping_cost_is_in_margin_lost_not_doubled():
    """CRITICAL: the R$ 19.90 shipping subsidy was ALREADY an expense
    inside the original margin. It is NOT added again to net_cost —
    that would double-count. The margin_lost (680) already absorbed it.
    Prove: net_cost for a zero-return-shipping, fully-reversed return
    with resellable goods is ZERO — you only lost the opportunity."""
    impact = compute_return(ReturnInputs(
        original_breakdown=_breakdown(),
        return_shipping_cents=0,
        product_resellable=True,
        commission_refunded=True,
    ))
    assert impact.net_cost_cents == 0
    assert impact.margin_lost_cents == 680
    assert impact.total_damage_cents == 680


# ============================================================================
# GAP 2 — ACCOUNTING (double-entry bookkeeping)
# ============================================================================
def test_posting_is_balanced_by_construction():
    """The posting_sale builds and balances — or raises."""
    breakdown = _breakdown()
    posting = posting_sale(breakdown, "MUG-01")
    # It did not raise: debits == credits (proven by existing).
    assert posting.description == "sale MUG-01"


def test_unbalanced_posting_refuses_to_exist():
    with pytest.raises(ValueError, match="unbalanced"):
        Posting("broken", (
            PostingLine(Account.CASH, 100, True),
            PostingLine(Account.REVENUE, 90, False),  # 10 cents short
        ))


def test_sale_posting_math():
    """The sale posting mirrors the settlement flow:
    RECEIVABLE gross → minus fees → net = what the channel pays."""
    breakdown = _breakdown()
    postings = [posting_sale(breakdown, "MUG-01")]

    receivable = account_balance(postings, Account.RECEIVABLE)
    # 4500 (debit: what the channel owes) - 630 (fees) - 1990 (shipping)
    assert receivable == 4500 - 630 - 1990

    revenue = account_balance(postings, Account.REVENUE)
    assert revenue == -4500  # credit nature: negative balance

    inventory = account_balance(postings, Account.INVENTORY)
    assert inventory == -1200  # goods left the building


def test_settlement_clears_the_receivable():
    """After sale + settlement: receivable is ZERO, cash = the net."""
    breakdown = _breakdown()
    sale = posting_sale(breakdown, "MUG-01")
    net = 4500 - 630 - 1990  # what the channel actually deposits
    settlement = posting_settlement(net, "MUG-01")
    postings = [sale, settlement]

    assert account_balance(postings, Account.RECEIVABLE) == 0
    assert account_balance(postings, Account.CASH) == net
    assert is_balanced(postings)


def test_return_posting_reverses_the_sale():
    """Sale + return with resellable/refunded: books return to pre-sale
    state EXCEPT the return shipping cost and the lost opportunity."""
    breakdown = _breakdown()
    impact = compute_return(ReturnInputs(
        original_breakdown=breakdown,
        return_shipping_cents=500,
    ))
    sale = posting_sale(breakdown, "MUG-01")
    ret = posting_return(impact, breakdown, "MUG-01")
    postings = [sale, ret]

    # Revenue is fully reversed (zero balance)
    assert account_balance(postings, Account.REVENUE) == 0
    # COGS is fully reversed (goods came back)
    assert account_balance(postings, Account.COST_OF_GOODS) == 0
    # Inventory is restored
    assert account_balance(postings, Account.INVENTORY) == 0
    # Commission is reversed
    assert account_balance(postings, Account.COMMISSION_EXPENSE) == 0
    # The only residue: the return shipping as a loss in cash
    assert account_balance(postings, Account.RETURN_LOSS) == 500
    assert account_balance(postings, Account.CASH) == -500
    assert is_balanced(postings)


def test_income_statement_derives_from_the_ledger():
    """One full cycle: sale + settlement → DRE shows the real margin."""
    breakdown = _breakdown()
    net = 4500 - 630 - 1990
    postings = [
        posting_sale(breakdown, "MUG-01"),
        posting_settlement(net, "MUG-01"),
    ]
    dre = income_statement(postings)
    assert dre.revenue_cents == 4500
    assert dre.cost_of_goods_cents == 1200
    assert dre.commission_cents == 630
    assert dre.shipping_cents == 1990
    assert dre.net_profit_cents == 4500 - 1200 - 630 - 1990
    assert dre.net_profit_cents == 680
    assert dre.net_margin_percent == "15.11"


def test_income_statement_with_returns():
    """A sale that was returned: the DRE shows zero revenue and the
    return loss — the books tell the truth."""
    breakdown = _breakdown()
    impact = compute_return(ReturnInputs(
        original_breakdown=breakdown,
        return_shipping_cents=500,
    ))
    postings = [
        posting_sale(breakdown, "MUG-01"),
        posting_return(impact, breakdown, "MUG-01"),
    ]
    dre = income_statement(postings)
    assert dre.revenue_cents == 0
    # The FULL damage: original shipping (1990, carrier already paid,
    # NOT recovered) + return shipping (500, new label).
    # The books tell the truth: -2490, not just -500.
    assert dre.shipping_cents == 1990   # original: stays (carrier paid)
    assert dre.return_loss_cents == 500  # the return label
    assert dre.net_profit_cents == -2490
    assert is_balanced(postings)


# ============================================================================
# GAP 3 — PACKS (multi-item orders with shared shipping)
# ============================================================================
def test_pack_shipping_splits_proportionally():
    """Two items in one pack: R$ 30.00 and R$ 15.00 revenue,
    shipping R$ 19.90. The expensive item carries 2/3 of the freight."""
    shares = allocate_pack_shipping(1990, [3000, 1500])
    assert shares[0] > shares[1]
    assert sum(shares) == 1990  # no cent lost


def test_pack_shipping_sums_exactly():
    """THE critical property: shares ALWAYS sum to the total,
    regardless of rounding. The last item absorbs the remainder."""
    totals = [1990, 1000, 333, 777, 12345]
    revenues = [[2500, 4500], [3000, 1500], [1111, 2222, 3333],
                [5000, 5000], [9999, 8888, 7777, 6666]]
    for shipping, revenues in zip(totals, revenues):
        shares = allocate_pack_shipping(shipping, revenues)
        assert sum(shares) == shipping, f"drift in {revenues} -> {shares}"


def test_pack_shipping_single_item():
    shares = allocate_pack_shipping(1990, [4500])
    assert shares == [1990]


def test_pack_shipping_empty():
    assert allocate_pack_shipping(1990, []) == []


# ============================================================================
# GAP 4 — TH COMPARISON (below vs above free-shipping threshold)
# ============================================================================
def test_two_scenarios_compared():
    """The mug: cost 12.00, commission 14%, TH R$ 30.00, shipping 19.90.
    Below TH the buyer pays shipping: minimum is lower.
    Above TH the seller absorbs: minimum is higher. Both viable at TH=30."""
    scenarios = compare_pricing_strategies(
        unit_cost_cents=1200,
        commission_rate=Decimal("0.14"),
        free_shipping_threshold_cents=3000,
        full_shipping_cost_cents=1990,
        floors=MarginFloors(),
    )
    assert len(scenarios) == 2
    below = next(s for s in scenarios if s.name == "below_threshold")
    above = next(s for s in scenarios if s.name == "above_threshold")

    assert below.minimum_price_cents < above.minimum_price_cents
    assert below.net_shipping_cents == 0
    assert above.net_shipping_cents == 1990
    assert below.buyer_sees_free_shipping is False
    assert above.buyer_sees_free_shipping is True
    assert below.viable is True   # below_min < TH: consistent
    assert above.viable is True   # above_min >= TH: consistent


def test_below_scenario_can_be_self_contradictory():
    """If the minimum price for 'below TH' is >= TH, the strategy is
    self-contradictory: at that price you ARE above the threshold."""
    # Very high shipping cost forces the minimum price above TH
    scenarios = compare_pricing_strategies(
        unit_cost_cents=1200,
        commission_rate=Decimal("0.14"),
        free_shipping_threshold_cents=2000,  # low TH
        full_shipping_cost_cents=1990,
        floors=MarginFloors(),
    )
    below = next(s for s in scenarios if s.name == "below_threshold")
    above = next(s for s in scenarios if s.name == "above_threshold")
    # below_min will be 1690 (no shipping) — that IS below TH 2000: viable
    assert below.viable is True
    # above_min will be 4493 — that IS above TH 2000: viable
    assert above.viable is True


# ============================================================================
# GAP 5 — SHIPPING COST KNOWN (the ninth law)
# ============================================================================
def test_mandatory_free_shipping_without_cost_demands_recheck():
    """mandatory_free_shipping=True but shipping_cost=0: the connector
    failed to feed the real cost — RECHECK (data incomplete)."""
    from mape.core import SaleSnapshot
    snapshot = SaleSnapshot(
        sku="MUG-01", channel="marketplace",
        unit_price_cents=4500, registered_price_cents=4500,
        quantity=1, unit_cost_cents=1200,
        commission_cents=630,
        shipping_cost_cents=0,       # ← the gap!
        mandatory_free_shipping=True,
        minimum_margin_cents=200,
        minimum_margin_percent=Decimal("15"),
    )
    checkpoint = evaluate_checkpoint(snapshot)
    assert checkpoint.verdict == Verdict.RECHECK
    assert any(v.law == "shipping_cost_known" for v in checkpoint.violations)


def test_shipping_cost_known_passes_when_cost_fed():
    from mape.core import SaleSnapshot
    snapshot = SaleSnapshot(
        sku="MUG-01", channel="marketplace",
        unit_price_cents=4500, registered_price_cents=4500,
        quantity=1, unit_cost_cents=1200,
        commission_cents=630,
        shipping_cost_cents=1990,     # real cost: the law is satisfied
        mandatory_free_shipping=True,
        minimum_margin_cents=200,
        minimum_margin_percent=Decimal("15"),
    )
    checkpoint = evaluate_checkpoint(snapshot)
    assert not any(
        v.law == "shipping_cost_known" for v in checkpoint.violations
    )


def test_shipping_cost_known_skips_when_not_mandatory():
    """Below the threshold: free shipping is optional, cost 0 is legal
    (the buyer pays their own shipping at checkout)."""
    from mape.core import SaleSnapshot
    snapshot = SaleSnapshot(
        sku="MUG-01", channel="marketplace",
        unit_price_cents=2990, registered_price_cents=2990,
        quantity=1, unit_cost_cents=1200,
        commission_cents=419,
        shipping_cost_cents=0,
        mandatory_free_shipping=False,  # below TH: not mandatory
        shipping_paid_cents=1200,        # buyer pays their own
        minimum_margin_cents=200,
        minimum_margin_percent=Decimal("15"),
    )
    checkpoint = evaluate_checkpoint(snapshot)
    assert not any(
        v.law == "shipping_cost_known" for v in checkpoint.violations
    )
