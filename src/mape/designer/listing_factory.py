"""Listing Factory — the automated pipeline: product → global listing.

The complete flow (fully automated):
1. Input: N products from the catalog (champions with 50k+ sales)
2. For each product:
   a. Get product data (ds.product.get: title, detail, images, SKUs,
      package_info_dto → weight/dimensions required by the POP post)
   b. Upload images to Photobank (aliexpress.photobank.redefining.
      uploadimageforsdk) — solution.product.post REJECTS third-party
      CDN urls (error F00-00-10006)
   c. Calculate optimal price per country (MultiCountryRouter.optimize_pricing)
   d. Translate title + description to 10+ languages (LLM NVIDIA NIM / rules)
   e. Generate the POP listing payload (global_listing.build_global_listing)
3. Output: list of POPListingPayloads ready for solution.product.post
   (client.post_product)

Doc mechanics honored here (solution.product.post parameter table):
- required: inventory_deduction_strategy, freight_template_id, weight,
  main_image_urls_list, package_length/width/height, sku_info_list
  (price + sku_code per sku), language
- freight_template_id: real seller template — id 1000 (the default)
  does not work for oversea sellers; resolved from
  aliexpress.freight.redefining.listfreighttemplate when not configured
- multi_language_* lists must contain the ORIGINAL locale
- sku_price_by_country_list keys on sku_code (not sku_id)
- attribute_list (POP guide Step 2) comes from
  data/listing_attributes.json — values must be the ones the
  attribute query API returned (isv.7010025 rejects invented values)

The factory is a PIPELINE: each step feeds the next. If any step
fails, the product is SKIPPED (never blocks the batch).
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from ..market.global_listing import build_global_listing
from ..market.multilanguage import languages_for_countries
from ..market.order_router import MultiCountryRouter
from .llm_translator import LLMConfig, translate_batch

PHOTOBANK_MAX_BYTES = 3 * 1024 * 1024
DEFAULT_FREIGHT_TEMPLATE = 1000


def _env_int(name: str) -> int:
    try:
        return int(os.environ.get(name, "") or 0)
    except ValueError:
        return 0


def _download(url: str) -> bytes:
    """Fetch one image for the photobank upload (max 3MB, docId 617)."""
    import httpx

    with httpx.Client(timeout=30.0, follow_redirects=True) as client:
        response = client.get(url)
        response.raise_for_status()
        return response.content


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

    quality_verdict: str = ""
    """What the quality gate decided: publish | blocked | unknown.
    Empty when no gate ran (the pipeline may be used without one)."""

    quality_reason: str = ""
    """Why — the platform's `optimization_suggestion` when it blocked."""

    ai_notes: list[str] = field(default_factory=list)
    """What the AI copy writer did per language — 'pt: gerado',
    'es: caiu para a tradução (resCode 501)'. The chargeable calls this
    run made are an expense; leaving no trace of them is how a bill
    grows unnoticed."""


