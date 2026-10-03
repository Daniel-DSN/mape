"""Supplier package — implements the core's SupplierCatalogPort.

Two implementations:
- CsvSupplier: manual catalog (you fill the file — full control)
- AlibabaSupplier: real AliExpress dropshipping API (auto-sourcing)
Both implement the same Port — the orchestrator doesn't know which is active.
"""

from .csv_supplier import CsvSupplier
from .alibaba_supplier import AlibabaSupplier, AlibabaProductEntry

__all__ = ["CsvSupplier", "AlibabaSupplier", "AlibabaProductEntry"]
