"""Listing factory tests — the automated pipeline."""

import json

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

    PRODUCT_RESPONSE = {
        "code": "0",
        "result": {
            "ae_item_base_info_dto": {
                "subject": "Thermal Bottle 500ml",
                "detail": "<p>Keep drinks hot for 12 hours</p>",
                "mobile_detail": "mobile detail",
            },
            "ae_item_sku_info_dtos": [
                {"offer_sale_price": "21.69", "sku_attr": "14:366",
                 "sku_id": "12000023999200390"},
            ],
            "ae_multimedia_info_dto": {
                "image_urls": [
                    "https://ae.com/img1.jpg", "https://ae.com/img2.jpg",
                ],
            },
            "package_info_dto": {
                "gross_weight": "0.45",
                "package_length": 20,
                "package_width": 12,
                "package_height": 8,
                "product_unit": 100000015,
            },
        },
    }

    class MockClient:
        def __init__(self, package=None, freight_templates=None, images=None,
                     freight_cents=300):
            self.package = package
            self.freight_templates = freight_templates
            self.images = images
            self.freight_cents = freight_cents
            self.uploads = []

        def freight_query(self, product_id, quantity, **kwargs):
            """ds.freight.query — the REAL quote the landed cost uses."""
            return {"code": "0", "result": {"delivery_options": [{
                "code": "CAINIAO_STD",
                "shipping_fee_cent": f"{self.freight_cents / 100:.2f}",
                "shipping_fee_format": f"$ {self.freight_cents / 100:.2f}",
                "shipping_fee_currency": kwargs.get("currency", "BRL"),
                "min_delivery_days": 5,
                "max_delivery_days": 12,
                "tracking": "true",
            }]}}

        def _post(self, method, params):
            if method == "aliexpress.freight.redefining.listfreighttemplate":
                return {"code": "0", "aeop_freight_template_d_t_o_list": []}
            response = json.loads(json.dumps(TestListingFactory.PRODUCT_RESPONSE))
            result = response["result"]
            if self.package is not None:
                result["package_info_dto"] = self.package
            if self.images is not None:
                result["ae_multimedia_info_dto"]["image_urls"] = self.images
            return response

        def list_freight_templates(self):
            if self.freight_templates is None:
                return [
                    {"template_id": "1000", "is_default": "true"},
                    {"template_id": "703476858", "is_default": "false"},
                ]
            return self.freight_templates

        def upload_photobank(self, image_bytes, file_name, group_id=""):
            self.uploads.append((image_bytes, file_name))
            return f"https://g02.a.alicdn.com/kf/{file_name}"

    @staticmethod
    def _factory(client=None, **kwargs):
        kwargs.setdefault("downloader", lambda url: b"img-bytes")
        return ListingFactory(client or TestListingFactory.MockClient(), **kwargs)

    def test_process_success(self):
        result = self._factory().process("1005005169097710")
        assert result.status == "success", result.error_message
        assert result.listing_payload is not None
        assert "multi_country_price_configuration" in result.listing_payload
        assert len(result.languages_generated) > 0

    def test_process_batch(self):
        result = self._factory().process_batch(["1001", "1002", "1003"])
        assert len(result) == 3
        assert all(r.status == "success" for r in result)

    def test_description_comes_from_detail(self):
        """ds.product.get has `detail`/`mobile_detail` — no `description`."""
        result = self._factory().process("1005005169097710")
        assert result.status == "success"
        assert result.listing_payload["description"] == "<p>Keep drinks hot for 12 hours</p>"

    def test_payload_has_multi_language(self):
        result = self._factory().process("1005005169097710")
        payload = result.listing_payload
        assert "multi_language_subject_list" in payload
        assert "multi_language_description_list" in payload
        assert len(payload["multi_language_subject_list"]) > 1

    def test_multi_language_contains_original_locale(self):
        """Doc: the lists MUST contain the original locale (en here)."""
        result = self._factory().process("1005005169097710")
        languages = {e["language"] for e in result.listing_payload["multi_language_subject_list"]}
        assert "en" in languages

    def test_payload_has_country_pricing(self):
        result = self._factory().process("1005005169097710")
        pricing = result.listing_payload["multi_country_price_configuration"]
        assert pricing["price_type"] == "absolute"
        assert len(pricing["country_price_list"]) > 0

    def test_country_pricing_keys_on_sku_code(self):
        """Doc: sku_price_by_country_list carries sku_code, not sku_id."""
        result = self._factory().process("1005005169097710")
        country = result.listing_payload["multi_country_price_configuration"]["country_price_list"][0]
        entry = country["sku_price_by_country_list"][0]
        assert "sku_code" in entry
        assert "sku_id" not in entry

    def test_country_cost_uses_that_market_currency(self):
        """A US cost is quoted in USD/en_US — the old probe asked every
        country in BRL/pt_BR (a US price in the wrong currency)."""
        captured = {}

        class CapturingClient(TestListingFactory.MockClient):
            def _post(self, method, params):
                if params.get("ship_to_country") == "US":
                    captured.update(params)
                return super()._post(method, params)

        factory = self._factory(client=CapturingClient())
        cost = factory._get_country_cost("100500", "US")
        assert captured["target_currency"] == "USD"
        assert captured["target_language"] == "en_US"
        assert cost is not None

    def test_country_cost_includes_the_real_freight(self):
        """Landed: the SKU price PLUS its ds.freight.query quote —
        the same cost the order will actually pay."""
        factory = self._factory(
            client=TestListingFactory.MockClient(freight_cents=500)
        )
        # 21.69 → 2169 + 500 = 2669
        assert factory._get_country_cost("100500", "BR") == 2669

    def test_country_cost_refuses_without_a_real_quote(self):
        """No freight quote for any SKU ≠ zero freight: the market is
        refused (None) instead of listing at a fictional cost."""

        class NoFreightClient(TestListingFactory.MockClient):
            def freight_query(self, product_id, quantity, **kwargs):
                raise RuntimeError("DELIVERY_INFO_EMPTY")

        factory = self._factory(client=NoFreightClient())
        assert factory._get_country_cost("100500", "BR") is None

    def test_unknown_country_cost_is_refused(self):
        """An unmapped market is refused (None), never priced on an
        invented conversion."""
        assert self._factory()._get_country_cost("100500", "XX") is None

    def test_required_post_fields_present(self):
        """Doc: required by solution.product.post (weight, package_*,
        inventory_deduction_strategy, freight_template_id, language)."""
        result = self._factory().process("1005005169097710")
        payload = result.listing_payload
        assert payload["weight"] == "0.45"
        assert payload["package_length"] == 20
        assert payload["package_width"] == 12
        assert payload["package_height"] == 8
        assert payload["inventory_deduction_strategy"] == "place_order_withhold"
        assert payload["freight_template_id"] == 703476858
        assert payload["language"] == "en"
        assert payload["product_unit"] == 100000015

    def test_store_name_not_sent(self):
        """`store_name` is not a solution.product.post parameter."""
        result = self._factory().process("1005005169097710")
        assert "store_name" not in result.listing_payload

    def test_freight_template_skips_default_1000(self):
        """Doc: template id 1000 does not work for oversea sellers."""
        client = self.MockClient(freight_templates=[
            {"template_id": "1000"}, {"template_id": "703476858"},
        ])
        result = self._factory(client).process("1005005169097710")
        assert result.status == "success"
        assert result.listing_payload["freight_template_id"] == 703476858

    def test_missing_freight_template_errors(self):
        client = self.MockClient(freight_templates=[])
        result = self._factory(client).process("1005005169097710")
        assert result.status == "error"
        assert "freight_template_id" in result.error_message

    def test_configured_freight_template_wins(self):
        result = self._factory(freight_template_id=12345).process("1005005169097710")
        assert result.status == "success"
        assert result.listing_payload["freight_template_id"] == 12345

    def test_images_must_come_from_photobank(self):
        result = self._factory().process("1005005169097710")
        for url in result.listing_payload["main_image_urls_list"]:
            assert url.startswith("https://g02.a.alicdn.com/kf/")

    def test_photobank_failure_errors(self):
        def broken(url):
            raise RuntimeError("cannot download")

        result = self._factory(downloader=broken).process("1005005169097710")
        assert result.status == "error"
        assert "Photobank" in result.error_message

    def test_missing_package_info_errors(self):
        client = self.MockClient(package={
            "package_length": 20, "package_width": 12, "package_height": 8,
        })
        result = self._factory(client).process("1005005169097710")
        assert result.status == "error"
        assert "gross_weight" in result.error_message

    def test_invalid_package_dims_error(self):
        client = self.MockClient(package={
            "gross_weight": "0.45", "package_length": 0,
            "package_width": 12, "package_height": 8,
        })
        result = self._factory(client).process("1005005169097710")
        assert result.status == "error"
        assert "package_length" in result.error_message

    def test_error_handled(self):
        class BrokenClient:
            def _post(self, method, params):
                raise RuntimeError("network down")

        result = self._factory(BrokenClient()).process("123")
        assert result.status == "error"
        assert result.error_message

    def test_attribute_list_from_json(self, tmp_path):
        """POP Step 2: operator-provided values ride attribute_list."""
        (tmp_path / "listing_attributes.json").write_text(
            '[{"aliexpress_attribute_name_id": 14,'
            ' "aliexpress_attribute_value_id": 593}]',
            encoding="utf-8",
        )
        result = self._factory(data_dir=tmp_path).process("1005005169097710")
        assert result.status == "success"
        assert result.listing_payload["attribute_list"] == [
            {"aliexpress_attribute_name_id": 14,
             "aliexpress_attribute_value_id": 593}
        ]

    def test_no_attribute_list_without_file(self, tmp_path):
        result = self._factory(data_dir=tmp_path).process("1005005169097710")
        assert result.status == "success"
        assert "attribute_list" not in result.listing_payload

    def test_broken_attribute_file_is_ignored(self, tmp_path):
        (tmp_path / "listing_attributes.json").write_text(
            "not json", encoding="utf-8"
        )
        result = self._factory(data_dir=tmp_path).process("1005005169097710")
        assert result.status == "success"
        assert "attribute_list" not in result.listing_payload
