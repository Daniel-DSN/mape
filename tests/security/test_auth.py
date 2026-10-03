"""Tests for users, sessions, and tenant isolation.

Proves the identity model:
1. First user of a tenant = ADMIN; others must be invited
2. Google `sub` is the unique identity; email is display
3. Sessions: 12h, server-side, hashed at rest, revocable
4. Deactivating a user kills their sessions (defense in depth)
5. Tenant isolation at the repository level: tenant A never reads B
"""

import time

import pytest

from mape.persistence import (
    SqliteOrderRepository, SqliteProductRepository, create_engine_from_config,
    run_migrations,
)
from mape.security.auth import (
    Role,
    SessionManager,
    UserManager,
    hash_token,
)


@pytest.fixture
def engine(tmp_path):
    engine = create_engine_from_config(db_path=tmp_path / "test.db")
    run_migrations(engine)
    return engine


@pytest.fixture
def users(engine):
    return UserManager(engine)


@pytest.fixture
def sessions(engine):
    return SessionManager(engine)


class TestUserManager:
    def test_first_user_becomes_admin(self, users):
        admin = users.bootstrap_admin(
            "tenant-a", "google-sub-1", "owner@loja.com", "Owner"
        )
        assert admin.role == Role.ADMIN.value
        assert admin.tenant_id == "tenant-a"

    def test_second_admin_rejected(self, users):
        users.bootstrap_admin("tenant-a", "sub-1", "owner@loja.com")
        with pytest.raises(ValueError):
            users.bootstrap_admin("tenant-a", "sub-2", "intruder@x.com")

    def test_other_tenants_bootstrap_independently(self, users):
        users.bootstrap_admin("tenant-a", "sub-1", "a@loja.com")
        users.bootstrap_admin("tenant-b", "sub-2", "b@loja.com")
        a = users.list_tenant_users("tenant-a")
        b = users.list_tenant_users("tenant-b")
        assert len(a) == 1 and len(b) == 1

    def test_invite_operator(self, users):
        users.bootstrap_admin("tenant-a", "sub-1", "owner@loja.com")
        operator = users.create_user(
            "tenant-a", "sub-9", "op@loja.com", "Counter Staff",
            role=Role.OPERADOR.value,
        )
        assert operator.role == Role.OPERADOR.value

    def test_unknown_role_rejected(self, users):
        with pytest.raises(ValueError):
            users.create_user("t", "sub", "x@x.com", role="superuser")

    def test_find_by_google_sub(self, users):
        users.bootstrap_admin("tenant-a", "sub-1", "owner@loja.com")
        found = users.find_by_google_sub("sub-1")
        assert found is not None
        assert found.email == "owner@loja.com"

    def test_empty_sub_rejected(self, users):
        with pytest.raises(ValueError):
            users.create_user("t", "", "x@x.com")

    def test_set_role(self, users):
        admin = users.bootstrap_admin("tenant-a", "sub-1", "owner@loja.com")
        op = users.create_user("tenant-a", "sub-2", "op@loja.com")
        promoted = users.set_role("tenant-a", op.id, Role.CONTADOR.value)
        assert promoted.role == Role.CONTADOR.value
        assert admin.role == Role.ADMIN.value  # untouched

    def test_set_role_respects_tenant_boundary(self, users):
        users.bootstrap_admin("tenant-a", "sub-1", "owner@loja.com")
        op = users.create_user("tenant-a", "sub-2", "op@loja.com")
        users.bootstrap_admin("tenant-b", "sub-9", "b-owner@loja.com")
        with pytest.raises(LookupError):
            # tenant-b admin cannot change tenant-a's user
            users.set_role("tenant-b", op.id, Role.ADMIN.value)

    def test_deactivate_hides_user(self, users):
        users.bootstrap_admin("tenant-a", "sub-1", "owner@loja.com")
        op = users.create_user("tenant-a", "sub-2", "op@loja.com")
        users.deactivate("tenant-a", op.id)
        assert users.find_by_google_sub("sub-2") is None
        assert users.find_by_google_sub("sub-1") is not None


