"""Webhook + diagnostic tests — notifications in, honesty out.

1. Webhook: ML order notification → checkpoint → order persisted
2. Webhook: raw order payload (sandbox inline data) works
3. Webhook: unknown topics are ignored, never crash
4. The 409 diagnostic: the blocked sale TELLS the operator the
   minimum price that survives the fee — "raise to at least R$ X"
"""


class TestWebhook:
    def _source_product(self, admin_client):
        admin_client.post("/v1/products/source", json={"keyword": "caneca"})

    def test_order_notification_processes_checkpoint(
        self, admin_client, operator_client
    ):
        """ML notifies a paid order → the 9 laws judge it → PROCEED."""
        self._source_product(admin_client)
        # The sourced product's registered price (marketplace floor)
        product = admin_client.get("/v1/products/MUG-01").json()
        price = product["suggested_price_cents"]

        response = admin_client.post(
            "/v1/webhook/ml",
            json={
                "topic": "orders",
                "resource": "/orders/98765",
                "sku": "MUG-01",
                "unit_price_cents": price,
                "quantity": 1,
            },
        )
        assert response.status_code == 200
        body = response.json()
        assert body["action"] == "order_processed:proceed"

        # The order landed in the tenant's books
        orders = admin_client.get("/v1/orders").json()
        assert any(o["external_order_id"] == "98765" for o in orders)

    def test_raw_order_payload(self, admin_client):
        """Sandbox mode: the payload IS the order (no ML fetch yet)."""
        self._source_product(admin_client)
        product = admin_client.get("/v1/products/MUG-01").json()
        response = admin_client.post(
            "/v1/webhook/ml",
            json={
                "external_order_id": "RAW-1",
                "sku": "MUG-01",
                "unit_price_cents": product["suggested_price_cents"],
            },
        )
        assert response.status_code == 200
        assert response.json()["action"] == "order_processed:proceed"

    def test_unknown_topic_ignored(self, admin_client):
        response = admin_client.post(
            "/v1/webhook/ml",
            json={"topic": "pictures", "resource": "/x"},
        )
        assert response.status_code == 200
        assert response.json()["action"] == "ignored"

    def test_operator_cannot_post_webhook(self, operator_client):
        """The webhook is the admin's channel — operators sell at the
        counter, they do not inject marketplace events."""
        response = operator_client.post(
            "/v1/webhook/ml", json={"topic": "orders", "sku": "MUG-01"}
        )
        assert response.status_code == 403

    def test_webhook_audited(self, admin_client):
        admin_client.post("/v1/webhook/ml", json={"topic": "orders"})
        events = admin_client.get("/v1/audit").json()["events"]
        assert any(e["operation"] == "webhook_ml" for e in events)


class TestBlockedSaleDiagnostic:
    """The 409 that TEACHES: 'raise to at least R$ X'."""

    def test_409_carries_minimum_price(self, operator_client):
        # cost 1200, price 1400 → cash survives at the floor;
        # credit 3.99% (56 cents) kills the R$ 2.00 floor
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "unit_price_cents": 1400},
        )
        response = operator_client.post(
            "/v1/pdv/pay", json={"method": "credito"}
        )
        assert response.status_code == 409
        detail = response.json()["detail"]

        suggestions = detail["suggestions"]
        assert len(suggestions) == 1
        assert suggestions[0]["sku"] == "MUG-01"
        minimum = suggestions[0]["minimum_price_cents"]
        # The minimum survives the credit fee at BOTH floors:
        #   absolute: (1200 + 200)/(1 − 0.0399) = 1458.28 → 1459
        #   percent: 1200/(1 − 0.0399 − 0.10)  = 1395.2  → 1396
        # The absolute side binds → 1459
        assert minimum == 1459

    def test_suggestion_actually_works(self, operator_client):
        """Prove the diagnosis: at the suggested price, the sale passes."""
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "unit_price_cents": 1400},
        )
        response = operator_client.post("/v1/pdv/pay", json={"method": "credito"})
        minimum = response.json()["detail"]["suggestions"][0]["minimum_price_cents"]

        # The operator adjusts the price (rm + re-add at minimum)
        operator_client.request("DELETE", "/v1/pdv/cart/items/MUG-01",
                                json={"quantity": 10})
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "unit_price_cents": minimum},
        )
        retry = operator_client.post(
            "/v1/pdv/pay", json={"method": "credito"}
        )
        assert retry.status_code == 200, (
            f"the suggested price {minimum} must close the sale"
        )

    def test_cash_never_needs_suggestion(self, operator_client):
        """Cash has no fee — the same sale sails through."""
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "unit_price_cents": 1400},
        )
        response = operator_client.post("/v1/pdv/pay", json={"method": "dinheiro"})
        assert response.status_code == 200

    def test_pix_suggestion_for_zero_fee(self, operator_client):
        """Even PIX (0% default) gets a suggestion when something
        else breaks the floor — here: the price below the cost."""
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "unit_price_cents": 900},
        )
        response = operator_client.post("/v1/pdv/pay", json={"method": "pix"})
        assert response.status_code == 409
        suggestion = response.json()["detail"]["suggestions"][0]
        # Cost 1200: the minimum sits above the cost at the floor
        assert suggestion["minimum_price_cents"] >= 1333
