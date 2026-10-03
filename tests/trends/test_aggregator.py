"""Trends aggregator tests — multi-source signal combination, zero network."""

from decimal import Decimal

from mape.core.contracts import TrendKeyword
from mape.trends import TrendAggregator


def _kw(keyword, source="mercadolivre", position=10, segment="growth"):
    return TrendKeyword(keyword=keyword, source=source, rank_position=position, segment=segment)


# -------------------------------------------------------------- scoring
def test_single_source_basic_score():
    """Position 1 in one source: score = 10 × 0.98 × 1.0 = 9.80."""
    trends = TrendAggregator([])  # no sources — we feed directly
    consolidated = trends.consolidate([_kw("chair gamer", position=1)])
    assert len(consolidated) == 1
    assert consolidated[0].trend_score == Decimal("9.80")
    assert consolidated[0].sources == ("mercadolivre",)
    assert consolidated[0].best_position == 1


def test_multi_source_boost():
    """Same keyword in 3 sources: the boost multiplies the score."""
    trends = TrendAggregator([])
    consolidated = trends.consolidate([
        _kw("chair gamer", source="mercadolivre", position=10),
        _kw("chair gamer", source="amazon", position=15),
        _kw("chair gamer", source="shopee", position=20),
    ])
    assert len(consolidated) == 1
    t = consolidated[0]
    assert len(t.sources) == 3
    assert t.best_position == 10
    # avg=15, score = 10 × (1-15/50) × (1+2×0.2) = 10 × 0.7 × 1.4 = 9.80
    assert t.trend_score == Decimal("9.80")


def test_weaker_signal_scores_lower():
    """Position 45 in one source: score = 10 × 0.1 × 1.0 = 1.00."""
    trends = TrendAggregator([])
    consolidated = trends.consolidate([_kw("obscure product", position=45)])
    assert consolidated[0].trend_score == Decimal("1.00")


def test_ranked_by_score():
    """Higher scores first; multi-source beats single-source."""
    trends = TrendAggregator([])
    consolidated = trends.consolidate([
        _kw("trend b", source="mercadolivre", position=40),  # weak
        _kw("trend a", source="mercadolivre", position=5),
        _kw("trend a", source="amazon", position=3),         # strong (multi)
        _kw("trend c", source="mercadolivre", position=10),  # medium
    ])
    assert consolidated[0].keyword == "trend a"  # multi-source wins
    assert consolidated[0].trend_score > consolidated[1].trend_score


def test_keywords_normalized_across_sources():
    """'Cadeira Gamer' (ML) == 'cadeira gamer' (Shopee): same trend."""
    trends = TrendAggregator([])
    consolidated = trends.consolidate([
        TrendKeyword(keyword="Cadeira Gamer", source="mercadolivre", rank_position=10),
        TrendKeyword(keyword="cadeira gamer", source="shopee", rank_position=12),
    ])
    assert len(consolidated) == 1  # merged, not duplicated
    assert consolidated[0].keyword == "cadeira gamer"  # normalized


def test_segments_combined():
    """Same keyword in 'growth' (ML) and 'most_wanted' (Amazon): both recorded."""
    trends = TrendAggregator([])
    consolidated = trends.consolidate([
        _kw("creatina", source="mercadolivre", position=5, segment="growth"),
        _kw("creatina", source="amazon", position=20, segment="most_wanted"),
    ])
    assert set(consolidated[0].segments) == {"growth", "most_wanted"}


def test_growth_filter():
    """growth_opportunities returns only 'growth' segment trends."""
    class FakeSource:
        def fetch_trends(self, category_id=None):
            return [
                _kw("explosive product", position=3, segment="growth"),
                _kw("steady product", position=35, segment="popular"),
            ]

    aggregator = TrendAggregator([FakeSource()])
    growth = aggregator.growth_opportunities()
    assert len(growth) == 1
    assert growth[0].keyword == "explosive product"


def test_top_n():
    class FakeSource:
        def fetch_trends(self, category_id=None):
            return [_kw(f"product {i}", position=i + 1) for i in range(20)]

    aggregator = TrendAggregator([FakeSource()])
    assert len(aggregator.top(5)) == 5
    assert aggregator.top(5)[0].keyword == "product 0"  # highest position


# ------------------------------------------------------ ML trend mapping
def test_ml_translator_maps_trends():
    """The ML translator maps positions to segments correctly."""
    import httpx
    from mape.gateway.http import GatewayClient
    from mape.translator import MercadoLivreTranslator
    from mape.gateway.oauth import TokenPair

    class FakeStore:
        def load_tokens(self):
            return TokenPair(access_token="t", refresh_token="r")
        def save_tokens(self, tokens): pass
        def clear_tokens(self): pass

    raw_trends = [
        {"keyword": f"trend {i}", "url": f"https://example.com/trend-{i}"}
        for i in range(50)
    ]

    def handler(request):
        return httpx.Response(200, json=raw_trends)

    store = FakeStore()
    client = GatewayClient(store, lambda rt: None, transport=httpx.MockTransport(handler))
    translator = MercadoLivreTranslator(client)
    trends = translator.fetch_trends()

    assert len(trends) == 50
    assert trends[0].segment == "growth"      # position 1
    assert trends[10].segment == "most_wanted" # position 11
    assert trends[30].segment == "popular"     # position 31
    assert all(t.source == "mercadolivre" for t in trends)
