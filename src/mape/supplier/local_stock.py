"""Local stock — the units physically in hand at the counter.

The atravessador sells without stock, but the PDV counter implies
goods in hand for immediate delivery. This ledger tracks those units
in a simple JSON file (`data/local_stock.json`):

    {"MUG-01": 5, "CHAIR-01": 2}

Rules:
- No entry = the SKU is dropship-only (no local stock, law skips)
- A counter sale DECREMENTS the entry — the goods left the drawer
- Never negative: selling below local stock means the entry lied,
  so it zeroes out and the sale notes it
- Rupture alerts come from StockManager against these levels
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class StockMovementResult:
    """What happened to local stock after one sale line."""

    sku: str
    quantity_sold: int
    remaining: int | None
    """None = the SKU has no local stock (dropship)."""
    negative_prevented: bool = False
    """True if the entry was bigger than reality — zeroed with a note."""


class LocalStockLedger:
    """JSON-file ledger of units physically at the counter."""

    def __init__(self, path: Path) -> None:
        self._path = Path(path)

    # -- Reading ----------------------------------------------------------

    def get(self, sku: str) -> int | None:
        """Units in hand; None = no entry (dropship SKU)."""
        data = self._load()
        return data.get(sku)

    def list_all(self) -> dict[str, int]:
        """Every SKU with local stock."""
        return dict(self._load())

    # -- Writing ----------------------------------------------------------

    def set(self, sku: str, units: int) -> None:
        """Define the units in hand for one SKU."""
        if units < 0:
            raise ValueError(f"local stock cannot be negative, got {units}")
        data = self._load()
        data[sku] = units
        self._save(data)

    def remove_entry(self, sku: str) -> None:
        """Forget a SKU's local stock (back to dropship)."""
        data = self._load()
        data.pop(sku, None)
        self._save(data)

    def decrement(self, sku: str, quantity: int) -> StockMovementResult:
        """Consume units after a counter sale.

        If the entry cannot cover the sale, it zeroes (never negative)
        and flags `negative_prevented` — the operator should recount.
        """
        if quantity <= 0:
            raise ValueError(f"quantity must be positive, got {quantity}")
        data = self._load()
        if sku not in data:
            return StockMovementResult(
                sku=sku, quantity_sold=quantity, remaining=None
            )

        current = data[sku]
        if current >= quantity:
            data[sku] = current - quantity
            self._save(data)
            return StockMovementResult(
                sku=sku, quantity_sold=quantity, remaining=data[sku]
            )

        # The entry lied: more sold than stocked. Zero it, flag it.
        data[sku] = 0
        self._save(data)
        return StockMovementResult(
            sku=sku, quantity_sold=quantity, remaining=0,
            negative_prevented=True,
        )

    # -- File IO ------------------------------------------------------------

    def _load(self) -> dict:
        if not self._path.exists():
            return {}
        try:
            return json.loads(self._path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}  # corrupted file: treat as empty, never crash the sale

    def _save(self, data: dict) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )


class LocalStockSupplier:
    """Wraps any supplier: local stock OVERRIDES the catalog's.

    The PDV counter sells what is in hand first. When the drawer has
    units, THAT is the truth for the stock_available law; when it
    does not, the wrapped supplier's stock (or None) answers.
    """

    def __init__(self, inner, local: LocalStockLedger) -> None:
        self._inner = inner
        self._local = local

    def unit_cost_cents(self, sku: str):
        return self._inner.unit_cost_cents(sku)

    def available_units(self, sku: str):
        local = self._local.get(sku)
        if local is not None:
            return local
        return self._inner.available_units(sku)

    def search_by_keyword(self, keyword: str):
        search = getattr(self._inner, "search_by_keyword", None)
        return search(keyword) if search else []
