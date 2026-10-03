"""CSV Supplier — reads a catalog file and implements SupplierCatalogPort.

The simplest honest supplier: a CSV file you control. Each row is a
product with its cost, dimensions, category and stock. The file is
yours — you fill it after negotiating with the real dropship supplier.

Format (comma-separated, first row = header):
    sku,title,cost_cents,category_id,dimensions,stock,keywords

    keywords = comma-separated terms used to match against trends.
    When a trending keyword matches, the orchestrator finds the source.

Example (note: dimensions contain commas, so they must be QUOTED):
    sku,title,cost_cents,category_id,dimensions,stock,keywords
    CHAIR-01,Cadeira Gamer,45900,MLB193945,"70x80x120,15000",10,"cadeira gamer"
    MUG-01,Caneca Personalizada,1200,MLB1430,"10x10x15,350",50,"caneca"

Implements the core's SupplierCatalogPort:
    unit_cost_cents(sku) → what the supplier charges
    available_units(sku) → stock (None = unknown/dropship)
    search_by_keyword(keyword) → products matching a trend
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from ..core.contracts import SupplierCatalogPort


@dataclass(frozen=True)
class SupplierEntry:
    """One product in the supplier's catalog."""

    sku: str
    title: str
    cost_cents: int
    category_id: str
    dimensions: str
    stock: int | None
    keywords: tuple[str, ...]
    orders_count: int | None = None
    """The market's vote: how many buyers already chose this."""
    rating: float | None = None
    """The product's score (0-5) — quality signal."""


class CsvSupplier(SupplierCatalogPort):
    """Reads a supplier catalog from a CSV file.

    Pure data access: reads the file once at construction, serves
    queries from memory. No network, no API — just your file.
    """

    def __init__(self, csv_path: Path) -> None:
        self._path = Path(csv_path)
        self._entries: dict[str, SupplierEntry] = {}
        self._load()

    def _load(self) -> None:
        """Parse the CSV into memory. Empty or missing file = empty catalog."""
        self._entries.clear()
        if not self._path.exists():
            return
        with open(self._path, newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            for row in reader:
                sku = (row.get("sku") or "").strip()
                if not sku:
                    continue
                stock_raw = (row.get("stock") or "").strip()
                keywords_raw = (row.get("keywords") or "").strip()
                orders_raw = (row.get("orders") or "").strip()
                rating_raw = (row.get("rating") or "").strip()
                self._entries[sku] = SupplierEntry(
                    sku=sku,
                    title=(row.get("title") or "").strip(),
                    cost_cents=int(row.get("cost_cents") or 0),
                    category_id=(row.get("category_id") or "").strip(),
                    dimensions=(row.get("dimensions") or "").strip(),
                    stock=int(stock_raw) if stock_raw else None,
                    keywords=tuple(
                        k.strip().lower()
                        for k in keywords_raw.split(",")
                        if k.strip()
                    ),
                    orders_count=int(orders_raw) if orders_raw else None,
                    rating=float(rating_raw) if rating_raw else None,
                )

    # ------------------------------------------------------------------
    # SupplierCatalogPort implementation
    # ------------------------------------------------------------------

    def unit_cost_cents(self, sku: str) -> int:
        entry = self._entries.get(sku)
        return entry.cost_cents if entry else 0

    def available_units(self, sku: str) -> int | None:
        entry = self._entries.get(sku)
        return entry.stock if entry else None

    # ------------------------------------------------------------------
    # Trend matching (used by the orchestrator's sourcing step)
    # ------------------------------------------------------------------

    def search_by_keyword(self, keyword: str) -> list[SupplierEntry]:
        """Find products whose keywords match a trending term."""
        term = keyword.strip().lower()
        if not term:
            return []
        return [
            entry for entry in self._entries.values()
            if any(term in kw for kw in entry.keywords)
        ]

    def get_entry(self, sku: str) -> SupplierEntry | None:
        """The full entry (title, dimensions, etc.) for a SKU."""
        return self._entries.get(sku)

    def all_skus(self) -> list[str]:
        return sorted(self._entries.keys())

    def catalog_size(self) -> int:
        return len(self._entries)
