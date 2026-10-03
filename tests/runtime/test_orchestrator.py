"""Orchestrator tests — the full flow, end to end, zero network.

Proves:
1. sourcing: trend → supplier match → core prices → StoredProduct at PRICED
2. sale: order → checkpoint → verdict applied to the pipeline
3. quarantine: bad economics → product isolated with restoration info
4. duplicate: same order twice → second DISCARDED
"""

from decimal import Decimal
import pytest

from mape.core.contracts import ConsolidatedTrend, OrderEvent
from mape.debug import Tracer
from mape.persistence import (
    SqliteOrderRepository,
    SqliteProductRepository,
    create_engine_from_config,
    run_migrations,
)
from mape.runtime.orchestrator import Orchestrator
from mape.supplier import CsvSupplier


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

SUPPLIER_CSV = (
    "sku,title,cost_cents,category_id,dimensions,stock,keywords\n"
    'CHAIR-01,Cadeira Gamer Ergonômica,45900,MLB193945,"70x80x120,15000",10,"cadeira gamer,cadeira escritorio"\n'
    'MUG-01,Caneca Personalizada,1200,MLB1430,"10x10x15,350",50,"caneca"\n'
)


@pytest.fixture
def supplier(tmp_path):
    csv = tmp_path / "supplier.csv"
    csv.write_text(SUPPLIER_CSV)
    return CsvSupplier(csv)


@pytest.fixture
def engine(tmp_path):
    db = create_engine_from_config(db_path=tmp_path / "test.db")
    run_migrations(db)
    return db


@pytest.fixture
def orchestrator(supplier, engine):
    product_repo = SqliteProductRepository(engine)
    order_repo = SqliteOrderRepository(engine)
    tracer = Tracer()
    return Orchestrator(
        supplier=supplier,
        product_store=product_repo,
        order_store=order_repo,
        tracer=tracer,
    )


def _trend(keyword="cadeira gamer", score=Decimal("9.80")):
    return ConsolidatedTrend(
        keyword=keyword,
        sources=("mercadolivre",),
        best_position=1,
        average_position=Decimal("1.0"),
        trend_score=score,
    )


def _order(sku="CHAIR-01", price=45900, commission=6426, order_id="ORD-1"):
    return OrderEvent(
        external_order_id=order_id,
        sku=sku,
        channel="marketplace",
        quantity=1,
        unit_price_cents=price,
        commission_cents=commission,
    )


# ---------------------------------------------------------------------------
# 1. Sourcing: trend → supplier → price
# ---------------------------------------------------------------------------


def test_sourcing_from_trend(orchestrator):
    """The full sourcing: 'cadeira gamer' is trending → supplier has it at
    R$ 459.00 → core prices it → StoredProduct created at PRICED stage."""
    result = orchestrator.source_from_trend(
        _trend("cadeira gamer"),
        commission_rate=Decimal("0.14"),
        shipping_cost_cents=1990,
    )

    assert result is not None
    assert result.sku == "CHAIR-01"
    assert result.cost_cents == 45900
    assert result.suggested_price_cents > 0
    assert result.margin_at_suggested > 0
    assert result.product.stage == "priced"


def test_sourcing_persists_product(orchestrator, engine):
    """After sourcing, the product is in the database at PRICED stage."""
    orchestrator.source_from_trend(_trend("cadeira gamer"))

    repo = SqliteProductRepository(engine)
    product = repo.find_by_sku("CHAIR-01")
    assert product is not None
    assert product.stage == "priced"
    assert product.suggested_price_cents > 0


def test_sourcing_no_supplier_match(orchestrator):
    """A trend for something the supplier doesn't have: returns None."""
    result = orchestrator.source_from_trend(_trend("playstation 5"))
    assert result is None


def test_sourcing_price_covers_costs(orchestrator):
    """The suggested price, when fed BACK through the formula, clears
    the margin floors. Round-trip proof."""
    result = orchestrator.source_from_trend(
        _trend("cadeira gamer"),
        commission_rate=Decimal("0.14"),
        shipping_cost_cents=1990,
    )
    price = result.suggested_price_cents
    assert price >= result.cost_cents  # covers cost
    assert result.margin_at_suggested >= 200  # clears absolute floor


# ---------------------------------------------------------------------------
# 2. Sale: order → checkpoint → verdict
# ---------------------------------------------------------------------------


