"""dropship-status — the doc's post-order polling (trade.ds.order.get +
ds.order.tracking.get), exercised without network.
"""

import pytest

from mape.runtime.commands import sourcing


class FakeClient:
    """The two doc calls with their documented envelopes."""

    def __init__(self, order_result=None, tracking_result=None,
                 order_error=None, tracking_error=None):
        self.order_result = order_result
        self.tracking_result = tracking_result or {"result": {}}
        self.order_error = order_error
        self.tracking_error = tracking_error
        self.order_calls = 0
        self.tracking_calls = 0

    def get_order(self, ae_order_id):
        self.order_calls += 1
        if self.order_error:
            raise self.order_error
        return {"code": "0", "result": self.order_result}

    def get_order_tracking(self, ae_order_id, language="pt_BR"):
        self.tracking_calls += 1
        if self.tracking_error:
            raise self.tracking_error
        return {"code": "0", "result": self.tracking_result}


ORDER_RESULT = {
    "gmt_create": "2026-10-04 12:00:00",
    "order_status": "PAID",
    "logistics_status": "SELLER_SEND_GOODS",
    "order_amount": {"amount": "199.00", "currency_code": "USD"},
    "store_info": {"store_name": "FUQIAN Eyewear Store"},
    "logistics_info_list": [
        {"logistics_no": "CP0_318495001", "logistics_service": "EMS"},
    ],
}

TRACKING_RESULT = {
    "ret": True,
    "data": {
        "tracking_detail_line_list": [{
            "mail_no": "62727952231",
            "carrier_name": "AliExpress Selection Standard",
            "detail_node_list": [
                {"time_stamp": "1720181940000",
                 "tracking_name": "Delivery update",
                 "tracking_detail_desc": "Package delivered"},
            ],
        }],
    },
}


def _args(**overrides):
    class Args:
        ae_order_id = "500123456789"
        wait = 0
    for key, value in overrides.items():
        setattr(Args, key, value)
    return Args()


def _run(monkeypatch, client):
    monkeypatch.setattr(sourcing, "alibaba_client",
                        lambda require_tokens=True: client)
    return sourcing.cmd_dropship_status(_args())


def test_status_prints_order_and_tracking(monkeypatch, capsys):
    client = FakeClient(ORDER_RESULT, TRACKING_RESULT)
    code = _run(monkeypatch, client)

    assert code == 0
    out = capsys.readouterr().out
    assert "500123456789" in out
    assert "PAID" in out
    assert "SELLER_SEND_GOODS" in out
    assert "199.00 USD" in out
    assert "CP0_318495001" in out              # logistics_info_list
    assert "Package delivered" in out          # tracking nodes
    assert client.order_calls == 1
    assert client.tracking_calls == 1


def test_tracking_failure_still_reports_status(monkeypatch, capsys):
    """Tracking is auxiliary: its absence must not fail the poll."""
    client = FakeClient(ORDER_RESULT,
                        tracking_error=RuntimeError("no tracking data"))
    code = _run(monkeypatch, client)

    assert code == 0
    out = capsys.readouterr().out
    assert "PAID" in out
    assert "tracking unavailable" in out


def test_order_query_failure_exits_nonzero(monkeypatch, capsys):
    client = FakeClient(order_error=RuntimeError("isv.invalid-parameter"))
    code = _run(monkeypatch, client)
    assert code == 1
    assert "trade.ds.order.get failed" in capsys.readouterr().out


def test_missing_order_id_prints_usage(monkeypatch, capsys):
    monkeypatch.setattr(sourcing, "alibaba_client",
                        lambda require_tokens=True: None)
    assert sourcing.cmd_dropship_status(_args(ae_order_id="")) == 1
    assert "Usage" in capsys.readouterr().out


def test_empty_result_is_reported(monkeypatch, capsys):
    client = FakeClient(order_result={})
    code = _run(monkeypatch, client)
    assert code == 1
    assert "no result" in capsys.readouterr().out
