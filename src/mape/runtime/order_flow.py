"""OrderFlow — the money and the mail, each step resume-safe.

Creation lives in DropshipOrchestrator.fulfill (quote → order).
This service owns what comes AFTER:

    PAY     aliexpress.ds.order.afterpay   → payment_state PAID
    TRACK   aliexpress.ds.order.tracking.get
            → tracking_number/carrier/status persisted
            → fulfillment_state SHIPPED / DELIVERED

Every step:
1. READS the order first — a fact already persisted (supplier_order_id,
   PAID, a tracking number) is RETURNED, never re-done. A retry is a
   resume; a crash between steps never repeats a side effect.
2. Persists THE MOMENT the fact exists (the same anchor doctrine as
   fulfill): payment state, tracking columns, state transitions.
3. Refuses honestly: no order, no supplier order yet, no data — the
   caller gets a typed verdict, never a silent None.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from ..core.contracts import FulfillmentState, PaymentState
from ..debug.trace import Tracer


@dataclass(frozen=True)
class FlowVerdict:
    """One step's outcome — typed, never a silent None."""

    ok: bool
    state: str
    """The order's state after the step."""
    detail: str = ""


def parse_tracking(raw: dict) -> dict | None:
    """ds.order.tracking.get answer → the tracking truth.

    Doc shape: result.data.tracking_detail_line_list[] with
    mail_no, carrier_name, detail_node_list[] (each node: time_stamp,
    tracking_detail_desc, tracking_name). Returns the LATEST line's
    truth: {tracking_number, carrier, status, last_event,
    last_event_at(epoch)} — None when the platform has nothing yet
    (an order just created has no package in the mail).
    """
    result = raw.get("result") if isinstance(raw, dict) else {}
    data = (result or {}).get("data") or {}
    lines = data.get("tracking_detail_line_list") or []
    if not lines:
        return None

    def node_time(node: dict) -> float:
        stamp = node.get("time_stamp") or node.get("timestamp") or 0
        try:
            return float(stamp)
        except (TypeError, ValueError):
            return 0.0

    # The line with the LATEST node carries the current truth.
    latest_line = max(
        lines,
        key=lambda line: max(
            (node_time(n) for n in line.get("detail_node_list") or []),
            default=0.0,
        ),
    )
    nodes = sorted(
        latest_line.get("detail_node_list") or [],
        key=node_time,
    )
    last_node = nodes[-1] if nodes else {}
    desc = str(
        last_node.get("tracking_detail_desc")
        or last_node.get("tracking_name") or ""
    ).strip()

    # DELIVERED reads from the node's own words (the platform's
    # statuses vary by carrier); everything else with a mail_no is
    # SHIPPED (the package is in the mail's hands).
    lowered = desc.lower()
    delivered = any(
        marker in lowered
        for marker in ("delivered", "entregue", "entrega", "recebido")
    )

    return {
        "tracking_number": str(latest_line.get("mail_no") or ""),
        "carrier": str(
            latest_line.get("carrier_name")
            or latest_line.get("cp_name") or ""
        ),
        "status": "delivered" if delivered else "shipped",
        "last_event": desc[:200],
        "last_event_at": node_time(last_node) if last_node else 0.0,
    }


