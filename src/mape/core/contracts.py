"""Contracts — the ports and event DTOs of the core.

The core never performs I/O, but it OWNS the contracts that the outside
world must implement. Connectors (marketplace, shipping, supplier,
payment) implement these protocols; the core consumes their normalized
output through the snapshot. This file is the seam between the pure
core and the impure world.

Everything here is a Protocol (structural typing): connectors do not
import the core to inherit — they just match the shape.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol


# ---------------------------------------------------------------------------
# Order flow states — the life of a sale from decision to delivery
# ---------------------------------------------------------------------------


class FulfillmentState:
    """The order's state machine (persisted on every transition).

    quote_confirmed → order_creating → order_created → payment_pending
    → paid → fulfilling → shipped → delivered

    Error states: payment_failed, cancelled, failed. A retry NEVER
    re-runs a step whose state already advanced — the persisted
    state (plus supplier_order_id) is the resume point.
    """

    READY = "ready"
    QUOTE_CONFIRMED = "quote_confirmed"
    ORDER_CREATING = "order_creating"
    ORDER_CREATED = "order_created"
    PAYMENT_PENDING = "payment_pending"
    PAID = "paid"
    FULFILLING = "fulfilling"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    PAYMENT_FAILED = "payment_failed"
    CANCELLED = "cancelled"
    FAILED = "failed"

    ALL = (
        READY, QUOTE_CONFIRMED, ORDER_CREATING, ORDER_CREATED,
        PAYMENT_PENDING, PAID, FULFILLING, SHIPPED, DELIVERED,
        PAYMENT_FAILED, CANCELLED, FAILED,
    )


class PaymentState:
    """The money's side of the flow (kept separate from shipping)."""

    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


# ---------------------------------------------------------------------------
# Events (normalized DTOs — connectors translate raw API payloads into these)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class OrderEvent:
    """A sale, normalized from the channel's order payload.

    From the marketplace research, an order CARRIES the economic truth:
    ``sale_fee`` (real commission), ``shipping_cost`` (buyer-paid
    shipping), ``gross_price`` and the ``discounts.seller`` share.
    The connector fills these; the core never guesses them.
    """

    external_order_id: str
    sku: str
    channel: str
    quantity: int
    unit_price_cents: int
    """What was actually charged per unit (after discounts applied)."""
    registered_price_cents: int = 0
    """The price we published (0 when unknown — the law skips)."""
    commission_cents: int = 0
    """``order_items[].sale_fee`` — the real commission charged."""
    buyer_paid_shipping_cents: int = 0
    """``payments[].shipping_cost`` — what the buyer paid for shipping."""
    seller_discount_cents: int = 0
    """Our funded share of campaign discounts (``discounts.seller``)."""
    fraud_flagged: bool = False
    """True when tagged ``fraud_risk_detected``."""
    paid: bool = True
    """True when the order status is paid."""


@dataclass(frozen=True)
class ShipmentEvent:
    """A delivery update, normalized from the channel's shipment payload."""

    external_shipment_id: str
    external_order_id: str
    status: str
    """pending | handling | ready_to_ship | shipped | delivered |
    not_delivered | cancelled."""
    shipping_cost_cents: int = 0
    """``base_cost`` — what the delivery really costs the seller."""
    tracking_number: str | None = None


# ---------------------------------------------------------------------------
# Ports (protocols the connectors implement — the core's sensor sockets)
# ---------------------------------------------------------------------------


class CommissionQuotePort(Protocol):
    """Estimates the marketplace commission BEFORE a sale (pricing mode).

    Implementation note (research): the endpoint is
    ``GET /sites/MLB/listing_prices?price&category_id&listing_type_id&
    logistic_type&shipping_mode`` and the MLB percentage varies by
    category, price range and commercial factors — always query.
    """

    def quote_commission(
        self,
        price_cents: int,
        category_id: str,
        listing_type_id: str,
        logistic_type: str,
    ) -> int:
        """Total commission in cents (percentage + fixed fee) for a
        hypothetical sale at this price."""
        ...


class ShippingQuotePort(Protocol):
    """Estimates the delivery cost BEFORE a sale (pricing mode).

    Implementation note (research): the endpoint is
    ``GET /users/$ID/shipping_options/free`` with dimensions
    (``HxWxL,weight``), item_price, logistic_type and free_shipping
    (query BOTH true and false to see both cost scenarios).
    """

    def quote_shipping(
        self,
        dimensions: str,
        item_price_cents: int,
        logistic_type: str,
        free_shipping: bool,
        origin_zip_code: str = "",
    ) -> int:
        """The seller's shipping cost in cents for this scenario."""
        ...


class SupplierCatalogPort(Protocol):
    """The supplier's catalog: unit cost and availability (sourcing mode)."""

    def unit_cost_cents(self, sku: str) -> int: ...
    def available_units(self, sku: str) -> int | None: ...
    """None when availability is unknown (dropship with no stock feed)."""


# ---------------------------------------------------------------------------
# Trends — multi-marketplace trend aggregation (the sourcing compass)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class TrendKeyword:
    """One trending search term from one marketplace."""

    keyword: str
    source: str
    """Which marketplace reported it: 'mercadolivre', 'amazon', 'shopee'."""
    rank_position: int
    """Position in the source's trend list (1 = hottest)."""
    segment: str = "popular"
    """'growth' (fastest rising) | 'most_wanted' (highest volume) |
    'popular' (comparing week-over-week)."""


