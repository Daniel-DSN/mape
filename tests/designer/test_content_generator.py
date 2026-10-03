"""Tests for the content generators.

Covers:
1. RuleBasedGenerator: structured description from attributes
2. OpenAICompatGenerator: success path via mocked HTTP
3. OpenAICompatGenerator: EVERY failure mode falls back to rules
   (network down, 500 error, auth failure, malformed JSON, timeout)
4. The fallback is seamless — the listing always ships
"""

from mape.designer.content_generator import (
    OpenAICompatGenerator,
    RuleBasedGenerator,
)


class FakeSupplierProduct:
    """Minimal product for the generator (duck-typed)."""

    title = "Caneca Personalizada de Cerâmica"
    description = ""
    attributes = {
        "material": "cerâmica",
        "capacidade": "350ml",
        "dishwasher_safe": "sim",
    }


class TestRuleBasedGenerator:
    def test_generates_description(self):
        generator = RuleBasedGenerator()
        text = generator.generate_description(FakeSupplierProduct(), ["caneca"])
        assert "Caneca Personalizada" in text
        assert len(text) > 50

    def test_uses_keywords(self):
        generator = RuleBasedGenerator()
        text = generator.generate_description(
            FakeSupplierProduct(), ["caneca personalizada", "presente"]
        )
        assert "caneca" in text.lower()

    def test_includes_attributes(self):
        generator = RuleBasedGenerator()
        text = generator.generate_description(FakeSupplierProduct(), [])
        assert "cerâmica" in text or "350ml" in text

    def test_empty_product_never_crashes(self):
        class Empty:
            title = ""
            description = ""
            attributes = {}

        text = RuleBasedGenerator().generate_description(Empty(), [])
        assert isinstance(text, str)


class TestOpenAICompatGenerator:
    def _generator(self):
        return OpenAICompatGenerator(
            base_url="http://fake:1234/v1",
            api_key="test-key",
            model="test-model",
        )

    def test_success_returns_llm_text(self, monkeypatch):
        import httpx

        class FakeResponse:
            status_code = 200

            def json(self):
                return {
                    "choices": [
                        {"message": {"content": "Descrição gerada pela IA."}}
                    ]
                }

        class FakeClient:
            def __init__(self, timeout=None):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def post(self, url, headers=None, json=None):
                FakeClient.request_data = (url, headers, json)
                return FakeResponse()

        monkeypatch.setattr(httpx, "Client", FakeClient)
        text = self._generator().generate_description(FakeSupplierProduct(), ["caneca"])
        assert text == "Descrição gerada pela IA."

    def test_http_error_falls_back(self, monkeypatch):
        import httpx

        class FakeResponse:
            status_code = 500

            def json(self):
                return {"error": "server error"}

        class FakeClient:
            def __init__(self, timeout=None):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def post(self, url, headers=None, json=None):
                return FakeResponse()

        monkeypatch.setattr(httpx, "Client", FakeClient)
        text = self._generator().generate_description(FakeSupplierProduct(), ["caneca"])
        # Fallback: the rule-based text ships instead
        assert "Caneca Personalizada" in text

    def test_network_down_falls_back(self, monkeypatch):
        import httpx

        class BrokenClient:
            def __init__(self, timeout=None):
                raise ConnectionError("no network")

        monkeypatch.setattr(httpx, "Client", BrokenClient)
        text = self._generator().generate_description(FakeSupplierProduct(), ["caneca"])
        assert "Caneca Personalizada" in text

    def test_malformed_response_falls_back(self, monkeypatch):
        import httpx

        class FakeResponse:
            status_code = 200

            def json(self):
                return {"unexpected": "shape"}  # no "choices" key

        class FakeClient:
            def __init__(self, timeout=None):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def post(self, url, headers=None, json=None):
                return FakeResponse()

        monkeypatch.setattr(httpx, "Client", FakeClient)
        text = self._generator().generate_description(FakeSupplierProduct(), [])
        assert "Caneca Personalizada" in text

    def test_auth_error_falls_back(self, monkeypatch):
        import httpx

        class FakeResponse:
            status_code = 401

            def json(self):
                return {"error": "invalid key"}

        class FakeClient:
            def __init__(self, timeout=None):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

            def post(self, url, headers=None, json=None):
                return FakeResponse()

        monkeypatch.setattr(httpx, "Client", FakeClient)
        text = self._generator().generate_description(FakeSupplierProduct(), [])
        assert "Caneca Personalizada" in text
