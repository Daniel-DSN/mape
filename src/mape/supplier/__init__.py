"""Supplier package — implements the core's SupplierCatalogPort.

Two implementations:
- CsvSupplier: manual catalog (you fill the file — full control)
- AliexpressSupplier: real AliExpress dropshipping API (auto-sourcing)
Both implement the same Port — the orchestrator doesn't know which is active.
"""

from .csv_supplier import CsvSupplier
from .aliexpress_supplier import AliexpressSupplier, AliexpressProductEntry

__all__ = ["CsvSupplier", "AliexpressSupplier", "AliexpressProductEntry"]
