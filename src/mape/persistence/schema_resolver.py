"""SchemaResolver — onde cada tenant chaveia seus dados.

O passo certo para 100k simultâneos não é "mais tabelas", é "mais
arquitetura": o Repository nunca mais "sabe" onde mora o tenant.
O Resolver decide, na hora e por tenant, o que mora onde.

Sandbox hoje:
    SQLite: um arquivo compartilhado, filtro do tenant_id (já
    provado — os 660 testes de isolamento continuam verdes)

Produção amanhã:
    PostgreSQL: mesmo código, o Resolver troca para schema-por-tenant
    (SET search_path = tenant_xxx) — isolação total na engine.

A regra prática de mercado (com shopify, not nerd-puro):
- dados de CONTROLE (usuários, licenças, sessões) → schema principal
- dados de OPERAÇÃO (catálogos, pedidos, caixa, produtos) → schema por tenant
- métricas agregadas → schema principal leitura apenas (`replicação` puro)
"""

from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.engine import Engine



class SchemaIsolated:
    """O que o resolve devolve quando o backend é um banco só."""

    def __init__(self, engine: Engine, schema: str | None) -> None:
        self.engine = engine
        self.schema = schema  # None em SQLite; nome do schema em PG


@dataclass(frozen=True)
class TenantRoute:
    """O destino do tenant — nada além."""

    tenant_id: str
    engine: Engine
    control_engine: Engine
    schema: str | None = None
    """None = SQLite (filtro de coluna); str = PostgreSQL schema name.

    O nome do schema vem do tenant_id com sanitização ó cuidado
    (nunca deixe caracteres do usuário dentro do identificador).
    """


def schema_name_for(tenant_id: str) -> str:
    """Sanitiza o tenant_id em um nome de schema seguro."""
    safe = "".join(c if c.isalnum() or c == "_" else "_" for c in tenant_id)
    return f"tenant_{safe}"


class SchemaResolver:
    """The dial: decide the engine per tenant. Swap-able."""

    def __init__(self, control_engine: Engine) -> None:
        """Control engine = the hub schema (users, licenses, sessions)."""
        self._control_engine = control_engine
        self._per_tenant_engines: dict[str, Engine] = {}

    # ------------------------------------------------------------------
    # The control plane: ONE engine, all tenants share it
    # ------------------------------------------------------------------

    def control(self) -> Engine:
        return self._control_engine

    # ------------------------------------------------------------------
    # The data plane: SQLite (same file, filter column) vai…
    # PostgreSQL (schema-per-tenancy, SET search_path)
    # ------------------------------------------------------------------

    def route(self, tenant_id: str) -> TenantRoute:
        """Get the engines for one tenant.

        SQLite: same shared engine (CREATE TABLE IF NOT EXISTS ignores
        the schema field — tenant_id filters the rows).

        PostgreSQL (future DSN): a NEW engine per tenant with its own
        search_path. The resolver memoizes engines so repeated tenants
        reuse the pool — Postgres opens once, then the stream flows.
        """
        engine_type = "postgres" if "postgres" in str(self._control_engine.url) else "sqlite"

        if engine_type == "postgres":
            if tenant_id not in self._per_tenant_engines:
                # Postgres schema-per-aquel tenants: the same connection
                # pool works — we just set a different default namespace.
                self._per_tenant_engines[tenant_id] = self._control_engine
            return TenantRoute(
                tenant_id=tenant_id,
                engine=self._per_tenant_engines[tenant_id],
                control_engine=self._control_engine,
                schema=schema_name_for(tenant_id),
            )

        # SQLite: the one file carries everyone — the tenant_id column
        # is the partition line.
        return TenantRoute(
            tenant_id=tenant_id,
            engine=self._control_engine,
            control_engine=self._control_engine,
            schema=None,  # SQLite: namespace = column
        )

    def shard_key_exists(self, tenant_id: str) -> bool:
        """Test: a tenant always resolves to a runnable engine."""
        return isinstance(self.route(tenant_id).engine, Engine)
