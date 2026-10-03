"""Unit of Work — a sale ALL-OR-NOTHING, no half-effects allowed.

The PDV sale needs three writes on the books (product stage, order,
posting) that must survive together — today a crash between them
leaves the ledger dishonest (order saved, posting lost). Not anymore:

    with UnitOfWork(engine, tenant_id="default",
                    orders=orders, postings=postings,
                    products=products) as uow:
        uow.orders().save(order)       # the SAME object you passed in
        uow.postings().save(posting)
        uow.products().save(product_advanced)
        uow.commit()

The adoption contract — repos pelo IDENTIFICADOR, não repositórios
novos:

- Repositories are GIVEN to the UoW (``orders=``, ``postings=``,
  ``products=``, ``pdv_sessions=``). Whoever owns them (the PDV cart,
  the API state) keeps the SAME identity: ``uow.orders() is orders``.
- ``adopt(repo)`` ties the given repo to the UoW's connection at the
  act — ``repo._connection is uow._conn`` — and returns the very same
  object. Nothing is wrapped, nothing is rebuilt.
- Missing repositories are fabricated from the engine (standalone
  callers stay unchanged), then adopted the same way.
- Reversible: when the context exits, every adopted repo gets its
  previous ``_connection`` back (``None`` for the standalone ones) —
  the connection falls off, in-memory semantics untouched.

One connection, one transaction: writes happen on the shared
connection, commit only when commit() is called and the context exits
cleanly, rollback otherwise. A sale never persists half of itself.
"""

from __future__ import annotations

from contextlib import AbstractContextManager
from typing import Any

from sqlalchemy.engine import Connection, Engine


class UnitOfWork(AbstractContextManager):
    """Paço único atômico: os repositórios DADOS dividem uma conexão."""

    def __init__(
        self,
        engine: Engine,
        tenant_id: str | None = None,
        *,
        orders=None,
        postings=None,
        products=None,
        pdv_sessions=None,
    ) -> None:
        self._engine = engine
        self._tenant_id = tenant_id
        self._given = {
            "orders": orders,
            "postings": postings,
            "products": products,
            "pdv_sessions": pdv_sessions,
        }
        self._conn: Connection | None = None
        self._tx = None
        self._committed = False
        self._adopted: dict[int, tuple[Any, Any]] = {}
        """id(repo) → (repo, previous_connection) — restores on exit."""

    # ------------------------------------------------------------------
    # The boundary
    # ------------------------------------------------------------------

    def __enter__(self) -> "UnitOfWork":
        self._conn = self._engine.connect()
        try:
            self._tx = self._conn.begin()
        except Exception:
            self._conn.close()
            self._conn = None
            raise
        return self

    def commit(self) -> None:
        """Sinaliza OK — o checkpoint final escreve na saída."""
        self._committed = True

    def __exit__(self, exc_type, exc, tb) -> bool:
        tx, self._tx = self._tx, None
        try:
            if tx is not None:
                if self._committed and exc_type is None:
                    tx.commit()
                else:
                    # sem commit (ou exceção) → rollback completo
                    tx.rollback()
        finally:
            # Reversível primeiro: a conexão CAI dos repos adotados...
            self._release()
            # ...e só então a conexão fecha.
            if self._conn is not None:
                self._conn.close()
                self._conn = None
        return False  # exceptions recurse

    # ------------------------------------------------------------------
    # Adoption — the same repo, tied to THIS connection, at the act
    # ------------------------------------------------------------------

    def adopt(self, repo):
        """Adota o repo dado: devolve o MESMO objeto, ``._connection``
        amarrada na conexão da UoW. Restaurado ao estado anterior na
        saída do contexto — adoção nunca é permanente."""
        if repo is None:
            return None
        if id(repo) not in self._adopted:
            self._adopted[id(repo)] = (
                repo,
                getattr(repo, "_connection", None),
            )
        repo._connection = self._conn
        return repo

    def _release(self) -> None:
        """Desfaz toda adoção, na ordem inversa — a conexão cai."""
        while self._adopted:
            _, (repo, previous) = self._adopted.popitem()
            repo._connection = previous

    def _repo(self, key: str, factory):
        """O repo DADO (adotado em place) ou um fabricado do engine."""
        repo = self._given.get(key)
        if repo is None:
            repo = factory()
            self._given[key] = repo
        return self.adopt(repo)

    # ------------------------------------------------------------------
    # Repositórios sobre a mesma conexão — identidade preservada
    # ------------------------------------------------------------------

    def products(self):
        from .repositories import SqliteProductRepository

        return self._repo(
            "products",
            lambda: SqliteProductRepository(self._engine, self._tenant_id),
        )

    def orders(self):
        from .repositories import SqliteOrderRepository

        return self._repo(
            "orders",
            lambda: SqliteOrderRepository(self._engine, self._tenant_id),
        )

    def postings(self):
        from .repositories import SqlitePostingRepository

        return self._repo(
            "postings",
            lambda: SqlitePostingRepository(self._engine, self._tenant_id),
        )

    def pdv_sessions(self):
        from .repositories import SqlitePdvSessionRepository

        return self._repo(
            "pdv_sessions",
            lambda: SqlitePdvSessionRepository(self._engine, self._tenant_id),
        )


__all__ = ["UnitOfWork"]
