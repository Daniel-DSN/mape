"""The laws — the invariants every checkpoint must hold.

A law is a small, focused rule over the formula's output. Each one knows
exactly one thing and states its evidence when violated. Laws never
perform I/O: they receive the snapshot and the breakdown, and return a
violation or silence.

Pattern: chain of responsibility — the checkpoint runs every law and
aggregates the violations into one verdict.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Protocol


class VerdictAction:
    """What a violation demands from the pipeline."""

    QUARANTINE = "quarantine"
    """Economic violation or fraud: isolate the product until a human
    releases it."""
    RECHECK = "recheck"
    """Something changed or is missing: stop the world and re-verify
    with fresh data."""
    DISCARD = "discard"
    """Reject the event with no side effects (duplicates)."""


@dataclass(frozen=True)
class Violation:
    """One broken law, with human-readable evidence for the audit trail."""

    law: str
    detail: str
    action: str  # a VerdictAction value


class Law(Protocol):
    """Contract of one invariant. Silence (None) means approval."""

    code: str

    def check(self, snapshot, breakdown) -> Violation | None: ...


# ---------------------------------------------------------------------------
# Each law below, in the order the checkpoint runs them.
# ---------------------------------------------------------------------------


class PricePositive:
    """A sale without a positive price is broken data, not a bad deal.

    Quarantine (not recheck): a price of zero or negative means the data
    pipeline itself is wrong — a human must look at it.
    """

    code = "price_positive"

    def check(self, snapshot, breakdown) -> Violation | None:
        if snapshot.unit_price_cents <= 0:
            return Violation(
                self.code,
                f"unit price is {snapshot.unit_price_cents} cents — "
                "invalid data, human inspection required",
                VerdictAction.QUARANTINE,
            )
        return None


class CostKnown:
    """A sale with unknown cost cannot be judged — and must not proceed.

    Without cost there is no margin, only faith. Recheck: the supplier
    feed may simply be late; if it persists, the pipeline quarantines.
    """

    code = "cost_known"

    def check(self, snapshot, breakdown) -> Violation | None:
        if snapshot.unit_cost_cents <= 0:
            return Violation(
                self.code,
                f"unit cost is {snapshot.unit_cost_cents} cents for sku "
                f"{snapshot.sku!r} — margin cannot be computed",
                VerdictAction.RECHECK,
            )
        return None


class CostTrusted:
    """The supplier cost changed since the last checkpoint.

    The dropship supplier is an external will: prices move without
    warning. A changed cost means every margin computed before is now
    a historical document — stop the world, re-verify with the new one.
    """

    code = "cost_trusted"

    def check(self, snapshot, breakdown) -> Violation | None:
        previous = snapshot.previous_unit_cost_cents
        if (
            previous is not None
            and previous > 0
            and snapshot.unit_cost_cents > 0
            and snapshot.unit_cost_cents != previous
        ):
            return Violation(
                self.code,
                f"unit cost changed since the last checkpoint: "
                f"{previous} -> {snapshot.unit_cost_cents} cents",
                VerdictAction.RECHECK,
            )
        return None


class PriceMatches:
    """The price charged must equal the price registered.

    If the marketplace charged a different price than the one we
    published (campaign shadow, manual edit, data lag), the economics
    of the decision no longer apply to the sale that just happened.
    """

    code = "price_matches"

    def check(self, snapshot, breakdown) -> Violation | None:
        # Only applies when both prices are known.
        if snapshot.registered_price_cents <= 0:
            return None
        if snapshot.unit_price_cents != snapshot.registered_price_cents:
            return Violation(
                self.code,
                f"charged {snapshot.unit_price_cents} != registered "
                f"{snapshot.registered_price_cents} cents",
                VerdictAction.RECHECK,
            )
        return None


class StockAvailable:
    """Local fulfillment needs local stock.

    None (check not applicable) means dropshipping: the supplier holds
    the goods. A shortage is a recheck — stock may free up any moment;
    if it persists, quarantine protects the reputation.
    """

    code = "stock_available"

    def check(self, snapshot, breakdown) -> Violation | None:
        if snapshot.stock_available is None:
            return None
        if snapshot.stock_available < snapshot.quantity:
            return Violation(
                self.code,
                f"local stock {snapshot.stock_available} < quantity "
                f"{snapshot.quantity} for sku {snapshot.sku!r}",
                VerdictAction.RECHECK,
            )
        return None


class MarginFloor:
    """The sacred law: no sale below the margin floor.

    Two floors, the MOST RESTRICTIVE wins:
    - absolute cents per sale (default R$ 2.00) — protects cheap items,
      where 15% of nothing pays no fee;
    - percent of revenue (marketplace 15%, counter 10%) — the survival
      threshold that absorbs returns, taxes and price variance.

    A violation is an economic verdict, not a data error: quarantine.
    """

    code = "margin_floor"

    def check(self, snapshot, breakdown) -> Violation | None:
        if (
            snapshot.minimum_margin_cents <= 0
            and snapshot.minimum_margin_percent <= 0
        ):
            return None  # floors disabled: no economic doctrine applies

        breaks_cents = breakdown.real_margin_cents < snapshot.minimum_margin_cents
        breaks_percent = (
            snapshot.minimum_margin_percent > 0
            and breakdown.real_margin_percent < snapshot.minimum_margin_percent
        )
        if breaks_cents or breaks_percent:
            details = []
            if breaks_cents:
                details.append(
                    f"margin {breakdown.real_margin_cents} cents below the "
                    f"absolute floor {snapshot.minimum_margin_cents}"
                )
            if breaks_percent:
                details.append(
                    f"margin {breakdown.real_margin_percent}% below the "
                    f"percent floor {snapshot.minimum_margin_percent}%"
                )
            return Violation(
                self.code,
                "; ".join(details),
                VerdictAction.QUARANTINE,
            )
        return None


class FraudFree:
    """A fraud-flagged order must not ship — the channel said stop.

    Research note: the order arrives with the ``fraud_risk_detected``
    tag and the docs are explicit — the order must be cancelled. There
    is no recheck at this level: quarantine now.
    """

    code = "fraud_free"

    def check(self, snapshot, breakdown) -> Violation | None:
        if snapshot.fraud_flagged:
            return Violation(
                self.code,
                "order flagged with fraud_risk_detected — the channel "
                "requires cancellation",
                VerdictAction.QUARANTINE,
            )
        return None


class NoDuplicates:
    """The same external order never processes twice.

    Webhook replays, double clicks, integration retries: all produce the
    same order twice. The second arrival is discarded with no side
    effects — it is not an error, it is the system being correct.
    """

    code = "no_duplicates"

    def check(self, snapshot, breakdown) -> Violation | None:
        if snapshot.duplicate_order:
            order = snapshot.external_order_id or "unknown"
            return Violation(
                self.code,
                f"external order {order} already processed — discarding "
                "the repeat event",
                VerdictAction.DISCARD,
            )
        return None


class ShippingCostKnown:
    """Mandatory free shipping means the seller absorbs the cost — but
    the cost MUST be fed to the snapshot.

    ``mandatory_free_shipping=True`` with ``shipping_cost_cents=0``
    means the data is incomplete: the listing IS above the threshold
    (that is what made free shipping mandatory), so the shipping has a
    real cost that the connector failed to read. Recheck: feed the
    real cost before judging.
    """

    code = "shipping_cost_known"

    def check(self, snapshot, breakdown) -> Violation | None:
        if (
            snapshot.mandatory_free_shipping
            and snapshot.shipping_cost_cents <= 0
        ):
            return Violation(
                self.code,
                "mandatory free shipping but shipping cost is 0 — "
                "the real cost was not fed; data incomplete",
                VerdictAction.RECHECK,
            )
        return None


ALL_LAWS: list = [
    PricePositive(),
    CostKnown(),
    CostTrusted(),
    PriceMatches(),
    StockAvailable(),
    ShippingCostKnown(),
    MarginFloor(),
    FraudFree(),
    NoDuplicates(),
]
"""The full chain, in evaluation order. The checkpoint runs them all."""


@dataclass(frozen=True)
class MarginFloors:
    """Policy: the margin floors of a channel, config-adjustable.

    Agreed defaults (adjustable via configuration):
    - marketplace: 15% of revenue
    - counter (PDV): 10% of revenue
    - absolute floor: R$ 2.00 (200 cents) per sale
    """

    minimum_margin_cents: int = 200
    marketplace_percent: Decimal = Decimal("15")
    counter_percent: Decimal = Decimal("10")

    def for_channel(self, channel: str) -> "MarginFloors":
        """Floors bound to one channel's percent (absolute floor shared)."""
        percent = (
            self.counter_percent if channel == "counter" else self.marketplace_percent
        )
        return MarginFloors(
            minimum_margin_cents=self.minimum_margin_cents,
            marketplace_percent=percent,
            counter_percent=percent,
        )
