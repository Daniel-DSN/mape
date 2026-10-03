"""Stress do Unit of Work — a prova de que a transação aguenta o peso."""

import pytest

from mape.core.contracts import StoredOrder, StoredProduct, StoredPosting
from mape.persistence import (
    SqliteOrderRepository, SqlitePostingRepository,
    SqliteProductRepository, create_engine_from_config, run_migrations,
)
from mape.persistence.uow import UnitOfWork


@pytest.fixture
def engine(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "stress.db")
    run_migrations(engine)
    return engine


def test_200_atomic_sales(engine):
    """200 vendas completas — pedido + postagem + produto — não perdem nada."""
    orders = SqliteOrderRepository(engine)
    postings = SqlitePostingRepository(engine)
    products = SqliteProductRepository(engine)
    products.save(StoredProduct(sku="STRESS-01", title="Stress", unit_cost_cents=100,
                             suggested_price_cents=200, channel="counter", stage="listed"))

    for i in range(200):
        order = StoredOrder(external_order_id=f"S{i}", channel="counter", sku="STRESS-01",
                            quantity=1, unit_price_cents=200, commission_cents=0,
                            buyer_paid_shipping_cents=0, verdict="proceed", real_margin_cents=100)
        posting = StoredPosting(description=f"sale S{i}", lines_json="[]")

        with UnitOfWork(engine) as uow:
            uow.orders().save(order)
            uow.postings().save(posting)
            uow.commit()

    assert len(orders.list_recent(500)) == 200
    assert len(postings.list_all()) == 200


def test_failed_tx_never_partial_commits(engine):
    """Mid-transaction error → nada fica."""
    orders = SqliteOrderRepository(engine)
    with pytest.raises(Exception):
        with UnitOfWork(engine) as uow:
            uow.orders().save(StoredOrder(external_order_id="FAIL-1", channel="counter",
                                          sku="X", quantity=1, unit_price_cents=100,
                                          commission_cents=0, buyer_paid_shipping_cents=0,
                                          verdict="proceed", real_margin_cents=50))
            raise RuntimeError("explode")
    assert orders.find_by_external_id("FAIL-1") is None
