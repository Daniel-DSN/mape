"""Multi-country listing builder — ONE post, ALL countries, optimized prices.

The model (from the user's docs, confirmed by API probe):
- AliExpress POP: ONE product post is visible in ALL ~200 countries
- NO separate listings per country needed
- AliExpress auto-localizes (currency, shipping display)
- multi_country_price_configuration: OPTIONAL per-country prices
- multi_language_subject_list: OPTIONAL per-language titles

What this builder generates:
1. The POP product payload (ready for aliexpress.solution.product.post)
2. Per-country pricing (from the order_router's optimization)
3. Multi-language titles/descriptions (optional, for conversion optimization)

The key answer to the user's question:
    Cada fornecedor JÁ TEM listagens visíveis globalmente (uma postagem).
    Você NÃO precisa de template por país — MAS pode otimizar o preço
    por país via multi_country_price_configuration, e o título/descrição
    por idioma via multi_language lists.
"""

from __future__ import annotations

from dataclasses import dataclass


# ---------------------------------------------------------------------------
# The POP listing payload (what we send to AliExpress)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CountryPrice:
    """One SKU's price in one country's market."""

    ship_to_country: str
    price_cents: int
    sku_id: str = ""


@dataclass(frozen=True)
class MultiCountryPriceConfig:
    """The multi_country_price_configuration block for the POP post."""

    price_type: str = "absolute"
    """'absolute' = fixed prices per country (what we want)."""

    country_prices: tuple[CountryPrice, ...] = ()
    """One entry per country with per-SKU prices."""

    def to_dict(self) -> dict:
        return {
            "price_type": self.price_type,
            "country_price_list": [
                {
                    "ship_to_country": cp.ship_to_country,
                    "sku_price_by_country_list": [
                        {"sku_id": cp.sku_id, "price": f"{cp.price_cents / 100:.2f}"}
                    ],
                }
                for cp in self.country_prices
            ],
        }


@dataclass(frozen=True)
class LanguageContent:
    """One language variant of the product title/description."""

    language: str
    """e.g., 'pt', 'en', 'es', 'de'"""

    subject: str
    """Product title in this language (max 128 chars)."""

    web_detail: str
    """HTML description in this language."""


@dataclass(frozen=True)
class POPListingPayload:
    """The COMPLETE payload for aliexpress.solution.product.post.

    One post → visible globally → per-country prices → per-language titles.
    """

    # Base listing (shared across ALL countries)
    subject: str
    """Default title (English, auto-translated by AliExpress)."""

    description: str
    """Default description HTML."""

    aliexpress_category_id: int = 0
    """Leaf category (is_leaf_category=true required)."""

    freight_template_id: int = 0
    """Shipping template (must exist before posting)."""

    sku_info_list: tuple = ()
    """SKU definitions: price, inventory, sku_code, attributes."""

    # Multi-country pricing (OPTIONAL but powerful)
    multi_country_pricing: MultiCountryPriceConfig | None = None

    # Multi-language (OPTIONAL, improves local conversion)
    multi_language_subject_list: tuple[LanguageContent, ...] = ()

    # Images (MUST be from AliExpress Photobank)
    main_image_urls_list: tuple[str, ...] = ()

    def to_post_dict(self) -> dict:
        """The payload dict ready for aliexpress.solution.product.post."""
        payload = {
            "subject": self.subject,
            "description": self.description,
            "aliexpress_category_id": str(self.aliexpress_category_id),
            "freight_template_id": str(self.freight_template_id),
            "sku_info_list": [
                {
                    "price": f"{sku.get('price_cents', 0) / 100:.2f}",
                    "inventory": sku.get("inventory", 0),
                    "sku_code": sku.get("sku_code", ""),
                    "sku_attributes_list": sku.get("sku_attributes_list", []),
                }
                for sku in self.sku_info_list
            ],
            "main_image_urls_list": list(self.main_image_urls_list),
            "language": "en",
        }

        # Multi-country pricing
        if self.multi_country_pricing:
            payload["multi_country_price_configuration"] = (
                self.multi_country_pricing.to_dict()
            )

        # Multi-language
        if self.multi_language_subject_list:
            payload["multi_language_subject_list"] = [
                {"language": lc.language, "subject": lc.subject}
                for lc in self.multi_language_subject_list
            ]
            payload["multi_language_description_list"] = [
                {"language": lc.language, "web_detail": lc.web_detail}
                for lc in self.multi_language_subject_list
            ]

        return payload


# ---------------------------------------------------------------------------
# The builder: from supplier product + pricing → POP payload
# ---------------------------------------------------------------------------


def build_global_listing(
    product_title: str,
    product_description: str,
    product_id: str,
    images: list[str],
    category_id: int,
    freight_template_id: int,
    country_pricing: dict[str, int],
    sku_id: str = "",
    base_inventory: int = 999,
    languages: list[tuple[str, str, str]] | None = None,
) -> POPListingPayload:
    """Generate the complete POP listing for global visibility.

    Args:
        country_pricing: from MultiCountryRouter.optimize_pricing()
        languages: optional [(lang, title, desc), ...] for localization
    """
    # Base SKU (one SKU, global inventory)
    base_price = min(country_pricing.values()) if country_pricing else 0
    sku_info = {
        "price_cents": base_price,
        "inventory": base_inventory,
        "sku_code": f"MAPE-{product_id[-6:]}",
        "sku_attributes_list": [],
    }

    # Multi-country pricing
    country_prices = tuple(
        CountryPrice(
            ship_to_country=code,
            price_cents=price,
            sku_id=sku_info["sku_code"],
        )
        for code, price in sorted(country_pricing.items())
    )
    pricing = MultiCountryPriceConfig(
        price_type="absolute",
        country_prices=country_prices,
    )

    # Multi-language (optional)
    lang_contents = tuple(
        LanguageContent(language=lang, subject=title, web_detail=desc)
        for lang, title, desc in (languages or [])
    )

    return POPListingPayload(
        subject=product_title[:128],
        description=product_description,
        aliexpress_category_id=category_id,
        freight_template_id=freight_template_id,
        sku_info_list=(sku_info,),
        multi_country_pricing=pricing,
        multi_language_subject_list=lang_contents,
        main_image_urls_list=tuple(images[:6]),
    )


def generate_country_pricing_summary(
    payload: POPListingPayload,
    country_names: dict[str, str] | None = None,
) -> str:
    """Human-readable summary of the listing's pricing per country."""
    if not payload.multi_country_pricing:
        return "No multi-country pricing configured."

    lines = [
        f"  {'Country':<20} {'Price':>10} {'SKU':<15}",
        f"  {'-'*50}",
    ]
    for cp in payload.multi_country_pricing.country_prices:
        name = (country_names or {}).get(cp.ship_to_country, cp.ship_to_country)
        lines.append(f"  {name:<20} R$ {cp.price_cents / 100:>8.2f} {cp.sku_id:<15}")
    return "\n".join(lines)
