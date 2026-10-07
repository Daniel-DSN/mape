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


def afterpay_paid(raw: dict) -> bool:
    """True when the ds.order.afterpay answer confirms the payment.

    Shape-honest: the doc (7529) declares ``result`` as a Boolean
    while builds also answer a string or a dict wrapper — the old
    parser read ``result.ret`` and CRASHED on the documented boolean
    (``True.get`` → AttributeError after a SUCCESSFUL payment).

    Rules:
    - an explicit false-ish flag (False / "false" / "0" / "no") → NOT paid
    - an explicit true-ish flag ("true" / "success" / "ok" / "1") → paid
    - no flag at all after the gateway accepted the envelope (code 0)
      → the pay request was accepted → paid
    """
    if not isinstance(raw, dict):
        return False
    result = raw.get("result")
    if isinstance(result, dict):
        for key in ("ret", "success", "is_success", "paid"):
            if key in result:
                value = str(result[key]).strip().lower()
                if value in ("false", "0", "no", "fail", "failed"):
                    return False
                if value in ("true", "1", "yes", "success", "ok"):
                    return True
        result = None  # wrapper without a flag: the envelope code decides
    if isinstance(result, bool):
        return result
    if result is not None and str(result).strip():
        value = str(result).strip().lower()
        if value in ("false", "0", "no", "fail", "failed"):
            return False
        if value in ("true", "1", "yes", "success", "ok"):
            return True
        # An unrecognized non-empty value: fall through to the code —
        # the gateway already raised on a non-zero platform code.
    code = str(raw.get("rsp_code") or raw.get("code") or "")
    return code in ("0", "200")


def parse_order_status(raw: dict) -> int | None:
    """trade.ds.order.get answer → the canonical order_status NUMBER.

    The guide's map (ORDER_GUIDE.md — both forms appear in the wild):
        1 PLACE_ORDER_SUCCESS   — created, awaiting payment
        2 PAYMENT_PROCESSING    — payment in flight
        3 WAIT_SELLER_EXAMINE_MONEY
        4 RISK_CONTROL / 5 RISK_CONTROL_HOLD
        6 WAIT_SELLER_SEND_GOODS — PAID (seller must ship)
        7 SELLER_PART_SEND_GOODS
        8 WAIT_BUYER_ACCEPT_GOODS
        9 FINISH
        10 IN_CANCEL
    None when the answer carries no status (not indexed yet).
    """
    result = raw.get("result") if isinstance(raw, dict) else {}
    if not isinstance(result, dict):
        return None
    raw_status = result.get("order_status")

    _STRING_MAP = {
        "PLACE_ORDER_SUCCESS": 1,
        "PAYMENT_PROCESSING": 2,
        "WAIT_SELLER_EXAMINE_MONEY": 3,
        "RISK_CONTROL": 4,
        "RISK_CONTROL_HOLD": 5,
        "WAIT_SELLER_SEND_GOODS": 6,
        "SELLER_PART_SEND_GOODS": 7,
        "WAIT_BUYER_ACCEPT_GOODS": 8,
        "FINISH": 9,
        "IN_CANCEL": 10,
    }
    if isinstance(raw_status, bool) or raw_status in (None, ""):
        return None
    if isinstance(raw_status, (int, float)):
        return int(raw_status)
    as_string = str(raw_status).strip().upper()
    if as_string.isdigit():
        return int(as_string)
    return _STRING_MAP.get(as_string)


