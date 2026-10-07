"""API PDV tests — the whole counter over HTTP.

Proves the same honesty the CLI has, now through endpoints:
1. Cart: add (suggested price), remove, discount, preview verdicts
2. Pay: fee judged BEFORE the verdict; 409 when the fee kills the margin
3. Troco computed for cash; insufficient payment rejected
4. The sale persists: order + balanced posting + receipt on disk
5. Cash session: abertura → sale → sangria → fechamento reconciles
6. Stock decremented after the counter sale
7. Two operators never share carts
"""


class TestCart:
    def test_add_with_suggested_price(self, operator_client):
        response = operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "quantity": 2}
        )
        assert response.status_code == 201
        body = response.json()
        # Suggested price clears the counter floor
        assert body["unit_price_cents"] >= 1333
        assert body["unit_cost_cents"] == 1200

    def test_preview_shows_verdicts(self, operator_client):
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "unit_price_cents": 2500},
        )
        response = operator_client.get("/v1/pdv/cart")
        assert response.status_code == 200
        body = response.json()
        assert body["verdicts"] == {"MUG-01": "proceed"}
        assert body["blocked"] is False

    def test_discount_percent(self, operator_client):
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "unit_price_cents": 2500},
        )
        response = operator_client.post(
            "/v1/pdv/cart/discount", json={"percent": 10}
        )
        assert response.status_code == 200
        preview = operator_client.get("/v1/pdv/cart").json()
        assert preview["discount_cents"] == 250

    def test_discount_needs_exactly_one_field(self, operator_client):
        response = operator_client.post(
            "/v1/pdv/cart/discount", json={"percent": 10, "fixed_cents": 100}
        )
        assert response.status_code == 422
        response = operator_client.post("/v1/pdv/cart/discount", json={})
        assert response.status_code == 422

    def test_remove_item(self, operator_client):
        operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "quantity": 3}
        )
        response = operator_client.request(
            "DELETE",
            "/v1/pdv/cart/items/MUG-01",
            json={"quantity": 2},
        )
        assert response.status_code == 200
        preview = operator_client.get("/v1/pdv/cart").json()
        assert preview["items"][0]["quantity"] == 1

    def test_unknown_sku_404(self, operator_client):
        response = operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "NOPE-99"}
        )
        assert response.status_code == 404


