"""Message Push classification — the pure mapping, pinned headless.

The doc's message_type table (seller orders, product, logistics,
video) and the dropship status strings both land on the project's
own state vocabulary (FulfillmentState / PaymentState).
"""

from mape.core.message_push import parse_message
from mape.core.contracts import FulfillmentState, PaymentState


def _push(message_type: int, data: dict) -> dict:
    return {"message_type": message_type, "data": data,
            "timestamp": 1650435537, "site": "ae_global"}


class TestSellerOrderTable:
    def test_type_1_order_created(self):
        u = parse_message(_push(1, {"trade_order_id": "301"}))
        assert u.trade_order_id == "301"
        assert u.kind == "order"
        assert u.fulfillment_state == FulfillmentState.ORDER_CREATED
        assert u.payment_state == PaymentState.PENDING

    def test_type_41_paid(self):
        u = parse_message(_push(41, {"trade_order_id": "301"}))
        assert u.payment_state == PaymentState.PAID
        assert u.fulfillment_state == ""  # says nothing about shipping

    def test_type_6_waiting_shipping_is_fulfilling(self):
        u = parse_message(_push(6, {"trade_order_id": "301"}))
        assert u.fulfillment_state == FulfillmentState.FULFILLING
        assert u.payment_state == PaymentState.PAID

    def test_type_10_in_transit_and_type_12_delivered(self):
        transit = parse_message(_push(10, {"trade_order_id": "301"}))
        assert transit.fulfillment_state == FulfillmentState.SHIPPED
        assert transit.tracking_status == "in_transit"
        done = parse_message(_push(12, {"trade_order_id": "301"}))
        assert done.fulfillment_state == FulfillmentState.DELIVERED

    def test_type_5_and_42_cancel(self):
        assert parse_message(
            _push(5, {"trade_order_id": "301"})
        ).fulfillment_state == FulfillmentState.CANCELLED
        assert parse_message(
            _push(42, {"trade_order_id": "301"})
        ).fulfillment_state == FulfillmentState.CANCELLED

    def test_type_2_risk_control_is_an_issue_not_a_state(self):
        u = parse_message(_push(2, {"trade_order_id": "301"}))
        assert u.issue_status == "risk_control"
        assert u.fulfillment_state == ""  # the order is not dead

    def test_qd_money_family(self):
        assert parse_message(
            _push(31, {"trade_order_id": "301"})
        ).payment_state == PaymentState.REFUNDED
        assert parse_message(
            _push(34, {"trade_order_id": "301"})
        ).payment_state == PaymentState.FAILED

    def test_type_18_waybill_carries_the_number(self):
        u = parse_message(_push(18, {"trade_order_id": "301",
                                     "logistics_no": "LP123"}))
        assert u.kind == "logistics"
        assert u.tracking_number == "LP123"

    def test_type_15_product_delete_is_its_own_kind(self):
        u = parse_message(_push(15, {"product_id": 1000096}))
        assert u.kind == "product"
        assert u.fulfillment_state == ""  # never touches an order

    def test_type_0_is_the_console_test_probe(self):
        u = parse_message(_push(0, {}))
        assert u.kind == "test"


class TestDropshipStatusStrings:
    def test_place_order_success(self):
        u = parse_message(_push(53, {"ae_order_id": "500",
                                     "order_status": "PLACE_ORDER_SUCCESS"}))
        assert u.fulfillment_state == FulfillmentState.ORDER_CREATED
        assert u.payment_state == PaymentState.PENDING

    def test_seller_send_goods_ships(self):
        u = parse_message(_push(53, {"ae_order_id": "500",
                                     "order_status": "SELLER_SEND_GOODS"}))
        assert u.fulfillment_state == FulfillmentState.SHIPPED
        assert u.tracking_status == "in_transit"

    def test_finish_delivers_in_cancel_cancels(self):
        assert parse_message(_push(53, {
            "ae_order_id": "500", "order_status": "FINISH"
        })).fulfillment_state == FulfillmentState.DELIVERED
        assert parse_message(_push(53, {
            "ae_order_id": "500", "order_status": "IN_CANCEL"
        })).fulfillment_state == FulfillmentState.CANCELLED


class TestTolerance:
    def test_unmapped_type_is_unknown_not_a_crash(self):
        u = parse_message(_push(99, {"trade_order_id": "301"}))
        assert u.kind == "unknown"
        assert u.note.startswith("unmapped")

    def test_key_spelling_variants(self):
        u = parse_message(_push(41, {"aeOrderId": "77"}))
        assert u.trade_order_id == "77"

    def test_garbage_returns_none(self):
        assert parse_message({}) is None
        assert parse_message([]) is None
        assert parse_message({"data": "not-a-dict"}) is None

    def test_string_message_type_from_legacy_envelope(self):
        u = parse_message({"code": "41", "data": {"order_id": "9"}})
        assert u.payment_state == PaymentState.PAID
        assert u.trade_order_id == "9"
