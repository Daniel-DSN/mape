"""Multi-country router tests — the global atravessador engine."""

from decimal import Decimal as D

from mape.market.order_router import (
    DeliveryContext,
    MultiCountryRouter,
    SupplierCandidate,
)
from mape.market.supplier_health import SupplierHealth


def make_supplier(pid, cost, ship=4.5, comm=4.2, desc=4.7, orders=10000, dead=False):
    h = SupplierHealth(
        shipping_speed=ship, communication=comm, as_described=desc,
        orders_count=0 if dead else orders,
    )
    return SupplierCandidate(
        product_id=pid, cost_cents=cost, shipping_days=7, health=h,
    )


class TestRouting:
    def test_routes_to_cheapest_alive(self):
        """3 suppliers → cheapest living wins."""
        delivery = DeliveryContext(country_code="BR")
        candidates = [
            make_supplier("A", 2000, orders=50000),
            make_supplier("B", 1500, orders=10000),
            make_supplier("C", 3000, orders=5000),
        ]
        decision = MultiCountryRouter.route(delivery, candidates)
        assert decision.selected.product_id == "B"
        assert decision.savings_cents == 1500  # vs C at 3000

    def test_dead_supplier_never_selected(self):
        """R$ 500 dead supplier loses to R$ 2000 alive."""
        delivery = DeliveryContext(country_code="VN")
        candidates = [
            make_supplier("DEAD", 500, dead=True),
            make_supplier("ALIVE", 2000, orders=10000),
        ]
        decision = MultiCountryRouter.route(delivery, candidates)
        assert decision.selected.product_id == "ALIVE"
        assert decision.rejected[0].product_id == "DEAD"

    def test_trust_breaks_tie_within_10_percent(self):
        """Two suppliers within 10% of each other → higher trust wins."""
        delivery = DeliveryContext(country_code="US")
        cheap_low_trust = make_supplier("CHEAP", 1000, orders=100)  # low orders
        slightly_more_high_trust = make_supplier("TRUST", 1050, orders=50000)
        candidates = [cheap_low_trust, slightly_more_high_trust]
        decision = MultiCountryRouter.route(delivery, candidates)
        # 1050 is within 10% of 1000 → trust decides
        assert decision.selected.product_id == "TRUST"

    def test_all_dead_returns_cheapest_with_warning(self):
        delivery = DeliveryContext(country_code="MA")
        candidates = [
            make_supplier("A", 1000, dead=True),
            make_supplier("B", 2000, dead=True),
        ]
        decision = MultiCountryRouter.route(delivery, candidates)
        # Everyone dead: NO selection — a dead supplier never ships.
        # All candidates land in rejected for the caller's diagnosis.
        assert decision.selected is None
        assert decision.routed is False
        assert len(decision.rejected) == 2

    def test_empty_candidates(self):
        delivery = DeliveryContext(country_code="XX")
        decision = MultiCountryRouter.route(delivery, [])
        assert decision.selected is None
        assert decision.routed is False


