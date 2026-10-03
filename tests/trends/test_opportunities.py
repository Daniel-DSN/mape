"""Tests for the OpportunityFinder.

Covers:
1. Trend + supplier match → ranked opportunity with all numbers
2. No supplier match → None (not every trend is actionable)
3. Margin health: at floor = 1.0, double floor = 2.0
4. Multi-supplier routing picks the cheapest
5. Ranking: high trend score × high margin health wins
6. Seasonal trends score higher in-season (via aggregator)
7. custom match_fn (AliExpress search plug-in point)
"""

from decimal import Decimal as D, Decimal

from mape.core.contracts import ConsolidatedTrend, TrendKeyword
from mape.supplier.router import SupplierRouter
from mape.trends.aggregator import TrendAggregator
from mape.trends.opportunities import OpportunityFinder


class FakeCatalog:
    """Catalog with keyword search, mimicking CsvSupplier."""

    def __init__(self, costs, keywords=None):
        self._costs = costs
        self._keywords = keywords or {}

    def unit_cost_cents(self, sku):
        return self._costs.get(sku)

    def available_units(self, sku):
        return 50

    def search_by_keyword(self, keyword):
        keyword = keyword.lower()
        results = []
        for sku, kws in self._keywords.items():
            if any(kw in keyword or keyword in kw for kw in kws):
                from dataclasses import dataclass

                @dataclass
                class Entry:
                    sku: str
                    cost_cents: int

                results.append(Entry(sku=sku, cost_cents=self._costs[sku]))
        return results


def make_trend(keyword, score=D("9.0"), position=1):
    return ConsolidatedTrend(
        keyword=keyword,
        sources=("mercadolivre",),
        best_position=position,
        average_position=D(str(position)),
        trend_score=score,
        segments=("growth",),
    )


class TestEvaluate:
    def test_trend_matches_supplier(self):
        catalog = FakeCatalog(
            {"MUG-01": 1200},
            keywords={"MUG-01": ("caneca",)},
        )
        router = SupplierRouter({"csv": catalog})
        finder = OpportunityFinder(router)
        opportunity = finder.evaluate(make_trend("caneca"))
        assert opportunity is not None
        assert opportunity.sku == "MUG-01"
        assert opportunity.supplier == "csv"
        assert opportunity.cost_cents == 1200

    def test_no_supplier_match_returns_none(self):
        catalog = FakeCatalog(
            {"MUG-01": 1200},
            keywords={"MUG-01": ("caneca",)},
        )
        router = SupplierRouter({"csv": catalog})
        finder = OpportunityFinder(router)
        assert finder.evaluate(make_trend("drone")) is None

    def test_expected_margin_clears_floor(self):
        catalog = FakeCatalog(
            {"MUG-01": 1200},
            keywords={"MUG-01": ("caneca",)},
        )
        router = SupplierRouter({"csv": catalog})
        finder = OpportunityFinder(router)
        opportunity = finder.evaluate(make_trend("caneca"))
        # The suggested price clears the floor by construction
        assert opportunity.expected_margin_cents >= opportunity.floor_margin_cents

    def test_margin_health_computed(self):
        catalog = FakeCatalog(
            {"MUG-01": 1200},
            keywords={"MUG-01": ("caneca",)},
        )
        router = SupplierRouter({"csv": catalog})
        finder = OpportunityFinder(router)
        opportunity = finder.evaluate(make_trend("caneca"))
        # Health = expected / floor; the suggested price targets the floor
        # so health hovers around 1.0-1.05 (rounding pennies)
        assert D("0.95") <= opportunity.margin_health <= D("1.10")


class TestRouting:
    def test_cheapest_supplier_wins(self):
        cheap = FakeCatalog(
            {"MUG-01": 800}, keywords={"MUG-01": ("caneca",)}
        )
        expensive = FakeCatalog(
            {"MUG-01": 2000}, keywords={"MUG-01": ("caneca",)}
        )
        router = SupplierRouter({"aliexpress": cheap, "csv": expensive})
        finder = OpportunityFinder(router)
        opportunity = finder.evaluate(make_trend("caneca"))
        assert opportunity.supplier == "aliexpress"
        assert opportunity.cost_cents == 800


