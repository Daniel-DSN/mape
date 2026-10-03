"""O muro da norma final: tudo normalizado, injeções rejeitadas."""

import pytest

from mape.security.sanitize import InjectionDetected, InputSanitizer


@pytest.fixture
def sanitizer():
    return InputSanitizer()


class TestNormalization:
    def test_plain_text_passing(self, sanitizer):
        assert sanitizer.text("sku", "MUG-01").text == "MUG-01"

    def test_unicode_is_normalized(self, sanitizer):
        # acentos ficam iguais
        assert sanitizer.text("nome", "Câmara").text == "Câmara"

    def test_null_bytes_stripped(self, sanitizer):
        assert sanitizer.text("x", "a\x00b").text == "ab"

    def test_size_capped(self, sanitizer):
        out = sanitizer.text("x", "A" * 5000, )
        assert len(out.text) == 2048  # the hard cap


class TestInjectionRejection:
    def test_sql_injection_blocked(self, sanitizer):
        with pytest.raises(InjectionDetected):
            sanitizer.text("field", "' OR '1'='1")

    def test_sql_like_payload(self, sanitizer):
        with pytest.raises(InjectionDetected):
            sanitizer.text("field", "'; DROP TABLE users; --")

    def test_path_traversal_blocked(self, sanitizer):
        with pytest.raises(InjectionDetected):
            sanitizer.text("file", "../../etc/passwd")

    def test_command_injection_blocked(self, sanitizer):
        with pytest.raises(InjectionDetected):
            sanitizer.text("command", "test; rm -rf /")

    def test_legitimate_absolute_paths_pass(self, sanitizer):
        # /orders/123 = um recurso ML válido, não ataque
        assert sanitizer.text('resource', '/orders/98765').text == '/orders/98765'

    def test_template_injection_blocked(self, sanitizer):
        with pytest.raises(InjectionDetected):
            sanitizer.text("field", "{{7*7}}")

    def test_legit_dash_and_semicolons_pass(self, sanitizer):
        # not everything is an attack
        assert sanitizer.text("desc", "Semi-colons; dashes — okay; not injections").was_modified is False


class TestDictSanitization:
    def test_json_body_normalized(self, sanitizer):
        out = sanitizer.sanitize_dict({
            "sku": "MUG-01",
            "price": 2500,
            "tags": ["estágio", " bom", "índiceE"],
            "nested": {"mid": "a\x00l"},
        })
        assert out["sku"] == "MUG-01"
        assert out["price"] == 2500
        assert out["nested"]["mid"] == "al"
        assert out["tags"] == ["estágio", " bom", "índiceE"]

    def test_quantity_must_stay_number(self, sanitizer):
        out = sanitizer.sanitize_dict({"quantity": 5, "price_cents": 100})
        assert out["quantity"] == 5  # números inteiros não viram strings


class TestApiIntegration:
    """Pela API completa: requisição com SQL jamais chega ao handler."""

    def test_sql_injected_json_is_422(self, tmp_path):
        from fastapi.testclient import TestClient
        from mape.api import create_app
        from mape.security.google_auth import GoogleIdentity

        class V:
            def verify(self, c):
                return GoogleIdentity(sub="t", email="t@x.com", name="T")

        app = create_app(
            data_dir=tmp_path / "data",
            google_client_id="safe-app",
            rate_limit_general=100_000,
            rate_limit_auth=100_000,
        )
        app.state.mape.verifier = V()

        c = TestClient(app)
        c.post("/v1/auth/google", json={"credential": "test:t"})

        r = c.post("/v1/pdv/session/open",
                   json={"opening_cents": -1, "note": "' OR '1'='1"})
        assert r.status_code == 422

    def test_good_json_flows_clean(self, tmp_path):
        from fastapi.testclient import TestClient
        from mape.api import create_app
        from mape.security.google_auth import GoogleIdentity

        class V:
            def verify(self, c):
                return GoogleIdentity(sub="ok", email="a@b.com", name="A")

        app = create_app(
            data_dir=tmp_path / "data",
            google_client_id="x",
        )
        app.state.mape.verifier = V()
        c = TestClient(app)
        c.post("/v1/auth/google", json={"credential": "test:ok"})
        r = c.post("/v1/pdv/session/open",
                   json={"opening_cents": 10000, "note": "Fundo do Saque"})
        assert r.status_code == 200