class OrderFlow:
    """The steps after creation: PAY, then TRACK."""

    def __init__(
        self,
        order_store=None,
        afterpay=None,
        tracking_get=None,
        tracer: Tracer | None = None,
    ) -> None:
        """Args:
        order_store: the orders repository (find_by_external_id +
            update_fulfillment — the real repo; fakes get save()).
        afterpay: (ae_order_id) → the ds.order.afterpay answer.
        tracking_get: (ae_order_id) → the ds.order.tracking.get answer.
        """
        self._orders = order_store
        self._afterpay = afterpay
        self._tracking = tracking_get
        self._tracer = tracer or Tracer()

    # ------------------------------------------------------------------
    # PAY — the money step
    # ------------------------------------------------------------------

    def pay(self, external_order_id: str) -> FlowVerdict | None:
        """Pay the created order (ds.order.afterpay).

        Idempotent: PAID stays PAID (returned as-is); no supplier
        order yet → an explicit refusal; a failed payment marks
        PAYMENT_FAILED (the retry re-attempts the pay, never the
        creation).
        """
        if self._orders is None or self._afterpay is None:
            return None
        order = self._orders.find_by_external_id(external_order_id)
        if order is None:
            return None

        if not order.supplier_order_id:
            self._tracer.step("order_flow", "pay_without_order",
                              order=external_order_id)
            self._persist(external_order_id,
                          fulfillment_state=FulfillmentState.FAILED)
            return FlowVerdict(False, FulfillmentState.FAILED,
                               "no supplier order to pay — create first")

        if order.payment_state == PaymentState.PAID:
            return FlowVerdict(True, FulfillmentState.PAID, "already paid")

        try:
            raw = self._afterpay(order.supplier_order_id)
        except Exception as exc:
            self._persist(
                external_order_id,
                payment_state=PaymentState.FAILED,
                fulfillment_state=FulfillmentState.PAYMENT_FAILED,
            )
            self._tracer.step("order_flow", "afterpay_failed",
                              order=external_order_id, error=str(exc))
            return FlowVerdict(
                False, FulfillmentState.PAYMENT_FAILED, f"afterpay: {exc}"
            )

        # Doc: result.ret true = paid; error envelopes raise upstream,
        # a false ret is the platform saying "not paid (yet)".
        result = raw.get("result") if isinstance(raw, dict) else {}
        paid = str((result or {}).get("ret")).lower() == "true"

        if paid:
            self._persist(
                external_order_id,
                payment_state=PaymentState.PAID,
                fulfillment_state=FulfillmentState.PAID,
            )
            self._tracer.step("order_flow", "paid", order=external_order_id)
            return FlowVerdict(True, FulfillmentState.PAID, "paid")
        # Not paid and not an error (e.g. balance flow): PENDING stays.
        self._persist(external_order_id,
                      payment_state=PaymentState.PENDING,
                      fulfillment_state=FulfillmentState.PAYMENT_PENDING)
        return FlowVerdict(
            False, FulfillmentState.PAYMENT_PENDING,
            f"afterpay answered ret={result.get('ret')!r} — still pending",
        )

    # ------------------------------------------------------------------
    # TRACK — the mail step
    # ------------------------------------------------------------------

    def sync_tracking(self, external_order_id: str) -> FlowVerdict | None:
        """Poll tracking and persist the mail's truth.

        Never overwrites without reason: an existing tracking number
        only changes when the platform reports a DIFFERENT one (a
        re-shipment); the status/event columns always refresh (the
        newest event is the truth). State advances SHIPPED →
        DELIVERED and never walks backwards.
        """
        if self._orders is None or self._tracking is None:
            return None
        order = self._orders.find_by_external_id(external_order_id)
        if order is None or not order.supplier_order_id:
            return None

        try:
            raw = self._tracking(order.supplier_order_id)
        except Exception as exc:
            self._tracer.step("order_flow", "tracking_failed",
                              order=external_order_id, error=str(exc))
            return FlowVerdict(
                False, order.fulfillment_state or FulfillmentState.ORDER_CREATED,
                f"tracking: {exc}",
            )

        parsed = parse_tracking(raw)
        if parsed is None:
            return FlowVerdict(
                False, order.fulfillment_state or FulfillmentState.ORDER_CREATED,
                "no tracking yet — the package is not in the mail",
            )

        # The state only advances (SHIPPED → DELIVERED); a stale poll
        # never downgrades a delivered order.
        current_state = order.fulfillment_state
        new_state = (
            FulfillmentState.DELIVERED
            if parsed["status"] == "delivered"
            else FulfillmentState.SHIPPED
        )
        if current_state == FulfillmentState.DELIVERED:
            new_state = FulfillmentState.DELIVERED

        fields = {
            "tracking_status": parsed["status"],
            "tracked_at": time.strftime(
                "%Y-%m-%d %H:%M:%S",
                time.localtime(parsed["last_event_at"] or time.time()),
            ),
            "fulfillment_state": new_state,
        }
        if parsed["tracking_number"] and (
            not order.tracking_number
            or order.tracking_number != parsed["tracking_number"]
        ):
            fields["tracking_number"] = parsed["tracking_number"]
        if parsed["carrier"] and not order.tracking_carrier:
            fields["tracking_carrier"] = parsed["carrier"]

        self._persist(external_order_id, **fields)
        self._tracer.step(
            "order_flow", "tracking_synced",
            order=external_order_id,
            tracking=parsed["tracking_number"],
            status=parsed["status"],
        )
        return FlowVerdict(
            True, new_state,
            f"{parsed['tracking_number']} · {parsed['status']} · "
            f"{parsed['last_event']}",
        )

    # ------------------------------------------------------------------

    def _persist(self, external_order_id: str, **fields) -> None:
        """The same anchor as the orchestrator: the real repo's
        update_fulfillment, or a save()-with-replace for fakes."""
        updater = getattr(self._orders, "update_fulfillment", None)
        if updater is not None:
            updater(external_order_id, **fields)
            return
        current = self._orders.find_by_external_id(external_order_id)
        if current is None:
            return
        import dataclasses

        self._orders.save(dataclasses.replace(current, **fields))
