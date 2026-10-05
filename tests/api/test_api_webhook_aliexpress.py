"""AE Message Push endpoint — signed, public, fast ACK (doc 1478/1679).

The signature is the ONLY wall: hex_lower(HMAC-SHA256(app_key +
raw_body)) in the Authorization header, verified against the RAW bytes.
"""

import hashlib
import hmac
import json

import pytest
from fastapi.testclient import TestClient

from mape.api import create_app, resolve_aliexpress_webhook_verifier

APP_KEY = "ae-push-key"
APP_SECRET = "ae-push-secret"


def sign(body: bytes, key: str = APP_KEY, secret: str = APP_SECRET) -> str:
    return hmac.new(secret.encode(), key.encode() + body, hashlib.sha256).hexdigest()


@pytest.fixture
def ae_client(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    app = create_app(
        data_dir=data_dir,
        google_client_id="test-app",
        aliexpress_app_key=APP_KEY,
        aliexpress_app_secret=APP_SECRET,
    )
    return TestClient(app)


def _post(client, payload: dict, authorization: str | None = None):
    body = json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"}
    if authorization is not None:
        headers["Authorization"] = authorization
    return client.post("/v1/webhook/aliexpress", content=body, headers=headers)


class TestSignatureWall:
    def test_valid_signature_is_accepted(self, ae_client):
        payload = {"data": {"ae_order_id": "500123456789",
                            "order_status": "PAID"},
                   "message_type": 53}
        body = json.dumps(payload).encode()
        response = _post(ae_client, payload, sign(body))
        assert response.status_code == 200
        assert response.json() == {"received": True}

    def test_missing_authorization_is_401(self, ae_client):
        response = _post(ae_client, {"message_type": 53}, authorization=None)
        assert response.status_code == 401

    def test_wrong_signature_is_401(self, ae_client):
        response = _post(ae_client, {"message_type": 53}, "deadbeef" * 8)
        assert response.status_code == 401

    def test_tampered_body_is_401(self, ae_client):
        """Sign body A, send body B — raw-byte verification kills it."""
        signed = json.dumps({"data": {"order_status": "PAID"}}).encode()
        forged = json.dumps({"data": {"order_status": "CANCELED"}}).encode()
        response = _post(
            ae_client, json.loads(forged), sign(signed),
        )
        assert response.status_code == 401

    def test_case_insensitive_hex_is_accepted(self, ae_client):
        payload = {"message_type": 53}
        body = json.dumps(payload).encode()
        response = _post(ae_client, payload, sign(body).upper())
        assert response.status_code == 200

    def test_unconfigured_verifier_is_503(self, ae_client):
        """No creds → refuse the push loudly (never accept unsigned)."""
        ae_client.app.state.mape.ae_webhook = None
        payload = {"message_type": 53}
        response = _post(ae_client, payload, sign(json.dumps(payload).encode()))
        assert response.status_code == 503

    def test_non_json_body_with_valid_signature_is_400(self, ae_client):
        body = b"not-json"
        response = ae_client.post(
            "/v1/webhook/aliexpress", content=body,
            headers={"Authorization": sign(body),
                     "Content-Type": "application/json"},
        )
        assert response.status_code == 400


class TestPayloadHandling:
    def test_dropship_status_update_is_audited(self, ae_client, tmp_path):
        payload = {
            "data": {
                "ae_order_id": "500987654321",
                "order_status": "SELLER_SEND_GOODS",
                "logistics_no": "LP123456789",
            },
            "message_type": 53,   # DROPSHIPPER_ORDER_STATUS_UPDATE
        }
        body = json.dumps(payload).encode()
        response = _post(ae_client, payload, sign(body))
        assert response.status_code == 200

        events = [
            json.loads(line)
            for line in (tmp_path / "data" / "audit.jsonl")
            .read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        ae_events = [e for e in events if e["operation"] == "webhook_ae"]
        assert ae_events, "the push must land in the audit trail"
        detail = ae_events[-1]["detail"]
        assert detail["message_type"] == 53
        assert detail["ae_order_id"] == "500987654321"
        assert detail["logistics_no"] == "LP123456789"

    def test_classic_envelope_also_parses(self, ae_client):
        payload = {"code": "0", "data": {"order_id": "12345", "status": "WAIT"}}
        body = json.dumps(payload).encode()
        response = _post(ae_client, payload, sign(body))
        assert response.status_code == 200


class TestResolver:
    def test_explicit_pair_builds_the_verifier(self):
        verifier = resolve_aliexpress_webhook_verifier(APP_KEY, APP_SECRET)
        assert verifier is not None
        body = b'{"message_type": 53}'
        assert verifier.verify(body, sign(body))

    def test_empty_pair_falls_back_to_env_or_dotenv(self, monkeypatch):
        """Real deployment: creds come from .env, no argument at all."""
        from mape.runtime import env as runtime_env

        monkeypatch.delenv("MAPE_AE_APP_KEY", raising=False)
        monkeypatch.delenv("MAPE_AE_APP_SECRET", raising=False)
        monkeypatch.setattr(runtime_env, "load_env",
                            lambda: {"MAPE_AE_APP_KEY": "env-key",
                                     "MAPE_AE_APP_SECRET": "env-secret"})
        verifier = resolve_aliexpress_webhook_verifier()
        assert verifier is not None
        body = b"{}"
        assert verifier.verify(
            body, hmac.new(b"env-secret", b"env-key" + body,
                           hashlib.sha256).hexdigest()
        )

    def test_nothing_configured_returns_none(self, monkeypatch):
        from mape.runtime import env as runtime_env

        monkeypatch.delenv("MAPE_AE_APP_KEY", raising=False)
        monkeypatch.delenv("MAPE_AE_APP_SECRET", raising=False)
        monkeypatch.setattr(runtime_env, "load_env", lambda: {})
        assert resolve_aliexpress_webhook_verifier() is None
