"""Catalog builder — AliExpress search results become the supplier CSV.

The merge rules (pure logic, no I/O):
- SKU = AE-{product_id} — stable across searches
- Existing rows stay unless the search re-finds them (update)
- Keywords = the search term + clean title tokens (feeds matching)
- Stock empty = dropship (unknown → the stock law does not apply)
"""

from __future__ import annotations

import re

FIELDNAMES = ["sku", "title", "cost_cents", "category_id",
              "dimensions", "stock", "keywords", "orders", "rating"]

MAX_TITLE = 120
MAX_KEYWORD_TOKENS = 6


def clean_keywords(title: str, base_keyword: str) -> str:
    """The search term first, then meaningful title tokens."""
    words = re.findall(r"[a-zà-ú0-9]{3,}", (title or "").lower())
    seen: set[str] = set()
    ordered: list[str] = []
    for word in words:
        if word not in seen:
            seen.add(word)
            ordered.append(word)
        if len(ordered) >= MAX_KEYWORD_TOKENS:
            break
    return " ".join([base_keyword] + ordered)


def merge_products(
    existing_rows: list[dict],
    products: list,
    keyword: str,
) -> tuple[list[dict], int, int]:
    """Merge AliExpress products into catalog rows.

    Returns (rows, added, updated). Existing rows for SKUs not in
    this search SURVIVE — searches accumulate into one catalog.
    """
    merged: dict[str, dict] = {}
    for row in existing_rows:
        sku = (row.get("sku") or "").strip()
        if sku:
            merged[sku] = dict(row)

    added = 0
    updated = 0
    for product in products:
        sku = f"AE-{product.product_id}"
        row = {
            "sku": sku,
            "title": (product.title or "")[:MAX_TITLE],
            "cost_cents": str(product.cost_cents),
            "category_id": "aliexpress",
            "dimensions": product.dimensions or "",
            "stock": "" if product.stock is None else str(product.stock),
            "keywords": clean_keywords(product.title or "", keyword),
            # Popularity: the market's own vote (best-seller signal)
            "orders": "" if product.orders_count is None else str(product.orders_count),
            "rating": "" if product.rating is None else str(product.rating),
        }
        if sku in merged:
            updated += 1
        else:
            added += 1
        merged[sku] = row

    rows = [merged[sku] for sku in sorted(merged)]
    return rows, added, updated
