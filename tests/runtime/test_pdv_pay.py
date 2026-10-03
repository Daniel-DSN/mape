"""Tests for PDV payment: fees, troco, blocking, persistence.

Proves the counter sale is HONEST:
1. The acquirer's fee (maquininha) enters the margin BEFORE the verdict
2. A sale that only survives without the fee is blocked
3. Cash computes troco; insufficient payment is rejected
4. The sale persists: orders saved, ledger balanced, product settled
5. The receipt (cupom) shows every number transparently
"""

import pytest
from decimal import Decimal

from mape.core.accounting import (
    Posting, income_statement, is_balanced, trial_balance_is_zero,
)
from mape.runtime.pdv import (
    PaymentFees,
    PaymentMethod,
    PdvBlockedError,
    PdvCart,
)
from mape.supplier.router import SupplierRouter


class FakeCatalog:
    def __init__(self, costs):
        self._costs = costs

    def unit_cost_cents(self, sku):
        return self._costs.get(sku)

    def available_units(self, sku):
        return 50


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


def make_cart(costs=None, prices=None, wired=False, fees=None):
    costs = costs or {"MUG-01": 1200, "CHAIR-01": 45900}
    router = SupplierRouter({"csv": FakeCatalog(costs)})
    stores = {}
    if wired:
        stores = {
            "order_store": InMemoryOrderStore(),
            "posting_store": InMemoryPostingStore(),
            "product_store": InMemoryProductStore(),
        }
        from mape.core.contracts import StoredProduct
        for sku, cost in costs.items():
            stores["product_store"].save(StoredProduct(
                sku=sku, title=sku, unit_cost_cents=cost,
                suggested_price_cents=(prices or {}).get(sku, cost * 2),
                channel="counter", stage="listed",
            ))
    cart = PdvCart(router, fees=fees, **stores)
    return cart, stores


class TestPaymentFees:
    def test_cash_has_no_fee(self):
        fees = PaymentFees()
        assert fees.fee_cents(PaymentMethod.DINHEIRO, 10000) == 0

    def test_pix_default_free(self):
        assert PaymentFees().fee_cents(PaymentMethod.PIX, 10000) == 0

    def test_debit_market_rate(self):
        # R$ 100.00 × 1.99% = R$ 1.99
        assert PaymentFees().fee_cents(PaymentMethod.DEBITO, 10000) == 199

    def test_credit_1x_market_rate(self):
        # R$ 100.00 × 3.99% = R$ 3.99
        assert PaymentFees().fee_cents(PaymentMethod.CREDITO_1X, 10000) == 399

    def test_credit_installments_base_rate(self):
        # R$ 100.00 × 4.49% = R$ 4.49 (2x default)
        assert PaymentFees().fee_cents(PaymentMethod.CREDITO_NX, 10000, 2) == 449

    def test_credit_installments_extra_per_parcel(self):
        fees = PaymentFees(credito_installment_extra_percent="2.99")
        # 6x: base 4.49% + 5 × 2.99% = 19.44% → R$ 19.44
        assert fees.fee_cents(PaymentMethod.CREDITO_NX, 10000, 6) == 1944

    def test_custom_maquininha_rates(self):
        # Your contract overrides the defaults — always configure real rates
        fees = PaymentFees(debito_percent="2.39", pix_percent="0.99")
        assert fees.fee_cents(PaymentMethod.DEBITO, 10000) == 239
        assert fees.fee_cents(PaymentMethod.PIX, 10000) == 99

    def test_fee_rounding_half_up(self):
        # R$ 33.33 × 3.99% = 1.3298... → 133 cents (half-up)
        assert PaymentFees().fee_cents(PaymentMethod.CREDITO_1X, 3333) == 133


