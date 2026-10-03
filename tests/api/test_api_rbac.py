"""API RBAC tests — the role walls over HTTP.

Every protected group checked with the RIGHT role (200) and the
WRONG role (403): the matrix must be enforced by the server, never
by the (future) panel hiding buttons.
"""


class TestOperatorWalls:
    def test_operator_sells(self, operator_client):
        response = operator_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01", "quantity": 1, "unit_price_cents": 2500},
        )
        assert response.status_code == 201

    def test_operator_views_stock(self, operator_client):
        assert operator_client.get("/v1/pdv/stock").status_code == 200

    def test_operator_sets_stock(self, operator_client):
        response = operator_client.post("/v1/pdv/stock/MUG-01", json={"units": 5})
        assert response.status_code == 200

    def test_operator_cannot_see_books(self, operator_client):
        assert operator_client.get("/v1/reports/dre").status_code == 403
        assert operator_client.get("/v1/reports/trial-balance").status_code == 403
        assert operator_client.get("/v1/reports/control").status_code == 403

    def test_operator_cannot_see_orders(self, operator_client):
        assert operator_client.get("/v1/orders").status_code == 403

    def test_operator_cannot_release_quarantine(self, operator_client):
        response = operator_client.post("/v1/quarantine/MUG-01/release")
        # 403 comes BEFORE 422 (the sku is not quarantined)
        assert response.status_code == 403

    def test_operator_cannot_run_scheduler(self, operator_client):
        assert operator_client.post("/v1/scheduler/run-once").status_code == 403

    def test_operator_cannot_read_audit(self, operator_client):
        assert operator_client.get("/v1/audit").status_code == 403

    def test_operator_cannot_source(self, operator_client):
        response = operator_client.post(
            "/v1/products/source", json={"keyword": "caneca"}
        )
        assert response.status_code == 403

    def test_operator_can_view_products(self, operator_client):
        assert operator_client.get("/v1/products").status_code == 200


class TestContadorWalls:
    def test_contador_reads_books(self, contador_client):
        assert contador_client.get("/v1/reports/dre").status_code == 200
        assert contador_client.get("/v1/reports/trial-balance").status_code == 200
        assert contador_client.get("/v1/reports/control").status_code == 200

    def test_contador_reads_orders(self, contador_client):
        assert contador_client.get("/v1/orders").status_code == 200

    def test_contador_cannot_sell(self, contador_client):
        response = contador_client.post(
            "/v1/pdv/cart/items",
            json={"sku": "MUG-01"},
        )
        assert response.status_code == 403

    def test_contador_cannot_open_cash_session(self, contador_client):
        response = contador_client.post(
            "/v1/pdv/session/open", json={"opening_cents": 10000}
        )
        assert response.status_code == 403

    def test_contador_cannot_manage_users(self, contador_client):
        assert contador_client.get("/v1/users").status_code == 403


class TestAdminWalls:
    def test_admin_does_back_office(self, admin_client):
        assert admin_client.get("/v1/users").status_code == 200
        assert admin_client.get("/v1/orders").status_code == 200
        assert admin_client.get("/v1/reports/dre").status_code == 200
        assert admin_client.get("/v1/audit").status_code == 200
        assert admin_client.get("/v1/opportunities").status_code == 200
        assert admin_client.post("/v1/scheduler/run-once").status_code == 200

    def test_admin_can_also_sell(self, admin_client):
        response = admin_client.post(
            "/v1/pdv/cart/items", json={"sku": "MUG-01"}
        )
        assert response.status_code == 201
        # Suggested price respects the counter floor
        assert response.json()["unit_price_cents"] >= 1333


class TestUnauthorizedWalls:
    def test_everything_requires_session(self, client):
        """No cookie → 401 on every protected endpoint."""
        protected = [
            ("GET", "/v1/auth/me"),
            ("GET", "/v1/users"),
            ("GET", "/v1/products"),
            ("GET", "/v1/orders"),
            ("GET", "/v1/reports/dre"),
            ("GET", "/v1/pdv/cart"),
            ("GET", "/v1/pdv/stock"),
            ("POST", "/v1/scheduler/run-once"),
            ("GET", "/v1/audit"),
        ]
        for method, path in protected:
            response = client.request(method, path)
            assert response.status_code == 401, f"{method} {path}"
