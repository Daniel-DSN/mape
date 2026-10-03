"""Persistence engine — database creation, schema migration, and PERFORMANCE.

SQLite today, PostgreSQL tomorrow. The connection string decides:

    SQLite (default):     sqlite:///data/mape.db
    PostgreSQL (future):   postgresql://user:pass@host:5432/mape

The "acceleration procedures" (SQLite pragmas — the real engine
tuning under a relational engine):

    journal_mode=WAL         — writers and readers don't lock each other
    busy_timeout=2000        — writers wait at most 2s instead of failing
    synchronous=NORMAL       — commit costs drop, durability stays safe
    cache_size=-64000        — 64 MB of page cache (catalog kept hot)
    temp_store=MEMORY        — temp tables live in RAM, not disk

With WAL the system is truly multi-service: the PDV can sell while the
scheduler rechecks — serialized writers, instant readers.

The migrations are simple CREATE TABLE IF NOT EXISTS statements —
for the MVP this is sufficient. When the schema evolves, upgrade to
Alembic (same SQLAlchemy foundation, zero code change in repositories).
"""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


def _sqlite_pragmas(engine: Engine):
    """Hooks the pragmas on EVERY pooled connection."""
    from sqlalchemy import event

    @event.listens_for(engine, "connect")
    def _set_pragmas(dbapi_conn, _connection_record) -> None:
        dbapi_conn.execute("PRAGMA journal_mode=WAL")
        dbapi_conn.execute("PRAGMA busy_timeout=2000")
        dbapi_conn.execute("PRAGMA synchronous=NORMAL")
        dbapi_conn.execute("PRAGMA cache_size=-64000")
        dbapi_conn.execute("PRAGMA temp_store=MEMORY")


def create_engine_from_config(db_path: Path | None = None, dsn: str | None = None) -> Engine:
    """Create a SQLAlchemy engine.

    Args:
        db_path: Path to the SQLite file (ignored if dsn is given).
        dsn: A full connection string (postgresql://...). When provided,
             it overrides db_path entirely — this is the migration path.
    """
    if dsn:
        return create_engine(dsn, future=True)
    path = db_path or Path("data/mape.db")
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite:///{path}", future=True)
    _sqlite_pragmas(engine)
    return engine


def run_migrations(engine: Engine) -> None:
    """Create the schema (idempotent) and evolve in place.

    New tables get created by the CREATE IF NOT EXISTS statements;
    existing databases gain new columns via the ALTER TABLE step below.
    """
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT NOT NULL,
                title TEXT NOT NULL DEFAULT '',
                description TEXT NOT NULL DEFAULT '',
                category_id TEXT NOT NULL DEFAULT '',
                dimensions TEXT NOT NULL DEFAULT '',
                unit_cost_cents INTEGER NOT NULL DEFAULT 0,
                channel TEXT NOT NULL DEFAULT '',
                stage TEXT NOT NULL DEFAULT 'sourced',
                stage_before_quarantine TEXT,
                suggested_price_cents INTEGER NOT NULL DEFAULT 0,
                is_active INTEGER NOT NULL DEFAULT 1,
                images_json TEXT NOT NULL DEFAULT '[]',
                keywords_json TEXT NOT NULL DEFAULT '[]',
                tenant_id TEXT NOT NULL DEFAULT 'default',
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                UNIQUE(tenant_id, sku)
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                external_order_id TEXT NOT NULL UNIQUE,
                channel TEXT NOT NULL DEFAULT '',
                sku TEXT NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                unit_price_cents INTEGER NOT NULL DEFAULT 0,
                commission_cents INTEGER NOT NULL DEFAULT 0,
                buyer_paid_shipping_cents INTEGER NOT NULL DEFAULT 0,
                verdict TEXT NOT NULL DEFAULT 'proceed',
                real_margin_cents INTEGER NOT NULL DEFAULT 0,
                fraud_flagged INTEGER NOT NULL DEFAULT 0,
                tenant_id TEXT NOT NULL DEFAULT 'default',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS postings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                lines_json TEXT NOT NULL DEFAULT '[]',
                tenant_id TEXT NOT NULL DEFAULT 'default',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS pipeline_states (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sku TEXT NOT NULL,
                channel TEXT NOT NULL,
                stage TEXT NOT NULL,
                stage_before_quarantine TEXT,
                updated_at TEXT NOT NULL DEFAULT (datetime('now')),
                UNIQUE(sku, channel)
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS pdv_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                opened_at TEXT NOT NULL DEFAULT (datetime('now')),
                opening_cents INTEGER NOT NULL DEFAULT 0,
                operator TEXT NOT NULL DEFAULT '',
                closed_at TEXT,
                counted_cents INTEGER,
                tenant_id TEXT NOT NULL DEFAULT 'default'
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS pdv_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER NOT NULL REFERENCES pdv_sessions(id),
                kind TEXT NOT NULL,
                sale_id TEXT NOT NULL DEFAULT '',
                method TEXT NOT NULL DEFAULT '',
                cents INTEGER NOT NULL DEFAULT 0,
                note TEXT NOT NULL DEFAULT '',
                tenant_id TEXT NOT NULL DEFAULT 'default',
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tenant_id TEXT NOT NULL,
                google_sub TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL DEFAULT '',
                display_name TEXT NOT NULL DEFAULT '',
                role TEXT NOT NULL DEFAULT 'operador',
                active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                tenant_id TEXT NOT NULL,
                token_hash TEXT NOT NULL UNIQUE,
                expires_at REAL NOT NULL,
                revoked INTEGER NOT NULL DEFAULT 0,
                created_at REAL NOT NULL DEFAULT 0
            )
        """))
        # In-place evolution: databases created BEFORE multi-tenancy
        # gain the tenant_id column now (CREATE IF NOT EXISTS never
        # alters a table that already exists).
        for table_name in (
            "products", "orders", "postings", "pdv_sessions", "pdv_movements",
        ):
            columns = conn.execute(
                text(f"PRAGMA table_info({table_name})")
            ).mappings().all()
            if "tenant_id" not in {c["name"] for c in columns}:
                conn.execute(text(
                    f"ALTER TABLE {table_name} "
                    "ADD COLUMN tenant_id TEXT NOT NULL DEFAULT 'default'"
                ))