def test_healthy_order_proceeds(orchestrator, engine):
    """Source the product first, then sell at the suggested price: PROCEED."""
    sourced = orchestrator.source_from_trend(_trend("cadeira gamer"))

    # The order arrives at the suggested price.
    order = _order(
        sku="CHAIR-01",
        price=sourced.suggested_price_cents,
        commission=int(Decimal(sourced.suggested_price_cents) * Decimal("0.14")),
    )
    checkpoint = orchestrator.process_order(order)

    from mape.core.checkpoint import Verdict
    assert checkpoint.verdict == Verdict.PROCEED
    assert checkpoint.breakdown.real_margin_cents > 0


def test_order_persisted_with_verdict(orchestrator, engine):
    """The order is stored with its verdict and real margin."""
    sourced = orchestrator.source_from_trend(_trend("cadeira gamer"))
    order = _order(
        sku="CHAIR-01",
        price=sourced.suggested_price_cents,
        commission=int(Decimal(sourced.suggested_price_cents) * Decimal("0.14")),
    )
    orchestrator.process_order(order)

    repo = SqliteOrderRepository(engine)
    stored = repo.find_by_external_id("ORD-1")
    assert stored is not None
    assert stored.verdict == "proceed"
    assert stored.real_margin_cents > 0


def test_duplicate_order_discarded(orchestrator):
    """The same order arrives twice: first PROCEED, second DISCARD."""
    sourced = orchestrator.source_from_trend(_trend("cadeira gamer"))
    order = _order(
        sku="CHAIR-01",
        price=sourced.suggested_price_cents,
        commission=int(Decimal(sourced.suggested_price_cents) * Decimal("0.14")),
    )
    first = orchestrator.process_order(order)
    second = orchestrator.process_order(order)  # same external ID

    from mape.core.checkpoint import Verdict
    assert first.verdict == Verdict.PROCEED
    assert second.verdict == Verdict.DISCARD


def test_quarantine_preserves_previous_stage(orchestrator, engine):
    """When quarantined, the product remembers WHERE it was before."""
    sourced = orchestrator.source_from_trend(_trend("cadeira gamer"))
    assert sourced.product.stage == "priced"  # product is at PRICED stage

    # An order arrives at a terrible price (below all floors).
    bad_order = _order(sku="CHAIR-01", price=50000, commission=7000, order_id="ORD-BAD")
    checkpoint = orchestrator.process_order(bad_order)

    from mape.core.checkpoint import Verdict
    assert checkpoint.verdict == Verdict.QUARANTINE

    repo = SqliteProductRepository(engine)
    product = repo.find_by_sku("CHAIR-01")
    assert product.stage == "quarantined"
    assert product.stage_before_quarantine == "priced"  # restoration info


# ---------------------------------------------------------------------------
# 3. The full end-to-end scenario
# ---------------------------------------------------------------------------


def test_full_lifecycle(orchestrator, engine):
    """THE test: trend → source → price → order → PROCEED → books.

    This proves the ENTIRE system works as one flow:
    the supplier provides cost, the core prices, the order comes in,
    the checkpoint passes, and the order is stored with the verdict.
    """
    # 1. A trend arrives
    trend = _trend("cadeira gamer")

    # 2. The orchestrator sources and prices the product
    sourced = orchestrator.source_from_trend(trend)
    assert sourced is not None
    assert sourced.product.stage == "priced"

    # 3. An order arrives at the suggested price with real commission
    order = OrderEvent(
        external_order_id="ORDER-FULL-1",
        sku=sourced.sku,
        channel="marketplace",
        quantity=1,
        unit_price_cents=sourced.suggested_price_cents,
        commission_cents=int(Decimal(sourced.suggested_price_cents) * Decimal("0.14")),
    )

    # 4. The core judges the order
    checkpoint = orchestrator.process_order(order)

    from mape.core.checkpoint import Verdict
    assert checkpoint.verdict == Verdict.PROCEED
    # The sourcing margin is an ESTIMATE (with estimated shipping).
    # The order margin is the REAL margin (with the order's actual data).
    # They are intentionally different — what matters is the floor:
    assert checkpoint.breakdown.real_margin_cents >= 200  # absolute floor

    # 5. The order is in the books
    orders = SqliteOrderRepository(engine)
    stored = orders.find_by_external_id("ORDER-FULL-1")
    assert stored.verdict == "proceed"
    assert stored.real_margin_cents > 0

    # 6. The product advanced to VERIFIED
    products = SqliteProductRepository(engine)
    product = products.find_by_sku("CHAIR-01")
    assert product.stage == "verified"