@dataclass(frozen=True)
class ConsolidatedTrend:
    """A trend signal aggregated across all configured marketplaces.

    The stronger the signal (more sources, higher positions), the
    more confidence the pipeline has in the sourcing decision.
    """

    keyword: str
    sources: tuple[str, ...]
    """Every marketplace where this keyword is trending."""
    best_position: int
    """The highest (lowest number) position across all sources."""
    average_position: Decimal
    """The mean position — lower is stronger."""
    trend_score: Decimal
    """0.00–10.00: how strong the combined signal is.
    Formula: 10 × (1 − avg_position / 50), boosted by source count."""
    segments: tuple[str, ...] = ()
    """Which segments this keyword appeared in across sources."""


class TrendSource(Protocol):
    """A source of trend data — ML today, Amazon and Shopee tomorrow.

    The core defines the contract; each marketplace's translator
    implements it. The TrendAggregator (see mape.trends) combines
    all sources into one signal.
    """

    def fetch_trends(self, category_id: str | None = None) -> list[TrendKeyword]: ...


# ---------------------------------------------------------------------------
# Persistence — the core defines WHAT to store, the world decides HOW.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class StoredProduct:
    """A product in the catalog, ready to be listed or already listed."""

    sku: str
    title: str
    description: str = ""
    category_id: str = ""
    dimensions: str = ""
    unit_cost_cents: int = 0
    channel: str = ""
    stage: str = ""
    """The pipeline stage: sourced, priced, listed, sold, ..."""
    stage_before_quarantine: str = ""
    """The stage the product was in before being quarantined — so a
    release can restore it to exactly where it was."""
    suggested_price_cents: int = 0
    """The core's minimum_viable_price for this product (0 until priced)."""
    images: tuple[str, ...] = ()
    keywords: tuple[str, ...] = ()


class ProductRepository(Protocol):
    """Store and find products in the catalog."""

    def save(self, product: StoredProduct) -> None: ...
    def find_by_sku(self, sku: str) -> StoredProduct | None: ...
    def find_by_stage(self, stage: str) -> list[StoredProduct]: ...
    def list_all(self) -> list[StoredProduct]: ...


@dataclass(frozen=True)
class StoredOrder:
    """An order that was received and processed (or quarantined).

    The FLOW columns carry the sale through its whole life — the
    variant the customer bought, where it ships, who won the supplier
    decision, the supplier's own order id (persisted the MOMENT it
    exists — the idempotency anchor), the freight truth, the state
    machine, and the tracking that closes the loop. A crash at any
    point must find everything here to resume without re-buying.
    """

    external_order_id: str
    channel: str
    sku: str
    quantity: int
    unit_price_cents: int
    commission_cents: int
    buyer_paid_shipping_cents: int
    verdict: str
    """The checkpoint verdict: proceed, recheck, quarantine, discard."""
    real_margin_cents: int = 0
    fraud_flagged: bool = False
    created_at: str = ""

    # ── the flow columns ──────────────────────────────────────────
    sku_id: str = ""
    """The AliExpress VARIANT the customer chose ("" = unpinned).
    A sale for this SKU ships THIS SKU — never a substitute."""
    destination_country: str = ""
    destination_currency: str = ""
    supplier_name: str = ""
    """Who won the supplier decision."""
    supplier_order_id: str = ""
    """The AE order id — persisted IMMEDIATELY after creation. A retry
    reads this and RESUMES instead of re-buying (with out_order_id
    idempotency at the platform as the second wall)."""
    supplier_cost_cents: int = 0
    freight_cents: int = 0
    logistics_code: str = ""
    """The chosen delivery option's code (ds.freight.query) — travels
    as logistics_service_name into ds.order.create and back."""
    landed_cost_cents: int = 0
    """The ACTUAL acquisition cost paid once known: the supplier's
    product cost + the REAL quoted freight. The verdict judged the
    margin on the catalog cost; this is what the money actually paid."""
    realized_margin_cents: int = 0
    """The expected margin CORRECTED when the acquisition closed:
    real_margin + catalog cost − landed cost. 0 until an order is
    actually placed (the expected margin still rules before that)."""
    issue_status: str = ""
    """The platform's dispute state (NO_ISSUE | IN_ISSUE | END_ISSUE) as
    of the last seller-side check. Empty = never checked, NOT 'no
    dispute' — a dispute in IN_ISSUE means the money can come back, so
    `realized_margin_cents` is not yet the seller's."""
    frozen_status: str = ""
    """NO_FROZEN | IN_FROZEN — funds held by the platform."""
    fund_status: str = ""
    """NOT_PAY | PAY_SUCCESS | WAIT_SELLER_CHECK — whether the money
    actually arrived."""
    fulfillment_state: str = ""
    """ready → quote_confirmed → order_creating → order_created →
    payment_pending → paid → fulfilling → shipped → delivered
    (+ payment_failed / cancelled / failed)."""
    payment_state: str = ""
    tracking_number: str = ""
    tracking_carrier: str = ""
    tracking_status: str = ""
    tracked_at: str = ""

    # The acquisition chain's visible layers (2026-10-09): the books
    # audit a landed cost cent by cent — FX rate used, the conversion
    # spread, the bank transfer fee, the import charges.
    fx_rate: str = ""
    fx_fee_cents: int = 0
    transfer_fee_cents: int = 0
    import_charges_cents: int = 0


class OrderRepository(Protocol):
    """Store and find orders."""

    def save(self, order: StoredOrder) -> None: ...
    def find_by_external_id(self, external_id: str) -> StoredOrder | None: ...
    def list_recent(self, limit: int = 50) -> list[StoredOrder]: ...


@dataclass(frozen=True)
class StoredPosting:
    """One double-entry posting, persisted in the ledger."""

    description: str
    lines_json: str
    """JSON-encoded tuple of (account, amount_cents, is_debit) triples."""
    created_at: str = ""


class PostingRepository(Protocol):
    """The double-entry ledger."""

    def save(self, posting: StoredPosting) -> None: ...
    def list_all(self) -> list[StoredPosting]: ...
