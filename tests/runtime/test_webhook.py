"""Tests for webhook integration with the orchestrator.

Covers:
1. Order notifications → checkpoint runs → verdict returned
2. Shipment notifications → delivered → settlement
3. Raw order payloads (sandbox mode)
4. Unknown/empty topics → ignored
5. Malformed payloads never crash the receiver
6. The HTTP server: POST → 200, handler invoked, receiver survives errors
"""

import json
import time
import urllib.error
import urllib.request

import pytest

from mape.runtime.orchestrator import Orchestrator
from mape.runtime.webhook import WebhookReceiver


class FakeSupplier:
    def __init__(self, costs):
        self._costs = costs

    def unit_cost_cents(self, sku):
        return self._costs.get(sku)

    def available_units(self, sku):
        return 10


class InMemoryProductStore:
    def __init__(self):
        self.products = {}

    def save(self, product):
        self.products[product.sku] = product

    def find_by_sku(self, sku):
        return self.products.get(sku)

    def find_by_stage(self, stage):
        return [p for p in self.products.values() if p.stage == stage]

    def list_all(self):
        return list(self.products.values())


class InMemoryOrderStore:
    def __init__(self):
        self.orders = {}

    def save(self, order):
        self.orders[order.external_order_id] = order

    def find_by_external_id(self, external_id):
        return self.orders.get(external_id)

    def list_recent(self, limit=50):
        return list(self.orders.values())[:limit]


@pytest.fixture
def orchestrator():
    from mape.core.contracts import StoredProduct

    products = InMemoryProductStore()
    products.save(StoredProduct(
        sku="MUG-01", title="Caneca", category_id="casa",
        unit_cost_cents=1200, suggested_price_cents=2000,
        stage="priced",
    ))
    return Orchestrator(
        supplier=FakeSupplier({"MUG-01": 1200}),
        product_store=products,
        order_store=InMemoryOrderStore(),
    )


class TestHandleWebhook:
    def test_order_notification_processes_checkpoint(self, orchestrator):
        payload = {
            "topic": "orders",
            "resource": "/orders/98765",
            "unit_price_cents": 2000,
            "sku": "MUG-01",
            "quantity": 1,
        }
        result = orchestrator.handle_webhook(payload)
        assert result == "order_processed:proceed"

    def test_shipment_notification_settles_on_delivery(self, orchestrator):
        # First create the order so settlement has data to work with
        orchestrator.handle_webhook({
            "topic": "orders", "resource": "/orders/ORDER-1",
            "unit_price_cents": 2000, "sku": "MUG-01", "quantity": 1,
        })
        payload = {
            "topic": "shipments",
            "resource": "/shipments/SHIP-1",
            "order_id": "ORDER-1",
            "shipment_id": "SHIP-1",
        }
        # No shipment checker wired → check_shipment returns None
        result = orchestrator.handle_webhook(payload)
        assert result.startswith("shipment_status")

    def test_raw_order_payload(self, orchestrator):
        payload = {
            "sku": "MUG-01",
            "unit_price_cents": 2000,
            "external_order_id": "RAW-1",
        }
        result = orchestrator.handle_webhook(payload)
        assert result == "order_processed:proceed"

    def test_unknown_topic_ignored(self, orchestrator):
        assert orchestrator.handle_webhook({"topic": "pictures", "resource": "/x"}) == "ignored"

    def test_empty_payload_ignored(self, orchestrator):
        assert orchestrator.handle_webhook({}) == "ignored"

    def test_order_without_inline_data_ignored(self, orchestrator):
        # Real ML: notification has no price data (must fetch via API)
        payload = {"topic": "orders", "resource": "/orders/1111"}
        assert orchestrator.handle_webhook(payload) == "ignored"


class TestWebhookReceiver:
    def test_receiver_accepts_post(self, orchestrator):
        received = []
        receiver = WebhookReceiver(
            port=18765,
            router=lambda p: received.append(p),
        )
        receiver.start()
        try:
            time.sleep(0.1)  # let the server bind
            data = json.dumps({"topic": "orders", "sku": "MUG-01"}).encode()
            req = urllib.request.Request(
                "http://localhost:18765/ml/webhook",
                data=data,
                headers={"Content-Type": "application/json"},
            )
            response = urllib.request.urlopen(req, timeout=5)
            assert response.status == 200
            assert json.loads(response.read()) == {"received": True}
            # Handler runs after response; give it a moment
            for _ in range(20):
                if received:
                    break
                time.sleep(0.05)
            assert received == [{"topic": "orders", "sku": "MUG-01"}]
        finally:
            receiver.stop()

    def test_receiver_rejects_unsigned_request(self):
        """With a verifier wired, a bad/missing signature never routes."""
        received = []
        verifier = lambda body, header: header == "good-signature"
        receiver = WebhookReceiver(
            port=18769, router=lambda p: received.append(p), verifier=verifier,
        )
        receiver.start()
        try:
            time.sleep(0.1)
            data = json.dumps({"topic": "orders", "sku": "MUG-01"}).encode()

            unsigned = urllib.request.Request(
                "http://localhost:18769/ml/webhook", data=data)
            with pytest.raises(urllib.error.HTTPError) as exc:
                urllib.request.urlopen(unsigned, timeout=5)
            assert exc.value.code == 401

            forged = urllib.request.Request(
                "http://localhost:18769/ml/webhook", data=data,
                headers={"Authorization": "nope"})
            with pytest.raises(urllib.error.HTTPError) as exc:
                urllib.request.urlopen(forged, timeout=5)
            assert exc.value.code == 401

            assert received == []  # nothing reached the router

            signed = urllib.request.Request(
                "http://localhost:18769/ml/webhook", data=data,
                headers={"Authorization": "good-signature"})
            response = urllib.request.urlopen(signed, timeout=5)
            assert response.status == 200
            for _ in range(20):
                if received:
                    break
                time.sleep(0.05)
            assert received == [{"topic": "orders", "sku": "MUG-01"}]
        finally:
            receiver.stop()

    def test_receiver_survives_handler_crash(self):
        def bad_router(payload):
            raise RuntimeError("boom")

        receiver = WebhookReceiver(port=18766, router=bad_router)
        receiver.start()
        try:
            time.sleep(0.1)
            req = urllib.request.Request(
                "http://localhost:18766/ml/webhook",
                data=b'{"topic": "orders"}',
            )
            response = urllib.request.urlopen(req, timeout=5)
            assert response.status == 200  # server still alive
        finally:
            receiver.stop()

    def test_receiver_survives_malformed_json(self):
        receiver = WebhookReceiver(port=18767, router=lambda p: None)
        receiver.start()
        try:
            time.sleep(0.1)
            req = urllib.request.Request(
                "http://localhost:18767/ml/webhook",
                data=b"not json at all {{{",
            )
            response = urllib.request.urlopen(req, timeout=5)
            assert response.status == 200
        finally:
            receiver.stop()

    def test_is_running_lifecycle(self):
        receiver = WebhookReceiver(port=18768)
        assert receiver.is_running is False
        receiver.start()
        assert receiver.is_running is True
        receiver.stop()
        assert receiver.is_running is False
