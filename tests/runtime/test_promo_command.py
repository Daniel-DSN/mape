"""The promotion command — the sequence that spends margin.

The safety properties pinned here are the whole point of the command:

- it is DRY-RUN by default, so a mistyped product id cannot halve a price
- the margin gate runs BEFORE any network call, so a refusal never
  reaches AliExpress and never leaves a live promotion behind
- the confirmation is a RE-READ of the platform, not the write's own
  success flag — `conflict_products` can accompany `is_success: true`
"""

from types import SimpleNamespace

import pytest

from mape.gateway.aliexpress import AliexpressApiError
from mape.runtime.commands import promo


class FakeClient:
    """Records the sequence; every answer is configurable."""

    def __init__(self, *, created="112233", conflicts="",
                 product_promos=None, create_error=None):
        self.created = created
        self.conflicts = conflicts
        self.product_promos = product_promos
        self.create_error = create_error
        self.calls: list[str] = []
        self.added_objects = None

    def create_promotion(self, name, start, end, has_promo=False):
        self.calls.append("create")
        if self.create_error:
            raise self.create_error
        return {"target": self.created}

    def add_promotion_products(self, promotion_id, objects, **kw):
        self.calls.append("add")
        self.added_objects = objects
        return {
            "is_success": True,
            "target": {"conflict_products": self.conflicts},
        }

    def product_promotions(self, product_id):
        self.calls.append("verify")
        return self.product_promos if self.product_promos is not None else {
            "promotion_list": [{"promotion_id": "112233", "status": "Ongoing"}]
        }


def _args(**over):
    base = dict(
        product_id="100500", list_price="19.99", supplier_cost="7.50",
        freight="3.00", days=3, apply=False, discount=None, name="",
        terminal="ALL", fans_discount=None,
    )
    base.update(over)
    return SimpleNamespace(**base)


def _install(monkeypatch, client):
    monkeypatch.setattr(
        "mape.runtime.commands.promo.aliexpress_client",
        lambda require_tokens=True: client, raising=False,
    )
    monkeypatch.setattr(
        promo, "aliexpress_client", lambda require_tokens=True: client,
        raising=False,
    )


# ── the gate runs before the network ───────────────────────────────────

def test_dry_run_never_touches_the_network(monkeypatch, capsys):
    client = FakeClient()
    _install(monkeypatch, client)
    assert promo.cmd_promo(_args()) == 0
    assert client.calls == []
    assert "dry-run" in capsys.readouterr().out


def test_the_maximum_safe_discount_is_printed(monkeypatch, capsys):
    _install(monkeypatch, FakeClient())
    promo.cmd_promo(_args())
    out = capsys.readouterr().out
    assert "desconto máximo seguro" in out
    # the direction is spelled out, because it is the doc's trap
    assert "o comprador paga" in out


def test_a_refused_discount_creates_nothing(monkeypatch, capsys):
    client = FakeClient()
    _install(monkeypatch, client)
    assert promo.cmd_promo(_args(discount=10)) == 1
    assert client.calls == []          # the gate stopped it
    assert "não passa no piso" in capsys.readouterr().out


def test_unsellable_is_reported_as_unsellable(monkeypatch, capsys):
    client = FakeClient()
    _install(monkeypatch, client)
    assert promo.cmd_promo(
        _args(list_price="20.00", supplier_cost="15.00", freight="2.00")
    ) == 1
    assert client.calls == []
    assert "INVENDEVÁVEL" in capsys.readouterr().out


def test_missing_cost_is_named_not_called_unsellable(monkeypatch, capsys):
    """A missing input and a hopeless product are different problems;
    reporting both as 'unsellable' sends the operator to fix the wrong
    thing."""
    _install(monkeypatch, FakeClient())
    assert promo.cmd_promo(_args(supplier_cost="0")) == 1
    out = capsys.readouterr().out
    assert "custo do fornecedor ausente" in out
    assert "INVENDEVÁVEL" not in out


