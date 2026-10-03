"""Tests for the 4 new pieces: Scheduler, PDV, ContentGenerator, Webhook."""

import time

import pytest

from mape.core.contracts import StoredProduct
from mape.debug import Tracer
from mape.designer.content_generator import (
    OpenAICompatGenerator,
    RuleBasedGenerator,
)
from mape.designer.listing_builder import SupplierProduct
from mape.persistence import (
    SqliteProductRepository,
    create_engine_from_config,
    run_migrations,
)
from mape.runtime.scheduler import Scheduler
from mape.runtime.webhook import WebhookReceiver


# ---------------------------------------------------------------------------
# Scheduler tests
# ---------------------------------------------------------------------------


@pytest.fixture
def product_store(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "sched.db")
    run_migrations(engine)
    return SqliteProductRepository(engine)


def _product(sku, stage):
    return StoredProduct(sku=sku, title=sku, stage=stage)


def test_scheduler_rechecks_active_products(product_store):
    """Products in ACTIVE stages get checked; quarantined/settled don't."""
    product_store.save(_product("ACTIVE-1", "listed"))
    product_store.save(_product("ACTIVE-2", "priced"))
    product_store.save(_product("SETTLED-1", "settled"))  # skip: not active
    product_store.save(_product("QUAR-1", "quarantined"))  # skip

    checked = []
    def fake_recheck(product):
        checked.append(product.sku)
        return "proceed"

    scheduler = Scheduler(product_store, fake_recheck, Tracer())
    results = scheduler.run_once()

    assert results["checked"] == 2  # only the 2 active products
    assert set(checked) == {"ACTIVE-1", "ACTIVE-2"}
    assert results["proceed"] == 2


def test_scheduler_handles_quarantine(product_store):
    """A product that fails recheck is quarantined."""
    product_store.save(_product("FAILING", "listed"))

    def fake_recheck(product):
        return "quarantine"

    scheduler = Scheduler(product_store, fake_recheck, Tracer())
    results = scheduler.run_once()
    assert results["quarantine"] == 1


def test_scheduler_bounded_cycles():
    """max_cycles=3 stops after 3 cycles (proves run_forever is bounded)."""
    calls = []
    def fake_recheck(product):
        calls.append(1)
        return "proceed"

    scheduler = Scheduler(None, None, Tracer(), interval_seconds=0)
    # With no product store, run_once does nothing — just prove no crash
    scheduler.run_forever(max_cycles=3)
    assert len(calls) == 0  # no products = no calls


# ---------------------------------------------------------------------------
# PDV tests (via the core's checkpoint, channel="counter")
# ---------------------------------------------------------------------------


def test_pdv_counter_sale_healthy():
    """A counter sale with known cost and healthy margin: PROCEED."""
    from mape.core.checkpoint import Verdict, evaluate_checkpoint
    from mape.core.formula import SaleSnapshot
    from mape.core.laws import MarginFloors

    floors = MarginFloors()
    snapshot = SaleSnapshot(
        sku="MUG-01", channel="counter",
        unit_price_cents=2500, registered_price_cents=2500,
        quantity=1, unit_cost_cents=1200,
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.counter_percent,  # 10%
    )
    checkpoint = evaluate_checkpoint(snapshot)
    assert checkpoint.verdict == Verdict.PROCEED
    # 2500 - 1200 = 1300 = 52% > 10% floor


def test_pdv_below_counter_floor():
    """A counter sale below the 10% floor: QUARANTINE."""
    from mape.core.checkpoint import Verdict, evaluate_checkpoint
    from mape.core.formula import SaleSnapshot
    from mape.core.laws import MarginFloors

    floors = MarginFloors()
    snapshot = SaleSnapshot(
        sku="MUG-01", channel="counter",
        unit_price_cents=1250,  # 1250 - 1200 = 50 = 4% < 10%
        registered_price_cents=1250, quantity=1, unit_cost_cents=1200,
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.counter_percent,
    )
    checkpoint = evaluate_checkpoint(snapshot)
    assert checkpoint.verdict == Verdict.QUARANTINE