class TestPayBasics:
    def test_pay_cash_no_fee_honest_margin(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.DINHEIRO)
        assert result.payment_fee_cents == 0
        assert result.net_revenue_cents == 2000
        assert result.total_margin_cents == 800
        assert result.change_cents == 0

    def test_pay_debit_fee_applied(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.DEBITO)
        # Fee: 2000 × 1.99% = 40 cents (39.8 → 40)
        assert result.payment_fee_cents == 40
        # Honest margin: 2000 - 1200 - 40 = 760
        assert result.total_margin_cents == 760

    def test_pay_credit_1x(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.CREDITO_1X)
        # Fee: 2000 × 3.99% = 80 cents (79.8 → 80)
        assert result.payment_fee_cents == 80
        assert result.total_margin_cents == 720

    def test_pay_credit_parcelado_6x(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.CREDITO_NX, installments=6)
        # Fee: 2000 × 4.49% = 90 cents (89.8 → 90)
        assert result.payment_fee_cents == 90

    def test_nx_with_one_installment_becomes_1x(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.CREDITO_NX, installments=1)
        assert result.method == PaymentMethod.CREDITO_1X
        assert result.payment_fee_cents == 80

    def test_discount_then_fee_order(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        cart.apply_percent_discount(10)  # net 1800
        result = cart.pay(PaymentMethod.DEBITO)
        # Fee on the NET (1800 × 1.99% = 36 cents — 35.82 → 36)
        assert result.payment_fee_cents == 36
        assert result.net_revenue_cents == 1800

    def test_cart_empties_after_pay(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        cart.pay(PaymentMethod.PIX)
        assert cart.items == []
        with pytest.raises(ValueError):
            cart.pay(PaymentMethod.PIX)


class TestFeeBreaksFloor:
    def test_fee_can_block_the_sale(self):
        # The whole point: a margin that dies after the acquirer's
        # cut is a FANTASY margin — the checkpoint must block it.
        # cost 1200, price 1400 → margin 200 = the R$2 absolute floor
        # (cash passes exactly); credit 3.99% (56 cents) → 144 < 200
        cart, _ = make_cart(prices={"MUG-01": 1400})
        cart.add("MUG-01", unit_price_cents=1400)
        with pytest.raises(PdvBlockedError):
            cart.pay(PaymentMethod.CREDITO_1X)

    def test_blocked_error_carries_violations(self):
        cart, _ = make_cart(prices={"MUG-01": 1400})
        cart.add("MUG-01", unit_price_cents=1400)
        with pytest.raises(PdvBlockedError) as excinfo:
            cart.pay(PaymentMethod.CREDITO_1X)
        assert any("margin_floor" in v for v in excinfo.value.violations)
        assert excinfo.value.totals is not None

    def test_cash_passes_where_credit_blocks(self):
        cart, _ = make_cart(prices={"MUG-01": 1400})
        cart.add("MUG-01", unit_price_cents=1400)
        # Cash has no fee → the margin survives at the floor → PROCEED
        result = cart.pay(PaymentMethod.DINHEIRO)
        assert result.payment_fee_cents == 0
        assert result.total_margin_cents == 200


class TestTroco:
    def test_exact_payment_no_change(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.DINHEIRO, received_cents=2000)
        assert result.change_cents == 0

    def test_overpayment_computes_change(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.DINHEIRO, received_cents=5000)
        assert result.change_cents == 3000

    def test_insufficient_payment_rejected(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        with pytest.raises(ValueError):
            cart.pay(PaymentMethod.DINHEIRO, received_cents=1500)

    def test_received_ignored_for_non_cash(self):
        # Troco only makes sense for cash; card/PIX are exact by nature
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.PIX, received_cents=999999)
        assert result.change_cents == 0


class TestPersistence:
    def test_pay_without_stores_is_preview(self):
        cart, _ = make_cart(wired=False)
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.DINHEIRO)
        assert result.persisted is False

    def test_orders_saved_per_item(self):
        cart, stores = make_cart(wired=True)
        cart.add("MUG-01", unit_price_cents=2000)
        cart.add("CHAIR-01", unit_price_cents=60000)
        result = cart.pay(PaymentMethod.DINHEIRO)
        assert result.persisted is True

        saved = stores["order_store"].orders
        assert f"{result.sale_id}-1" in saved
        assert f"{result.sale_id}-2" in saved
        assert saved[f"{result.sale_id}-1"].channel == "counter"
        assert saved[f"{result.sale_id}-1"].verdict == "proceed"

    def test_ledger_posting_balanced(self):
        import json

        from mape.core.accounting import Account, PostingLine

        cart, stores = make_cart(wired=True)
        cart.add("MUG-01", unit_price_cents=2000)
        cart.pay(PaymentMethod.DEBITO)

        stored = stores["posting_store"].postings
        assert len(stored) == 1
        lines = [
            PostingLine(
                account=Account(line["account"]),
                amount_cents=line["amount"],
                is_debit=line["debit"],
            )
            for line in json.loads(stored[0].lines_json)
        ]
        posting = Posting(description=stored[0].description, lines=lines)
        assert is_balanced([posting])
        assert trial_balance_is_zero([posting])

    def test_ledger_reflects_fee_and_cash(self):
        import json

        from mape.core.accounting import Account

        cart, stores = make_cart(wired=True)
        cart.add("MUG-01", unit_price_cents=2000)
        cart.pay(PaymentMethod.DEBITO)  # fee 40

        lines = json.loads(stores["posting_store"].postings[0].lines_json)
        cash = sum(
            l["amount"] for l in lines
            if l["account"] == Account.CASH.value and l["debit"]
        )
        fee = sum(
            l["amount"] for l in lines
            if l["account"] == Account.PAYMENT_FEE_EXPENSE.value and l["debit"]
        )
        # Cash entered: 2000 − 40 = 1960; fee recorded: 40
        assert cash == 1960
        assert fee == 40

    def test_dre_shows_counter_sale_and_fee(self):
        import json

        from mape.core.accounting import Account, Posting, PostingLine

        cart, stores = make_cart(wired=True)
        cart.add("MUG-01", unit_price_cents=2000)
        cart.pay(PaymentMethod.DEBITO)

        stored = stores["posting_store"].postings[0]
        lines = tuple(
            PostingLine(
                account=Account(line["account"]),
                amount_cents=line["amount"],
                is_debit=line["debit"],
            )
            for line in json.loads(stored.lines_json)
        )
        dre = income_statement([Posting(description=stored.description, lines=lines)])
        assert dre.revenue_cents == 2000
        assert dre.cost_of_goods_cents == 1200
        assert dre.payment_fee_cents == 40
        # Net profit: 2000 − 1200 − 40 = 760 (the honest margin)
        assert dre.net_profit_cents == 760

    def test_product_advances_to_settled(self):
        cart, stores = make_cart(wired=True)
        cart.add("MUG-01", unit_price_cents=2000)
        cart.pay(PaymentMethod.PIX)
        assert stores["product_store"].find_by_sku("MUG-01").stage == "settled"


class TestReceipt:
    def test_receipt_shows_every_number(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.DEBITO)
        text = result.receipt_text
        assert "CUPOM NAO FISCAL" in text
        assert "MUG-01" in text
        assert "R$ 20.00" in text
        assert "Debito" in text
        assert "Taxa do cartao" in text

    def test_receipt_shows_troco(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        result = cart.pay(PaymentMethod.DINHEIRO, received_cents=3000)
        assert "Troco" in result.receipt_text
        assert "R$ 10.00" in result.receipt_text

    def test_receipt_shows_discount(self):
        cart, _ = make_cart()
        cart.add("MUG-01", unit_price_cents=2000)
        cart.apply_percent_discount(10)
        result = cart.pay(PaymentMethod.DINHEIRO)
        assert "Desconto" in result.receipt_text


class TestSuggestedMinimumPrice:
    """The 409 diagnostic: the minimum price that survives the fee."""

    def test_absolute_floor_binds(self):
        # cost 1200, credit 3.99%, R$2 floor:
        # (1200+200)/(1−0.0399) = 1458.28 → 1459
        from mape.core.laws import MarginFloors
        from mape.runtime.pdv import suggested_minimum_price

        minimum = suggested_minimum_price(1200, Decimal("3.99"), MarginFloors())
        assert minimum == 1459

    def test_both_floors_compared_when_cheap(self):
        # cost 100 (cheap): the ABSOLUTE R$2 floor dominates
        # absolute: (100+200)/(1−0.0399) = 312.46 → 313
        # percent:  100/(1−0.0399−0.10)  = 116.27 → 117
        # the answer is the binding constraint: 313
        from mape.core.laws import MarginFloors
        from mape.runtime.pdv import suggested_minimum_price

        minimum = suggested_minimum_price(100, Decimal("3.99"), MarginFloors())
        assert minimum == 313

    def test_suggestion_survives_reality(self):
        """The proof: at the suggested price the checkpoint passes."""
        from mape.core.checkpoint import Verdict, evaluate_checkpoint
        from mape.core.formula import SaleSnapshot
        from mape.core.laws import MarginFloors
        from mape.runtime.pdv import suggested_minimum_price

        floors = MarginFloors()
        minimum = suggested_minimum_price(1200, Decimal("3.99"), floors)
        fee = int(Decimal(minimum) * Decimal("3.99") / Decimal(100))
        snapshot = SaleSnapshot(
            sku="X", channel="counter", unit_price_cents=minimum,
            registered_price_cents=minimum, unit_cost_cents=1200,
            payment_fee_cents=fee,
            minimum_margin_cents=floors.minimum_margin_cents,
            minimum_margin_percent=floors.counter_percent,
        )
        assert evaluate_checkpoint(snapshot).verdict == Verdict.PROCEED

    def test_fee_beyond_floor_returns_none(self):
        # A fee ≥ (100% − floor%) means no price ever satisfies
        # the percent floor: the honest answer is "impossible"
        from mape.core.laws import MarginFloors
        from mape.runtime.pdv import suggested_minimum_price

        assert suggested_minimum_price(1200, Decimal("95"), MarginFloors()) is None
