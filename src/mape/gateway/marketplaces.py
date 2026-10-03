"""Marketplace adapters — Amazon and Shopee (stub implementations).

These stubs implement the core's Port protocols with SANDBOX data.
When the real APIs are contracted, replace the transport with a real
HTTP client — the Ports, translators, and orchestrator do not change.

What each stub provides today:
- quote_commission: the profile's rate + flat fee
- quote_shipping: profile-based estimate
- fetch_trends: static sandbox keywords (for aggregator testing)
- publish_listing: returns a sandbox listing ID

The marketplace profiles (commission, thresholds) come from
mape.translator.marketplace_profile.
"""

from __future__ import annotations

from decimal import Decimal

from ..core.contracts import TrendKeyword
from ..translator.marketplace_profile import PROFILES, MarketplaceProfile


class BaseMarketplaceStub:
    """Shared sandbox logic for all marketplace stubs."""

    profile_key: str = ""

    @property
    def profile(self) -> MarketplaceProfile:
        return PROFILES[self.profile_key]

    # -- CommissionQuotePort ----------------------------------------------

    def quote_commission(
        self,
        price_cents: int,
        category_id: str = "",
        listing_type_id: str = "",
        logistic_type: str = "",
    ) -> int:
        """Percentage commission + flat fee, from the profile."""
        percentage = int(
            (Decimal(price_cents) * self.profile.commission_rate).quantize(
                Decimal("1"), rounding="ROUND_HALF_UP"
            )
        )
        return percentage + self.profile.flat_fee_cents

    # -- ShippingQuotePort --------------------------------------------------

    def quote_shipping(
        self,
        dimensions: str = "",
        item_price_cents: int = 0,
        logistic_type: str = "",
        free_shipping: bool = False,
        origin_zip_code: str = "",
    ) -> int:
        """Sandbox estimate: free shipping above threshold, flat otherwise."""
        threshold = self.profile.free_shipping_threshold_cents
        if threshold and item_price_cents >= threshold:
            return 2490  # seller absorbs ~R$ 24.90 (sandbox estimate)
        return 1990      # standard freight ~R$ 19.90 (sandbox estimate)

    # -- ListingPublisherPort -------------------------------------------------

    def publish_listing(self, listing_data: dict) -> dict:
        """Sandbox publication: returns a fake marketplace ID."""
        return {
            "id": f"{self.profile_key.upper()}-SANDBOX-{listing_data.get('sku', 'X')}",
            "status": "active",
            "marketplace": self.profile.name,
        }

    # -- helpers ---------------------------------------------------------------

    @staticmethod
    def _trend(keyword: str, source: str, position: int, segment: str) -> TrendKeyword:
        return TrendKeyword(
            keyword=keyword, source=source,
            rank_position=position, segment=segment,
        )


class AmazonStub(BaseMarketplaceStub):
    """Amazon Brasil sandbox adapter.

    Real integration (future): SP-API (Seller Partner) — requires
    Professional seller account, LWA OAuth, and the Products/Fees
    APIs. The Ports here already match the data we will need.
    """

    profile_key = "amazon"

    def fetch_trends(self, category_id: str | None = None) -> list[TrendKeyword]:
        """Amazon's Best Sellers — sandbox keywords for now."""
        return [
            self._trend("echo dot", "amazon", 1, "growth"),
            self._trend("fire tv stick", "amazon", 2, "top"),
            self._trend("kindle", "amazon", 3, "top"),
            self._trend("robot aspirador", "amazon", 12, "growth"),
            self._trend("cadeira gamer", "amazon", 18, "standard"),
        ]


class ShopeeStub(BaseMarketplaceStub):
    """Shopee Brasil sandbox adapter.

    Real integration (future): Shopee OpenAPI — requires partner ID,
    key, and shop-level OAuth. Commission via the fee API.
    """

    profile_key = "shopee"

    def fetch_trends(self, category_id: str | None = None) -> list[TrendKeyword]:
        """Shopee's trending searches — sandbox keywords for now."""
        return [
            self._trend("capinha celular", "shopee", 1, "growth"),
            self._trend("fone bluetooth", "shopee", 2, "growth"),
            self._trend("mouse gamer", "shopee", 5, "top"),
            self._trend("caneca", "shopee", 9, "standard"),
            self._trend("guarda roupa", "shopee", 22, "standard"),
        ]
