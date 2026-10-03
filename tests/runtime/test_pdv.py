"""Tests for the PDV cart.

Covers:
1. Adding items with automatic supplier cost lookup
2. Suggested pricing (counter floor 10% respected)
3. Percent and fixed discounts, combined
4. Proportional discount allocation (zero cent drift)
5. Checkpoint integration (cost_known law passes now)
6. Blocked sales (item below floor → blocked)
7. Validation: empty cart, bad quantities, bad prices, unknown SKU
"""

import pytest

from mape.core.checkpoint import Verdict
from mape.runtime.pdv import PdvCart
from mape.supplier.router import SupplierRouter


class FakeCatalog:
    def __init__(self, costs):
        self._costs = costs

    def unit_cost_cents(self, sku):
        return self._costs.get(sku)

    def available_units(self, sku):
        return 50


def make_cart(costs=None):
    costs = costs or {"MUG-01": 1200, "CHAIR-01": 45900, "PEN-01": 100}
    router = SupplierRouter({"csv": FakeCatalog(costs)})
    return PdvCart(router)


class TestAddItems:
    def test_cost_looked_up_automatically(self):
        cart = make_cart()
        item = cart.add("MUG-01", quantity=2, unit_price_cents=2000)
        assert item.unit_cost_cents == 1200  # from the supplier, not hardcoded

    def test_suggested_price_respects_counter_floor(self):
        cart = make_cart()
        item = cart.add("MUG-01")  # no explicit price → suggested
        # 10% floor on cost 1200 → price at least 1334 (rounding up)
        assert item.unit_price_cents >= 1333

    def test_unknown_sku_rejected(self):
        cart = make_cart()
        with pytest.raises(LookupError):
            cart.add("NOPE-99")

    def test_zero_quantity_rejected(self):
        cart = make_cart()
        with pytest.raises(ValueError):
            cart.add("MUG-01", quantity=0)

    def test_negative_price_rejected(self):
        cart = make_cart()
        with pytest.raises(ValueError):
            cart.add("MUG-01", unit_price_cents=-100)


class TestCloseTotals:
    def test_simple_totals_no_discount(self):
        cart = make_cart()
        cart.add("MUG-01", quantity=2, unit_price_cents=2000)
        totals = cart.close()
        assert totals.gross_cents == 4000
        assert totals.discount_cents == 0
        assert totals.net_revenue_cents == 4000
        assert totals.total_cost_cents == 2400
        assert totals.total_margin_cents == 1600

    def test_checkpoint_passes_with_real_cost(self):
        # The original bug: PDV had cost 0 → cost_known law failed.
        # Now cost comes from the supplier → PROCEED.
        cart = make_cart()
        cart.add("MUG-01", quantity=1, unit_price_cents=2000)
        totals = cart.close()
        assert totals.blocked is False
        assert all(v == Verdict.PROCEED for v in totals.verdicts.values())

    def test_below_floor_blocks_sale(self):
        cart = make_cart()
        # cost 1200, price 1210 → margin 10 < R$2.00 absolute floor
        cart.add("MUG-01", unit_price_cents=1210)
        totals = cart.close()
        assert totals.blocked is True
        assert totals.verdicts["MUG-01"] != Verdict.PROCEED
        assert any("margin_floor" in v for v in totals.violations)

    def test_multi_item_margins_sum(self):
        cart = make_cart()
        cart.add("MUG-01", quantity=1, unit_price_cents=2000)
        cart.add("PEN-01", quantity=3, unit_price_cents=500)
        totals = cart.close()
        # 2000 - 1200 + 3×(500-100) = 800 + 1200 = 2000
        assert totals.total_margin_cents == 2000
        assert totals.total_cost_cents == 1200 + 300

    def test_empty_cart_rejected_on_pay(self):
        from mape.runtime.pdv import PaymentMethod
        cart = make_cart()
        # Preview tolerates an empty cart (REPL shows zero)...
        totals = cart.close()
        assert totals.gross_cents == 0
        # ...but paying nothing is not a sale.
        with pytest.raises(ValueError):
            cart.pay(PaymentMethod.DINHEIRO)


class TestDiscounts:
    def test_percent_discount(self):
        cart = make_cart()
        cart.add("MUG-01", quantity=1, unit_price_cents=2000)
        cart.apply_percent_discount(10)
        totals = cart.close()
        assert totals.discount_cents == 200
        assert totals.net_revenue_cents == 1800

    def test_fixed_discount(self):
        cart = make_cart()
        cart.add("MUG-01", quantity=1, unit_price_cents=2000)
        cart.apply_fixed_discount(300)
        totals = cart.close()
        assert totals.discount_cents == 300
        assert totals.net_revenue_cents == 1700

    def test_combined_discounts(self):
        cart = make_cart()
        cart.add("MUG-01", quantity=1, unit_price_cents=2000)
        cart.apply_percent_discount(10)   # 200
        cart.apply_fixed_discount(100)    # +100 = 300
        totals = cart.close()
        assert totals.discount_cents == 300

    def test_discount_never_negative_total(self):
        cart = make_cart()
        cart.add("MUG-01", quantity=1, unit_price_cents=2000)
        cart.apply_fixed_discount(99999999)  # absurd discount
        totals = cart.close()
        assert totals.net_revenue_cents == 0  # clamped, not negative

    def test_discount_over_100_rejected(self):
        cart = make_cart()
        with pytest.raises(ValueError):
            cart.apply_percent_discount(150)

    def test_negative_discount_rejected(self):
        cart = make_cart()
        with pytest.raises(ValueError):
            cart.apply_fixed_discount(-100)


class TestDiscountAllocation:
    def test_proportional_allocation_no_drift(self):
        cart = make_cart()
        # gross 10000: mug 2000 (20%), chair 8000 (80%)
        cart.add("MUG-01", unit_price_cents=2000)
        cart.add("CHAIR-01", unit_price_cents=8000)
        cart.apply_percent_discount(33)  # 3300 total
        totals = cart.close()
        # No drift: discount splits proportionally
        assert totals.gross_cents == 10000
        assert totals.discount_cents == 3300
        # Margin after discount still consistent: net - cost
        assert totals.total_margin_cents == (
            totals.net_revenue_cents - totals.total_cost_cents
        )

    def test_uneven_split_no_lost_cents(self):
        cart = make_cart()
        # Three items of 1000 each, discount 100 → 33.33 each; sum must be 100
        for _ in range(3):
            cart.add("PEN-01", unit_price_cents=1000)
        cart.apply_fixed_discount(100)
        totals = cart.close()
        assert totals.discount_cents == 100
        # The sum of margins + costs + discount must equal gross — zero drift
        assert (
            totals.total_margin_cents
            + totals.total_cost_cents
            + totals.discount_cents
            == totals.gross_cents
        )

    def test_zero_discount_allocation(self):
        cart = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        totals = cart.close()
        assert totals.discount_cents == 0
