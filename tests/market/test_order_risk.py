"""Seller-side order risk — disputes, funds and freezes.

What is pinned here, because each of these was invisible to Mape:

- `issue_status = IN_ISSUE` means the platform may take the money back,
  so the margin we recorded is not yet the seller's. That is a fact
  worth persisting, not a status decoration.
- A query that FAILS must not write an empty string. Empty is how
  "no dispute" is spelled, and writing it after a failed query
  manufactures safety.
- A dispute does not change the order's fulfillment state. It changes
  whether the margin holds; reporting it as a flow failure would be a
  category error the reader cannot act on.
"""

import dataclasses

import pytest

from mape.core.contracts import FulfillmentState, StoredOrder
from mape.gateway.aliexpress import AliexpressApiError
from mape.market.order_risk import (
    FUND_NOT_PAY, FUND_PAY_SUCCESS, FROZEN_ACTIVE, FROZEN_NONE,
    ISSUE_CLOSED, ISSUE_NONE, ISSUE_OPEN, LOAN_WAIT, OrderRisk,
    assess, parse_order_risk,
)
from mape.runtime.order_flow import FlowVerdict, OrderFlow


# ── parsing ────────────────────────────────────────────────────────────

def test_parse_reads_the_three_states_that_move_money():
    raw = {"code": "0", "result": {"order": {
        "order_id": 123,
        "order_status": "WAIT_SELLER_SEND_GOODS",
        "fund_status": "PAY_SUCCESS",
        "issue_status": "IN_ISSUE",
        "frozen_status": "IN_FROZEN",
        "loan_status": "wait_loan",
    }}}
    risk = parse_order_risk(raw)
    assert risk.known is True
    assert risk.fund_status == FUND_PAY_SUCCESS
    assert risk.issue_status == ISSUE_OPEN
    assert risk.disputed and risk.frozen and risk.at_risk


def test_an_unanswerable_query_is_unknown_not_safe():
    """The one that matters: an empty state must never read as 'no
    dispute'."""
    for raw in ({}, {"result": {}}, {"code": "0"}, None):
        risk = parse_order_risk(raw, order_id="123")
        assert risk.known is False
        assert risk.disputed is False
        # ...and the verdict must say the margin is UNCONFIRMED
        verdict = assess(risk, realized_margin_cents=4500)
        assert verdict.margin_holds is False
        assert verdict.kind == "UNKNOWN"
        assert "NÃO" in verdict.reason or "não" in verdict.reason


def test_the_order_list_envelope_is_accepted_too():
    raw = {"result": {"order_list": [
        {"order_id": 1, "fund_status": "PAY_SUCCESS"},
        {"order_id": 2, "fund_status": "NOT_PAY"},
    ]}}
    assert parse_order_risk(raw).fund_status == "PAY_SUCCESS"
    assert parse_order_risk({"result": {"order_list": [{"order_id": 9}]}},
                            order_id="9").order_id == "9"


# ── assessment ─────────────────────────────────────────────────────────

def test_a_dispute_means_the_margin_is_not_the_sellers_yet():
    risk = OrderRisk("1", fund_status=FUND_PAY_SUCCESS, issue_status=ISSUE_OPEN)
    verdict = assess(risk, realized_margin_cents=4500)
    assert verdict.margin_holds is False
    assert verdict.kind == "DISPUTE"
    assert verdict.at_risk_cents == 4500


def test_a_closed_dispute_is_not_a_dispute():
    risk = OrderRisk("1", fund_status=FUND_PAY_SUCCESS,
                     issue_status=ISSUE_CLOSED)
    assert assess(risk, 4500).margin_holds is True


def test_frozen_funds_are_not_in_the_pocket_yet():
    risk = OrderRisk("1", fund_status=FUND_PAY_SUCCESS,
                     frozen_status=FROZEN_ACTIVE)
    verdict = assess(risk, 4500)
    assert verdict.margin_holds is False
    assert verdict.kind == "FROZEN"


def test_a_loan_not_released_counts_as_frozen():
    """loan_status carries the same fact in another field; reading only
    frozen_status would miss it."""
    risk = OrderRisk("1", fund_status=FUND_PAY_SUCCESS, loan_status=LOAN_WAIT)
    assert assess(risk, 4500).kind == "FROZEN"


def test_paid_unfrozen_undisputed_is_the_only_clear_state():
    risk = OrderRisk("1", fund_status=FUND_PAY_SUCCESS, issue_status=ISSUE_NONE,
                     frozen_status=FROZEN_NONE)
    verdict = assess(risk, 4500)
    assert verdict.margin_holds is True
    assert verdict.kind == "CLEAR"