class TestPricingOptimizer:
    def test_competitive_pricing(self):
        """Price is 10% below retail but at least 2x supplier cost."""
        retail = {"BR": 5000, "US": 8000, "VN": 3000}
        costs = {"BR": 2000, "US": 2200, "VN": 1500}
        listing = MultiCountryRouter.optimize_pricing(retail, costs)

        # BR: retail 5000 → competitive 4500, profitable 4000 → 4500
        assert listing.country_pricing["BR"].suggested_price_cents == 4500
        # US: retail 8000 → competitive 7200, profitable 4400 → 7200
        assert listing.country_pricing["US"].suggested_price_cents == 7200
        # VN: retail 3000 → competitive 2700, profitable 3000 → 3000
        assert listing.country_pricing["VN"].suggested_price_cents == 3000

    def test_margin_after_commission(self):
        """Margin = suggested − cost − 8% commission."""
        retail = {"BR": 5000}
        costs = {"BR": 2000}
        listing = MultiCountryRouter.optimize_pricing(retail, costs)
        cp = listing.country_pricing["BR"]
        assert cp.margin_cents == 4500 - 2000 - 360

    def test_viable_countries(self):
        """Countries where margin > 15% of price are viable."""
        retail = {"BR": 5000, "VN": 1600, "DE": 3000}
        costs = {"BR": 2000, "VN": 1500, "DE": 2500}
        listing = MultiCountryRouter.optimize_pricing(retail, costs)

        # BR: margin = 4500-2000-360 = 2140 → viable (47.6% of 4500)
        assert "BR" in listing.viable_countries

        # VN: suggested = max(1600*0.9, 1500*2) = 3000 → margin = 3000-1500-240 = 1260 → viable
        assert "VN" in listing.viable_countries

        # DE: suggested = max(3000*0.9, 2500*2) = 5000 → margin = 5000-2500-400 = 2100 → viable
        assert "DE" in listing.viable_countries

    def test_best_margin_country(self):
        """Which country gives the best margin?"""
        retail = {"BR": 5000, "US": 8000}
        costs = {"BR": 2000, "US": 2200}
        listing = MultiCountryRouter.optimize_pricing(retail, costs)
        # US has higher margin (7200-2200-576=4424) vs BR (4500-2000-360=2140)
        assert listing.best_margin_country == "US"

    def test_missing_cost_excluded(self):
        """If no supplier delivers to a country, it's not in the listing."""
        retail = {"BR": 5000, "XX": 10000}
        costs = {"BR": 2000}  # nobody delivers to XX
        listing = MultiCountryRouter.optimize_pricing(retail, costs)
        assert "XX" not in listing.country_pricing


class TestGlobalListing:
    def test_base_cost_is_global_minimum(self):
        retail = {"BR": 5000, "VN": 3000}
        costs = {"BR": 2000, "VN": 1500}
        listing = MultiCountryRouter.optimize_pricing(retail, costs)
        assert listing.base_cost_cents == 1500  # VN is cheaper


class TestEndToEnd:
    """The full circle: optimize pricing → order comes in → route to supplier."""

    def test_customer_in_vietnam_gets_cheapest_supplier(self):
        # 1. Set up the global listing
        retail = {"VN": 3000, "BR": 5000, "US": 8000}
        costs = {"VN": 1500, "BR": 2000, "US": 2200}
        listing = MultiCountryRouter.optimize_pricing(retail, costs)

        # 2. Customer in Vietnam buys at the Vietnamese price
        vn_price = listing.country_pricing["VN"].suggested_price_cents

        # 3. System finds suppliers who can deliver to Vietnam
        candidates = [
            make_supplier("SUP-A", 1500, orders=50000),
            make_supplier("SUP-B", 1800, orders=20000),
            make_supplier("SUP-C", 1200, dead=True),  # dead, skip
        ]
        delivery = DeliveryContext(country_code="VN")
        decision = MultiCountryRouter.route(delivery, candidates)

        # 4. The cheapest LIVING supplier is selected
        assert decision.selected.product_id == "SUP-A"
        assert decision.selected.cost_cents == 1500

        # 5. The margin is correct
        commission = int(D(vn_price) * D("0.08"))
        margin = vn_price - decision.selected.cost_cents - commission
        assert margin == listing.country_pricing["VN"].margin_cents

    def test_customer_in_brazil_gets_brazil_supplier(self):
        """When a customer from BR buys, the system queries suppliers
        who can deliver to BR. The candidates' costs are FOR BR delivery."""
        # Candidates already queried FOR BR delivery:
        # SUP-BR delivers to BR at R$ 18, SUP-VN delivers to BR at R$ 22
        # (SUP-VN might be cheaper for VN, but for BR it's more expensive)
        candidates = [
            make_supplier("SUP-VN", 2200, orders=30000),  # cost FOR BR delivery
            make_supplier("SUP-BR", 1800, orders=20000),  # cost FOR BR delivery
        ]
        delivery = DeliveryContext(country_code="BR")
        decision = MultiCountryRouter.route(delivery, candidates)
        # The router picks the cheapest for THIS destination
        assert decision.selected.product_id == "SUP-BR"
        assert decision.selected.cost_cents == 1800
