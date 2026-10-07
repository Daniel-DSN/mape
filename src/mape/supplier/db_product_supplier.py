"""DbProductSupplier — the products TABLE as a cost source.

The counter's honest fallback when no CSV catalog exists on disk.
Serverless starts with an empty /tmp every cold start — the
supplier.csv an operator drops locally never rides the deployment
— but the STAGED PRODUCTS live in the database with their costs,
surviving every instance recycling. The PDV never 503s for want of
a file again: it sells what the catalog staged.

Implements SupplierCatalogPort over one tenant's product
repository (the tenant wall rides the repo — a DB supplier never
leaks another tenant's SKU).
"""

from __future__ import annotations

from ..core.contracts import SupplierCatalogPort


class DbProductSupplier(SupplierCatalogPort):
    """Products repository → the supplier catalog contract."""

    def __init__(self, products_repo) -> None:
        self._repo = products_repo

    def unit_cost_cents(self, sku: str) -> int:
        product = self._repo.find_by_sku(sku)
        if product is None:
            return 0  # nobody has it (router skips cost <= 0)
        return product.unit_cost_cents

    def available_units(self, sku: str) -> int | None:
        """Unknown — dropship honesty: the stock ledger speaks on
        its own endpoint; the cost truth is what the counter needs."""
        return None
