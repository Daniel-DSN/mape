"""Persistence — SQLAlchemy Core, migratable from SQLite to PostgreSQL.

The core defines WHAT to store (Repository protocols in contracts.py).
This package defines HOW (SQLAlchemy tables + repository implementations).

Migration path: SQLite today (local development, zero setup) →
PostgreSQL/Supabase tomorrow (change the connection string). The
repository implementations use SQLAlchemy expressions — the same code
works on both databases.

The core NEVER imports SQLAlchemy. Only this package does.
"""

from .engine import (
    create_engine_from_config,
    ddl_statements,
    reset_identity_sequences,
    resolve_database_dsn,
    run_migrations,
)
from .ae_freight_store import AeFreightStore
from .ae_product_store import AeProductStore
from .repositories import (
    SqliteOrderRepository,
    SqlitePdvSessionRepository,
    SqlitePostingRepository,
    SqliteProductRepository,
)
from .user_api_store import DbAliexpressTokenStore, UserApi, UserApiStore
from .push_store import PushMessage, PushStore

__all__ = [
    "create_engine_from_config",
    "ddl_statements",
    "reset_identity_sequences",
    "resolve_database_dsn",
    "run_migrations",
    "SqliteProductRepository",
    "SqliteOrderRepository",
    "SqlitePostingRepository",
    "SqlitePdvSessionRepository",
    "AeProductStore",
    "AeFreightStore",
    "DbAliexpressTokenStore",
    "UserApi",
    "UserApiStore",
    "PushMessage",
    "PushStore",
]
