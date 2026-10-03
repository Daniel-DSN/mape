"""Listing Builder — supplier catalog data → marketplace-ready listing.

The designer's core piece: takes what the SUPPLIER provides and
produces what the MARKETPLACE rewards.

ML SEO rules (from the ranking research):
- Title: 60 characters max, most important keywords first, no ALL CAPS
- Description: structured (specs → benefits → call to action)
- Category: the RIGHT category is the biggest ranking factor
- Keywords: ML's own trend keywords boost discovery

The ListingSpec output carries everything the pipeline needs to:
1. Quote the commission (category_id → listing_prices)
2. Quote the shipping (dimensions → shipping_options)
3. Compute the minimum viable price (core formula)
4. Publish the listing
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from ..core.contracts import TrendKeyword


@dataclass(frozen=True)
class SupplierProduct:
    """Raw product data from the supplier's catalog.

    What the DROPSHIP supplier gives you — often unstructured,
    inconsistent, and not marketplace-ready.
    """

    sku: str
    title: str
    """The supplier's raw title (often generic or too technical)."""
    description: str = ""
    """The supplier's raw description (often a wall of text)."""
    dimensions: str = ""
    """ML format: HxWxL,weight (e.g., '10x20x30,500')."""
    category_id: str = ""
    """ML category ID — if the supplier provides one."""
    unit_cost_cents: int = 0
    """What the supplier charges per unit."""
    brand: str = ""
    images: list[str] = field(default_factory=list)
    attributes: dict = field(default_factory=dict)
    """Free-form product attributes from the supplier."""


@dataclass(frozen=True)
class ListingSpec:
    """A marketplace-ready listing, designed from supplier data.

    This is what goes to the pipeline's PRICED stage — the core
    computes the economics, the designer handled the presentation.
    """

    sku: str
    title: str
    """SEO-optimized: keywords first, 60 chars max, title case."""
    description: str
    """Structured: specs → benefits → CTA."""
    category_id: str
    """The ML category that maximizes discovery."""
    dimensions: str
    """ML format for the shipping calculator."""
    unit_cost_cents: int
    suggested_price_cents: int = 0
    """Filled by the core's minimum_viable_price — the designer
    leaves it 0 and the pipeline fills it after the formula runs."""
    images: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    """The trend keywords this listing targets."""


class ContentGenerator(Protocol):
    """A Port for optional AI-powered content generation.

    The default implementation is rule-based (no LLM). To use an
    LLM, implement this protocol and inject it into the builder.
    The core never knows which generator is active.
    """

    def generate_description(self, product: SupplierProduct, keywords: list[str]) -> str: ...


class ListingBuilder:
    """Designs marketplace-optimized listings from supplier catalogs.

    Pure transformation: SupplierProduct + TrendKeywords → ListingSpec.
    No I/O, no network — all data arrives as parameters.
    """

    def __init__(
        self,
        content_generator: ContentGenerator | None = None,
        max_title_length: int = 60,
    ) -> None:
        self._generator = content_generator
        self._max_title = max_title_length

    def design(
        self,
        product: SupplierProduct,
        trending_keywords: list[TrendKeyword] | None = None,
    ) -> ListingSpec:
        """Create a listing from supplier data, guided by trends."""
        keywords = trending_keywords or []
        keyword_terms = [kw.keyword for kw in keywords]

        title = self._optimize_title(product, keyword_terms)
        description = self._build_description(product, keyword_terms)
        category = product.category_id or ""
        images = self._select_images(product)

        return ListingSpec(
            sku=product.sku,
            title=title,
            description=description,
            category_id=category,
            dimensions=product.dimensions,
            unit_cost_cents=product.unit_cost_cents,
            images=images,
            keywords=keyword_terms,
        )

    # ------------------------------------------------------------------

    def _optimize_title(self, product: SupplierProduct, keywords: list[str]) -> str:
        """ML SEO rules: keywords first, 60 chars max, readable.

        Strategy: if any trending keyword is relevant to this product,
        lead with it. Then the supplier's title, trimmed to fit.
        Title case (not ALL CAPS — ML penalizes shouting).
        """
        # Start with the supplier's title, cleaned up.
        base = product.title.strip()

        # Find the highest-scoring trending keyword that fits.
        best_keyword = ""
        for keyword in keywords:
            # The keyword must be shorter than the title to add value.
            if keyword.lower() not in base.lower() and len(keyword) < len(base):
                best_keyword = keyword
                break

        if best_keyword:
            # Trending keyword first, then the descriptive title.
            candidate = f"{best_keyword} {base}"
        else:
            candidate = base

        # Trim to ML's limit, cutting on a word boundary.
        if len(candidate) > self._max_title:
            candidate = candidate[: self._max_title]
            # Cut at the last complete word.
            space = candidate.rfind(" ")
            if space > 20:  # avoid cutting too aggressively
                candidate = candidate[:space]

        return candidate

    def _build_description(self, product: SupplierProduct, keywords: list[str]) -> str:
        """Generate the description — rule-based or LLM-powered.

        Rule-based (default): a structured layout with specs, benefits
        and a CTA. No fluff, no wall of text.
        """
        if self._generator is not None:
            return self._generator.generate_description(product, keywords)

        # Rule-based: structured, scannable, honest.
        sections = []

        # Opening: what the product IS (1 sentence).
        sections.append(product.title.strip().rstrip(".") + ".")

        # Specs: from the supplier's attributes, if available.
        if product.attributes:
            specs = [
                f"• {key.replace('_', ' ').title()}: {value}"
                for key, value in product.attributes.items()
                if value and str(value).strip()
            ]
            if specs:
                sections.append("\n".join(specs))

        # Supplier's own description, cleaned (if it adds info).
        if product.description and len(product.description) > 50:
            cleaned = product.description.strip()
            # Take the first 500 chars — ML descriptions get truncated.
            if len(cleaned) > 500:
                cleaned = cleaned[:500].rsplit(" ", 1)[0] + "…"
            sections.append(cleaned)

        # CTA.
        sections.append("Frete rápido e embalagem segura. Compre com confiança!")

        return "\n\n".join(sections)

    def _select_images(self, product: SupplierProduct) -> list[str]:
        """Select and order images from the supplier's catalog.

        ML rewards: clear main image, multiple angles, white
        background. The supplier's first image is usually the
        best candidate for the main listing image.
        """
        if not product.images:
            return []
        # For now: keep the supplier's order (first = main).
        # Future: score images by quality, background, resolution.
        return list(product.images)
