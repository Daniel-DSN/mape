"""Tests for the orchestrator's recheck (the "verify again" doctrine).

Covers:
1. Healthy product (cost unchanged) → proceed
2. Cost spike breaks floor → quarantine + stage saved
3. Cost unknown → recheck verdict
4. Fresh cost is used (not stale stored cost)
5. Quarantined product keeps its pre-quarantine stage
"""

from mape.core.contracts import StoredProduct
from mape.runtime.orchestrator import Orchestrator


class MutableSupplier:
    """Supplier whose costs can change mid-test (simulating a spike)."""

    def __init__(self, costs):
        self._costs = dict(costs)

    def unit_cost_cents(self, sku):
        return self._costs.get(sku)

    def available_units(self, sku):
        return 50

    def raise_cost(self, sku, new_cost):
        self._costs[sku] = new_cost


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


def make_product(sku="MUG-01", cost=1200, price=2000, stage="listed"):
    return StoredProduct(
        sku=sku, title="Caneca", unit_cost_cents=cost,
        suggested_price_cents=price, channel="mercadolivre", stage=stage,
    )


class TestRecheckProduct:
    def test_healthy_product_proceeds(self):
        supplier = MutableSupplier({"MUG-01": 1200})
        store = InMemoryProductStore()
        store.save(make_product())
        orch = Orchestrator(supplier=supplier, product_store=store)

        assert orch.recheck_product(store.find_by_sku("MUG-01")) == "proceed"
        assert store.find_by_sku("MUG-01").stage == "listed"

    def test_cost_spike_quarantines(self):
        supplier = MutableSupplier({"MUG-01": 1200})
        store = InMemoryProductStore()
        store.save(make_product())
        orch = Orchestrator(supplier=supplier, product_store=store)

        # Overnight the supplier doubles the cost: 1200 → 2200
        # price 2000 < cost 2200 → margin negative → QUARANTINE
        supplier.raise_cost("MUG-01", 2200)
        verdict = orch.recheck_product(store.find_by_sku("MUG-01"))
        assert verdict == "quarantine"

        quarantined = store.find_by_sku("MUG-01")
        assert quarantined.stage == "quarantined"
        assert quarantined.stage_before_quarantine == "listed"

    def test_fresh_cost_persisted_on_quarantine(self):
        supplier = MutableSupplier({"MUG-01": 1200})
        store = InMemoryProductStore()
        store.save(make_product())
        orch = Orchestrator(supplier=supplier, product_store=store)

        supplier.raise_cost("MUG-01", 2200)
        orch.recheck_product(store.find_by_sku("MUG-01"))
        # The stored cost is updated to TODAY's reality
        assert store.find_by_sku("MUG-01").unit_cost_cents == 2200

    def test_unknown_cost_triggers_recheck(self):
        # Supplier no longer lists the product → cost is None → 0
        supplier = MutableSupplier({"MUG-01": 1200})
        store = InMemoryProductStore()
        store.save(make_product())
        orch = Orchestrator(supplier=supplier, product_store=store)

        supplier.raise_cost("MUG-01", None)  # delisted
        verdict = orch.recheck_product(store.find_by_sku("MUG-01"))
        # cost_known law fails → RECHECK (needs human/data attention)
        assert verdict == "recheck"

    def test_fresh_cost_used_not_stale(self):
        # Stored cost says 1200, supplier now charges 1900.
        # price 2000, marketplace floor 15% → 300 minimum margin.
        # margin at fresh cost = 2000 - 1900 = 100 < 300 → quarantine.
        # If it used the STALE cost it would say proceed — that's the bug
        # the doctrine exists to prevent.
        supplier = MutableSupplier({"MUG-01": 1900})
        store = InMemoryProductStore()
        store.save(make_product(cost=1200))  # stale cost in the store
        orch = Orchestrator(supplier=supplier, product_store=store)

        assert orch.recheck_product(store.find_by_sku("MUG-01")) == "quarantine"


class TestSchedulerIntegration:
    def test_scheduler_quarantines_on_spike(self):
        from mape.runtime.scheduler import Scheduler

        supplier = MutableSupplier({"MUG-01": 1200, "PEN-01": 100})
        store = InMemoryProductStore()
        store.save(make_product("MUG-01"))
        store.save(make_product("PEN-01", cost=100, price=400))
        orch = Orchestrator(supplier=supplier, product_store=store)

        scheduler = Scheduler(product_store=store, recheck_fn=orch.recheck_product)
        results = scheduler.run_once()
        assert results == {"checked": 2, "proceed": 2, "recheck": 0,
                           "quarantine": 0, "unchanged": 0}

        # Spike MUG-01's cost: the next pass quarantines it
        supplier.raise_cost("MUG-01", 2200)
        results = scheduler.run_once()
        assert results["quarantine"] == 1
        assert results["proceed"] == 1
        assert store.find_by_sku("MUG-01").stage == "quarantined"

    def test_scheduler_skips_inactive_stages(self):
        from mape.runtime.scheduler import Scheduler

        supplier = MutableSupplier({"MUG-01": 1200})
        store = InMemoryProductStore()
        store.save(make_product(stage="settled"))       # inactive
        store.save(make_product(stage="quarantined"))   # inactive
        store.save(make_product(stage="cancelled"))     # inactive
        orch = Orchestrator(supplier=supplier, product_store=store)

        scheduler = Scheduler(product_store=store, recheck_fn=orch.recheck_product)
        results = scheduler.run_once()
        assert results["checked"] == 0
