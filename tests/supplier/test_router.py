"""Tests for supplier routing.

Covers:
1. Cheapest supplier wins
2. Tie-breaking: availability, then shipping time, then stable order
3. Missing SKUs (nobody has it → None)
4. Zero/negative cost quotes are rejected
5. Savings calculation vs the most expensive alternative
6. Multi-SKU routing
7. Shipping day estimates per supplier type
"""

import pytest

from mape.supplier.router import SupplierRouter


class FakeCatalog:
    """In-memory supplier catalog for testing."""

    def __init__(self, costs: dict[str, int], units: dict[str, int] | None = None):
        self._costs = costs
        self._units = units or {}

    def unit_cost_cents(self, sku: str):
        return self._costs.get(sku)

    def available_units(self, sku: str):
        return self._units.get(sku, 100)


class TestRouting:
    def test_cheapest_supplier_wins(self):
        catalogs = {
            "aliexpress": FakeCatalog({"MUG-01": 800}),
            "csv": FakeCatalog({"MUG-01": 1200}),
        }
        router = SupplierRouter(catalogs)
        decision = router.route("MUG-01")
        assert decision.chosen.supplier_name == "aliexpress"
        assert decision.chosen.unit_cost_cents == 800

    def test_routing_reports_savings(self):
        catalogs = {
            "aliexpress": FakeCatalog({"MUG-01": 800}),
            "csv": FakeCatalog({"MUG-01": 1500}),
        }
        decision = SupplierRouter(catalogs).route("MUG-01")
        assert decision.savings_cents == 700

    def test_missing_sku_returns_none(self):
        catalogs = {"csv": FakeCatalog({"MUG-01": 1200})}
        assert SupplierRouter(catalogs).route("NOPE-99") is None

    def test_zero_cost_quote_rejected(self):
        catalogs = {"broken": FakeCatalog({"MUG-01": 0})}
        assert SupplierRouter(catalogs).route("MUG-01") is None

    def test_negative_cost_quote_rejected(self):
        # A negative price is data corruption, never a bargain
        catalogs = {"broken": FakeCatalog({"MUG-01": -500})}
        assert SupplierRouter(catalogs).route("MUG-01") is None

    def test_alternatives_listed(self):
        catalogs = {
            "cheap": FakeCatalog({"X": 100}),
            "mid": FakeCatalog({"X": 200}),
            "expensive": FakeCatalog({"X": 300}),
        }
        decision = SupplierRouter(catalogs).route("X")
        assert len(decision.alternatives) == 2
        assert all(
            a.unit_cost_cents >= decision.chosen.unit_cost_cents
            for a in decision.alternatives
        )


class TestTieBreaking:
    def test_same_cost_more_units_wins(self):
        catalogs = {
            "few": FakeCatalog({"X": 1000}, units={"X": 5}),
            "many": FakeCatalog({"X": 1000}, units={"X": 50}),
        }
        decision = SupplierRouter(catalogs).route("X")
        assert decision.chosen.supplier_name == "many"

    def test_faster_shipping_wins_on_full_tie(self):
        # csv ships in 3 days, aliexpress in 20 — same cost, same units
        catalogs = {
            "aliexpress": FakeCatalog({"X": 1000}),
            "csv": FakeCatalog({"X": 1000}),
        }
        decision = SupplierRouter(catalogs).route("X")
        assert decision.chosen.supplier_name == "csv"

    def test_unknown_supplier_shipping_default(self):
        catalogs = {"mystery": FakeCatalog({"X": 100})}
        decision = SupplierRouter(catalogs).route("X")
        assert decision.chosen.shipping_days == 15


class TestRouteMany:
    def test_route_many_routes_each(self):
        catalogs = {
            "aliexpress": FakeCatalog({"A": 100, "B": 200}),
            "csv": FakeCatalog({"B": 150, "C": 300}),
        }
        decisions = SupplierRouter(catalogs).route_many(["A", "B", "C", "D"])
        assert set(decisions.keys()) == {"A", "B", "C"}
        assert decisions["B"].chosen.supplier_name == "csv"

    def test_route_many_empty_list(self):
        catalogs = {"csv": FakeCatalog({"A": 100})}
        assert SupplierRouter(catalogs).route_many([]) == {}


class TestValidation:
    def test_empty_catalogs_rejected(self):
        with pytest.raises(ValueError):
            SupplierRouter({})
