"""Supplier health tests — alive vs dead, the dimension that matters."""

from mape.market.supplier_health import (
    SupplierHealth,
    SupplierStatus,
)


class TestStatusVerdict:
    def test_alive_supplier(self):
        h = SupplierHealth(
            shipping_speed=4.5, communication=4.2, as_described=4.7,
            evaluate_rate=97.0, orders_count=10000,
        )
        assert h.status == SupplierStatus.ALIVE
        assert h.is_buyable is True

    def test_dead_no_orders(self):
        h = SupplierHealth(
            shipping_speed=4.5, communication=4.2, as_described=4.7,
            orders_count=0,
        )
        assert h.status == SupplierStatus.DEAD
        assert h.is_buyable is False

    def test_dead_low_rating(self):
        h = SupplierHealth(
            shipping_speed=1.5, communication=4.0, as_described=4.0,
            orders_count=5000,
        )
        assert h.status == SupplierStatus.DEAD
        assert h.is_buyable is False

    def test_warning_borderline(self):
        h = SupplierHealth(
            shipping_speed=2.5, communication=3.5, as_described=4.0,
            orders_count=1000,
        )
        assert h.status == SupplierStatus.WARNING
        assert h.is_buyable is True  # warning is buyable with caution

    def test_zero_ratings_dead(self):
        h = SupplierHealth(orders_count=5000)
        # All ratings are 0 → dead
        assert h.status == SupplierStatus.DEAD


class TestHealthScore:
    def test_alive_high_score(self):
        h = SupplierHealth(
            shipping_speed=4.8, communication=4.5, as_described=4.7,
            evaluate_rate=98.0, orders_count=50000,
        )
        assert h.health_score > 6.0

    def test_dead_low_score(self):
        h = SupplierHealth(orders_count=0)
        assert h.health_score < 2.0

    def test_moderate_supplier(self):
        h = SupplierHealth(
            shipping_speed=3.5, communication=3.0, as_described=3.5,
            evaluate_rate=90.0, orders_count=1000,
        )
        assert 3.0 < h.health_score < 7.0


class TestFromSearchResult:
    def test_parse_orders(self):
        p = {"orders": "3,000+", "score": "4.5", "evaluateRate": "97.1%"}
        h = SupplierHealth.from_search_result(p)
        assert h.orders_count == 3000
        assert h.shipping_speed == 4.5
        assert h.evaluate_rate == 97.1

    def test_parse_garbage(self):
        p = {"orders": "N/A", "score": None, "evaluateRate": "unknown"}
        h = SupplierHealth.from_search_result(p)
        assert h.orders_count == 0
        assert h.shipping_speed == 0


class TestTrustScoreWithHealth:
    """Trust score must zero out DEAD suppliers — cheap and dead = loss."""

    def test_alive_supplier_keeps_trust(self):
        from mape.market.cheapest_source import SupplierOffer

        h = SupplierHealth(
            shipping_speed=4.5, communication=4.2, as_described=4.7,
            orders_count=10000,
        )
        offer = SupplierOffer(
            product_id="X", title="T", price_cents=1000,
            rating=4.5, orders_count=10000, health=h,
        )
        assert offer.trust_score > 0

    def test_dead_supplier_zero_trust(self):
        from mape.market.cheapest_source import SupplierOffer

        h = SupplierHealth(orders_count=0)  # dead
        offer = SupplierOffer(
            product_id="X", title="T", price_cents=100,
            rating=5.0, orders_count=0, health=h,
        )
        assert offer.trust_score == 0.0

    def test_warning_half_trust(self):
        from mape.market.cheapest_source import SupplierOffer

        h_alive = SupplierHealth(
            shipping_speed=4.0, communication=4.0, as_described=4.0,
            orders_count=10000,
        )
        h_warn = SupplierHealth(
            shipping_speed=2.5, communication=4.0, as_described=4.0,
            orders_count=10000,
        )
        offer_alive = SupplierOffer(
            product_id="A", title="T", price_cents=1000,
            rating=4.5, orders_count=10000, health=h_alive,
        )
        offer_warn = SupplierOffer(
            product_id="W", title="T", price_cents=1000,
            rating=4.5, orders_count=10000, health=h_warn,
        )
        assert offer_warn.trust_score < offer_alive.trust_score

    def test_dead_cheapest_never_recommended(self):
        """The whole point: R$ 5 dead supplier loses to R$ 15 alive."""
        from mape.market.cheapest_source import ProductCluster, SupplierOffer

        dead = SupplierOffer(
            product_id="DEAD", title="T", price_cents=500,
            rating=4.9, orders_count=0,
            health=SupplierHealth(orders_count=0),
        )
        alive = SupplierOffer(
            product_id="ALIVE", title="T", price_cents=1500,
            rating=4.5, orders_count=50000,
            health=SupplierHealth(
                shipping_speed=4.5, communication=4.2, as_described=4.7,
                orders_count=50000,
            ),
        )
        cluster = ProductCluster(offers=(dead, alive))
        best = cluster.best_offer
        assert best.product_id == "ALIVE"
        assert best.price_cents == 1500  # not the dead R$ 5.00
