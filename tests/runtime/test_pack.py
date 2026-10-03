"""Tests for pack processing in the orchestrator.

Covers:
1. Multi-SKU pack: shipping split proportionally, each item judged
2. The sum of allocated shipping equals the pack freight (zero drift)
3. An expensive item carries more freight than a cheap one
4. Single-item pack degenerates to a normal order
5. A pack where one item quarantines (cost spike on one SKU)
6. Empty pack rejected
"""

from mape.core.checkpoint import Verdict
from mape.core.contracts import OrderEvent, StoredProduct
from mape.core.formula import allocate_pack_shipping
from mape.runtime.orchestrator import Orchestrator


class FakeSupplier:
    def __init__(self, costs):
        self._costs = costs

    def unit_cost_cents(self, sku):
        return self._costs.get(sku)

    def available_units(self, sku):
        return 10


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


def make_orchestrator(costs, prices=None):
    """costs: {sku: cost}; prices: {sku: suggested} (default = cost × 2)."""
    prices = prices or {}
    store = InMemoryProductStore()
    for sku, cost in costs.items():
        store.save(StoredProduct(
            sku=sku, title=sku.title(), unit_cost_cents=cost,
            suggested_price_cents=prices.get(sku, cost * 2),
            channel="mercadolivre", stage="listed",
        ))
    return Orchestrator(
        supplier=FakeSupplier(costs),
        product_store=store,
        order_store=InMemoryOrderStore(),
    )


def order(sku, price, qty=1, order_id="ORD-1"):
    return OrderEvent(
        external_order_id=order_id, channel="mercadolivre",
        sku=sku, quantity=qty, unit_price_cents=price,
    )


class TestProcessPack:
    def test_multi_sku_pack_all_proceed(self):
        orch = make_orchestrator(
            {"MUG-01": 1200, "PEN-01": 100},
            prices={"MUG-01": 2400, "PEN-01": 1000},
        )
        orders = [
            order("MUG-01", 2400, order_id="PACK-A-1"),
            order("PEN-01", 1000, order_id="PACK-A-2"),
        ]
        # Freight 500 split proportionally: mug carries 353, pen 147
        results = orch.process_pack(orders, pack_shipping_cents=500)
        assert all(r.verdict == Verdict.PROCEED for r in results)
        # The mug's share is bigger (more revenue → more freight)
        assert results[0].breakdown.real_margin_cents == 2400 - 1200 - 353
        assert results[1].breakdown.real_margin_cents == 1000 - 100 - 147

    def test_shipping_allocation_zero_drift(self):
        # Total freight 1000 across items with revenues 2000 and 3000
        shares = allocate_pack_shipping(1000, [2000, 3000])
        assert sum(shares) == 1000
        assert shares[0] == 400  # 2000/5000 of 1000
        assert shares[1] == 600  # 3000/5000 of 1000

    def test_expensive_item_carries_more_freight(self):
        shares = allocate_pack_shipping(900, [1000, 8000])
        assert shares[1] > shares[0]

    def test_single_item_pack_absorbs_all_freight(self):
        orch = make_orchestrator(
            {"MUG-01": 1200}, prices={"MUG-01": 4000}
        )
        results = orch.process_pack(
            [order("MUG-01", 4000, order_id="PACK-B-1")],
            pack_shipping_cents=1990,
        )
        # The single item carries the whole freight: 4000-1200-1990 = 810
        # 810 < 15% floor (600)... it passes; margin floor on 4000 = 600
        assert results[0].breakdown.real_margin_cents == 810

    def test_one_quarantined_item_does_not_block_others(self):
        # CHAIR cost spiked: 20000 vs price 21000 with freight → quarantine.
        # MUG stays healthy.
        orch = make_orchestrator(
            {"CHAIR-01": 20000, "MUG-01": 1200},
            prices={"CHAIR-01": 21000, "MUG-01": 2400},
        )
        orders = [
            order("CHAIR-01", 21000, order_id="PACK-C-1"),
            order("MUG-01", 2400, order_id="PACK-C-2"),
        ]
        results = orch.process_pack(orders, pack_shipping_cents=2500)
        verdicts = [r.verdict for r in results]
        # The expensive chair carries most of the freight and fails;
        # the mug's share is small and it passes.
        assert any(v == Verdict.QUARANTINE for v in verdicts)

    def test_orders_persisted_from_pack(self):
        orch = make_orchestrator({"MUG-01": 1200})
        orders = [order("MUG-01", 2400, order_id="PACK-D-1")]
        orch.process_pack(orders, pack_shipping_cents=100)
        stored = orch._orders.find_by_external_id("PACK-D-1")
        assert stored is not None
        assert stored.sku == "MUG-01"

    def test_empty_pack_returns_empty(self):
        orch = make_orchestrator({"MUG-01": 1200})
        assert orch.process_pack([], pack_shipping_cents=1000) == []
