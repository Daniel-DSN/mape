"""Listing Factory — the automated pipeline: product → global listing.

The complete flow (fully automated):
1. Input: N products from the catalog (champions with 50k+ sales)
2. For each product:
   a. Get product data (ds.product.get: title, description, images, SKUs)
   b. Upload images to Photobank (aliexpress.photobank.redefining.uploadimageforsdk)
   c. Calculate optimal price per country (MultiCountryRouter.optimize_pricing)
   d. Translate title + description to 10+ languages (LLM NVIDIA NIM / rules)
   e. Generate the POP listing payload (global_listing.build_global_listing)
3. Output: list of POPListingPayloads ready for solution.product.post

The factory is a PIPELINE: each step feeds the next. If any step
fails, the product is SKIPPED (never blocks the batch).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from ..market.multilanguage import languages_for_countries
from ..market.order_router import MultiCountryRouter
from .brand import Brand
from .llm_translator import LLMConfig, translate_batch


@dataclass(frozen=True)
class FactoryResult:
    """One product's listing factory output."""

    product_id: str
    title: str
    status: str
    """success | skipped | error"""

    listing_payload: dict | None = None
    """The POP listing dict (ready for solution.product.post)."""

    languages_generated: list[str] = None
    error_message: str = ""


class ListingFactory:
    """The automated pipeline: catalog products → global POP listings."""

    def __init__(
        self,
        client,
        llm_config: LLMConfig | None = None,
        data_dir: Path | None = None,
    ) -> None:
        """Args:
        client: AlibabaClient (DS API for product data)
        llm_config: LLM endpoint for translation (None = rules only)
        """
        self._client = client
        self._llm = llm_config
        self._data_dir = data_dir or Path("data")

    def process(
        self,
        product_id: str,
        target_countries: list[str] | None = None,
    ) -> FactoryResult:
        """Generate ONE product's global listing.

        Steps:
        1. ds.product.get → product data + images
        2. Photobank upload → POP-valid image URLs
        3. Price optimization per country
        4. Multi-language translation
        5. POP payload assembly
        """
        countries = target_countries or ["BR", "US", "DE", "FR", "IT", "ES",
                                          "GB", "JP", "KR", "VN", "TH", "MX"]
        try:
            # STEP 1: Get product data
            raw = self._client._post("aliexpress.ds.product.get", {
                "product_id": product_id,
                "ship_to_country": "BR",
                "target_currency": "BRL",
                "target_language": "pt_BR",
            })
            result = raw.get("result", {})
            base_info = result.get("ae_item_base_info_dto", {})
            skus = result.get("ae_item_sku_info_dtos", [])
            multimedia = result.get("ae_multimedia_info_dto", {})

            title = base_info.get("subject", "")
            description = base_info.get("description", "") or title
            # Doc types image_urls as String ("url;url;..."), the SDK
            # sometimes answers a list — normalize or [:6] cuts chars.
            from ..translator.alibaba import image_tuple
            image_urls = list(image_tuple(multimedia.get("image_urls")))

            if not title or not skus:
                return FactoryResult(
                    product_id=product_id,
                    title=title,
                    status="error",
                    error_message="No title or SKUs from product.get",
                )

            # STEP 2: Upload images to Photobank
            photobank_urls = self._upload_to_photobank(image_urls)

            # STEP 3: Price optimization per country
            supplier_costs = {}
            retail_prices = {}
            for country in countries:
                cost = self._get_country_cost(product_id, country)
                if cost:
                    supplier_costs[country] = cost

            # Use supplier cost as baseline retail estimate
            # (in production: search local retail for accurate pricing)
            for country in supplier_costs:
                retail_prices[country] = supplier_costs[country] * 3  # 3x markup

            listing = MultiCountryRouter.optimize_pricing(retail_prices, supplier_costs)

            # STEP 4: Multi-language translation
            needed_langs = languages_for_countries(countries)
            translations = translate_batch(
                title, description, needed_langs, self._llm
            )

            # STEP 5: Assemble the POP payload
            payload = self._build_payload(
                product_id=product_id,
                title=title,
                description=description,
                images=photobank_urls or image_urls,
                country_pricing={
                    c: listing.country_pricing[c].suggested_price_cents
                    for c in listing.country_pricing
                },
                translations=translations,
                sku_id=f"MAPE-{product_id[-6:]}",
            )

            return FactoryResult(
                product_id=product_id,
                title=title,
                status="success",
                listing_payload=payload,
                languages_generated=list(translations.keys()),
            )

        except Exception as exc:
            return FactoryResult(
                product_id=product_id,
                title="",
                status="error",
                error_message=str(exc)[:200],
            )

    def process_batch(
        self,
        product_ids: list[str],
        target_countries: list[str] | None = None,
    ) -> list[FactoryResult]:
        """Process N products — skips failures, never blocks the batch."""
        results = []
        for pid in product_ids:
            result = self.process(pid, target_countries)
            results.append(result)
        return results

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _get_country_cost(self, product_id: str, country: str) -> int | None:
        """Get the cheapest supplier cost for delivery to a country."""
        try:
            raw = self._client._post("aliexpress.ds.product.get", {
                "product_id": product_id,
                "ship_to_country": country,
                "target_currency": "BRL",
                "target_language": "pt_BR",
            })
            skus = raw.get("result", {}).get("ae_item_sku_info_dtos", [])
            if skus:
                return int(min(float(s.get("offer_sale_price") or 0) for s in skus) * 100)
        except Exception:
            pass
        return None

    def _upload_to_photobank(self, image_urls: list[str]) -> list[str]:
        """Upload images to AliExpress Photobank (requires POP permission).

        For now: returns original URLs (they work for DS).
        When POP permission arrives: call aliexpress.photobank.redefining.uploadimageforsdk
        """
        # TODO: When POP permission is active:
        # for url in image_urls:
        #     result = self._client._post(
        #         "aliexpress.photobank.redefining.uploadimageforsdk",
        #         # Doc: image_bytes (byte[]), file_name, optional group_id
        #         {"image_bytes": download(url), "file_name": basename(url)},
        #     )
        #     photobank_url = result["result"]["photobank_url"]
        #     uploaded.append(photobank_url)
        return image_urls

    def _build_payload(
        self,
        product_id: str,
        title: str,
        description: str,
        images: list[str],
        country_pricing: dict[str, int],
        translations: dict[str, tuple[str, str]],
        sku_id: str = "",
    ) -> dict:
        """Assemble the POP listing payload."""
        # Multi-country pricing block
        country_prices = [
            {
                "ship_to_country": code,
                "sku_price_by_country_list": [
                    {"sku_id": sku_id, "price": f"{price_cents / 100:.2f}"}
                ],
            }
            for code, price_cents in sorted(country_pricing.items())
        ]

        # Multi-language blocks
        multi_lang_subjects = [
            {"language": lang, "subject": texts[0][:128]}
            for lang, texts in sorted(translations.items())
        ]
        multi_lang_descriptions = [
            {"language": lang, "web_detail": texts[1][:500]}
            for lang, texts in sorted(translations.items())
        ]

        # Base SKU
        base_price = min(country_pricing.values()) if country_pricing else 0

        brand = Brand()
        return {
            "store_name": brand.pop_store_name,
            "subject": title[:128],
            "description": description[:5000],
            "aliexpress_category_id": "0",  # TODO: auto-detect from title
            "freight_template_id": "0",     # TODO: auto-create freight template
            "language": "en",
            "sku_info_list": [
                {
                    "price": f"{base_price / 100:.2f}",
                    "inventory": 999,
                    "sku_code": sku_id,
                    "sku_attributes_list": [],
                }
            ],
            "main_image_urls_list": images[:6],
            "multi_country_price_configuration": {
                "price_type": "absolute",
                "country_price_list": country_prices,
            },
            "multi_language_subject_list": multi_lang_subjects,
            "multi_language_description_list": multi_lang_descriptions,
        }
