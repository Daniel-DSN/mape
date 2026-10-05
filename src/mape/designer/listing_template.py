"""Listing templates — every product gets its OWN announcement.

Each product carries its default template (the supplier's content:
title, description, images) and the user can OVERRIDES anything per
SKU. A "list" and "get" pair — the design layer that generates the
announcement for the marketplace is never rewritten, only customized.

Files on disk:
    data/listing_templates/{sku}.json        — the template (generated)
    data/listing_customizations/{sku}.json   — user overrides

What a product looks like in a template:
    title: AliExpress title (truncated to 80 chars — ML's limit)
    description: grouped sections with the product's details
    images: the AliExpress media list (what the DP had)
    price: our minimum viable price (from the formula)
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ListingTemplate:
    """One product's listing blueprint — what can be overridden."""

    sku: str
    title: str
    """The marketplace it goes to (ML 80 chars max)."""
    description: str
    """The HTML/text selling description."""
    images: tuple[str, ...]
    """The supplier's deliverable photos."""
    price_cents: int
    """The formula's minimum viable price (for THIS market)."""
    listing_type: str
    """gold_special | gold_pro | free — ML, Shopee, Amazon all accept."""
    category_id: str
    """Domain definition on the marketplace (MLB-MUGS, etc.)."""

    # User-only overrides (None = use the template's default)
    title_override: str | None = None
    description_override: str | None = None
    price_override_cents: int | None = None

    @property
    def effective_title(self) -> str:
        return (self.title_override or self.title).strip()

    @property
    def effective_description(self) -> str:
        return (self.description_override or self.description).strip()

    @property
    def effective_price_cents(self) -> int:
        return self.price_override_cents or self.price_cents


class ListingTemplateStore:
    """File-backed template storage. Each product has at most ONE."""

    def __init__(self, root: Path) -> None:
        self._dir = root / "listing_templates"
        self._dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # The template lives in one JSON file per SKU
    # ------------------------------------------------------------------

    def save(self, template: ListingTemplate) -> None:
        path = self._dir / f"{template.sku}.json"
        path.write_text(json.dumps({
            "sku": template.sku,
            "title": template.title,
            "description": template.description,
            "images": list(template.images),
            "price_cents": template.price_cents,
            "listing_type": template.listing_type,
            "category_id": template.category_id,
            "title_override": template.title_override,
            "description_override": template.description_override,
            "price_override_cents": template.price_override_cents,
        }, indent=2, ensure_ascii=False), encoding="utf-8")
        import os
        os.chmod(path, 0o600)

    def get(self, sku: str) -> ListingTemplate | None:
        path = self._dir / f"{sku}.json"
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return ListingTemplate(
            sku=data["sku"], title=data["title"],
            description=data.get("description") or "",
            images=tuple(data.get("images") or []),
            price_cents=int(data.get("price_cents") or 0),
            listing_type=data.get("listing_type") or "gold_special",
            category_id=data.get("category_id") or "",
            title_override=data.get("title_override"),
            description_override=data.get("description_override"),
            price_override_cents=data.get("price_override_cents"),
        )

    def exists(self, sku: str) -> bool:
        return (self._dir / f"{sku}.json").exists()

    # ------------------------------------------------------------------
    # The customization: only what the user wrote overrides
    # ------------------------------------------------------------------

    def apply_overrides(
        self,
        sku: str,
        title: str | None = None,
        description: str | None = None,
        price_cents: int | None = None,
    ) -> ListingTemplate:
        """Apply the user's overrides — the product's default stays as base."""
        base = self.get(sku)
        if base is None:
            raise LookupError(f"no template for '{sku}'")
        from dataclasses import replace
        updated = replace(
            base,
            title_override=title or base.title_override,
            description_override=description or base.description_override,
            price_override_cents=price_cents or base.price_override_cents,
        )
        self.save(updated)
        return updated


def template_from_product(product) -> ListingTemplate:
    """Generate the template from an AliexpressProduct (AliExpress detail).

    We keep the AliExpress branding assets (images, descriptions) as
    the DEFAULT, and let the user customize at will.
    """
    title = (product.title or "Product")[:80]
    sections = []
    if product.description:
        sections.append(product.description.strip())
    if product.dimensions:
        sections.append(f"Package: {product.dimensions}")
    if product.orders_count:
        sections.append(f"Proven by {product.orders_count}+ buyers.")
    if product.rating is not None:
        sections.append(f"Rating: ★ {product.rating}")

    description = "\n\n".join(sections) or (
        "Excellent product, verified quality."
    )
    return ListingTemplate(
        sku=product.product_id if hasattr(product, "product_id") else product.sku,
        title=title,
        description=description,
        images=tuple(product.images) if getattr(product, "images") else (),
        price_cents=product.cost_cents if hasattr(product, "cost_cents") else 0,
        listing_type="gold_special",
        category_id="",
    )
