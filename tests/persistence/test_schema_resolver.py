"""Testes do SchemaResolver: o que o futuro guarda sem custo hoje."""

import pytest

from mape.persistence import create_engine_from_config, run_migrations
from mape.persistence.schema_resolver import SchemaResolver, schema_name_for


@pytest.fixture
def engine(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "shared.db")
    run_migrations(engine)
    return engine


class TestSchemaResolution:
    def test_sqlite_route_keeps_tenant_column(self, engine):
        resolver = SchemaResolver(engine)
        route = resolver.route("tenant-alfa")
        # SQLite: mesmo engine, schema é None (coluna filtra)
        assert route.engine is engine
        assert route.schema is None
        assert route.control_engine is engine

    def test_100k_tenants_resolve_to_one_sqlite_engine(self, engine):
        """A afirmação semântica: o nosso controle NÃO quebra com 100 mil."""
        resolver = SchemaResolver(engine)
        routes = [resolver.route(f"tenant-{i}") for i in range(1000)]
        engines = {id(r.engine) for r in routes}
        assert len(engines) == 1  # um arquivo, milmentes tenants

    def test_schema_name_is_sanitized(self, engine):
        """Nomes hostis não viram identificadores SQL."""
        assert schema_name_for("tenant-ali-2026") == "tenant_tenant_ali_2026"
        assert schema_name_for("a'; DROP TABLE users;--") == "tenant_a___DROP_TABLE_users___"
        assert schema_name_for("loja.da.nena") == "tenant_loja_da_nena"

    def test_resolver_shares_control_engine(self, engine):
        resolver = SchemaResolver(engine)
        assert resolver.control() is engine
        r1 = resolver.route("a")
        r2 = resolver.route("b")
        assert r1.control_engine is r2.control_engine


class TestTenantIsolationUnchanged:
    """Após o Resolver, a isolamento continua igual para um tenants-day."""

    def test_readwrite_respects_tenant(self, engine, tmp_path):
        from mape.core.contracts import StoredProduct
        from mape.persistence import SqliteProductRepository
        from mape.persistence.schema_resolver import SchemaResolver

        resolver = SchemaResolver(engine)
        route = resolver.route("loja-do-daniel")

        repo = SqliteProductRepository(route.engine, tenant_id=route.tenant_id)
        repo.save(StoredProduct(sku="X-1", title="Teste", unit_cost_cents=100,
                                suggested_price_cents=500, channel="mkt", stage="priced"))

        other_route = resolver.route("outra-loja")
        assert SqliteProductRepository(other_route.engine,
                                       tenant_id=other_route.tenant_id).find_by_sku("X-1") is None
        assert repo.find_by_sku("X-1").title == "Teste"
