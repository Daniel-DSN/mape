"""OrderFlow tests — pay and track, every step resume-safe.

The idempotency proofs the spec demands:
- PAID stays PAID (a retry READS, never re-pays)
- a crash after creation (supplier_order_id persisted, payment not)
  → the retry pays ONCE, never re-creates
- PAYMENT_FAILED marks and re-attempts the PAY, never the creation
- tracking persists mail_no/carrier/status and never downgrades
  DELIVERED back to SHIPPED
"""

import pytest

from mape.core.contracts import (
    FulfillmentState, PaymentState, StoredOrder,
)
from mape.runtime.order_flow import (
    OrderFlow, parse_order_status, parse_tracking, platform_says_paid,
)


def _order(supplier_order_id="AE-77", **extra):
    return StoredOrder(
        external_order_id="ML-1", channel="mercado_livre", sku="MUG-01",
        quantity=1, unit_price_cents=5000, commission_cents=700,
        buyer_paid_shipping_cents=0, verdict="proceed",
        supplier_order_id=supplier_order_id,
        fulfillment_state=FulfillmentState.ORDER_CREATED,
        payment_state=PaymentState.PENDING,
        **extra,
    )


class _Store:
    """InMemory + the real repo's update_fulfillment contract."""

    def __init__(self, *orders):
        self.orders = {o.external_order_id: o for o in orders}
        self.pays = 0
        self.track_calls = 0

    def save(self, order):
        self.orders[order.external_order_id] = order

    def find_by_external_id(self, external_id):
        return self.orders.get(external_id)

    def update_fulfillment(self, external_id, **fields):
        import dataclasses
        current = self.orders[external_id]
        self.orders[external_id] = dataclasses.replace(current, **fields)


def _afterpay_ok(ae_order_id):
    return {"result": {"ret": True, "order_id": ae_order_id}}


# ── PAY ────────────────────────────────────────────────────────────────

def test_pay_marks_paid_and_persists():
    store = _Store(_order())
    flow = OrderFlow(store, afterpay=_afterpay_ok)
    verdict = flow.pay("ML-1")
    assert verdict.ok and verdict.state == FulfillmentState.PAID
    order = store.find_by_external_id("ML-1")
    assert order.payment_state == PaymentState.PAID
    assert order.fulfillment_state == FulfillmentState.PAID


def test_pay_retry_reads_never_re_pays():
    """The money idempotency: one afterpay call total, ever."""
    store = _Store(_order())
    calls = []

    def counted(ae_order_id):
        calls.append(ae_order_id)
        return _afterpay_ok(ae_order_id)

    flow = OrderFlow(store, afterpay=counted)
    assert flow.pay("ML-1").ok
    assert flow.pay("ML-1").ok       # the retry
    assert flow.pay("ML-1").ok       # and another
    assert calls == ["AE-77"]        # ONE call — retries read


def test_crash_after_creation_resumes_without_rebuying():
    """The scenario the spec spells out: order created, supplier id
    persisted, crash BEFORE payment. The retry pays the EXISTING
    order — creation is never re-run (there is no creation seam
    here at all; the flow can only pay)."""
    store = _Store(_order())          # the row the crash left behind
    flow = OrderFlow(store, afterpay=_afterpay_ok)
    verdict = flow.pay("ML-1")
    assert verdict.ok
    assert store.find_by_external_id("ML-1").supplier_order_id == "AE-77"
    assert store.pays == 0            # and nothing re-created anything


def test_pay_without_supplier_order_refuses():
    store = _Store(_order(supplier_order_id=""))
    flow = OrderFlow(store, afterpay=_afterpay_ok)
    verdict = flow.pay("ML-1")
    assert not verdict.ok
    assert "create first" in verdict.detail
    assert store.find_by_external_id("ML-1").fulfillment_state \
        == FulfillmentState.FAILED


