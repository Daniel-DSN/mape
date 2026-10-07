"""dropship-pay — the money step reachable, persisted and idempotent.

The spec's payment proof: creation and payment are SEPARATE steps, the
supplier order id is the anchor, and a retry NEVER pays (or buys) twice.
"""

from types import SimpleNamespace

from mape.core.contracts import StoredOrder
from mape.persistence import (
    SqliteOrderRepository, create_engine_from_config, run_migrations,
)
from mape.runtime.commands import sourcing


class FakeClient:
    """order_afterpay with the documented answer shapes."""

    def __init__(self, answer=None, error=None):
        self.answer = answer if answer is not None else {"code": "0", "result": True}
        self.error = error
        self.calls: list[str] = []

    def order_afterpay(self, ae_order_id):
        self.calls.append(ae_order_id)
        if self.error:
            raise self.error
        return self.answer

    def get_order(self, ae_order_id):
        """trade.ds.order.get: the platform still says UNPAID
        (order_status 1) — the CLI reconciles, then pays."""
        return {"result": {"order_status": 1}}


def _stack(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "pay.db")
    run_migrations(engine)
    return engine, SqliteOrderRepository(engine)


def _order(**extra):
    fields = dict(
        external_order_id="ML-1", channel="mercado_livre", sku="MUG-01",
        quantity=1, unit_price_cents=5000, commission_cents=700,
        buyer_paid_shipping_cents=0, verdict="proceed",
        supplier_order_id="AE-77", fulfillment_state="order_created",
        payment_state="pending",
    )
    fields.update(extra)
    return StoredOrder(**fields)


def _run(monkeypatch, engine, client, external_id="ML-1"):
    monkeypatch.setattr(
        "mape.persistence.create_engine_from_config",
        lambda *a, **k: engine,
    )
    monkeypatch.setattr(
        sourcing, "aliexpress_client", lambda require_tokens=True: client
    )
    return sourcing.cmd_dropship_pay(
        SimpleNamespace(external_id=external_id)
    )


def test_pay_settles_and_persists(tmp_path, monkeypatch, capsys):
    engine, repo = _stack(tmp_path)
    repo.save(_order())
    client = FakeClient()

    assert _run(monkeypatch, engine, client) == 0
    row = repo.find_by_external_id("ML-1")
    assert row.payment_state == "paid"
    assert row.fulfillment_state == "paid"
    assert client.calls == ["AE-77"]
    assert "paid" in capsys.readouterr().out
    engine.dispose()


def test_pay_retry_never_pays_twice(tmp_path, monkeypatch):
    """The money idempotency: one afterpay call, ever — the retry
    READS the persisted PAID and answers from the row."""
    engine, repo = _stack(tmp_path)
    repo.save(_order())
    client = FakeClient()

    assert _run(monkeypatch, engine, client) == 0
    assert _run(monkeypatch, engine, client) == 0
    assert client.calls == ["AE-77"]
    engine.dispose()


def test_pay_failure_marks_and_exits_nonzero(tmp_path, monkeypatch, capsys):
    engine, repo = _stack(tmp_path)
    repo.save(_order())
    client = FakeClient(error=RuntimeError("BALANCE_NOT_ENOUGH"))

    assert _run(monkeypatch, engine, client) == 1
    row = repo.find_by_external_id("ML-1")
    assert row.payment_state == "failed"
    assert row.fulfillment_state == "payment_failed"
    assert row.supplier_order_id == "AE-77"   # creation never re-runs
    assert "BALANCE_NOT_ENOUGH" in capsys.readouterr().out
    engine.dispose()


def test_pay_explicit_false_stays_pending(tmp_path, monkeypatch):
    engine, repo = _stack(tmp_path)
    repo.save(_order())
    client = FakeClient(answer={"code": "0", "result": False})

    assert _run(monkeypatch, engine, client) == 1
    assert repo.find_by_external_id("ML-1").payment_state == "pending"
    engine.dispose()


def test_pay_without_order_refuses(tmp_path, monkeypatch, capsys):
    """No supplier order on the row → explicit refusal, never a
    creation attempt (dropship-pay can only PAY)."""
    engine, repo = _stack(tmp_path)
    repo.save(_order(supplier_order_id=""))
    client = FakeClient()

    assert _run(monkeypatch, engine, client) == 1
    assert client.calls == []                  # the platform never dialed
    assert "create first" in capsys.readouterr().out
    engine.dispose()


def test_missing_external_id_prints_usage(monkeypatch, capsys):
    monkeypatch.setattr(
        sourcing, "aliexpress_client", lambda require_tokens=True: None
    )
    assert sourcing.cmd_dropship_pay(
        SimpleNamespace(external_id="")
    ) == 1
    assert "Usage" in capsys.readouterr().out
