"""Message Push classification — the pure truth of one AE push.

The platform's Message Push (doc 1478/1679) delivers at-least-once
order/product/logistics updates; this module turns ONE payload into
the fields OUR order books need — with no I/O, no clock, no network
(the API router writes the result, the tests pin the mapping).

Two vocabularies arrive:

- ``message_type`` (the seller-order table): 1 created, 2 risk
  control, 5 cancellation, 6 waiting for shipping, 8 partial ship,
  10 in transit, 12 transaction success, 20/25 reverse, 31–39 the
  QD (quick-deposit) money family, 41 paid, 42 JIT cancel,
  15 product delete, 18 waybill change, 22/40 video audit.
- dropship order status (``message_type`` 53): the DS flow's own
  ``order_status`` strings (PLACE_ORDER_SUCCESS, SELLER_SEND_GOODS,
  FINISH, IN_CANCEL, …) — classified by STRING, the same vocabulary
  the dropship flow writes on our side.
"""

from __future__ import annotations

from dataclasses import dataclass

from .contracts import FulfillmentState, PaymentState


@dataclass(frozen=True)
class PushUpdate:
    """What one push means for OUR order books.

    Empty string = "this push says nothing about that field" — the
    router only writes the non-empty ones (update_fulfillment's
    contract).
    """

    trade_order_id: str
    kind: str
    """order | logistics | product | video | test | unknown"""

    fulfillment_state: str = ""
    payment_state: str = ""
    issue_status: str = ""
    tracking_number: str = ""
    tracking_status: str = ""
    note: str = ""


# message_type → (fulfillment, payment, issue, note) — the seller table
_TYPE_TABLE: dict[int, tuple[str, str, str, str]] = {
    # 0 = TEST AE PUSH — the console's "Testing Callback" probe
    0: ("", "", "", "test push"),
    1: (FulfillmentState.ORDER_CREATED, PaymentState.PENDING, "",
        "order created"),
    2: ("", "", "risk_control", "risk control 24h"),
    3: ("", "", "seller_verification", "waiting seller verification"),
    4: ("", "", "group_buy", "waiting for group"),
    5: (FulfillmentState.CANCELLED, "", "", "cancellation process"),
    6: (FulfillmentState.FULFILLING, PaymentState.PAID, "",
        "waiting for shipping"),
    8: (FulfillmentState.SHIPPED, "", "", "partially shipped"),
    10: (FulfillmentState.SHIPPED, "", "in_transit", "in transit"),
    12: (FulfillmentState.DELIVERED, "", "", "transaction successful"),
    20: ("", "", "reverse", "reverse status"),
    25: ("", "", "reverse", "reverse status changing"),
    31: ("", PaymentState.REFUNDED, "refunded", "QD refund success"),
    32: ("", PaymentState.FAILED, "qd", "QD responsible payment"),
    34: ("", PaymentState.FAILED, "qd_payment_failed", "QD payment fail"),
    35: (FulfillmentState.CANCELLED, "", "", "QD order closing"),
    36: ("", PaymentState.FAILED, "qd_payment_refused", "QD refusal to pay"),
    37: ("", PaymentState.REFUNDED, "refunded", "QD refund"),
    38: (FulfillmentState.CANCELLED, "", "", "QD order stop"),
    39: ("", "", "", "QD order unfrozen"),
    41: ("", PaymentState.PAID, "", "payment success"),
    42: (FulfillmentState.CANCELLED, "", "", "JIT purchase order cancel"),
    15: ("", "", "", "product deleted"),
    18: ("", "", "", "waybill number change"),
    22: ("", "", "", "video dump"),
    40: ("", "", "", "video audit"),
}

# dropship ``order_status`` strings → the same vocabulary above
_DS_STATUS_TABLE: dict[str, tuple[str, str, str]] = {
    "PLACE_ORDER_SUCCESS": (
        FulfillmentState.ORDER_CREATED, PaymentState.PENDING, ""),
    "PLACE_ORDER_FAILED": (FulfillmentState.FAILED, PaymentState.FAILED, ""),
    "PAYMENT_SUCCESS": ("", PaymentState.PAID, ""),
    "PAYMENT_FINISHED": ("", PaymentState.PAID, ""),
    "WAIT_SELLER_SEND_GOODS": (FulfillmentState.FULFILLING, PaymentState.PAID, ""),
    "SELLER_SEND_GOODS": (FulfillmentState.SHIPPED, "", ""),
    "WAIT_BUYER_ACCEPT_GOODS": (FulfillmentState.SHIPPED, "", "in_transit"),
    "FINISH": (FulfillmentState.DELIVERED, "", ""),
    "IN_CANCEL": (FulfillmentState.CANCELLED, "", ""),
    "CANCEL": (FulfillmentState.CANCELLED, "", ""),
    "IN_FROZEN": ("", "", "frozen"),
    "RISK_CONTROL": ("", "", "risk_control"),
}


def _first(data: dict, *keys: str) -> str:
    """First non-empty value among the tolerated key spellings."""
    for key in keys:
        value = data.get(key)
        if value:
            return str(value)
    return ""


def parse_message(payload: dict) -> PushUpdate | None:
    """Classify ONE Message Push payload — None when nothing usable.

    The payload's ``data`` carries the keys with platform-dependent
    spellings (``trade_order_id``/``ae_order_id``/``order_id``);
    the classifier is tolerant, the routing is exact.
    """
    if not isinstance(payload, dict):
        return None
    data = payload.get("data")
    if not isinstance(data, dict):
        data = {}
    # Nothing at all — no type, no data, no order: unusable. An
    # EXPLICIT type 0 (the console's Testing Callback probe) is a
    # valid test push and must ACK.
    if ("message_type" not in payload and "code" not in payload
            and not data):
        return None
    message_type = payload.get("message_type", payload.get("code", 0))
    try:
        message_type = int(message_type or 0)
    except (TypeError, ValueError):
        message_type = 0

    order_id = _first(
        data, "trade_order_id", "ae_order_id", "aeOrderId",
        "order_id", "orderId",
    )
    kind = {
        15: "product",
        18: "logistics",
        22: "video",
        40: "video",
        0: "test",
    }.get(message_type, "order" if order_id else "unknown")

    # Dropship status (53 and friends): the STRING decides
    status = _first(data, "order_status", "status", "logistics_status")
    ds = _DS_STATUS_TABLE.get(status.upper().replace(" ", "_"))
    if ds is not None:
        return PushUpdate(
            trade_order_id=order_id,
            kind=kind,
            fulfillment_state=ds[0],
            payment_state=ds[1],
            issue_status=ds[2],
            tracking_number=_first(data, "logistics_no", "tracking_number",
                                    "waybill"),
            tracking_status="in_transit" if status == "SELLER_SEND_GOODS" else "",
            note=f"dropship status: {status}",
        )

    # The seller-order table
    row = _TYPE_TABLE.get(message_type)
    if row is None:
        return PushUpdate(
            trade_order_id=order_id, kind="unknown",
            note=f"unmapped message_type {message_type}",
        )
    fulfillment, payment, issue, note = row
    return PushUpdate(
        trade_order_id=order_id,
        kind=kind,
        fulfillment_state=fulfillment,
        payment_state=payment,
        issue_status=issue,
        tracking_number=(
            _first(data, "logistics_no", "tracking_number", "waybill")
            if message_type == 18 else ""
        ),
        tracking_status="in_transit" if message_type == 10 else "",
        note=note,
    )
