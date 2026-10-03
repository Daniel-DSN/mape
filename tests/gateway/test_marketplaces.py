"""Tests for the Amazon and Shopee stub adapters.

Covers:
1. Commission quoting matches each profile (rate + flat fee)
2. Shipping quotes respect free-shipping thresholds
3. Sandbox listing publication returns marketplace IDs
4. Trend stubs feed the aggregator (multi-source consolidation)
5. The profiles themselves: floors, thresholds, counter vs marketplace
"""

from decimal import Decimal as D

from mape.core.contracts import TrendKeyword
from mape.gateway.marketplaces import AmazonStub, ShopeeStub
from mape.translator.marketplace_profile import PROFILES


class TestCommission:
    def test_amazon_commission_15_percent(self):
        stub = AmazonStub()
        # R$ 100.00 × 15% = R$ 15.00
        assert stub.quote_commission(10000) == 1500

    def test_shopee_commission_14_percent_plus_flat(self):
        stub = ShopeeStub()
        # R$ 100.00 × 14% + R$ 4.00 flat = R$ 18.00
        assert stub.quote_commission(10000) == 1800

    def test_shopee_flat_fee_applied_at_low_prices(self):
        stub = ShopeeStub()
        # R$ 10.00 × 14% = 140 + 400 flat = 540
        assert stub.quote_commission(1000) == 540

    def test_profiles_carry_correct_rates(self):
        assert PROFILES["amazon"].commission_rate == D("0.15")
        assert PROFILES["shopee"].commission_rate == D("0.14")
        assert PROFILES["mercado_livre"].commission_rate == D("0.14")
        assert PROFILES["counter"].commission_rate == D("0")


class TestShipping:
    def test_amazon_free_shipping_threshold(self):
        stub = AmazonStub()
        # Above R$ 49: seller absorbs the heavier cost
        assert stub.quote_shipping(item_price_cents=4900) == 2490
        # Below: standard freight
        assert stub.quote_shipping(item_price_cents=4899) == 1990

    def test_shopee_low_threshold(self):
        stub = ShopeeStub()
        # Shopee's threshold is R$ 19.00
        assert stub.quote_shipping(item_price_cents=1900) == 2490
        assert stub.quote_shipping(item_price_cents=1899) == 1990

    def test_counter_profile_no_threshold(self):
        assert PROFILES["counter"].free_shipping_threshold_cents == 0


class TestListing:
    def test_amazon_publish_returns_id(self):
        result = AmazonStub().publish_listing({"sku": "CHAIR-01"})
        assert result["id"] == "AMAZON-SANDBOX-CHAIR-01"
        assert result["status"] == "active"

    def test_shopee_publish_returns_id(self):
        result = ShopeeStub().publish_listing({"sku": "MUG-01"})
        assert result["id"] == "SHOPEE-SANDBOX-MUG-01"
        assert result["marketplace"] == "Shopee"


class TestTrends:
    def test_amazon_trends_are_trendkeywords(self):
        trends = AmazonStub().fetch_trends()
        assert all(isinstance(t, TrendKeyword) for t in trends)
        assert all(t.source == "amazon" for t in trends)

    def test_shopee_trends_are_trendkeywords(self):
        trends = ShopeeStub().fetch_trends()
        assert all(isinstance(t, TrendKeyword) for t in trends)
        assert all(t.source == "shopee" for t in trends)

    def test_multi_source_aggregation_works(self):
        """The whole point: ML + Amazon + Shopee consolidate together."""
        from mape.trends.aggregator import TrendAggregator

        class StaticSource:
            def __init__(self, keywords):
                self._keywords = keywords

            def fetch_trends(self, category_id=None):
                return self._keywords

        ml = StaticSource([
            TrendKeyword(keyword="cadeira gamer", source="mercadolivre",
                         rank_position=5, segment="growth"),
        ])
        amazon = AmazonStub()
        shopee = ShopeeStub()

        aggregator = TrendAggregator([ml, amazon, shopee])
        top = aggregator.top(limit=10)
        # "cadeira gamer" appears in BOTH ML and Amazon → stronger signal
        gamer = next(t for t in top if t.keyword == "cadeira gamer")
        assert "mercadolivre" in gamer.sources
        assert "amazon" in gamer.sources
        # Multi-source boost: 7.7 base × 1.2 two-source boost = 9.24,
        # which BEATS the ML-only score at position 5 (base 9.0 × 1.0)
        assert gamer.trend_score == D("9.24")
        ml_only = TrendAggregator([ml]).top(limit=1)[0]
        assert gamer.trend_score > ml_only.trend_score


class TestProfilesIntegrity:
    def test_counter_has_lower_floor(self):
        assert PROFILES["counter"].margin_floor_percent == D("10")
        assert PROFILES["mercado_livre"].margin_floor_percent == D("15")

    def test_counter_is_flagged(self):
        assert PROFILES["counter"].is_counter is True
        assert PROFILES["shopee"].is_counter is False

    def test_marketplace_profile_is_frozen(self):
        import pytest
        with pytest.raises(Exception):
            PROFILES["amazon"].commission_rate = D("0")  # type: ignore[misc]
