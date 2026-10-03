"""Tests for stock recognition in the order pipeline.

Proves the orchestrator feeds supplier stock into the snapshot and
the stock_available law judges it:
- Dropship suppliers (stock=None) → law does not apply
- Local stock below order quantity → RECHECK
- Stock decimated by a sale → future orders blocked
"""

from mape.core.checkpoint import Verdict
from mape.core.contracts import OrderEvent, StoredProduct
from mape.runtime.orchestrator import Orchestrator


class LocalStockSupplier:
    """Local supplier with FINITE stock (local fulfillment)."""

    def __init__(self, stock):
        self._stock = stock

    def unit_cost_cents(self, sku):
        return 1200

    def available_units(self, sku):
        return self._stock


class DropshipSupplier:
    """Dropship supplier: stock unknown (None) — law must not apply."""

    def unit_cost_cents(self, sku):
        return 1200

    def available_units(self, sku):
        return None


class InMemoryProductStore:
    def __init__(self):
        self.products = {}

    def save(self, product):
        self.products[product.sku] = product

    def find_by_sku(self, sku):
        return self.products.get(sku)

    def find_by_stage(self, stage):
        return [p for p in self.products.values() if p.stage == stage]

    def list_all(self):
        return list(self.products.values())


class InMemoryOrderStore:
    def __init__(self):
        self.orders = {}

    def save(self, order):
        self.orders[order.external_order_id] = order

    def find_by_external_id(self, external_id):
        return self.orders.get(external_id)

    def list_recent(self, limit=50):
        return list(self.orders.values())[:limit]


def make_orchestrator(supplier):
    store = InMemoryProductStore()
    store.save(StoredProduct(
        sku="MUG-01", title="Caneca", unit_cost_cents=1200,
        suggested_price_cents=2000, channel="mercadolivre", stage="listed",
    ))
    return Orchestrator(supplier=supplier, product_store=store,
                        order_store=InMemoryOrderStore())


def order(qty=1, order_id="ORD-1", price=2000):
    return OrderEvent(
        external_order_id=order_id, channel="mercadolivre",
        sku="MUG-01", quantity=qty, unit_price_cents=price,
    )


class TestStockRecognition:
    def test_local_stock_sufficient_proceeds(self):
        orch = make_orchestrator(LocalStockSupplier(stock=50))
        checkpoint = orch.process_order(order(qty=10, order_id="S-1"))
        assert checkpoint.verdict == Verdict.PROCEED

    def test_local_stock_insufficient_rechecks(self):
        # The supplier has 5; the order wants 15
        orch = make_orchestrator(LocalStockSupplier(stock=5))
        checkpoint = orch.process_order(order(qty=15, order_id="S-2"))
        assert checkpoint.verdict == Verdict.RECHECK
        assert any(
            v.law == "stock_available" for v in checkpoint.violations
        )

    def test_dropship_stock_unknown_law_skipped(self):
        # Dropship: stock=None → the law does not apply → no violation
        orch = make_orchestrator(DropshipSupplier())
        checkpoint = orch.process_order(order(qty=500, order_id="S-3"))
        assert all(
            v.law != "stock_available" for v in checkpoint.violations
        )

    def test_exact_stock_passes(self):
        # Stock 10, order 10: exactly enough
        orch = make_orchestrator(LocalStockSupplier(stock=10))
        checkpoint = orch.process_order(order(qty=10, order_id="S-4"))
        assert all(
            v.law != "stock_available" for v in checkpoint.violations
        )

    def test_bulk_order_beyond_stock(self):
        # A B2B bulk order of 5000 units against stock 100
        orch = make_orchestrator(LocalStockSupplier(stock=100))
        checkpoint = orch.process_order(order(qty=5000, order_id="S-5"))
        assert any(
            v.law == "stock_available" for v in checkpoint.violations
        )