class TestPay:
    def test_pix_sale_end_to_end(self, operator_client):
        """Cart → pay → the books written + receipt saved."""
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "quantity": 2, "unit_price_cents": 2500},
        )
        response = operator_client.post(
            "/v1/pdv/pay", json={"method": "pix"}
        )
        assert response.status_code == 200
        body = response.json()
        assert body["net_revenue_cents"] == 5000
        assert body["payment_fee_cents"] == 0
        assert body["persisted"] is True
        assert body["receipt_path"] is not None
        assert body["sale_id"].startswith("PDV-")

        # Receipt on disk, reprintable
        receipt = operator_client.get(f"/v1/pdv/receipts/{body['sale_id']}")
        assert receipt.status_code == 200
        assert "CUPOM" in receipt.json()["receipt_text"]

        # The cart empties after the sale
        preview = operator_client.get("/v1/pdv/cart").json()
        assert preview["items"] == []

    def test_debit_fee_charged(self, operator_client):
        operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "unit_price_cents": 2500}
        )
        body = operator_client.post(
            "/v1/pdv/pay", json={"method": "debito"}
        ).json()
        # 2500 × 1.99% = 50 cents (49.75 → 50)
        assert body["payment_fee_cents"] == 50
        assert body["total_margin_cents"] == 2500 - 1200 - 50

    def test_credit_fee_can_block_the_sale(self, operator_client):
        """The honest wall: R$14.00 with cost R$12.00 passes cash,
        blocks on credit (the 56-cent fee kills the R$2.00 floor)."""
        operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "unit_price_cents": 1400}
        )
        response = operator_client.post(
            "/v1/pdv/pay", json={"method": "credito"}
        )
        assert response.status_code == 409
        assert "violations" in response.json()["detail"]
        assert any(
            "margin_floor" in v for v in response.json()["detail"]["violations"]
        )

    def test_cash_change_computed(self, operator_client):
        operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "unit_price_cents": 2500}
        )
        body = operator_client.post(
            "/v1/pdv/pay",
            json={"method": "dinheiro", "received_cents": 5000},
        ).json()
        assert body["change_cents"] == 2500

    def test_insufficient_cash_422(self, operator_client):
        operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "unit_price_cents": 2500}
        )
        response = operator_client.post(
            "/v1/pdv/pay",
            json={"method": "dinheiro", "received_cents": 1000},
        )
        assert response.status_code == 422

    def test_credit_parcelado_6x(self, operator_client):
        # A HEALTHY price survives the 6x fee; the suggested price
        # (at the floor) would block — honesty in action.
        operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "CHAIR-01", "unit_price_cents": 60000},
        )
        body = operator_client.post(
            "/v1/pdv/pay",
            json={"method": "credito-parcelado", "installments": 6},
        ).json()
        # 60000 × 4.49% = 2694 cents (2694.0 exact)
        assert body["payment_fee_cents"] == 2694
        # Honest margin: 60000 − 45900 − 2694 = 11406
        assert body["total_margin_cents"] == 11406

    def test_unknown_method_422(self, operator_client):
        operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01"}
        )
        response = operator_client.post(
            "/v1/pdv/pay", json={"method": "bitcoin"}
        )
        assert response.status_code == 422

    def test_empty_cart_pay_422(self, operator_client):
        response = operator_client.post("/v1/pdv/pay", json={"method": "pix"})
        assert response.status_code == 422


class TestCashSession:
    def test_full_drawer_cycle(self, operator_client):
        # Abertura
        opened = operator_client.post(
            "/v1/pdv/session/open", json={"opening_cents": 10000}
        )
        assert opened.status_code == 200
        assert opened.json()["opening_cents"] == 10000

        # Cash sale: net 2500 enters the drawer
        operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "unit_price_cents": 2500}
        )
        operator_client.post("/v1/pdv/pay", json={"method": "dinheiro"})

        # Sangria for lunch
        operator_client.post(
            "/v1/pdv/session/sangria",
            json={"cents": 1500, "note": "almoco"},
        )

        current = operator_client.get("/v1/pdv/session").json()
        assert current["open"] is True
        assert current["cash_sales_cents"] == 2500
        assert current["sangria_cents"] == 1500
        # 10000 + 2500 − 1500 = 11000 expected in the drawer
        assert current["expected_drawer_cents"] == 11000

        # Fechamento: counted 11000 → difference zero
        closed = operator_client.post(
            "/v1/pdv/session/close", json={"counted_cents": 11000}
        )
        assert closed.status_code == 200
        assert closed.json()["difference_cents"] == 0

        # The drawer is closed now
        assert operator_client.get("/v1/pdv/session").json()["open"] is False

    def test_two_open_sessions_rejected(self, operator_client):
        operator_client.post(
            "/v1/pdv/session/open", json={"opening_cents": 1000}
        )
        response = operator_client.post(
            "/v1/pdv/session/open", json={"opening_cents": 1000}
        )
        assert response.status_code == 422

    def test_sangria_requires_open_session(self, operator_client):
        response = operator_client.post(
            "/v1/pdv/session/sangria", json={"cents": 100}
        )
        assert response.status_code == 422