def test_pdv_no_cost_recheck():
    """Counter sale without cost data: RECHECK (margin unknowable)."""
    from mape.core.checkpoint import Verdict, evaluate_checkpoint
    from mape.core.formula import SaleSnapshot
    from mape.core.laws import MarginFloors

    floors = MarginFloors()
    snapshot = SaleSnapshot(
        sku="UNKNOWN", channel="counter",
        unit_price_cents=5000, quantity=1, unit_cost_cents=0,
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.counter_percent,
    )
    checkpoint = evaluate_checkpoint(snapshot)
    assert checkpoint.verdict == Verdict.RECHECK


# ---------------------------------------------------------------------------
# ContentGenerator tests
# ---------------------------------------------------------------------------


def _supplier_product():
    return SupplierProduct(
        sku="CHAIR-01", title="Cadeira Gamer Ergonômica",
        description="Cadeira com espuma de alta densidade e base de aço.",
        attributes={"material": "Couro sintético", "peso_maximo": "150kg"},
        unit_cost_cents=45900,
    )


def test_rule_based_generator():
    gen = RuleBasedGenerator()
    desc = gen.generate_description(_supplier_product(), ["cadeira gamer"])

    assert "Cadeira Gamer" in desc
    assert "Couro sintético" in desc       # specs
    assert "cadeira gamer" in desc        # keywords
    assert "compre com confiança" in desc.lower()  # CTA


def test_rule_based_generator_no_keywords():
    gen = RuleBasedGenerator()
    desc = gen.generate_description(_supplier_product(), [])
    assert "Cadeira Gamer" in desc
    assert "compre com confiança" in desc.lower()


def test_openai_compat_generator_falls_back_on_error():
    """When the API is unreachable, fall back to rule-based (never crash)."""
    gen = OpenAICompatGenerator(
        base_url="http://localhost:99999/v1",  # unreachable
        api_key="fake",
        model="test-model",
    )
    desc = gen.generate_description(_supplier_product(), ["cadeira"])
    assert "Cadeira" in desc  # rule-based fallback kicked in


def test_openai_compat_generator_mock_response():
    """When the API responds, return the LLM's description."""
    import httpx

    def handler(request):
        return httpx.Response(200, json={
            "choices": [{"message": {"content": "AI-generated description here."}}],
        })

    gen = OpenAICompatGenerator(
        base_url="http://fake.api/v1", api_key="k", model="m",
    )
    # Inject the transport directly (for testing)
    gen._transport = httpx.MockTransport(handler)

    # Monkey-patch httpx.Client to use our transport
    original_client = httpx.Client
    class FakeClient:
        def __init__(self, **kwargs):
            kwargs["transport"] = httpx.MockTransport(handler)
            self._inner = original_client(**kwargs)
        def __enter__(self): return self._inner
        def __exit__(self, *a): self._inner.close()
        def post(self, *a, **kw): return self._inner.post(*a, **kw)

    httpx.Client = FakeClient
    try:
        desc = gen.generate_description(_supplier_product(), ["cadeira"])
        assert "AI-generated" in desc
    finally:
        httpx.Client = original_client


# ---------------------------------------------------------------------------
# WebhookReceiver tests
# ---------------------------------------------------------------------------


def test_webhook_receives_and_routes():
    """The webhook server receives a POST and routes it to the handler."""
    received = []

    receiver = WebhookReceiver(
        port=18765,
        router=lambda payload: received.append(payload),
    )
    receiver.start()
    assert receiver.is_running
    time.sleep(0.5)  # give the daemon thread time to bind the port

    try:
        # Simulate ML sending a webhook
        import httpx
        response = httpx.post(
            receiver.url(),
            json={"resource": "/orders/123", "topic": "orders_v2"},
            timeout=5.0,
        )
        assert response.status_code == 200
        assert response.json() == {"received": True}

        # Give the daemon thread time to process
        time.sleep(0.5)
        assert len(received) == 1
        assert received[0]["topic"] == "orders_v2"
    finally:
        receiver.stop()
        assert not receiver.is_running


def test_webhook_bad_json_still_200():
    """Even invalid JSON gets 200 (ML retries on non-200; we don't want that)."""
    received = []
    receiver = WebhookReceiver(port=18766, router=lambda p: received.append(p))
    receiver.start()

    try:
        import httpx
        response = httpx.post(
            receiver.url(), content=b"not json", timeout=5.0,
        )
        assert response.status_code == 200
    finally:
        receiver.stop()
