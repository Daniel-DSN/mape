"""The pipeline — the lifecycle state machine.

Proves: every stage is reachable, no stage is skipped, side states
(quarantine, returns, cancellations) branch correctly, and the machine
has no holes (every stage has at least one legal event).
"""

from mape.core.pipeline import (
    Event,
    Stage,
    destination_of,
    transition_valid,
    valid_events_from,
)


def test_the_happy_path_is_walkable_stage_by_stage():
    """sourced → priced → listed → sold → verified → dispatched
    → delivered → settled — one step at a time, no skipping."""
    current = None
    happy = [
        (Event.SOURCE_FOUND, Stage.SOURCED),
        (Event.PRICE_APPROVED, Stage.PRICED),
        (Event.LISTING_PUBLISHED, Stage.LISTED),
        (Event.ORDER_ARRIVED, Stage.SOLD),
        (Event.SALE_VERIFIED, Stage.VERIFIED),
        (Event.SHIPMENT_DISPATCHED, Stage.DISPATCHED),
        (Event.SHIPMENT_DELIVERED, Stage.DELIVERED),
        (Event.PAYMENT_SETTLED, Stage.SETTLED),
    ]
    for event, expected in happy:
        assert transition_valid(current, event), f"{event} from {current}"
        assert destination_of(event) == expected
        current = expected
    assert current == Stage.SETTLED


def test_stages_cannot_be_skipped():
    """From SOURCED you cannot jump straight to DELIVERED."""
    assert not transition_valid(Stage.SOURCED, Event.SHIPMENT_DELIVERED)
    assert not transition_valid(None, Event.ORDER_ARRIVED)
    assert not transition_valid(Stage.LISTED, Event.SHIPMENT_DISPATCHED)


def test_completed_forward_stages_do_not_repeat():
    """You cannot be SOLD twice: the cycle moves forward."""
    assert not transition_valid(Stage.SOLD, Event.ORDER_ARRIVED)
    assert not transition_valid(Stage.PRICED, Event.PRICE_APPROVED)


def test_quarantine_is_reachable_from_any_stage():
    for stage in Stage:
        assert transition_valid(stage, Event.QUARANTINE)


def test_release_returns_from_quarantine_only():
    assert transition_valid(Stage.QUARANTINED, Event.RELEASE_FROM_QUARANTINE)
    assert not transition_valid(Stage.SOLD, Event.RELEASE_FROM_QUARANTINE)


def test_return_arrives_from_delivered_or_settled():
    assert transition_valid(Stage.DELIVERED, Event.RETURN_RECEIVED)
    assert transition_valid(Stage.SETTLED, Event.RETURN_RECEIVED)
    assert not transition_valid(Stage.DISPATCHED, Event.RETURN_RECEIVED)


def test_cancellation_only_before_dispatch():
    assert transition_valid(Stage.SOLD, Event.SALE_CANCELLED)
    assert transition_valid(Stage.VERIFIED, Event.SALE_CANCELLED)
    assert not transition_valid(Stage.DISPATCHED, Event.SALE_CANCELLED)


def test_periodic_recheck_applies_to_every_forward_stage():
    """The '10 minutes passed, verify again' doctrine: the recheck event
    is legal at any point of the forward cycle — it never advances."""
    forward = [
        Stage.SOURCED, Stage.PRICED, Stage.LISTED, Stage.SOLD,
        Stage.VERIFIED, Stage.DISPATCHED, Stage.DELIVERED, Stage.SETTLED,
    ]
    for stage in forward:
        assert transition_valid(stage, Event.PERIODIC_RECHECK)
    assert destination_of(Event.PERIODIC_RECHECK) is None  # stays
    assert not transition_valid(None, Event.PERIODIC_RECHECK)  # not started


def test_every_stage_has_at_least_one_legal_event():
    """No dead ends: every stage (and the start) has a way forward."""
    assert valid_events_from(None)  # the start has events
    for stage in Stage:
        assert valid_events_from(stage), f"dead end at {stage}"


def test_the_machine_has_exactly_the_nine_stages():
    assert len(Stage) == 11  # 8 forward + quarantined + returned + cancelled
    assert {s.value for s in Stage} == {
        "sourced", "priced", "listed", "sold", "verified",
        "dispatched", "delivered", "settled",
        "quarantined", "returned", "cancelled",
    }