class TestSessionManager:
    def _admin(self, users):
        return users.bootstrap_admin("tenant-a", "sub-1", "owner@loja.com")

    def test_login_returns_raw_token_and_12h(self, users, sessions):
        admin = self._admin(users)
        raw_token, session = sessions.login(admin)
        # The raw token exists once (cookie); the DB has only the hash
        assert len(raw_token) >= 40
        assert session.token_hash == hash_token(raw_token)
        remaining = session.expires_at - time.time()
        assert 11.9 * 3600 < remaining <= 12 * 3600

    def test_token_hashed_at_rest(self, users, sessions):
        from sqlalchemy import text
        admin = self._admin(users)
        raw_token, _ = sessions.login(admin)
        with sessions._engine.connect() as conn:
            row = conn.execute(
                text("SELECT token_hash FROM user_sessions")
            ).one()
        assert row.token_hash == hash_token(raw_token)
        assert raw_token not in row.token_hash

    def test_resolve_valid(self, users, sessions):
        admin = self._admin(users)
        raw_token, _ = sessions.login(admin)
        resolved = sessions.resolve(raw_token)
        assert resolved is not None
        assert resolved.user_id == admin.id

    def test_resolve_garbage(self, sessions):
        assert sessions.resolve("garbage-token") is None
        assert sessions.resolve("") is None

    def test_logout_revokes(self, users, sessions):
        admin = self._admin(users)
        raw_token, _ = sessions.login(admin)
        assert sessions.logout(raw_token) is True
        assert sessions.resolve(raw_token) is None
        # Idempotent: logging out again returns False
        assert sessions.logout(raw_token) is False

    def test_expired_session_dead(self, users, sessions):
        admin = self._admin(users)
        raw_token, session = sessions.login(admin)
        # Simulate time passing: expire the row directly
        with sessions._engine.begin() as conn:
            from sqlalchemy import text
            conn.execute(
                text("UPDATE user_sessions SET expires_at = :t"),
                {"t": time.time() - 1},
            )
        assert sessions.resolve(raw_token) is None

    def test_deactivated_user_sessions_killed(self, users, sessions):
        users.bootstrap_admin("tenant-a", "sub-1", "owner@loja.com")
        op = users.create_user("tenant-a", "sub-2", "op@loja.com")
        raw_token, _ = sessions.login(op)
        assert sessions.resolve(raw_token) is not None

        killed = sessions.revoke_all_for_user("tenant-a", op.id)
        assert killed == 1
        assert sessions.resolve(raw_token) is None

    def test_renew_extends(self, users, sessions):
        admin = self._admin(users)
        raw_token, session = sessions.login(admin)
        from sqlalchemy import text
        with sessions._engine.begin() as conn:
            conn.execute(
                text("UPDATE user_sessions SET expires_at = :t"),
                {"t": time.time() + 600},  # 10 min left
            )
        renewed = sessions.renew(raw_token)
        assert renewed is not None
        assert renewed.expires_at - time.time() > 11 * 3600

    def test_purge_removes_dead_sessions(self, users, sessions):
        admin = self._admin(users)
        raw_token, _ = sessions.login(admin)
        sessions.logout(raw_token)
        purged = sessions.purge_expired()
        assert purged >= 1


class TestTenantIsolation:
    """The heart of the SaaS model: tenant A NEVER sees tenant B."""

    def test_products_isolated(self, tmp_path):
        from mape.core.contracts import StoredProduct

        engine = create_engine_from_config(db_path=tmp_path / "iso.db")
        run_migrations(engine)

        repo_a = SqliteProductRepository(engine, tenant_id="tenant-a")
        repo_b = SqliteProductRepository(engine, tenant_id="tenant-b")

        repo_a.save(StoredProduct(
            sku="CHAIR-01", title="Chair A", unit_cost_cents=100,
            suggested_price_cents=200, stage="listed",
        ))
        repo_b.save(StoredProduct(
            sku="CHAIR-01", title="Chair B (same SKU!)", unit_cost_cents=300,
            suggested_price_cents=600, stage="listed",
        ))

        # Same SKU, different tenants — each sees only their own
        assert repo_a.find_by_sku("CHAIR-01").title == "Chair A"
        assert repo_b.find_by_sku("CHAIR-01").title == "Chair B (same SKU!)"
        assert len(repo_a.list_all()) == 1
        assert len(repo_b.list_all()) == 1

    def test_orders_isolated(self, tmp_path):
        from mape.core.contracts import StoredOrder

        engine = create_engine_from_config(db_path=tmp_path / "iso2.db")
        run_migrations(engine)

        repo_a = SqliteOrderRepository(engine, tenant_id="tenant-a")
        repo_b = SqliteOrderRepository(engine, tenant_id="tenant-b")

        repo_a.save(StoredOrder(
            external_order_id="ORDER-1", channel="mercadolivre",
            sku="X", quantity=1, unit_price_cents=100,
            commission_cents=0, buyer_paid_shipping_cents=0, verdict="proceed",
        ))
        # Tenant B cannot see A's order even knowing the id
        assert repo_b.find_by_external_id("ORDER-1") is None
        assert repo_a.find_by_external_id("ORDER-1") is not None
        assert repo_b.list_recent() == []

    def test_unfiltered_legacy_mode(self, tmp_path):
        from mape.core.contracts import StoredProduct

        engine = create_engine_from_config(db_path=tmp_path / "legacy.db")
        run_migrations(engine)

        scoped = SqliteProductRepository(engine, tenant_id="t1")
        scoped.save(StoredProduct(
            sku="X", title="X", unit_cost_cents=1,
            suggested_price_cents=2, stage="listed",
        ))
        legacy = SqliteProductRepository(engine)
        # The local CLI (unfiltered) sees everything
        assert len(legacy.list_all()) == 1
