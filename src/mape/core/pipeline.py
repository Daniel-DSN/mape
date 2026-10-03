"""The pipeline — the lifecycle of a product, one stage at a time.

The cycle researched from the marketplace APIs, expressed as a state
machine. Each stage transition is only legal from its predecessor, and
every transition must pass a checkpoint first (the core never advances
on faith).

Pattern: state machine. The pipeline is PURE — it validates transitions
and knows nothing about queues, storage or events.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Stage(str, Enum):
    """The life of a product through the system.

    sourced → priced → listed → sold → verified → dispatched
    → delivered → settled, plus the side states.
    """

    SOURCED = "sourced"
    """Supplier catalog consulted: the unit cost is known."""

    PRICED = "priced"
    """The formula ran with real quotes and a price was approved."""

    LISTED = "listed"
    """Published on the channel at a price that clears all floors."""

    SOLD = "sold"
    """An order arrived and was paid (tags: paid)."""

    VERIFIED = "verified"
    """The checkpoint passed with the REAL order values and the sale
    was confirmed."""

    DISPATCHED = "dispatched"
    """Shipment status shipped: local stock moved or supplier ordered."""

    DELIVERED = "delivered"
    """Shipment status delivered (status_history.date_delivered)."""

    SETTLED = "settled"
    """The channel released the money; supplier paid; margin in the books."""

    # --- side states -----------------------------------------------------

    QUARANTINED = "quarantined"
    """Isolated by a checkpoint verdict. Only a human releases it."""

    RETURNED = "returned"
    """The buyer exercised the 7-day remorse (CDC); the return shipment
    has its own cost and the reversal is accounted."""

    CANCELLED = "cancelled"
    """The sale died (fraud, buyer regret before shipping, mediation)."""


class Event(str, Enum):
    """The transitions between stages — one event, one checkpoint."""

    # Forward cycle
    SOURCE_FOUND = "source_found"          # → SOURCED
    PRICE_APPROVED = "price_approved"      # → PRICED
    LISTING_PUBLISHED = "listing_published"  # → LISTED
    ORDER_ARRIVED = "order_arrived"        # → SOLD
    SALE_VERIFIED = "sale_verified"        # → VERIFIED
    SHIPMENT_DISPATCHED = "shipment_dispatched"  # → DISPATCHED
    SHIPMENT_DELIVERED = "shipment_delivered"    # → DELIVERED
    PAYMENT_SETTLED = "payment_settled"    # → SETTLED

    # Side branches
    QUARANTINE = "quarantine"              # any → QUARANTINED
    RELEASE_FROM_QUARANTINE = "release_from_quarantine"  # QUARANTINED → previous
    RETURN_RECEIVED = "return_received"    # DELIVERED/SETTLED → RETURNED
    SALE_CANCELLED = "sale_cancelled"      # before DISPATCHED → CANCELLED

    # Re-verification without advancing (the "10 minutes passed, verify
    # again" doctrine)
    PERIODIC_RECHECK = "periodic_recheck"  # any forward stage → same stage


# (event, valid source stages, destination stage). None source = any.
TRANSITIONS: dict[Event, tuple[frozenset[Stage | None], Stage | None]] = {
    Event.SOURCE_FOUND: (frozenset({None}), Stage.SOURCED),
    Event.PRICE_APPROVED: (frozenset({Stage.SOURCED}), Stage.PRICED),
    Event.LISTING_PUBLISHED: (frozenset({Stage.PRICED}), Stage.LISTED),
    Event.ORDER_ARRIVED: (frozenset({Stage.LISTED}), Stage.SOLD),
    Event.SALE_VERIFIED: (frozenset({Stage.SOLD}), Stage.VERIFIED),
    Event.SHIPMENT_DISPATCHED: (frozenset({Stage.VERIFIED}), Stage.DISPATCHED),
    Event.SHIPMENT_DELIVERED: (frozenset({Stage.DISPATCHED}), Stage.DELIVERED),
    Event.PAYMENT_SETTLED: (frozenset({Stage.DELIVERED}), Stage.SETTLED),
    # Side branches
    Event.QUARANTINE: (None, Stage.QUARANTINED),
    Event.RELEASE_FROM_QUARANTINE: (frozenset({Stage.QUARANTINED}), None),
    Event.RETURN_RECEIVED: (
        frozenset({Stage.DELIVERED, Stage.SETTLED}),
        Stage.RETURNED,
    ),
    Event.SALE_CANCELLED: (
        frozenset({Stage.SOLD, Stage.VERIFIED}),
        Stage.CANCELLED,
    ),
    # Periodic re-verification: any forward stage, stays where it is.
    Event.PERIODIC_RECHECK: (
        frozenset({
            Stage.SOURCED, Stage.PRICED, Stage.LISTED, Stage.SOLD,
            Stage.VERIFIED, Stage.DISPATCHED, Stage.DELIVERED, Stage.SETTLED,
        }),
        None,
    ),
}


def transition_valid(current: Stage | None, event: Event) -> bool:
    """Is this event legal from the current stage?

    The pipeline never skips stages and never re-enters a completed
    forward stage. Release from quarantine is special: it returns to
    the stage the product was in when quarantined (tracked by the
    pipeline runtime, not by this pure function).
    """
    sources, _ = TRANSITIONS[event]
    if sources is None:
        return True
    return current in sources


def destination_of(event: Event) -> Stage | None:
    """The stage an event leads to, or None when it stays (rechecks,
    releases — the runtime resolves those with stored state)."""
    return TRANSITIONS[event][1]


def valid_events_from(current: Stage | None) -> list[Event]:
    """The legal events from a stage — used by the pipeline runtime and
    by tests to prove the machine has no holes."""
    return [
        event for event, (sources, _) in TRANSITIONS.items()
        if sources is None or current in sources
    ]


@dataclass(frozen=True)
class ProductState:
    """Where one product stands in the pipeline.

    ``stage_before_quarantine`` lets a release return the product to
    exactly where it was — quarantine never destroys progress.
    """

    sku: str
    channel: str
    stage: Stage | None
    stage_before_quarantine: Stage | None = None
