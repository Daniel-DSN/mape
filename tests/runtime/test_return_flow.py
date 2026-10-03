"""Tests for the return flow in the orchestrator.

Proves the full chain: stored order → rebuild breakdown →
compute_return → posting_return in the ledger → stage RETURNED.

Covers:
1. Clean return (resellable, commission refunded)
2. Damaged goods (cost written off)
3. Channel keeps the commission
4. Unknown order → None
5. The damage matches the formula's ReturnImpact
6. The product stage rolls back to returned
"""

from mape.core.checkpoint import Verdict
from mape.core.contracts import OrderEvent, StoredProduct
from mape.runtime.orchestrator import Orchestrator


class FakeSupplier:
    def unit_cost_cents(self, sku):
        return {"MUG-01": 1200}.get(sku, 0)

    def available_units(self, sku):
        return 50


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


class InMemoryPostingStore:
    def __init__(self):
        self.postings = []

    def save(self, posting):
        self.postings.append(posting)

    def list_all(self):
        return list(self.postings)


def make_orchestrator():
    products = InMemoryProductStore()
    products.save(StoredProduct(
        sku="MUG-01", title="Caneca", unit_cost_cents=1200,
        suggested_price_cents=2000, channel="mercadolivre",
        stage="settled",
    ))
    orders = InMemoryOrderStore()
    postings = InMemoryPostingStore()
    orch = Orchestrator(
        supplier=FakeSupplier(),
        product_store=products,
        order_store=orders,
        posting_store=postings,
    )
    # Create a verified order first (the return needs one)
    checkpoint = orch.process_order(OrderEvent(
        external_order_id="RET-1", channel="mercadolivre",
        sku="MUG-01", quantity=1, unit_price_cents=2000,
        commission_cents=280,  # 14% of 2000
    ))
    assert checkpoint.verdict == Verdict.PROCEED
    return orch, products, orders, postings


class TestProcessReturn:
    def test_clean_return(self):
        orch, products, orders, postings = make_orchestrator()
        summary = orch.process_return("RET-1")

        assert summary is not None
        assert summary["sku"] == "MUG-01"
        # Margin lost = the sale's entire margin (price - cost - commission)
        # 2000 - 1200 - 280 commission = 520
        assert summary["margin_lost_cents"] == 520
        # Net cost = 0: goods back to inventory, commission refunded
        assert summary["net_cost_cents"] == 0
        # Total damage = margin lost + net cost
        assert summary["total_damage_cents"] == 520
        # The books got the return posting
        assert len(postings.postings) == 1
        assert "return" in postings.postings[0].description
        # The product is in RETURNED stage
        assert products.find_by_sku("MUG-01").stage == "returned"

    def test_damaged_goods_write_off(self):
        orch, *_ = make_orchestrator()
        summary = orch.process_return("RET-1", product_resellable=False)
        # Goods NOT resellable: the cost (1200) is a pure loss
        assert summary["net_cost_cents"] == 1200
        assert summary["total_damage_cents"] == 520 + 1200

    def test_return_shipping_is_new_cost(self):
        orch, *_ = make_orchestrator()
        summary = orch.process_return("RET-1", return_shipping_cents=1500)
        # The return label: 1500 cents out of pocket
        assert summary["net_cost_cents"] == 1500
        assert summary["total_damage_cents"] == 520 + 1500

    def test_channel_keeps_commission(self):
        orch, *_ = make_orchestrator()
        summary = orch.process_return("RET-1", commission_refunded=False)
        # Commission not refunded: it becomes part of the damage
        assert summary["total_damage_cents"] > 520

    def test_unknown_order_returns_none(self):
        orch, *_ = make_orchestrator()
        assert orch.process_return("NOPE-404") is None

    def test_full_damage_accounting(self):
        """Worst case: damaged goods + return shipping + kept commission."""
        orch, *_ = make_orchestrator()
        clean = orch.process_return("RET-1")
        worst = orch.process_return("RET-1", product_resellable=False,
                                    return_shipping_cents=1500,
                                    commission_refunded=False)
        # The worst case damages more than the clean return
        assert worst["total_damage_cents"] > clean["total_damage_cents"]