class ListingFactory:
    """The automated pipeline: catalog products → global POP listings."""

    def __init__(
        self,
        client,
        llm_config: LLMConfig | None = None,
        data_dir: Path | None = None,
        *,
        freight_template_id: int | None = None,
        category_id: int | None = None,
        inventory_deduction_strategy: str = "place_order_withhold",
        downloader=None,
        quality_gate=None,
        ai_copy=None,
        ai_languages: tuple[str, ...] = (),
    ) -> None:
        """Args:
        client: AliexpressClient (DS API for data, POP APIs for listing)
        llm_config: LLM endpoint for translation (None = rules only)
        freight_template_id: MAPE_AE_FREIGHT_TEMPLATE_ID when omitted
        category_id: MAPE_AE_CATEGORY_ID when omitted (0 = unset)
        inventory_deduction_strategy: doc values place_order_withhold /
            payment_success_deduct
        downloader: image fetcher (tests inject bytes without network)
        quality_gate: optional callable(product_id) ->
            market.quality.QualityVerdict. When it refuses, the listing
            is BUILT but not marked publishable. None disables the
            gate (the pipeline must keep working without it).
        ai_copy: optional designer.ai_copy.AiCopyWriter. The AI
            endpoints are `chargeable: true`, so this is opt-in and the
            writer caches by input hash — a re-run costs nothing.
        ai_languages: which languages the AI writes. Empty = never call
            it (the LLM/rule translation stays).
        """
        self._client = client
        self._llm = llm_config
        self._data_dir = data_dir or Path("data")
        self._quality_gate = quality_gate
        self._ai_copy = ai_copy
        self._ai_languages = tuple(ai_languages or ())
        self._freight = (
            _env_int("MAPE_AE_FREIGHT_TEMPLATE_ID")
            if freight_template_id is None
            else int(freight_template_id)
        )
        self._category = (
            _env_int("MAPE_AE_CATEGORY_ID")
            if category_id is None
            else int(category_id)
        )
        self._strategy = inventory_deduction_strategy
        self._download = downloader or _download

    def process(
        self,
        product_id: str,
        target_countries: list[str] | None = None,
    ) -> FactoryResult:
        """Generate ONE product's global listing.

        Steps:
        0. freight template id (required by the doc)
        1. ds.product.get → product data + images + package info
        2. Photobank upload → POP-valid image URLs
        3. Price optimization per country
        4. Multi-language translation (original locale included)
        5. POP payload assembly
        """
        countries = target_countries or ["BR", "US", "DE", "FR", "IT", "ES",
                                          "GB", "JP", "KR", "VN", "TH", "MX"]
        try:
            if not self._resolve_freight_template():
                return FactoryResult(
                    product_id=product_id,
                    title="",
                    status="error",
                    error_message=(
                        "freight_template_id required by solution.product.post: "
                        "create one at freighttemplate.aliexpress.com or set "
                        "MAPE_AE_FREIGHT_TEMPLATE_ID"
                    ),
                )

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
            # Doc (ds.product.get): the description fields are `detail`
            # and `mobile_detail` — there is no `description`.
            description = (
                base_info.get("detail") or base_info.get("mobile_detail") or ""
            )
            # Doc types image_urls as String ("url;url;..."), the SDK
            # sometimes answers a list — normalize or [:6] cuts chars.
            from ..translator.aliexpress import image_tuple
            image_urls = list(image_tuple(multimedia.get("image_urls")))
            package = self._package_info(result)

            if not title or not skus:
                return FactoryResult(
                    product_id=product_id,
                    title=title,
                    status="error",
                    error_message="No title or SKUs from product.get",
                )
            if not image_urls:
                return FactoryResult(
                    product_id=product_id,
                    title=title,
                    status="error",
                    error_message="No images from product.get",
                )

            photobank_urls = self._upload_to_photobank(image_urls)
            if not photobank_urls:
                return FactoryResult(
                    product_id=product_id,
                    title=title,
                    status="error",
                    error_message=(
                        "Photobank upload failed for every image "
                        "(solution.product.post rejects non-platform urls, "
                        "error F00-00-10006)"
                    ),
                )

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

            needed_langs = languages_for_countries(countries)
            translations = translate_batch(
                title, description, needed_langs, self._llm
            )
            # Doc: the multi_language lists MUST contain the original
            # locale (language=en here — it is the main language).
            translations.setdefault("en", (title, description))

            # The AI writer replaces the per-language text where it is
            # configured. Opt-in (chargeable) and it NEVER removes a
            # language: a refusal falls back to the translation already
            # in hand, and the reason is reported.
            ai_notes = self._apply_ai_copy(
                title, description, translations
            )

            payload = self._build_payload(
                product_id=product_id,
                title=title,
                description=description,
                images=photobank_urls,
                country_pricing={
                    c: listing.country_pricing[c].suggested_price_cents
                    for c in listing.country_pricing
                },
                translations=translations,
                package=package,
            )

            # The quality gate runs AFTER the payload is built and
            # BEFORE anyone posts it. Building first is deliberate: a
            # blocked product still yields a payload the operator can
            # inspect, translate or fix by hand — the gate refuses to
            # PUBLISH, not to prepare.
            verdict_label, verdict_reason = self._run_quality_gate(
                product_id
            )

            return FactoryResult(
                product_id=product_id,
                title=title,
                status="success",
                listing_payload=payload,
                languages_generated=list(translations.keys()),
                quality_verdict=verdict_label,
                quality_reason=verdict_reason,
                ai_notes=ai_notes,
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

    def _apply_ai_copy(
        self, title: str, description: str, translations: dict
    ) -> list[str]:
        """Replace per-language copy with the platform's AI, where asked.

        Rules, in order of importance:
        - it never REMOVES a language. `multi_language_subject_list` must
          cover the markets we priced, so a refused generation falls
          back to the translation already in hand;
        - it never raises. These endpoints are chargeable AND failable
          (501 rate limit, 1000 sensitive data, 1002 risk filter), and a
          listing must still ship when the copy writer refuses;
        - it reports every call's outcome, because a chargeable call
          that nobody sees is a bill that grows unnoticed.
        """
        notes: list[str] = []
        if not self._ai_copy or not self._ai_languages:
            return notes

        from .ai_copy import AiCallError

        # The category drives the generation quality; without one the
        # doc's endpoint refuses, so ask with what we actually know.
        categories = [str(self._category)] if self._category else []

        for language in self._ai_languages:
            if language not in translations:
                notes.append(f"{language}: não traduzido — IA não chamada")
                continue
            try:
                if categories:
                    titles = self._ai_copy.titles(
                        product_name=title, category=categories,
                        language=language, description=description[:500],
                    )
                    if titles.variants:
                        new_title = titles.best
                        body = self._ai_copy.description(
                            title=new_title, category=categories,
                            language=language,
                            original=description[:2000] or "",
                        )
                        new_desc = body.best or translations[language][1]
                        translations[language] = (new_title, new_desc)
                        notes.append(f"{language}: IA"
                                     + (" (cache)" if titles.cached else ""))
                    else:
                        notes.append(
                            f"{language}: IA sem variantes — "
                            f"mantida a tradução"
                        )
                else:
                    notes.append(
                        f"{language}: sem categoria (MAPE_AE_CATEGORY_ID) — "
                        f"IA não chamada"
                    )
            except (AiCallError, ValueError) as exc:
                # The doc's refusals are actionable text: report it
                # instead of swallowing it into a generic failure.
                notes.append(f"{language}: caiu para a tradução "
                             f"({str(exc)[:80]})")
            except Exception as exc:
                notes.append(f"{language}: erro inesperado na IA "
                             f"({type(exc).__name__}: {str(exc)[:60]})")
        return notes

    def _run_quality_gate(self, product_id: str) -> tuple[str, str]:
        """(label, reason) from the quality gate — never raises.

        A gate that throws must not take the pipeline down with it: the
        failure is reported as "unknown", which the caller treats as
        publishable. The alternative — a broken quality check silently
        halting every listing — would be worse than no gate at all.
        """
        if self._quality_gate is None:
            return "", ""
        try:
            verdict = self._quality_gate(product_id)
        except Exception as exc:
            return "unknown", f"portão de qualidade falhou: {str(exc)[:120]}"
        if verdict is None:
            return "", ""
        publish = getattr(verdict, "publish", True)
        return ("publish" if publish else "blocked",
                str(getattr(verdict, "reason", "")))

    def _resolve_freight_template(self) -> int:
        """The REQUIRED freight_template_id (doc: id 1000 won't do).

        Configured id wins; otherwise ask AliExpress for this
        seller's templates and take the first real one.
        """
        if self._freight:
            return self._freight
        try:
            templates = self._client.list_freight_templates()
        except Exception:
            return 0
        for template in templates:
            template_id = int(str(template.get("template_id") or 0))
            if template_id > 0 and template_id != DEFAULT_FREIGHT_TEMPLATE:
                self._freight = template_id
                return template_id
        return 0

    def _package_info(self, result: dict) -> dict:
        """package_info_dto → the required weight/package_* fields.

        Doc (solution.product.post): weight (kg, 0.001..500) and
        package_length/width/height (cm, 1..700) are REQUIRED — ds
        .product.get is where they come from.
        """
        package = result.get("package_info_dto") or {}
        weight = str(package.get("gross_weight") or "").strip()
        dims = {
            key: int(package.get(key) or 0)
            for key in ("package_length", "package_width", "package_height")
        }
        try:
            weight_value = float(weight)
        except ValueError:
            weight_value = 0.0
        if not weight or not 0.001 <= weight_value <= 500:
            raise ValueError(
                "package_info_dto.gross_weight missing/invalid "
                "(doc: weight required, kg, 0.001..500)"
            )
        for key, value in dims.items():
            if not 1 <= value <= 700:
                raise ValueError(
                    f"package_info_dto.{key} missing/invalid "
                    "(doc: required, cm, 1..700)"
                )
        return {
            "weight": weight,
            "package_length": dims["package_length"],
            "package_width": dims["package_width"],
            "package_height": dims["package_height"],
            "product_unit": int(package.get("product_unit") or 0),
        }

    def _get_country_cost(self, product_id: str, country: str) -> int | None:
        """Get the cheapest LANDED supplier cost for delivery to a country.

        Landed = the SKU's price in THAT market's currency/language
        (market_of(country)) + its REAL freight quote (ds.freight.query,
        the same API the order flow pays). A SKU without a real freight
        quote is SKIPPED — pricing on an invented zero would list at a
        cost the order can't honor. An unknown market is refused (None).
        """
        import logging

        from ..core.money import to_cents
        from ..market.context import market_of
        from ..market.freight import freight_quoter_for

        logger = logging.getLogger("mape.listing_factory")
        try:
            market = market_of(country)
        except ValueError as exc:
            logger.warning("min-price probe skipped for %s — %s", country, exc)
            return None
        try:
            raw = self._client._post("aliexpress.ds.product.get", {
                "product_id": product_id,
                "ship_to_country": market.country,
                "target_currency": market.currency,
                "target_language": market.language,
            })
        except Exception as exc:
            # REPORTED: a failed price probe means the listing prices
            # blind — the caller must know why.
            logger.warning(
                "min-price probe failed for %s — %s: %s",
                getattr(self, "_last_product_id", "?"), type(exc).__name__, exc,
            )
            return None

        skus = raw.get("result", {}).get("ae_item_sku_info_dtos", []) or []
        quoter = freight_quoter_for(self._client, market)
        best: int | None = None
        for sku in skus:
            price = to_cents(str(sku.get("offer_sale_price") or "0"))
            if price <= 0:
                continue
            try:
                quote = quoter(
                    product_id, 1, "", str(sku.get("sku_id") or ""),
                ) or {}
            except Exception as exc:
                # No real quote for THIS sku/destination: skip it, never
                # fall back to a fabricated zero freight.
                logger.warning(
                    "freight probe failed for %s → %s (sku %s) — %s: %s",
                    product_id, market.country, sku.get("sku_id"),
                    type(exc).__name__, exc,
                )
                continue
            landed = price + int(quote.get("freight_cents") or 0)
            best = landed if best is None else min(best, landed)
        return best

    def _upload_to_photobank(self, image_urls: list[str]) -> list[str]:
        """Upload images to the Photobank (docId 617).

        Returns the photobank urls only — solution.product.post
        rejects anything that is not a platform url (F00-00-10006).
        Images that fail (download >3MB, upload error) are dropped;
        an empty list means the product cannot be posted.
        """
        uploaded: list[str] = []
        for url in image_urls[:6]:
            try:
                image_bytes = self._download(url)
                if not image_bytes or len(image_bytes) > PHOTOBANK_MAX_BYTES:
                    continue
                name = url.split("?")[0].rstrip("/").rsplit("/", 1)[-1]
                uploaded.append(
                    self._client.upload_photobank(image_bytes, name or "image.jpg")
                )
            except Exception as exc:
                # REPORTED, not swallowed: a failed upload is a fact
                # the caller needs (the listing goes online with fewer
                # images — silently losing one hides a supplier's dead
                # CDN and ships a worse listing).
                import logging

                logging.getLogger("mape.listing_factory").warning(
                    "photobank upload failed for %s — %s: %s",
                    url, type(exc).__name__, exc,
                )
                continue
        return uploaded

    def _build_payload(
        self,
        product_id: str,
        title: str,
        description: str,
        images: list[str],
        country_pricing: dict[str, int],
        translations: dict[str, tuple[str, str]],
        package: dict,
    ) -> dict:
        """Assemble the POP listing payload (solution.product.post)."""
        payload = build_global_listing(
            product_title=title,
            product_description=description[:5000],
            product_id=product_id,
            images=images,
            category_id=self._category,
            freight_template_id=self._freight,
            country_pricing=country_pricing,
            sku_code=f"MAPE-{product_id[-6:]}",
            languages=[
                (lang, texts[0][:218], texts[1])
                for lang, texts in sorted(translations.items())
            ],
            weight=package["weight"],
            package_length=package["package_length"],
            package_width=package["package_width"],
            package_height=package["package_height"],
            inventory_deduction_strategy=self._strategy,
            product_unit=package["product_unit"],
        ).to_post_dict()
        attributes = self._load_attributes()
        if attributes:
            payload["attribute_list"] = attributes
        return payload

    def _load_attributes(self) -> list[dict]:
        """attribute_list from data/listing_attributes.json (doc Step 2).

        Values must come from the category attribute query
        (getchildattributesresultbypostcateidandpath) — the factory
        never invents them (isv.7010025 rejects made-up values).
        """
        path = self._data_dir / "listing_attributes.json"
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
        if not isinstance(raw, list):
            return []
        return [a for a in raw if isinstance(a, dict)]
