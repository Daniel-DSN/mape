"""Multi-catalog router — local CSV + AliExpress catalog together.

The router already picks the best supplier per SKU; this helper just
wires the catalogs that exist on disk:

    data/supplier.csv          → the local/negotiated catalog (fast shipping)
    data/aliexpress_catalog.csv   → the AliExpress dropship catalog (cheap)

If both have the same SKU, the ROUTER decides: cheapest cost wins;
tie → more units; tie → faster shipping (local 3d beats AliExpress 20d).
"""

from __future__ import annotations

from pathlib import Path

from .csv_supplier import CsvSupplier
from .router import SupplierRouter

LOCAL_CATALOG = "supplier.csv"
ALIEXPRESS_CATALOG = "aliexpress_catalog.csv"


def build_router(data_dir: Path) -> SupplierRouter:
    """Every catalog that exists, wired into one router.

    Order matters for stable tie-breaks: local first (national
    shipping wins ties), AliExpress second.
    """
    data_dir = Path(data_dir)
    catalogs: dict[str, CsvSupplier] = {}

    local_path = data_dir / LOCAL_CATALOG
    if local_path.exists():
        catalogs["csv"] = CsvSupplier(local_path)

    aliexpress_path = data_dir / ALIEXPRESS_CATALOG
    if aliexpress_path.exists():
        catalogs["aliexpress"] = CsvSupplier(aliexpress_path)

    if not catalogs:
        raise FileNotFoundError(
            f"no supplier catalogs in {data_dir} "
            f"(expected {LOCAL_CATALOG} or {ALIEXPRESS_CATALOG})"
        )
    return SupplierRouter(catalogs)


def available_catalogs(data_dir: Path) -> dict[str, bool]:
    """Which catalogs exist — for the status/health displays."""
    data_dir = Path(data_dir)
    return {
        "local": (data_dir / LOCAL_CATALOG).exists(),
        "aliexpress": (data_dir / ALIEXPRESS_CATALOG).exists(),
    }
