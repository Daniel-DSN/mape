"""Listing factory tests — the automated pipeline."""

from mape.designer.listing_factory import ListingFactory
from mape.designer.llm_translator import LLMConfig, translate_batch, translate_with_llm
from mape.market.multilanguage import _rule_based_translate


class TestRuleBasedTranslate:
    def test_portuguese(self):
        title, desc = _rule_based_translate("Test Product", "Good quality", "pt")
        assert "Frete Grátis" in title
        assert "envio direto" in desc

    def test_german(self):
        title, desc = _rule_based_translate("Test Product", "Good quality", "de")
        assert "Kostenloser Versand" in title

    def test_japanese(self):
        title, _ = _rule_based_translate("Test Product", "Good quality", "ja")
        assert "送料無料" in title

    def test_unknown_language_uses_english(self):
        title, _ = _rule_based_translate("Test Product", "Good", "xx")
        assert "Free Shipping" in title  # fallback to English template


class TestLLMTranslator:
    def test_translate_batch_without_llm(self):
        """Without LLM config, falls back to rules for every language."""
        results = translate_batch(
            "Test Product", "Good quality", ["pt", "de", "ja"]
        )
        assert len(results) == 3
        assert "Frete Grátis" in results["pt"][0]
        assert "Kostenloser Versand" in results["de"][0]
        assert "送料無料" in results["ja"][0]

    def test_llm_failure_returns_original(self):
        """When LLM crashes, returns the original English (never crashes)."""
        config = LLMConfig(
            base_url="http://localhost:1/v1",  # unreachable
            api_key="bad-key",
            model="test",
        )
        title, desc = translate_with_llm("Test", "Desc", "pt", config)
        assert title == "Test"
        assert desc == "Desc"

    def test_llm_config_defaults(self):
        from mape.designer.llm_translator import NVIDIA_NIM, GROQ
        assert "nvidia" in NVIDIA_NIM.base_url
        assert "groq" in GROQ.base_url
        assert NVIDIA_NIM.rpm_limit == 40
        assert GROQ.rpm_limit == 30


class TestListingFactory:
    """The factory with a mock client (no network)."""

    def _make_client(self):
        class MockClient:
            def _post(self, method, params):
                return {
                    "result": {
                        "ae_item_base_info_dto": {
                            "subject": "Thermal Bottle 500ml",
                            "description": "Keep drinks hot for 12 hours",
                        },
                        "ae_item_sku_info_dtos": [
                            {"offer_sale_price": "21.69", "sku_attr": "14:366"},
                        ],
                        "ae_multimedia_info_dto": {
                            "image_urls": ["https://ae.com/img1.jpg"],
                        },
                    }
                }

        return MockClient()

    def test_process_success(self):
        factory = ListingFactory(self._make_client())
        result = factory.process("1005005169097710")
        assert result.status == "success"
        assert result.listing_payload is not None
        assert "multi_country_price_configuration" in result.listing_payload
        assert len(result.languages_generated) > 0

    def test_process_batch(self):
        factory = ListingFactory(self._make_client())
        results = factory.process_batch(["1001", "1002", "1003"])
        assert len(results) == 3
        assert all(r.status == "success" for r in results)

    def test_payload_has_multi_language(self):
        factory = ListingFactory(self._make_client())
        result = factory.process("1005005169097710")
        payload = result.listing_payload
        assert "multi_language_subject_list" in payload
        assert "multi_language_description_list" in payload
        assert len(payload["multi_language_subject_list"]) > 1

    def test_payload_has_country_pricing(self):
        factory = ListingFactory(self._make_client())
        result = factory.process("1005005169097710")
        payload = result.listing_payload
        pricing = payload["multi_country_price_configuration"]
        assert pricing["price_type"] == "absolute"
        assert len(pricing["country_price_list"]) > 0

    def test_error_handled(self):
        class BrokenClient:
            def _post(self, method, params):
                raise RuntimeError("network down")

        factory = ListingFactory(BrokenClient())
        result = factory.process("123")
        assert result.status == "error"
        assert result.error_message
