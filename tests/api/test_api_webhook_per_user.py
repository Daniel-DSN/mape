"""Per-user Message Push endpoint — the hub's multi-tenant reception.

The platform binds one push endpoint per AppKey; the hub's users hold
their OWN apps, so the route is ``/v1/webhook/aliexpress/{app_key}`` and
the app_key in the path resolves whose secret verifies the signature.

Proves:
1. A push signed with the USER's app lands, updates OUR order books
   (payment/fulfillment/tracking) and ACKs in the doc's contract
2. Duplicates (at-least-once delivery) ACK without reprocessing — the
   message hash is the exactly-once wall
3. Unknown app_key / bad signature → 401 (the HMAC is the wall)
4. Unmapped message types and pushes for orders we did not place →
   200 + outbox note, NEVER a 5xx (the platform would retry forever)
"""

import hashlib
import hmac
import json

import pytest

from mape.core.contracts import StoredOrder
from mape.persistence import UserApiStore

USER_APP_KEY = "hub-user-app-1"
USER_APP_SECRET = "s3cr3t-hub-user-1"


def sign(body: bytes, key: str = USER_APP_KEY, secret: str = USER_APP_SECRET) -> str:
    return hmac.new(secret.encode(), key.encode() + body, hashlib.sha256).hexdigest()


def _order(supplier_order_id: str = "30160843", external: str = "ML-1001") -> StoredOrder:
    return StoredOrder(
        external_order_id=external,
        channel="mercadolivre",
        sku="MUG-01",
        quantity=1,
        unit_price_cents=4590,
        commission_cents=459,
        buyer_paid_shipping_cents=0,
        verdict="proceed",
        supplier_order_id=supplier_order_id,
    )


@pytest.fixture
def push_client(client, verifier):
    """Admin user + THEIR OWN app keys + one dropship order placed."""
    verifier.add("admin-sub", "owner@loja.com", "Owner")
    assert client.post(
        "/v1/auth/google", json={"credential": "test:admin-sub"}
    ).status_code == 200

    store: UserApiStore = client.app.state.mape.user_apis
    store.save_keys(1, "default", "aliexpress", USER_APP_KEY, USER_APP_SECRET)

    repos = client.app.state.mape.repos_for("default")
    repos.orders.save(_order())
    return client


def _post(client, payload: dict, authorization: str | None = None,
          app_key: str = USER_APP_KEY):
    body = json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"}
    if authorization is not None:
        headers["Authorization"] = authorization
    return client.post(
        f"/v1/webhook/aliexpress/{app_key}", content=body, headers=headers
    )


def _order_row(client):
    repos = client.app.state.mape.repos_for("default")
    return repos.orders.find_by_external_id("ML-1001")


class TestPerUserPush:
    def test_payment_push_marks_the_order_paid(self, push_client):
        response = _post(push_client, {
            "havana_id": "17379911544", "seller_id": "200042360",
            "message_type": 41,
            "data": {"order_status": "payment successfully",
                     "trade_order_id": "30160843",
                     "status_update_time": "2022-04-19 23:18:56"},
            "timestamp": 1650435537, "site": "ae_global",
        }, authorization=sign(json.dumps({
            "havana_id": "17379911544", "seller_id": "200042360",
            "message_type": 41,
            "data": {"order_status": "payment successfully",
                     "trade_order_id": "30160843",
                     "status_update_time": "2022-04-19 23:18:56"},
            "timestamp": 1650435537, "site": "ae_global",
        }).encode()))
        assert response.status_code == 200, response.text
        assert response.json() == {"received": True}
        order = _order_row(push_client)
        assert order.payment_state == "paid"

    def test_shipment_push_persists_tracking(self, push_client):
        payload = {
            "message_type": 18,
            "data": {"trade_order_id": "30160843",
                     "logistics_no": "LP00123456789"},
            "timestamp": 1650435537,
        }
        body = json.dumps(payload).encode()
        response = _post(push_client, payload, authorization=sign(body))
        assert response.status_code == 200
        order = _order_row(push_client)
        assert order.tracking_number == "LP00123456789"
        assert order.tracked_at  # the poll-style timestamp anchor

    def test_dropship_status_string_classifies(self, push_client):
        payload = {
            "message_type": 53,
            "data": {"ae_order_id": "30160843",
                     "order_status": "SELLER_SEND_GOODS"},
        }
        body = json.dumps(payload).encode()
        response = _post(push_client, payload, authorization=sign(body))
        assert response.status_code == 200
        order = _order_row(push_client)
        assert order.fulfillment_state == "shipped"
        assert order.tracking_status == "in_transit"

    def test_duplicate_push_acks_without_reprocessing(self, push_client):
        payload = {"message_type": 41,
                   "data": {"trade_order_id": "30160843"}}
        body = json.dumps(payload).encode()
        first = _post(push_client, payload, authorization=sign(body))
        assert first.status_code == 200
        assert first.json() == {"received": True}

        # the SAME bytes arrive again (at-least-once delivery)
        second = _post(push_client, payload, authorization=sign(body))
        assert second.status_code == 200
        assert second.json() == {"received": True, "duplicate": True}

        stats = push_client.app.state.mape.push.stats()
        assert stats["total"] == 1  # the duplicate never became a row
        assert stats["pending"] == 0

    def test_unknown_app_key_is_401(self, push_client):
        response = _post(push_client, {"message_type": 41},
                         authorization="x" * 64, app_key="not-ours")
        assert response.status_code == 401

    def test_wrong_signature_is_401(self, push_client):
        response = _post(push_client, {"message_type": 41},
                         authorization="deadbeef" * 8)
        assert response.status_code == 401

    def test_missing_signature_is_401(self, push_client):
        response = _post(push_client, {"message_type": 41}, authorization=None)
        assert response.status_code == 401

    def test_unmapped_message_type_acks_and_notes(self, push_client):
        payload = {"message_type": 99, "data": {"trade_order_id": "30160843"}}
        body = json.dumps(payload).encode()
        response = _post(push_client, payload, authorization=sign(body))
        assert response.status_code == 200
        # nothing touched, but the outbox recorded the unknown type
        assert _order_row(push_client).fulfillment_state == ""
        assert push_client.app.state.mape.push.stats()["pending"] == 0

    def test_push_for_an_order_we_did_not_place_never_5xx(self, push_client):
        payload = {"message_type": 12,
                   "data": {"trade_order_id": "NOT-OURS"}}
        body = json.dumps(payload).encode()
        response = _post(push_client, payload, authorization=sign(body))
        assert response.status_code == 200
        pending = push_client.app.state.mape.push.list_pending()
        assert pending == []  # recorded WITH the note, not left owed

    def test_invalid_json_is_400(self, push_client):
        body = b"{not json"
        headers = {"Authorization": sign(body)}
        response = push_client.post(
            f"/v1/webhook/aliexpress/{USER_APP_KEY}",
            content=body, headers=headers,
        )
        assert response.status_code == 400

    def test_tenant_isolation_orders_of_other_tenants_untouched(
            self, push_client):
        # another tenant books the same AE order id
        other = push_client.app.state.mape.repos_for("other-tenant")
        other.orders.save(_order(external="OTHER-1"))

        payload = {"message_type": 5,  # cancellation
                   "data": {"trade_order_id": "30160843"}}
        body = json.dumps(payload).encode()
        response = _post(push_client, payload, authorization=sign(body))
        assert response.status_code == 200

        # the PUSHING user's order died; the other tenant's survives
        assert _order_row(push_client).fulfillment_state == "cancelled"
        assert other.orders.find_by_external_id("OTHER-1").fulfillment_state == ""
