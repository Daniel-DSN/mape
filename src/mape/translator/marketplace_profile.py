"""Future marketplace adapters — structure for Amazon, Shopee, etc.

Each marketplace follows the SAME Port pattern as Mercado Livre:
- Gateway: HTTP client with signing/auth specific to the marketplace
- Translator: raw JSON → core DTOs (OrderEvent, CommissionQuotePort, etc.)
- Supplier/Channel: implements the core's Port protocols

This module defines the ABSTRACT base classes that each marketplace
adapter must follow, ensuring consistency and easy onboarding of new
marketplaces. When you're ready to add Amazon or Shopee, you:
1. Create a Gateway (auth + HTTP)
2. Create a Translator (JSON → DTOs)
3. Wire into the orchestrator
4. Zero changes to the core.

To add a new marketplace, subclass these:
    class MyMarketplaceGateway(MarketplaceGateway):
        def fetch_orders(...) -> list[OrderEvent]
        def quote_commission(...) -> int
        def quote_shipping(...) -> int
        def publish_listing(...) -> dict
        def fetch_trends(...) -> list[TrendKeyword]

The core's Port protocols (contracts.py) define WHAT; each adapter
defines HOW.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal


# ---------------------------------------------------------------------------
# The marketplace profile — what each channel costs and how it behaves
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class MarketplaceProfile:
    """The economic identity of a marketplace.

    Used by the pricing formula to know:
    - Commission rate (percentage of price)
    - Fixed fee per sale
    - Free shipping threshold (TH)
    - Counter vs marketplace behavior
    """

    name: str
    commission_rate: Decimal
    """e.g. Decimal('0.14') for 14%"""
    flat_fee_cents: int = 0
    """Fixed fee per sale (Shopee charges this; ML uses logistics-based)."""
    free_shipping_threshold_cents: int = 0
    """Above this price, free shipping is mandatory (0 = not enforced)."""
    is_counter: bool = False
    """True for local/counter sales (PDV) with no marketplace fees."""
    margin_floor_percent: Decimal = Decimal("15")
    """The minimum margin floor for this channel."""


# Standard profiles (adjust with research for each marketplace)
PROFILES: dict[str, MarketplaceProfile] = {
    "mercado_livre": MarketplaceProfile(
        name="Mercado Livre",
        commission_rate=Decimal("0.14"),
        flat_fee_cents=0,
        free_shipping_threshold_cents=7900,  # varies by category
        margin_floor_percent=Decimal("15"),
    ),
    "shopee": MarketplaceProfile(
        name="Shopee",
        commission_rate=Decimal("0.14"),
        flat_fee_cents=400,  # ~R$ 4.00 fixed fee
        free_shipping_threshold_cents=1900,
        margin_floor_percent=Decimal("15"),
    ),
    "amazon": MarketplaceProfile(
        name="Amazon",
        commission_rate=Decimal("0.15"),
        flat_fee_cents=0,
        free_shipping_threshold_cents=4900,  # free shipping above R$ 49
        margin_floor_percent=Decimal("15"),
    ),
    "counter": MarketplaceProfile(
        name="Counter (PDV)",
        commission_rate=Decimal("0"),
        flat_fee_cents=0,
        is_counter=True,
        margin_floor_percent=Decimal("10"),  # lower floor for counter
    ),
}


# ---------------------------------------------------------------------------
# Abstract marketplace adapter — the pattern every channel follows
# ---------------------------------------------------------------------------


class MarketplaceAdapter(ABC):
    """The base class every marketplace adapter must follow.

    Subclasses implement:
    - Gateway authentication and HTTP
    - Order normalization to OrderEvent
    - Commission and shipping quoting
    - Listing publication
    - Trend fetching

    The orchestrator treats all marketplaces identically — it only
    sees the core DTOs and Port protocols, never the adapter details.
    """

    @property
    @abstractmethod
    def channel_name(self) -> str:
        """The core's channel identifier: 'mercado_livre', 'shopee', etc."""
        ...

    @property
    @abstractmethod
    def profile(self) -> MarketplaceProfile:
        """The marketplace's economic profile (commission, fees, TH)."""
        ...

    @abstractmethod
    def fetch_orders(self, seller_id: int) -> list:
        """Fetch recent orders → list of core OrderEvent DTOs."""
        ...

    @abstractmethod
    def quote_commission(self, price_cents: int, category_id: str) -> int:
        """Query the marketplace's real commission for this price."""
        ...

    @abstractmethod
    def quote_shipping(self, dimensions: str, price_cents: int) -> int:
        """Query the marketplace's real shipping cost."""
        ...

    @abstractmethod
    def publish_listing(self, listing_data: dict) -> dict:
        """Publish a listing to the marketplace."""
        ...

    @abstractmethod
    def fetch_trends(self, category_id: str | None = None) -> list:
        """Fetch trending keywords → list of core TrendKeyword DTOs."""
        ...