def test_unpaid_is_a_theoretical_margin():
    risk = OrderRisk("1", fund_status=FUND_NOT_PAY)
    verdict = assess(risk, 4500)
    assert verdict.margin_holds is False
    assert verdict.kind == "UNPAID"


def test_a_dispute_outranks_an_unpaid_flag():
    """The most actionable fact wins the reason field."""
    risk = OrderRisk("1", fund_status=FUND_NOT_PAY, issue_status=ISSUE_OPEN)
    assert assess(risk, 4500).kind == "DISPUTE"


# ── the flow step ──────────────────────────────────────────────────────

def _order(**extra):
    fields = dict(
        external_order_id="ML-1", channel="mercado_livre", sku="MUG-01",
        quantity=1, unit_price_cents=5000, commission_cents=700,
        buyer_paid_shipping_cents=0, verdict="proceed",
        supplier_order_id="AE-77",
        fulfillment_state=FulfillmentState.SHIPPED,
        payment_state="paid", realized_margin_cents=4500,
    )
    fields.update(extra)
    return StoredOrder(**fields)


class _Store:
    def __init__(self, order):
        self.order = order
        self.updates: list[dict] = []

    def find_by_external_id(self, external_order_id):
        return self.order if self.order else None

    def update_fulfillment(self, external_order_id, **fields):
        self.updates.append(fields)
        self.order = dataclasses.replace(self.order, **fields)

    def save(self, order):
        self.order = order


def test_the_three_states_are_written_to_the_row():
    store = _Store(_order())
    flow = OrderFlow(store, risk_get=lambda ae: {"result": {"order": {
        "order_id": 77, "fund_status": "PAY_SUCCESS",
        "issue_status": "IN_ISSUE", "frozen_status": "NO_FROZEN",
    }}})
    verdict = flow.sync_risk("ML-1")
    assert verdict is not None
    assert store.order.issue_status == "IN_ISSUE"
    assert store.order.fund_status == "PAY_SUCCESS"
    assert store.order.frozen_status == "NO_FROZEN"


def test_a_failed_query_writes_nothing_at_all():
    """Writing '' on a failed query would spell 'no dispute' — the
    exact lie this step exists to prevent."""
    store = _Store(_order())

    def boom(ae_order_id):
        raise AliexpressApiError("system error", category="SYSTEM")

    flow = OrderFlow(store, risk_get=boom)
    verdict = flow.sync_risk("ML-1")
    assert verdict.ok is False
    assert store.updates == []
    assert store.order.issue_status == ""


def test_an_unreadable_answer_also_writes_nothing():
    store = _Store(_order())
    flow = OrderFlow(store, risk_get=lambda ae: {"code": "0"})
    verdict = flow.sync_risk("ML-1")
    assert verdict.ok is False
    assert store.updates == []


def test_a_dispute_does_not_rewrite_the_fulfillment_state():
    """The order IS shipped; the margin is what's in doubt. Reporting a
    dispute as a flow failure is a category error the reader cannot act
    on."""
    store = _Store(_order())
    flow = OrderFlow(store, risk_get=lambda ae: {"result": {"order": {
        "issue_status": "IN_ISSUE", "fund_status": "PAY_SUCCESS",
    }}})
    verdict = flow.sync_risk("ML-1")
    assert verdict.state == FulfillmentState.SHIPPED
    assert verdict.ok is False
    assert "DISPUTA" in verdict.detail


def test_without_a_risk_reader_the_step_is_absent_not_false():
    store = _Store(_order())
    assert OrderFlow(store).sync_risk("ML-1") is None


def test_a_risk_reader_without_a_store_is_absent():
    flow = OrderFlow(None, risk_get=lambda ae: {})
    assert flow.sync_risk("ML-1") is None


def test_an_order_with_no_ae_order_is_refused_explicitly():
    store = _Store(_order(supplier_order_id=""))
    flow = OrderFlow(store, risk_get=lambda ae: {})
    verdict = flow.sync_risk("ML-1")
    assert verdict.ok is False
    assert "create first" in verdict.detail
    assert store.updates == []


def test_running_it_twice_is_idempotent_in_what_it_stores():
    """It READS the platform and writes the state, so a second run
    costs one call and changes nothing."""
    store = _Store(_order())
    answer = {"result": {"order": {"issue_status": "NO_ISSUE",
                                   "fund_status": "PAY_SUCCESS",
                                   "frozen_status": "NO_FROZEN"}}}
    flow = OrderFlow(store, risk_get=lambda ae: answer)
    first = flow.sync_risk("ML-1")
    snapshot = (store.order.issue_status, store.order.frozen_status,
                store.order.fund_status)
    second = flow.sync_risk("ML-1")
    assert first.ok and second.ok
    assert snapshot == (store.order.issue_status, store.order.frozen_status,
                        store.order.fund_status)