def platform_says_paid(raw: dict) -> bool:
    """True when the platform's own state says the money landed:
    order_status ≥ 6 (WAIT_SELLER_SEND_GOODS and beyond — the seller
    OWES a shipment, which only happens after payment)."""
    status = parse_order_status(raw)
    return status is not None and status >= 6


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
        order_get=None,
        risk_get=None,
        tracer: Tracer | None = None,
    ) -> None:
        """Args:
        order_store: the orders repository (find_by_external_id +
            update_fulfillment — the real repo; fakes get save()).
        afterpay: (ae_order_id) → the ds.order.afterpay answer.
        tracking_get: (ae_order_id) → the ds.order.tracking.get answer.
        order_get: (ae_order_id) → the trade.ds.order.get answer —
            the SCENARIO C reconciler: before re-paying a
            locally-unpaid order, the platform's own order_status is
            the truth (≥ 6 = paid → no afterpay call, ever).
        risk_get: (ae_order_id) → the trade.redefining
            .findorderbaseinfo answer. The seller-side books: a dispute
            in IN_ISSUE means the money can come back, and that is not
            anywhere in the row until this runs.
        """
        self._orders = order_store
        self._afterpay = afterpay
        self._tracking = tracking_get
        self._order_get = order_get
        self._risk_get = risk_get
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

        # ── SCENARIO C reconciliation: the money may have LANDED on
        # the platform while we crashed before persisting it. Re-pay
        # blind and a non-idempotent gateway could double-charge —
        # the doc declares NO idempotency for afterpay. So when a
        # reconciler is wired, ASK the platform first: order_status
        # ≥ 6 (WAIT_SELLER_SEND_GOODS+) = paid → persist locally and
        # NEVER call afterpay.
        if self._order_get is not None:
            try:
                platform_raw = self._order_get(order.supplier_order_id)
            except Exception as exc:
                # The reconciler failing is NOT license to re-pay
                # blind — surface it and let the caller decide.
                self._tracer.step("order_flow", "reconcile_failed",
                                  order=external_order_id, error=str(exc))
                return FlowVerdict(
                    False, order.fulfillment_state,
                    f"cannot reconcile platform state — {exc} "
                    "(refusing to re-pay blind)",
                )
            if platform_says_paid(platform_raw):
                self._persist(
                    external_order_id,
                    payment_state=PaymentState.PAID,
                    fulfillment_state=FulfillmentState.PAID,
                )
                self._tracer.step("order_flow", "reconciled_paid",
                                  order=external_order_id)
                return FlowVerdict(
                    True, FulfillmentState.PAID,
                    "reconciled: the platform already shows PAID "
                    "(order_status ≥ 6) — no afterpay call",
                )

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

        # Doc: the response is {result: Boolean|String|{...}, code,
        # rsp_code, rsp_msg} — afterpay_paid() reads every shape; the
        # gateway already raised on a non-zero platform code.
        paid = afterpay_paid(raw)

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
            f"afterpay not confirmed: {str(raw)[:200]}",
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

    # ------------------------------------------------------------------
    # RISK — the seller-side books
    # ------------------------------------------------------------------

    def sync_risk(self, external_order_id: str) -> FlowVerdict | None:
        """Reconcile the order against the platform's seller-side books.

        The DS endpoints know whether we shipped. Only
        `trade.redefining.findorderbaseinfo` knows whether the money is
        there and whether a dispute can take it back. So this writes
        three facts the order row cannot derive on its own:

          issue_status  — IN_ISSUE means the recorded margin is not yet
                          the seller's
          frozen_status — funds held by the platform
          fund_status   — whether the payment actually arrived

        Idempotent: it reads the platform and writes the state, so
        running it twice costs one extra call and changes nothing.
        A query that cannot be answered leaves the row UNTOUCHED and
        reports unknown — never writes an empty string, which would
        read as "no dispute" when the truth is "we did not ask".
        """
        if self._orders is None or self._risk_get is None:
            return None
        order = self._orders.find_by_external_id(external_order_id)
        if order is None:
            return None
        if not order.supplier_order_id:
            return FlowVerdict(
                False, FulfillmentState.FAILED,
                "no AE order to check — create first",
            )

        from ..market.order_risk import assess, parse_order_risk

        try:
            raw = self._risk_get(order.supplier_order_id)
        except Exception as exc:
            # An unknown state is not a safe state: report, change nothing.
            self._tracer.step("order_flow", "risk_unknown",
                              order=external_order_id, error=str(exc)[:120])
            return FlowVerdict(
                False, order.fulfillment_state,
                f"risco não verificado: {str(exc)[:120]}",
            )

        risk = parse_order_risk(raw, order_id=order.supplier_order_id)
        if not risk.known:
            self._tracer.step("order_flow", "risk_unknown",
                              order=external_order_id)
            return FlowVerdict(
                False, order.fulfillment_state,
                "estado do pedido ilegível — margem não confirmada",
            )

        self._persist(
            external_order_id,
            issue_status=risk.issue_status,
            frozen_status=risk.frozen_status,
            fund_status=risk.fund_status,
        )
        verdict = assess(risk, order.realized_margin_cents)
        self._tracer.step(
            "order_flow", "risk",
            order=external_order_id, kind=verdict.kind,
            issue=risk.issue_status, fund=risk.fund_status,
        )
        # A dispute does not change the ORDER's fulfillment state — it
        # changes whether the margin holds. Reporting it as a flow
        # failure would be a category error the reader cannot act on.
        return FlowVerdict(
            verdict.margin_holds, order.fulfillment_state,
            f"{risk.summary} | {verdict.reason}",
        )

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
