"""Unit of Work's promise: a FAILED sale leaves zero traces.

Scenario: the ledger write fails MID-SALE (posting save). Before the
UoW, the order is persisted but the ledger lost it — dishonest books.
After: everything rolls back, and the PDV returns a clean refusal.

The core rule: money moves as ONE transaction or doesn't move.
"""

import pytest

from mape.core.contracts import StoredProduct
from mape.persistence import (
    SqliteOrderRepository, SqlitePostingRepository,
    SqliteProductRepository, create_engine_from_config, run_migrations,
)
from mape.persistence.uow import UnitOfWork
from mape.runtime.pdv import PaymentMethod, PdvCart
from mape.supplier.router import SupplierRouter


class ExplodingPostingStore(SqlitePostingRepository):
    """Sqlite posting repo that explodes when save is called."""

    def save(self, posting):
        raise RuntimeError("LEDGER_WRITE_FAILURE")


class FakeCatalog:
    def unit_cost_cents(self, sku):
        return 1200

    def available_units(self, sku):
        return 50


@pytest.fixture
def engine_and_repos(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "city.db")
    run_migrations(engine)
    order_repo = SqliteOrderRepository(engine)
    posting_repo = SqlitePostingRepository(engine)
    product_repo = SqliteProductRepository(engine)
    product_repo.save(StoredProduct(
        sku="MUG-01", title="Caneca", unit_cost_cents=1200,
        suggested_price_cents=2000, channel="counter", stage="listed",
    ))
    return engine, order_repo, posting_repo, product_repo


class TestAtomicSale:
    def test_sale_commits_as_one(self, engine_and_repos):
        engine, orders, postings, products = engine_and_repos
        cart = PdvCart(
            SupplierRouter({"csv": FakeCatalog()}),
            order_store=orders, posting_store=postings, product_store=products,
        )
        cart.references = ()
        cart.add("MUG-01", unit_price_cents=2000)
        cart.pay(PaymentMethod.DINHEIRO)

        assert orders.list_recent()
        assert postings.list_all()
        assert products.find_by_sku("MUG-01").stage == "settled"

    def test_ledger_failure_leaves_no_traces(self, engine_and_repos):
        """Se o ledger morre no MEIO da arquitetura da midway:
        - nenhum pedido salvo
        - nenhum produto avançado
        - nenhum posting gravado
        """
        engine, orders, postings, products = engine_and_repos
        # O seller explode DEPOIS da primeira gravação (erro controlado
        # DENTRO da UoW — o SqlitePostingStore adotado é ele mesmo)
        cart = PdvCart(
            SupplierRouter({"csv": FakeCatalog()}),
            order_store=orders,
            posting_store=ExplodingPostingStore(engine),
            product_store=products,
        )
        cart.add("MUG-01", unit_price_cents=2000)
        orders_pk = len(orders.list_recent())
        postings_pk = len(postings.list_all())
        # Com o armazenamento explodindo, a venda inteira sobe — rollback
        with pytest.raises(RuntimeError):
            cart.pay(PaymentMethod.DINHEIRO)
        assert len(orders.list_recent()) == orders_pk
        assert len(postings.list_all()) == postings_pk

        # Absolutamente NADA persistiu — a venda nunca ocorreu.
        assert orders.list_recent() == []
        assert postings.list_all() == []
        assert products.find_by_sku("MUG-01").stage == "listed"  # intacto

    def test_cart_survives_failed_pay(self, engine_and_repos):
        """The cart (o que o operador VÊ) survives the failed sale."""
        engine, orders, postings, products = engine_and_repos
        cart = PdvCart(
            SupplierRouter({"csv": FakeCatalog()}),
            order_store=orders,
            posting_store=ExplodingPostingStore(engine),
            product_store=products,
        )
        cart.add("MUG-01", unit_price_cents=2000)

        with pytest.raises(RuntimeError):
            cart.pay(PaymentMethod.DINHEIRO)

        # O carrinho continua cheio — o operador corrige e tenta de novo.
        assert cart.items != []
        assert cart.close().gross_cents == 2000


class TestAdoption:
    """A UoW ADOTA os repos dados: mesmo identificador, conexão dela,
    reversível na saída. Nenhum repo novo é criado por baixo do pano."""

    def test_uow_returns_the_same_repos_by_identity(self, engine_and_repos):
        engine, orders, postings, products = engine_and_repos
        with UnitOfWork(
            engine, orders=orders, postings=postings, products=products,
        ) as uow:
            # Identidade: o identificador é examinado — mesmo objeto.
            assert uow.orders() is orders
            assert uow.postings() is postings
            assert uow.products() is products
            # A conexão é a COLA: a da UoW, no ato.
            assert orders._connection is uow._conn
            assert postings._connection == uow._conn
            assert products._connection is uow._conn
            uow.commit()
        # Reversível: após o context, a conexão cai.
        assert orders._connection is None
        assert postings._connection is None
        assert products._connection is None

    def test_adopted_repos_write_and_commit_as_one(self, engine_and_repos):
        """Os MESMOS repos gravam dentro da UoW; commit persiste tudo."""
        import json

        from mape.core.contracts import StoredOrder, StoredPosting

        engine, orders, postings, products = engine_and_repos
        with UnitOfWork(engine, orders=orders, postings=postings) as uow:
            uow.orders().save(StoredOrder(
                external_order_id="ADOPT-1", channel="counter", sku="MUG-01",
                quantity=1, unit_price_cents=2000, commission_cents=0,
                buyer_paid_shipping_cents=0, verdict="proceed",
            ))
            uow.postings().save(StoredPosting(
                description="sale MUG-01", lines_json=json.dumps([]),
            ))
            uow.commit()
        # Leitura fora da UoW, conexão nova: os dados estão lá.
        assert orders.find_by_external_id("ADOPT-1") is not None
        assert [p.description for p in postings.list_all()] == ["sale MUG-01"]

    def test_adopted_repos_roll_back_without_commit(self, engine_and_repos):
        engine, orders, postings, products = engine_and_repos
        with UnitOfWork(engine, orders=orders) as uow:
            from mape.core.contracts import StoredOrder
            uow.orders().save(StoredOrder(
                external_order_id="ADOPT-2", channel="counter", sku="MUG-01",
                quantity=1, unit_price_cents=2000, commission_cents=0,
                buyer_paid_shipping_cents=0, verdict="proceed",
            ))
            # sem commit() → nada sai do contexto
        assert orders.find_by_external_id("ADOPT-2") is None
