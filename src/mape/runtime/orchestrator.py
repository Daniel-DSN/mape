"""Orchestrator — the pipeline runtime: connects every component into one flow.

This is THE piece that makes Mape a system instead of a library.
The orchestrator walks products through the lifecycle, feeding the
pure core with snapshots and applying its verdicts:

    trend detected → supplier cost found → core prices it → designer
    creates the listing → published → order arrives → core judges →
    PROCEED → dispatched → delivered → settled → books closed.

Every transition:
1. builds a fresh SaleSnapshot (the core never trusts stale data)
2. runs evaluate_checkpoint
3. applies the verdict (advance / recheck / quarantine / discard)
4. records everything (audit, trace, persistence)

The orchestrator is the ONLY component that knows about ALL the other
components. It is the composition root of the business flow.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from ..core.checkpoint import Checkpoint, Verdict, evaluate_checkpoint
from ..core.contracts import (
    ConsolidatedTrend,
    OrderEvent,
    StoredOrder,
    StoredProduct,
    SupplierCatalogPort,
)
from ..core.formula import (
    PricingInputs,
    SaleSnapshot,
    compute_margin,
    minimum_viable_price,
)
from ..core.laws import MarginFloors
from ..core.money import format_brl
from ..core.pipeline import Stage
from ..debug.trace import Tracer
from ..market.cash_flow import ML_COMMISSION_RATE, ML_PLANNING_SHIPPING_CENTS
from ..security.audit import AuditLog


@dataclass
class SourcingResult:
    """The outcome of the sourcing step: trend matched to supplier."""

    trend_keyword: str
    sku: str
    cost_cents: int
    suggested_price_cents: int
    """The core's minimum viable price for this product."""
    margin_at_suggested: int
    """The real margin at the suggested price."""
    product: StoredProduct