def test_missing_list_price_is_named(monkeypatch, capsys):
    _install(monkeypatch, FakeClient())
    assert promo.cmd_promo(_args(list_price="")) == 1
    assert "preço de lista ausente" in capsys.readouterr().out


# ── the apply path ─────────────────────────────────────────────────────

def test_apply_runs_create_then_add_then_verify(monkeypatch, capsys):
    client = FakeClient()
    _install(monkeypatch, client)
    assert promo.cmd_promo(_args(apply=True)) == 0
    assert client.calls == ["create", "add", "verify"]
    assert "confirmado" in capsys.readouterr().out


def test_the_added_object_carries_the_discount_direction(monkeypatch):
    client = FakeClient()
    _install(monkeypatch, client)
    promo.cmd_promo(_args(apply=True, discount=80))
    entry = client.added_objects[0]
    # 80 is what the buyer PAYS → 20% off. Never the off amount itself.
    assert entry["product_discount_list"][0]["discount"] == 80
    assert entry["product_id"] == 100500


def test_a_conflict_is_never_reported_as_success(monkeypatch, capsys):
    client = FakeClient(conflicts="100500")
    _install(monkeypatch, client)
    assert promo.cmd_promo(_args(apply=True)) == 1
    out = capsys.readouterr().out
    assert "100500" in out
    assert "confirmado" not in out


def test_a_platform_that_does_not_list_the_product_is_not_a_success(monkeypatch, capsys):
    """The write said fine; the platform disagrees. Trusting the write
    is how margin disappears."""
    client = FakeClient(product_promos={"promotion_list": []})
    _install(monkeypatch, client)
    assert promo.cmd_promo(_args(apply=True)) == 1
    assert "não lista o produto" in capsys.readouterr().out


def test_a_not_yet_ongoing_promotion_is_flagged(monkeypatch, capsys):
    """The discount only bites while Ongoing — a windowed promotion
    starts later by design."""
    client = FakeClient(product_promos={"promotion_list": [
        {"promotion_id": "112233", "status": "NotStarted"},
    ]})
    _install(monkeypatch, client)
    assert promo.cmd_promo(_args(apply=True)) == 0
    assert "Ongoing" in capsys.readouterr().out


def test_a_creation_without_an_id_stops_before_adding(monkeypatch, capsys):
    client = FakeClient(created="")
    _install(monkeypatch, client)
    assert promo.cmd_promo(_args(apply=True)) == 1
    assert client.calls == ["create"]      # never added to nothing
    assert "promotion_id" in capsys.readouterr().out


def test_a_refused_creation_is_surfaced(monkeypatch, capsys):
    client = FakeClient(create_error=AliexpressApiError(
        "GMP-F-0010 period too long", code="GMP-F-0010", category="ISV",
    ))
    _install(monkeypatch, client)
    assert promo.cmd_promo(_args(apply=True)) == 1
    assert "GMP-F-0010" in capsys.readouterr().out


def test_the_window_starts_in_the_future(monkeypatch):
    """GMP-F-0005 refuses a start time in the past, and clock skew
    trips it too — so the window starts an hour out. Asserted on the
    argument the platform receives, not on parsed output."""
    from datetime import datetime

    client = FakeClient()
    client.window = None
    _install(monkeypatch, client)
    original = client.create_promotion

    def capture(name, start, end, has_promo=False):
        client.window = (start, end)
        return original(name, start, end, has_promo)

    client.create_promotion = capture
    promo.cmd_promo(_args(apply=True))

    start, end = client.window
    fmt = "%Y-%m-%d %H:%M:%S"
    assert datetime.strptime(start, fmt) > datetime.now()
    assert datetime.strptime(end, fmt) > datetime.strptime(start, fmt)


@pytest.mark.parametrize("value,expected", [
    ("19.99", 1999), (19.99, 1999), (10, 1000), ("0.45", 45),
    ("", 0), ("abc", 0), (None, 0), (True, 0),
])
def test_money_from_the_terminal(value, expected):
    """A float reaches us from argparse; it is rounded, never truncated.
    A boolean is not R$ 1,00."""
    assert promo._to_cents(value) == expected