"""AcquisitionCost — the real chain from supplier USD to landed BRL.

ds.order.create charges USD (doc FAQ 1640's law); the books speak BRL.
The composition converts with the LIVE rate, adds the conversion
spread, the bank transfer fee and the import charges — each layer
VISIBLE, never dissolved into a single "cost".
"""

from decimal import Decimal as D

import pytest

from mape.core.costs import AcquisitionCost


class TestComposition:
    def test_convert_at_the_live_rate(self):
        """US$ 10.00 at 5.42 → R$ 54.20."""
        cost = AcquisitionCost(
            product_supplier_cents=1000, supplier_currency="USD",
            fx_rate=D("5.42"), market_currency="BRL",
        )
        assert cost.product_in_market_cents() == 5420
        assert cost.landed_cents() == 5420

    def test_every_layer_counts_toward_landed(self):
        cost = AcquisitionCost(
            product_supplier_cents=1000, supplier_currency="USD",
            freight_cents=1500, import_charges_cents=700,
            transfer_fee_cents=1200,
            fx_rate=D("5.00"),
            fx_spread_percent=D("2"),
            market_currency="BRL",
        )
        # product: 10.00 × 5.00 × 1.02 = R$ 51.00
        assert cost.product_in_market_cents() == 5100
        # spread alone: R$ 1.00 — the VISIBLE layer
        assert cost.fx_fee_cents() == 100
        # 51.00 + 15.00 + 7.00 + 12.00 = 85.00
        assert cost.landed_cents() == 8500

    def test_zero_product_needs_no_rate(self):
        """The refusal is for INVENTING rates — a zero cost has
        nothing to convert (the freight-only composition)."""
        cost = AcquisitionCost(freight_cents=1500)
        assert cost.landed_cents() == 1500

    def test_breakdown_names_every_cent(self):
        cost = AcquisitionCost(
            product_supplier_cents=1000, supplier_currency="USD",
            freight_cents=100, fx_rate=D("5.00"),
        )
        d = cost.breakdown()
        assert d["product_supplier_cents"] == 1000
        assert d["product_in_market_cents"] == 5000
        assert d["fx_rate"] == "5.00"
        assert d["landed_cents"] == 5100
        assert d["market_currency"] == "BRL"


class TestHonesty:
    def test_supplier_cost_without_rate_refuses_to_exist(self):
        """No rate = no composition — an invented rate must never
        decide a real margin (FxService's law, inherited)."""
        with pytest.raises(ValueError, match="fx_rate"):
            AcquisitionCost(product_supplier_cents=1000)

    def test_negative_values_rejected_at_birth(self):
        with pytest.raises(ValueError, match="cannot be negative"):
            AcquisitionCost(product_supplier_cents=-1)

    def test_same_currency_composes_without_fx(self):
        """Supplier already in the books' currency: nothing to
        convert, spread/fee/landed still compose."""
        cost = AcquisitionCost(
            product_supplier_cents=2000, supplier_currency="BRL",
            market_currency="BRL", freight_cents=300,
        )
        assert cost.product_in_market_cents() == 2000
        assert cost.landed_cents() == 2300