class Orchestrator:
    """The pipeline runtime — the maestro.

    Wires together:
    - supplier (costs) → core (pricing) → designer (listing) → publish
    - order events → checkpoint → verdict → pipeline stage
    - settlement → accounting postings
    """

    def __init__(
        self,
        supplier: SupplierCatalogPort,
        product_store=None,
        order_store=None,
        posting_store=None,
        tracer: Tracer | None = None,
        audit: AuditLog | None = None,
        floors: MarginFloors | None = None,
        listing_publisher=None,
        shipment_checker=None,
    ) -> None:
        self._supplier = supplier
        self._products = product_store
        self._orders = order_store
        self._posting_store = posting_store
        self._tracer = tracer or Tracer()
        self._audit = audit
        self._floors = floors or MarginFloors()
        self._listing_publisher = listing_publisher
        self._shipment_checker = shipment_checker

    # ------------------------------------------------------------------
    # SOURCING: trend → supplier cost → priced product
    # ------------------------------------------------------------------

    def source_from_trend(
        self,
        trend: ConsolidatedTrend,
        commission_rate: Decimal = ML_COMMISSION_RATE,
        shipping_cost_cents: int = ML_PLANNING_SHIPPING_CENTS,
    ) -> SourcingResult | None:
        """Find a supplier product matching a trend and price it.

        The full sourcing step:
        1. Search the supplier catalog for the trending keyword.
        2. If found: the core computes the minimum viable price.
        3. The product is ready for the designer to create the listing.
        """
        # 1. Match the trend against the supplier catalog.
        if hasattr(self._supplier, "search_by_keyword"):
            matches = self._supplier.search_by_keyword(trend.keyword)
        else:
            matches = []
        if not matches:
            self._tracer.step("sourcing", "no_match", keyword=trend.keyword)
            return None

        entry = matches[0]  # first match (best if supplier sorts by relevance)

        # 2. The core prices it: minimum viable price given cost, commission, shipping.
        suggested = minimum_viable_price(PricingInputs(
            unit_cost_cents=entry.cost_cents,
            commission_rate=commission_rate,
            net_shipping_cents=shipping_cost_cents,
            minimum_margin_cents=self._floors.minimum_margin_cents,
            minimum_margin_percent=self._floors.marketplace_percent,
        ))

        # 3. Compute the actual margin at the suggested price.
        snapshot = SaleSnapshot(
            sku=entry.sku,
            channel="marketplace",
            unit_price_cents=suggested,
            quantity=1,
            unit_cost_cents=entry.cost_cents,
            commission_cents=int(Decimal(suggested) * commission_rate),
            shipping_cost_cents=shipping_cost_cents,
            minimum_margin_cents=self._floors.minimum_margin_cents,
            minimum_margin_percent=self._floors.marketplace_percent,
        )
        breakdown = compute_margin(snapshot)

        product = StoredProduct(
            sku=entry.sku,
            title=entry.title,
            category_id=entry.category_id,
            dimensions=entry.dimensions,
            unit_cost_cents=entry.cost_cents,
            channel="marketplace",
            stage=Stage.PRICED.value,
            suggested_price_cents=suggested,
            keywords=(trend.keyword,),
        )

        # Persist if a product store is wired.
        if self._products is not None:
            self._products.save(product)

        self._tracer.step(
            "sourcing", "priced",
            sku=entry.sku,
            suggested=format_brl(suggested),
            margin=format_brl(breakdown.real_margin_cents),
        )
        if self._audit is not None:
            self._audit.record("sourcing", {
                "trend": trend.keyword,
                "sku": entry.sku,
                "suggested_price_cents": suggested,
            })

        return SourcingResult(
            trend_keyword=trend.keyword,
            sku=entry.sku,
            cost_cents=entry.cost_cents,
            suggested_price_cents=suggested,
            margin_at_suggested=breakdown.real_margin_cents,
            product=product,
        )

    # ------------------------------------------------------------------
    # SALE: order arrives → checkpoint → verdict
    # ------------------------------------------------------------------

    def process_order(self, order: OrderEvent) -> Checkpoint:
        """Judge an incoming order through the core's checkpoint.

        Builds a fresh snapshot from the order + stored product data,
        runs every law, and applies the verdict:
        - PROCEED: the order advances to VERIFIED in the pipeline
        - RECHECK: the order needs fresh data before proceeding
        - QUARANTINE: the product is isolated until human release
        - DISCARD: duplicate or invalid — dropped with no side effects
        """
        # Look up the product to get cost, registered price, etc.
        product = None
        if self._products is not None:
            product = self._products.find_by_sku(order.sku)

        unit_cost = product.unit_cost_cents if product else 0
        registered = product.suggested_price_cents if product else 0
        # Stock from the supplier (None = dropship, law does not apply)
        stock_available = self._supplier.available_units(order.sku) \
            if self._supplier is not None else None

        snapshot = SaleSnapshot(
            sku=order.sku,
            channel=order.channel,
            external_order_id=order.external_order_id,
            unit_price_cents=order.unit_price_cents,
            registered_price_cents=registered,
            quantity=order.quantity,
            unit_cost_cents=unit_cost,
            commission_cents=order.commission_cents,
            shipping_paid_cents=order.buyer_paid_shipping_cents,
            fraud_flagged=order.fraud_flagged,
            duplicate_order=self._is_duplicate(order.external_order_id),
            stock_available=stock_available,
            minimum_margin_cents=self._floors.minimum_margin_cents,
            minimum_margin_percent=self._floors.marketplace_percent,
        )

        checkpoint = evaluate_checkpoint(snapshot)
        self._apply_verdict(order, product, checkpoint)
        return checkpoint

    def process_pack(
        self, orders: list[OrderEvent], pack_shipping_cents: int
    ) -> list[Checkpoint]:
        """Judge a multi-item pack with ONE shipment.

        ML orders can bundle several SKUs in a single pack with a
        single freight. The freight belongs to the PACK, so we:
        1. allocate it across items proportional to their revenue
        2. checkpoint each item with its allocated shipping share
        3. return the per-item verdicts

        If ANY item quarantines, the caller decides whether to split
        the pack or cancel the offending item only.
        """
        from ..core.formula import allocate_pack_shipping

        item_revenues = [o.unit_price_cents * o.quantity for o in orders]
        shipping_shares = allocate_pack_shipping(
            pack_shipping_cents, item_revenues
        )

        results: list[Checkpoint] = []
        for order, share in zip(orders, shipping_shares):
            product = None
            if self._products is not None:
                product = self._products.find_by_sku(order.sku)
            unit_cost = product.unit_cost_cents if product else 0
            registered = product.suggested_price_cents if product else 0

            snapshot = SaleSnapshot(
                sku=order.sku,
                channel=order.channel,
                external_order_id=order.external_order_id,
                unit_price_cents=order.unit_price_cents,
                registered_price_cents=registered,
                quantity=order.quantity,
                unit_cost_cents=unit_cost,
                commission_cents=order.commission_cents,
                shipping_paid_cents=order.buyer_paid_shipping_cents,
                shipping_cost_cents=share,
                fraud_flagged=order.fraud_flagged,
                duplicate_order=self._is_duplicate(order.external_order_id),
                minimum_margin_cents=self._floors.minimum_margin_cents,
                minimum_margin_percent=self._floors.marketplace_percent,
            )
            checkpoint = evaluate_checkpoint(snapshot)
            self._apply_verdict(order, product, checkpoint)
            self._tracer.step(
                "pack", order.external_order_id,
                sku=order.sku,
                shipping_share=share,
                verdict=checkpoint.verdict.value,
            )
            results.append(checkpoint)
        return results

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _is_duplicate(self, external_id: str) -> bool:
        if self._orders is None:
            return False
        return self._orders.find_by_external_id(external_id) is not None

    def _apply_verdict(
        self,
        order: OrderEvent,
        product: StoredProduct | None,
        checkpoint: Checkpoint,
    ) -> None:
        """Persist the verdict and advance or quarantine the product."""
        verdict = checkpoint.verdict

        # Store the order with its verdict.
        if self._orders is not None:
            self._orders.save(StoredOrder(
                external_order_id=order.external_order_id,
                channel=order.channel,
                sku=order.sku,
                quantity=order.quantity,
                unit_price_cents=order.unit_price_cents,
                commission_cents=order.commission_cents,
                buyer_paid_shipping_cents=order.buyer_paid_shipping_cents,
                verdict=verdict.value,
                real_margin_cents=checkpoint.breakdown.real_margin_cents,
                fraud_flagged=order.fraud_flagged,
            ))

        # Update the product's pipeline stage.
        if product is not None and self._products is not None:
            if verdict == Verdict.PROCEED:
                product = StoredProduct(
                    **{
                        **product.__dict__,
                        "stage": Stage.VERIFIED.value,
                    }
                )
            elif verdict == Verdict.QUARANTINE:
                product = StoredProduct(
                    **{
                        **product.__dict__,
                        "stage_before_quarantine": product.stage,
                        "stage": Stage.QUARANTINED.value,
                    }
                )
            self._products.save(product)

        self._tracer.step(
            "checkpoint", order.external_order_id,
            verdict=verdict.value,
            margin=checkpoint.breakdown.real_margin_cents,
        )
        if self._audit is not None:
            self._audit.record("checkpoint", {
                "order": order.external_order_id,
                "verdict": verdict.value,
                "sku": order.sku,
            })

    # ------------------------------------------------------------------
    # LISTING: publish the product to the marketplace
    # ------------------------------------------------------------------

    def publish_product(self, product: StoredProduct, listing_data: dict) -> dict | None:
        """Publish a listing to the marketplace (PRICED → LISTED).

        Calls the translator's publish_listing; on success, advances
        the product to LISTED. Returns the ML response or None.
        """
        if product.stage != Stage.PRICED.value:
            self._tracer.step("publish", "wrong_stage", sku=product.sku, stage=product.stage)
            return None

        response = self._listing_publisher(listing_data)

        updated = StoredProduct(
            **{**product.__dict__, "stage": Stage.LISTED.value}
        )
        if self._products is not None:
            self._products.save(updated)

        self._tracer.step("publish", "listed", sku=product.sku)
        if self._audit is not None:
            self._audit.record("publish", {"sku": product.sku})
        return response

    # ------------------------------------------------------------------
    # SETTLEMENT: close the books on a delivered order
    # ------------------------------------------------------------------

    def settle_order(self, external_order_id: str) -> dict | None:
        """Settle a VERIFIED order: accounting postings + pipeline advance.

        The settlement is the accounting truth: the sale posting
        recognizes revenue + expenses (balanced by construction), and
        the settlement posting moves cash in and clears the receivable.
        """
        if self._orders is None:
            return None

        order = self._orders.find_by_external_id(external_order_id)
        if order is None or order.verdict != Verdict.PROCEED.value:
            self._tracer.step("settlement", "not_settleable", order=external_order_id)
            return None

        # Build the breakdown from the stored order (the checkpoint already proved it).
        from ..core.formula import SaleSnapshot, compute_margin

        # The REAL unit cost from the stored product — the books must
        # carry COGS, or the DRE shows fake profits.
        unit_cost = 0
        if self._products is not None:
            product = self._products.find_by_sku(order.sku)
            if product is not None:
                unit_cost = product.unit_cost_cents

        snapshot = SaleSnapshot(
            sku=order.sku,
            channel=order.channel,
            external_order_id=order.external_order_id,
            unit_price_cents=order.unit_price_cents,
            quantity=order.quantity,
            unit_cost_cents=unit_cost,
            commission_cents=order.commission_cents,
        )
        breakdown = compute_margin(snapshot)

        # The full breakdown with the REAL margin from the checkpoint.
        from dataclasses import replace
        breakdown = replace(breakdown, real_margin_cents=order.real_margin_cents)

        # 1. The sale posting: revenue + COGS + channel fees (balanced).
        from ..core.accounting import posting_sale, posting_settlement
        from ..core.money import format_brl
        import json

        sale_posting = posting_sale(breakdown, order.sku)
        settlement_posting = posting_settlement(
            breakdown.gross_revenue_cents
            - breakdown.commission_cents
            - breakdown.flat_fee_cents
            - max(breakdown.net_shipping_cents, 0),
            order.sku,
        )

        # 2. Persist the postings in the ledger.
        if self._posting_store is not None:
            from ..core.contracts import StoredPosting
            self._posting_store.save(StoredPosting(
                description=sale_posting.description,
                lines_json=json.dumps([
                    {"account": l.account.value, "amount": l.amount_cents, "debit": l.is_debit}
                    for l in sale_posting.lines
                ]),
            ))
            self._posting_store.save(StoredPosting(
                description=settlement_posting.description,
                lines_json=json.dumps([
                    {"account": l.account.value, "amount": l.amount_cents, "debit": l.is_debit}
                    for l in settlement_posting.lines
                ]),
            ))

        # 3. Advance the product to SETTLED.
        product = self._products.find_by_sku(order.sku) if self._products else None
        if product is not None:
            updated = StoredProduct(
                **{**product.__dict__, "stage": Stage.SETTLED.value}
            )
            self._products.save(updated)

        self._tracer.step(
            "settlement", "settled",
            order=external_order_id,
            margin=format_brl(order.real_margin_cents),
        )
        if self._audit is not None:
            self._audit.record("settlement", {
                "order": external_order_id,
                "margin_cents": order.real_margin_cents,
            })

        return {
            "order": external_order_id,
            "margin_cents": order.real_margin_cents,
            "stage": Stage.SETTLED.value,
        }

    # ------------------------------------------------------------------
    # Shipment: DISPATCHED → DELIVERED
    # ------------------------------------------------------------------

    def check_shipment(self, external_order_id: str, shipment_id: str) -> str | None:
        """Poll a shipment; if delivered, advance the product to DELIVERED."""
        if self._shipment_checker is None:
            return None

        raw = self._shipment_checker(shipment_id)
        status = (raw.get("status") or "unknown").lower()

        if status == "delivered":
            order = self._orders.find_by_external_id(external_order_id) if self._orders else None
            if order is not None:
                product = self._products.find_by_sku(order.sku) if self._products else None
                if product is not None:
                    updated = StoredProduct(
                        **{**product.__dict__, "stage": Stage.DELIVERED.value}
                    )
                    self._products.save(updated)
                    self._tracer.step("shipment", "delivered", order=external_order_id)

        return status

    # ------------------------------------------------------------------
    # RETURN: CDC 7-day remorse — the damage is a fact, not a decision
    # ------------------------------------------------------------------

    def process_return(
        self,
        external_order_id: str,
        return_shipping_cents: int = 0,
        product_resellable: bool = True,
        commission_refunded: bool = True,
    ) -> dict | None:
        """Process a return: compute the impact and record the damage.

        The return is a FACT (CDC guarantees the buyer's right). The
        core computes the economic damage and the books record it:
        1. Rebuild the original sale's breakdown (from stored data)
        2. compute_return → margin lost, net cost, total damage
        3. posting_return → double-entry in the ledger
        4. Product stage → RETURNED

        Returns a summary dict, or None if the order is unknown.
        """
        if self._orders is None:
            return None
        order = self._orders.find_by_external_id(external_order_id)
        if order is None:
            self._tracer.step("return", "unknown_order", order=external_order_id)
            return None

        # Rebuild the original breakdown from stored data
        from ..core.formula import ReturnInputs, compute_return

        unit_cost = 0
        product = None
        if self._products is not None:
            product = self._products.find_by_sku(order.sku)
            if product is not None:
                unit_cost = product.unit_cost_cents

        snapshot = SaleSnapshot(
            sku=order.sku,
            channel=order.channel,
            external_order_id=order.external_order_id,
            unit_price_cents=order.unit_price_cents,
            quantity=order.quantity,
            unit_cost_cents=unit_cost,
            commission_cents=order.commission_cents,
        )
        breakdown = compute_margin(snapshot)

        impact = compute_return(ReturnInputs(
            original_breakdown=breakdown,
            return_shipping_cents=return_shipping_cents,
            product_resellable=product_resellable,
            commission_refunded=commission_refunded,
        ))

        # The books: the sale un-happens + the damage is recorded
        if self._posting_store is not None:
            import json

            from ..core.accounting import posting_return
            from ..core.contracts import StoredPosting

            posting = posting_return(impact, breakdown, order.sku)
            self._posting_store.save(StoredPosting(
                description=posting.description,
                lines_json=json.dumps([
                    {"account": l.account.value, "amount": l.amount_cents,
                     "debit": l.is_debit}
                    for l in posting.lines
                ]),
            ))

        # The product goes to RETURNED
        if product is not None and self._products is not None:
            self._products.save(StoredProduct(
                **{**product.__dict__, "stage": Stage.RETURNED.value}
            ))

        summary = {
            "order": external_order_id,
            "sku": order.sku,
            "margin_lost_cents": impact.margin_lost_cents,
            "net_cost_cents": impact.net_cost_cents,
            "total_damage_cents": impact.total_damage_cents,
        }
        self._tracer.step("return", "processed", **summary)
        if self._audit is not None:
            self._audit.record("return", summary)
        return summary

    # ------------------------------------------------------------------
    # RECHECK: the "verify again" doctrine — fresh costs, fresh verdict
    # ------------------------------------------------------------------

    def recheck_product(self, product: StoredProduct) -> str:
        """Re-verify an active product with FRESH supplier costs.

        The doctrine: "passou 10 min, verificou". A product that was
        healthy yesterday can be quarantined today because the
        supplier raised the price. This method:
        1. queries the supplier for the CURRENT cost
        2. rebuilds the snapshot at the registered price
        3. runs the 9-law checkpoint
        4. quarantines the product if the margin floor broke

        Returns the verdict as a string: "proceed", "recheck",
        "quarantine", or "discard".
        """
        fresh_cost = self._supplier.unit_cost_cents(product.sku) or 0

        # Use the cheaper of stored vs fresh cost? NO — the fresh cost
        # is reality; the stored cost is history. The checkpoint must
        # judge against what we would pay TODAY.
        snapshot = SaleSnapshot(
            sku=product.sku,
            channel=product.channel or "mercadolivre",
            unit_price_cents=product.suggested_price_cents,
            registered_price_cents=product.suggested_price_cents,
            quantity=1,
            unit_cost_cents=fresh_cost,
            minimum_margin_cents=self._floors.minimum_margin_cents,
            minimum_margin_percent=self._floors.marketplace_percent,
        )
        checkpoint = evaluate_checkpoint(snapshot)
        verdict = checkpoint.verdict

        # A cost spike that breaks the floor quarantines the product
        if verdict == Verdict.QUARANTINE and self._products is not None:
            self._products.save(StoredProduct(
                **{
                    **product.__dict__,
                    "stage_before_quarantine": product.stage,
                    "stage": Stage.QUARANTINED.value,
                    "unit_cost_cents": fresh_cost,
                }
            ))

        self._tracer.step(
            "recheck", product.sku,
            verdict=verdict.value,
            fresh_cost=fresh_cost,
            margin=checkpoint.breakdown.real_margin_cents,
        )
        if self._audit is not None:
            self._audit.record("recheck", {
                "sku": product.sku,
                "verdict": verdict.value,
                "fresh_cost": fresh_cost,
            })
        return verdict.value

    # ------------------------------------------------------------------
    # WEBHOOK: react to marketplace push notifications
    # ------------------------------------------------------------------

    def handle_webhook(self, payload: dict) -> str:
        """Route an ML webhook notification to the right handler.

        ML pushes: {"topic": "orders", "resource": "/orders/12345"}
        Also handles raw order payloads (sandbox/test mode).

        Returns the action taken, e.g. "order_processed",
        "shipment_delivered", "ignored".
        """
        topic = (payload.get("topic") or "").lower()
        resource = payload.get("resource") or ""

        # Topic-based notifications (production ML format)
        if topic in ("orders", "created_orders", "orders_v2"):
            order_id = resource.rsplit("/", 1)[-1] if resource else payload.get("order_id", "")
            if not order_id:
                return "ignored"
            event = self._order_event_from_notification(payload, order_id)
            if event is None:
                return "ignored"
            checkpoint = self.process_order(event)
            return f"order_processed:{checkpoint.verdict.value}"

        if topic in ("shipments", "shipments_v1"):
            order_id = payload.get("order_id", resource.rsplit("/", 1)[-1])
            shipment_id = payload.get("shipment_id", resource.rsplit("/", 1)[-1])
            status = self.check_shipment(order_id, shipment_id)
            if status == "delivered":
                result = self.settle_order(order_id)
                return "shipment_delivered" if result else "delivered_no_settlement"
            return f"shipment_status:{status}"

        # Raw order payload (sandbox mode): sku + price fields present
        if payload.get("sku") and payload.get("unit_price_cents") is not None:
            event = OrderEvent(
                external_order_id=payload.get("external_order_id", "WEBHOOK-ORDER"),
                channel=payload.get("channel", "mercadolivre"),
                sku=payload["sku"],
                quantity=payload.get("quantity", 1),
                unit_price_cents=payload["unit_price_cents"],
                commission_cents=payload.get("commission_cents", 0),
                buyer_paid_shipping_cents=payload.get("buyer_paid_shipping_cents", 0),
                fraud_flagged=payload.get("fraud_flagged", False),
            )
            checkpoint = self.process_order(event)
            return f"order_processed:{checkpoint.verdict.value}"

        return "ignored"

    def _order_event_from_notification(
        self, payload: dict, order_id: str
    ) -> OrderEvent | None:
        """Build an OrderEvent from a webhook notification.

        In production the resource URL would be fetched via the ML
        API; in sandbox mode the payload carries the data inline.
        """
        if "unit_price_cents" not in payload:
            # The notification only tells us WHERE the order is; the
            # real fetch happens in the gateway. Without inline data
            # we cannot build a snapshot — signal the caller to fetch.
            return None
        return OrderEvent(
            external_order_id=order_id,
            channel=payload.get("channel", "mercadolivre"),
            sku=payload.get("sku", ""),
            quantity=payload.get("quantity", 1),
            unit_price_cents=payload["unit_price_cents"],
            commission_cents=payload.get("commission_cents", 0),
            buyer_paid_shipping_cents=payload.get("buyer_paid_shipping_cents", 0),
            fraud_flagged=payload.get("fraud_flagged", False),
        )