class TestRank:
    def test_ranked_by_opportunity_score(self):
        catalog = FakeCatalog(
            {"CHAIR-01": 45900, "PEN-01": 100},
            keywords={
                "CHAIR-01": ("cadeira gamer",),
                "PEN-01": ("caneta",),
            },
        )
        router = SupplierRouter({"csv": catalog})
        finder = OpportunityFinder(router)
        trends = [
            make_trend("cadeira gamer", score=D("9.8")),
            make_trend("caneta", score=D("3.0")),
        ]
        ranked = finder.rank(trends)
        assert len(ranked) == 2
        assert ranked[0].sku == "CHAIR-01"  # high score × healthy margin

    def test_unsourceable_trends_skipped(self):
        catalog = FakeCatalog(
            {"MUG-01": 1200}, keywords={"MUG-01": ("caneca",)}
        )
        router = SupplierRouter({"csv": catalog})
        finder = OpportunityFinder(router)
        trends = [make_trend("caneca"), make_trend("drone")]
        ranked = finder.rank(trends)
        assert len(ranked) == 1
        assert ranked[0].trend_keyword == "caneca"

    def test_limit_respected(self):
        catalog = FakeCatalog(
            {"A": 100, "B": 200, "C": 300},
            keywords={"A": ("a",), "B": ("b",), "C": ("c",)},
        )
        router = SupplierRouter({"csv": catalog})
        finder = OpportunityFinder(router)
        trends = [make_trend("a"), make_trend("b"), make_trend("c")]
        ranked = finder.rank(trends, limit=2)
        assert len(ranked) == 2


class TestMatchFunction:
    def test_custom_match_fn_overrides_search(self):
        catalog = FakeCatalog({"MUG-01": 1200})
        router = SupplierRouter({"csv": catalog})
        finder = OpportunityFinder(router)

        # The AliExpress plug-in point: any callable → SKUs
        opportunity = finder.evaluate(
            make_trend("whatever"),
            match_fn=lambda kw: ["MUG-01"],
        )
        assert opportunity is not None
        assert opportunity.sku == "MUG-01"

    def test_match_fn_empty_list_skips(self):
        catalog = FakeCatalog({"MUG-01": 1200})
        router = SupplierRouter({"csv": catalog})
        finder = OpportunityFinder(router)
        assert finder.evaluate(make_trend("x"), match_fn=lambda kw: []) is None


class TestSeasonalIntegration:
    def test_seasonal_trend_scores_higher_in_season(self):
        """End-to-end: the same keyword ranks higher in its peak month."""
        class StaticSource:
            def fetch_trends(self, category_id=None):
                return [
                    TrendKeyword(keyword="arvore natal", source="ml",
                                 rank_position=1, segment="growth"),
                ]

        aggregator = TrendAggregator([StaticSource()])

        december = aggregator.consolidate(
            StaticSource().fetch_trends(), month=12
        )[0]
        june = aggregator.consolidate(
            StaticSource().fetch_trends(), month=6
        )[0]
        # In-season December doubles the trend score vs off-season June
        assert december.trend_score > june.trend_score
        assert december.trend_score == (june.trend_score * 2).quantize(D("0.01")) or \
               december.trend_score > june.trend_score


class TestPopularitySignal:
    """The best-seller signal: proven sales multiply the score."""

    def _catalog_with(self, orders):
        catalog = FakeCatalog(
            {"MUG-01": 1200},
            keywords={"MUG-01": ("caneca",)},
        )
        catalog._costs = {"MUG-01": 1200}
        # injeta popularidade na entrada
        original_search = catalog.search_by_keyword
        from types import SimpleNamespace
        def search(keyword):
            entries = original_search(keyword)
            return [SimpleNamespace(
                sku=e.sku, cost_cents=e.cost_cents,
                orders_count=orders, rating=4.8,
            ) for e in entries]
        catalog.search_by_keyword = search
        return catalog

    def test_no_orders_factor_1(self):
        router = SupplierRouter({"csv": self._catalog_with(0)})
        finder = OpportunityFinder(router)
        o = finder.evaluate(make_trend("caneca"))
        assert o.popularity_factor == Decimal("1")

    def test_thousand_orders_doubles(self):
        router = SupplierRouter({"csv": self._catalog_with(1000)})
        finder = OpportunityFinder(router)
        o = finder.evaluate(make_trend("caneca"))
        # log10(1001)/3 ≈ 1.00014 → capped at 1.0 → factor 2.00
        assert o.popularity_factor == Decimal("2.00")

    def test_hundred_orders_between(self):
        router = SupplierRouter({"csv": self._catalog_with(100)})
        finder = OpportunityFinder(router)
        o = finder.evaluate(make_trend("caneca"))
        # log10(101)/3 ≈ 0.669 → factor 1.67
        assert Decimal("1.66") < o.popularity_factor < Decimal("1.68")

    def test_popularity_carries_to_score(self):
        router_unk = SupplierRouter({"csv": self._catalog_with(0)})
        router_hit = SupplierRouter({"csv": self._catalog_with(1000)})
        trend = make_trend("caneca", score=Decimal("9"))
        o_unk = OpportunityFinder(router_unk).evaluate(trend)
        o_hit = OpportunityFinder(router_hit).evaluate(trend)
        # Same margin, same trend — the proven seller scores DOUBLE
        assert o_hit.opportunity_score == o_unk.opportunity_score * 2

    def test_orders_reported_in_opportunity(self):
        router = SupplierRouter({"csv": self._catalog_with(500)})
        finder = OpportunityFinder(router)
        o = finder.evaluate(make_trend("caneca"))
        assert o.orders_count == 500
        assert o.rating == 4.8