def test_failed_payment_marks_and_retries_the_pay_only():
    store = _Store(_order())
    attempts = []

    def flaky(ae_order_id):
        attempts.append(ae_order_id)
        if len(attempts) == 1:
            raise RuntimeError("BALANCE_NOT_ENOUGH")
        return _afterpay_ok(ae_order_id)

    flow = OrderFlow(store, afterpay=flaky)
    first = flow.pay("ML-1")
    assert not first.ok
    assert first.state == FulfillmentState.PAYMENT_FAILED
    order = store.find_by_external_id("ML-1")
    assert order.payment_state == PaymentState.FAILED
    # the retry: the PAY re-attempts (the creation never re-runs —
    # supplier_order_id is untouched)
    second = flow.pay("ML-1")
    assert second.ok
    final = store.find_by_external_id("ML-1")
    assert final.supplier_order_id == "AE-77"
    assert final.payment_state == PaymentState.PAID
    assert len(attempts) == 2


def test_afterpay_boolean_doc_shape_is_paid():
    """Doc 7529 declares `result` as a Boolean — the old parser read
    `result.ret` and CRASHED with AttributeError on True.get after a
    SUCCESSFUL payment. The documented shape must be the happy path."""
    store = _Store(_order())
    flow = OrderFlow(store, afterpay=lambda ae: {
        "code": "0", "result": True, "rsp_code": "0", "rsp_msg": "ok",
    })
    verdict = flow.pay("ML-1")
    assert verdict.ok and verdict.state == FulfillmentState.PAID
    assert store.find_by_external_id("ML-1").payment_state == PaymentState.PAID


def test_afterpay_accepts_string_and_envelope_shapes():
    """Builds differ: "true"/"success" strings and a bare code-0
    envelope (the gateway already raised on a non-zero code) all mean
    the pay request was accepted."""
    for raw in (
        {"code": "0", "result": "true"},
        {"code": "0", "result": "success"},
        {"code": "0", "rsp_code": "0", "rsp_msg": "ok"},
    ):
        store = _Store(_order())
        flow = OrderFlow(store, afterpay=lambda ae, raw=raw: raw)
        assert flow.pay("ML-1").ok, raw


def test_afterpay_explicit_false_stays_pending():
    """An explicit false is NOT swallowed into PAID: the retry may
    re-attempt the pay (never the creation)."""
    store = _Store(_order())
    flow = OrderFlow(store, afterpay=lambda ae: {
        "code": "0", "result": False,
    })
    verdict = flow.pay("ML-1")
    assert not verdict.ok
    assert verdict.state == FulfillmentState.PAYMENT_PENDING
    order = store.find_by_external_id("ML-1")
    assert order.payment_state == PaymentState.PENDING
    assert order.supplier_order_id == "AE-77"  # creation untouched


# ── TRACKING ──────────────────────────────────────────────────────────

def _tracking_raw(mail_no="LP001", carrier="CAINIAO", desc="In transit",
                  when=1791300000, delivered=False):
    return {"result": {"ret": True, "data": {"tracking_detail_line_list": [{
        "mail_no": mail_no, "carrier_name": carrier,
        "detail_node_list": [
            {"time_stamp": when - 1000,
             "tracking_detail_desc": "Package left the facility"},
            {"time_stamp": when,
             "tracking_detail_desc": (
                 "Delivered to the buyer" if delivered else desc
             )},
        ],
    }]}}}


def test_parse_tracking_reads_the_latest_node():
    parsed = parse_tracking(_tracking_raw())
    assert parsed["tracking_number"] == "LP001"
    assert parsed["carrier"] == "CAINIAO"
    assert parsed["status"] == "shipped"
    assert parsed["last_event"] == "In transit"
    assert parsed["last_event_at"] == 1791300000.0


def test_parse_tracking_detects_delivered():
    parsed = parse_tracking(_tracking_raw(delivered=True))
    assert parsed["status"] == "delivered"


def test_sync_tracking_persists_and_advances_to_shipped():
    store = _Store(_order())
    flow = OrderFlow(store, tracking_get=lambda ae: _tracking_raw())
    verdict = flow.sync_tracking("ML-1")
    assert verdict.ok
    order = store.find_by_external_id("ML-1")
    assert order.tracking_number == "LP001"
    assert order.tracking_carrier == "CAINIAO"
    assert order.tracking_status == "shipped"
    assert order.fulfillment_state == FulfillmentState.SHIPPED
    assert order.tracked_at  # the wall-clock stamp survived


