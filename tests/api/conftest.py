"""Shared fixtures for the API test suite.

The verifier is FAKED at the exact same seam as production: the
AppState receives a verifier object; tests swap Google's JWKS for a
dict of test identities. Same code path, different keys — the
sandbox-first doctrine.
"""

import pytest
from fastapi.testclient import TestClient

from mape.api import create_app
from mape.security.google_auth import GoogleAuthError, GoogleIdentity


class FakeVerifier:
    """credential 'test:<sub>' → the identity registered for <sub>."""

    def __init__(self, known: dict[str, GoogleIdentity] | None = None):
        self.known = known or {}

    def verify(self, credential: str) -> GoogleIdentity:
        if not credential.startswith("test:"):
            raise GoogleAuthError("invalid credential: forged")
        sub = credential[len("test:"):]
        if sub not in self.known:
            raise GoogleAuthError("unknown Google identity")
        return self.known[sub]

    def add(self, sub: str, email: str, name: str = "") -> GoogleIdentity:
        identity = GoogleIdentity(sub=sub, email=email, name=name)
        self.known[sub] = identity
        return identity


@pytest.fixture
def verifier():
    return FakeVerifier()


@pytest.fixture
def client(tmp_path, verifier):
    """A fresh API with a supplier catalog and no users yet."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "supplier.csv").write_text(
        "sku,cost_cents,stock,keywords\n"
        "MUG-01,1200,50,mug caneca\n"
        "CHAIR-01,45900,10,cadeira gamer\n",
        encoding="utf-8",
    )
    app = create_app(data_dir=data_dir, google_client_id="test-app")
    app.state.mape.verifier = verifier
    return TestClient(app)


@pytest.fixture
def admin_client(client, verifier):
    """Logged in as the FIRST user ever → ADMIN of the default tenant."""
    verifier.add("admin-sub", "owner@loja.com", "Owner")
    response = client.post(
        "/v1/auth/google", json={"credential": "test:admin-sub"}
    )
    assert response.status_code == 200, response.text
    assert response.json()["role"] == "admin"
    return client


@pytest.fixture
def operator_client(admin_client, verifier):
    """Admin invites an operator; the operator logs in."""
    response = admin_client.post(
        "/v1/users",
        json={
            "google_sub": "op-sub",
            "email": "op@loja.com",
            "display_name": "Counter Staff",
            "role": "operador",
        },
    )
    assert response.status_code == 201, response.text

    verifier.add("op-sub", "op@loja.com", "Counter Staff")
    operator = TestClient(admin_client.app)
    login = operator.post(
        "/v1/auth/google", json={"credential": "test:op-sub"}
    )
    assert login.status_code == 200, login.text
    assert login.json()["role"] == "operador"
    return operator


@pytest.fixture
def contador_client(admin_client, verifier):
    """Admin invites the accountant; the accountant logs in."""
    response = admin_client.post(
        "/v1/users",
        json={
            "google_sub": "count-sub",
            "email": "contador@loja.com",
            "role": "contador",
        },
    )
    assert response.status_code == 201

    verifier.add("count-sub", "contador@loja.com", "Accountant")
    contador = TestClient(admin_client.app)
    login = contador.post(
        "/v1/auth/google", json={"credential": "test:count-sub"}
    )
    assert login.status_code == 200
    return contador