class TestStockIntegration:
    def test_sale_decrements_local_stock(self, operator_client):
        operator_client.post("/v1/pdv/stock/MUG-01", json={"units": 5})
        operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "quantity": 2,
                                        "unit_price_cents": 2500}
        )
        body = operator_client.post("/v1/pdv/pay", json={"method": "pix"}).json()
        stock_updates = {s["sku"]: s for s in body["stock"]}
        assert stock_updates["MUG-01"]["remaining"] == 3

        view = operator_client.get("/v1/pdv/stock").json()
        assert view["levels"]["MUG-01"] == 3

    def test_stock_alerts_flow(self, operator_client):
        operator_client.post("/v1/pdv/stock/MUG-01", json={"units": 2})
        view = operator_client.get("/v1/pdv/stock").json()
        alerts = {a["sku"]: a for a in view["alerts"]}
        # 2 units with minimum 3 → critical
        assert alerts["MUG-01"]["severity"] == "critical"
        assert alerts["MUG-01"]["reorder_quantity"] > 0


class TestCartIsolation:
    def test_operators_never_share_carts(self, admin_client, operator_client):
        """Two sessions, two carts — the wall between sellers."""
        admin_client.post(
            "/v1/pdv/cart/items", json={"sku": "CHAIR-01"}
        )
        operator_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01"}
        )

        admin_cart = admin_client.get("/v1/pdv/cart").json()
        op_cart = operator_client.get("/v1/pdv/cart").json()

        assert [i["sku"] for i in admin_cart["items"]] == ["CHAIR-01"]
        assert [i["sku"] for i in op_cart["items"]] == ["MUG-01"]


class TestServerlessCounter:
    """NO supplier.csv on disk (the serverless cold start) — the
    staged products in the DATABASE are the counter's catalog.

    Regression: the deployed system 503'd every cart add for want of
    a file that never rides the deployment; now the DB carries the
    honest costs and the counter sells."""

    @staticmethod
    def _counter_client(tmp_path, verifier):
        from mape.api import create_app

        data_dir = tmp_path / "data"
        data_dir.mkdir()  # empty — no supplier.csv, no stock file
        app = create_app(data_dir=data_dir, google_client_id="test-app")
        app.state.mape.verifier = verifier
        from fastapi.testclient import TestClient

        client = TestClient(app)
        verifier.add("admin-sub", "owner@loja.com")
        client.post("/v1/auth/google", json={"credential": "test:admin-sub"})
        return app, client

    def test_counter_sells_staged_products_without_any_csv(
        self, tmp_path, verifier,
    ):
        app, client = self._counter_client(tmp_path, verifier)
        from mape.core.contracts import StoredProduct

        app.state.mape.repos_for("default").products.save(
            StoredProduct(sku="MUG-01", title="Caneca", unit_cost_cents=1200)
        )

        added = client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "quantity": 2}
        )
        assert added.status_code == 201, added.text
        body = added.json()
        assert body["unit_cost_cents"] == 1200  # the DB cost, verbatim
        assert body["quantity"] == 2
        # no supplier.csv → the suggested price rides the margin floor
        assert body["unit_price_cents"] > 1200

        paid = client.post("/v1/pdv/pay", json={"method": "pix"})
        assert paid.status_code == 200, paid.text
        assert paid.json()["sale_id"]

    def test_missing_sku_is_the_honest_404(self, tmp_path, verifier):
        _, client = self._counter_client(tmp_path, verifier)
        r = client.post(
            "/v1/pdv/cart/items", json={"sku": "GHOST-01", "quantity": 1}
        )
        assert r.status_code == 404
        assert "no supplier has" in r.json()["detail"]

    def test_db_catalog_is_tenant_walled(self, tmp_path, verifier):
        """The DB fallback reads THE tenant's products — a SKU staged
        for another tenant never quotes."""
        app, client = self._counter_client(tmp_path, verifier)
        from mape.core.contracts import StoredProduct

        app.state.mape.repos_for("other").products.save(
            StoredProduct(sku="MUG-01", title="Caneca alheia", unit_cost_cents=99)
        )
        r = client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01", "quantity": 1}
        )
        assert r.status_code == 404  # default tenant has nothing staged