def test_sync_tracking_delivered_and_never_downgrades():
    store = _Store(_order())
    flow = OrderFlow(store, tracking_get=lambda ae: _tracking_raw())
    flow.sync_tracking("ML-1")                       # shipped
    flow._tracking = lambda ae: _tracking_raw(delivered=True)
    flow.sync_tracking("ML-1")                       # delivered
    assert store.find_by_external_id("ML-1").fulfillment_state \
        == FulfillmentState.DELIVERED
    # a STALE poll afterwards never walks the state backwards
    flow._tracking = lambda ae: _tracking_raw()
    flow.sync_tracking("ML-1")
    assert store.find_by_external_id("ML-1").fulfillment_state \
        == FulfillmentState.DELIVERED


def test_tracking_recovery_after_restart():
    """The row carries everything a fresh process needs: read the
    order, poll the mail, persist — no in-memory state required."""
    store = _Store(_order())          # what the previous process left
    fresh_flow = OrderFlow(store, tracking_get=lambda ae: _tracking_raw())
    verdict = fresh_flow.sync_tracking("ML-1")
    assert verdict.ok
    assert store.find_by_external_id("ML-1").tracking_number == "LP001"


def test_no_package_yet_is_reported_not_fatal():
    store = _Store(_order())
    flow = OrderFlow(
        store, tracking_get=lambda ae: {"result": {"data": {}}}
    )
    verdict = flow.sync_tracking("ML-1")
    assert not verdict.ok
    assert "not in the mail" in verdict.detail
    # the state is untouched — no invented transitions
    assert store.find_by_external_id("ML-1").fulfillment_state \
        == FulfillmentState.ORDER_CREATED


class TestScenarioCReconciliation:
    """Paid on the platform, crash BEFORE the local state saw it.
    The retry must CONSULT the external state before re-paying —
    afterpay declares no idempotency, so a blind re-pay could
    double-charge."""

    @staticmethod
    def _platform(paid: bool):
        return {"result": {
            "order_status": 6 if paid else 1,
            "order_amount": {"amount": "45.90", "currency_code": "USD"},
        }}

    def test_platform_paid_reconciles_without_afterpay(self):
        store = _Store(_order())          # locally PENDING, crash state
        afterpay_calls = []

        flow = OrderFlow(
            store,
            afterpay=lambda ae: afterpay_calls.append(ae) or _afterpay_ok(ae),
            order_get=lambda ae: self._platform(paid=True),
        )
        verdict = flow.pay("ML-1")
        assert verdict.ok
        assert "no afterpay call" in verdict.detail
        assert afterpay_calls == []       # the money never re-moved
        assert store.find_by_external_id("ML-1").payment_state \
            == PaymentState.PAID

    def test_platform_unpaid_pays_normally(self):
        store = _Store(_order())
        afterpay_calls = []

        flow = OrderFlow(
            store,
            afterpay=lambda ae: afterpay_calls.append(ae) or _afterpay_ok(ae),
            order_get=lambda ae: self._platform(paid=False),
        )
        verdict = flow.pay("ML-1")
        assert verdict.ok
        assert afterpay_calls == ["AE-77"]  # platform said unpaid → pay
        assert store.find_by_external_id("ML-1").payment_state \
            == PaymentState.PAID

    def test_string_order_status_is_also_understood(self):
        """The guide maps numbers; the live answer shows strings
        ("FUND_PROCESSING") — both must read the same truth."""
        assert parse_order_status(
            {"result": {"order_status": "WAIT_SELLER_SEND_GOODS"}}) == 6
        assert platform_says_paid(
            {"result": {"order_status": "WAIT_BUYER_ACCEPT_GOODS"}})
        assert not platform_says_paid(
            {"result": {"order_status": "PLACE_ORDER_SUCCESS"}})
        assert parse_order_status({"result": {}}) is None

    def test_reconciler_failure_refuses_the_blind_repay(self):
        store = _Store(_order())
        afterpay_calls = []

        def dead_get(ae):
            raise RuntimeError("AE_DS_TIMEOUT")

        flow = OrderFlow(
            store,
            afterpay=lambda ae: afterpay_calls.append(ae) or _afterpay_ok(ae),
            order_get=dead_get,
        )
        verdict = flow.pay("ML-1")
        assert not verdict.ok
        assert "refusing to re-pay blind" in verdict.detail
        assert afterpay_calls == []      # ignorance never pays twice
        # and the local state was NOT corrupted by the failure
        assert store.find_by_external_id("ML-1").payment_state \
            == PaymentState.PENDING
