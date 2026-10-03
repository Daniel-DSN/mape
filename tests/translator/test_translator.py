"""Translator tests — raw ML JSON → core DTOs, zero network.

Every test uses a real payload from the ML API documentation.
The tests prove the mapping rules: sale_fee → commission_cents,
shipping_cost → buyer_paid_shipping_cents, fraud tags, etc.
"""

import httpx

from mape.core.contracts import OrderEvent
from mape.core.money import to_cents
from mape.gateway.http import GatewayClient
from mape.translator import MercadoLivreTranslator


class MemoryStore:
    def __init__(self):
        from mape.gateway.oauth import TokenPair
        self._tokens = TokenPair(access_token="test", refresh_token="rt", user_id=42)

    def save_tokens(self, tokens):
        self._tokens = tokens

    def load_tokens(self):
        return self._tokens

    def clear_tokens(self):
        self._tokens = None


def _translator(handler) -> MercadoLivreTranslator:
    store = MemoryStore()
    refresh = lambda rt: store.save_tokens(store.load_tokens())
    client = GatewayClient(store, refresh, transport=httpx.MockTransport(handler))
    return MercadoLivreTranslator(client)


# ---------------------------------------------------------------------------
# Order translation — using the REAL ML docs example
# ---------------------------------------------------------------------------

REAL_ORDER = {
    "id": 2000003508897196,
    "status": "paid",
    "order_items": [{
        "item": {
            "id": "MLB2608564035",
            "title": "Camiseta Basica",
            "category_id": "MLB31447",
            "seller_sku": "TSHIRT-BASIC",
        },
        "quantity": 1,
        "unit_price": 50,
        "sale_fee": 12,
        "listing_type_id": "gold_special",
    }],
    "payments": [{
        "transaction_amount": 50,
        "shipping_cost": 0,
        "status": "approved",
    }],
    "shipping": {"id": 41297142475},
    "tags": ["paid", "not_delivered", "test_order"],
    "buyer": {"id": 266272126},
}


def test_real_order_translated_correctly():
    """The REAL example from the ML docs: price 50, sale_fee 12, paid."""
    translator = _translator(lambda req: httpx.Response(200, json={
        "results": [REAL_ORDER]
    }))
    orders = translator.fetch_recent_orders(42)

    assert len(orders) == 1
    order = orders[0]
    assert isinstance(order, OrderEvent)
    assert order.external_order_id == "2000003508897196"
    assert order.sku == "TSHIRT-BASIC"
    assert order.channel == "marketplace"
    assert order.quantity == 1
    assert order.unit_price_cents == to_cents(50)  # 5000
    assert order.commission_cents == to_cents(12)   # 1200 (REAL fee)
    assert order.buyer_paid_shipping_cents == 0
    assert order.paid is True
    assert order.fraud_flagged is False


def test_fraud_tag_detected():
    """Order with fraud_risk_detected: the translator flags it."""
    fraud_order = {**REAL_ORDER, "tags": ["fraud_risk_detected", "paid"]}
    translator = _translator(lambda req: httpx.Response(200, json={
        "results": [fraud_order]
    }))
    orders = translator.fetch_recent_orders(42)
    assert orders[0].fraud_flagged is True


def test_order_with_shipping_cost():
    """Order where the buyer paid shipping: payments[].shipping_cost."""
    order_with_ship = {**REAL_ORDER}
    order_with_ship["payments"] = [{
        "transaction_amount": 50,
        "shipping_cost": 19.90,
    }]
    translator = _translator(lambda req: httpx.Response(200, json={
        "results": [order_with_ship]
    }))
    orders = translator.fetch_recent_orders(42)
    assert orders[0].buyer_paid_shipping_cents == to_cents(19.90)


def test_multiple_orders_translated():
    translator = _translator(lambda req: httpx.Response(200, json={
        "results": [REAL_ORDER, REAL_ORDER, REAL_ORDER]
    }))
    orders = translator.fetch_recent_orders(42)
    assert len(orders) == 3


def test_empty_orders():
    translator = _translator(lambda req: httpx.Response(200, json={
        "results": []
    }))
    orders = translator.fetch_recent_orders(42)
    assert orders == []


# ---------------------------------------------------------------------------
# Commission quote translation (CommissionQuotePort)
# ---------------------------------------------------------------------------


def test_commission_quote_translated():
    """listing_prices response: sale_fee_amount is the total cut."""
    translator = _translator(lambda req: httpx.Response(200, json={
        "sale_fee_amount": 8.99,
        "currency_id": "BRL",
        "sale_fee_details": {
            "percentage_fee": 0.14,
            "fixed_fee": 6.75,
        },
    }))
    commission = translator.quote_commission(
        price_cents=6400,  # R$ 64.00
        category_id="MLB1055",
    )
    assert commission == to_cents(8.99)  # 899


# ---------------------------------------------------------------------------
# Shipping quote translation (ShippingQuotePort)
# ---------------------------------------------------------------------------


def test_shipping_quote_translated():
    """shipping_options response: coverage.all_country.list_cost."""
    translator = _translator(lambda req: httpx.Response(200, json={
        "coverage": {
            "all_country": {
                "list_cost": 19.90,
                "currency_id": "BRL",
            }
        }
    }))
    cost = translator.quote_shipping(
        dimensions="10x10x10,500",
        item_price_cents=4500,
    )
    assert cost == to_cents(19.90)


def test_mandatory_free_shipping_flag():
    """Items API: mandatory_free_shipping tag above the threshold."""
    translator = _translator(lambda req: httpx.Response(200, json={
        "shipping": {
            "tags": ["mandatory_free_shipping"],
            "free_shipping": True,
            "logistic_type": "cross_docking",
        }
    }))
    assert translator.is_mandatory_free_shipping("MLB123") is True
