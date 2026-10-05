"""Users, roles, and 12-hour revocable sessions.

The identity model (per the confirmed plan):
- Google for EVERYONE (admin, operator, accountant)
- `sub` (Google's stable id) is THE identity; email is display
- Sessions last 12 hours (like the product license), stored
  SERVER-SIDE: revocable, theft-detectable
- The raw token exists only in the user's cookie; the database
  stores its SHA-256 hash

Tenant isolation: every user belongs to one tenant; every query the
user can perform is scoped by that tenant (the repositories filter).

Roles:
- ADMIN:      the subscriber — full back office
- OPERADOR:   the counter staff — PDV and stock views
- CONTADOR:   the accountant — books, read-only
"""

from __future__ import annotations

import hashlib
import secrets
import time
from dataclasses import dataclass
from enum import Enum

from sqlalchemy import text
from sqlalchemy.engine import Engine

SESSION_HOURS = 12
"""Same duration as the product license — one workday, renewed online."""


class Role(str, Enum):
    ADMIN = "admin"
    OPERADOR = "operador"
    CONTADOR = "contador"


@dataclass(frozen=True)
class User:
    """One person with Google identity, in one tenant, with one role."""

    id: int
    tenant_id: str
    google_sub: str
    """Google's stable id — the unique key."""

    email: str
    display_name: str = ""
    role: str = Role.OPERADOR.value
    active: bool = True
    created_at: str = ""


@dataclass(frozen=True)
class UserSession:
    """One login, 12h, revocable — stored hashed."""

    id: int
    user_id: int
    tenant_id: str
    token_hash: str
    """SHA-256 of the raw token. The raw token never touches the DB."""

    expires_at: float
    revoked: bool = False
    created_at: float = 0.0


def hash_token(raw_token: str) -> str:
    """SHA-256 — fast, standard, no salt needed (token is 256-bit random)."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


class UserManager:
    """CRUD for users — SQLite-backed, tenant-scoped by construction."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def bootstrap_admin(
        self,
        tenant_id: str,
        google_sub: str,
        email: str,
        display_name: str = "",
    ) -> User:
        """The FIRST user of a tenant becomes ADMIN.

        Called at login when the Google identity is unknown: the first
        Google account to touch a tenant owns it.
        """
        if self.count_tenant_users(tenant_id) > 0:
            raise ValueError(
                f"tenant '{tenant_id}' already has users — invite instead"
            )
        return self.create_user(
            tenant_id=tenant_id,
            google_sub=google_sub,
            email=email,
            display_name=display_name or email,
            role=Role.ADMIN.value,
        )

    def create_user(
        self,
        tenant_id: str,
        google_sub: str,
        email: str,
        display_name: str = "",
        role: str = Role.OPERADOR.value,
    ) -> User:
        if role not in (r.value for r in Role):
            raise ValueError(f"unknown role: {role}")
        if not google_sub:
            raise ValueError("google_sub is required")
        with self._engine.begin() as conn:
            cursor = conn.execute(text("""
                INSERT INTO users
                    (tenant_id, google_sub, email, display_name, role)
                VALUES
                    (:tenant_id, :google_sub, :email, :display_name, :role)
                RETURNING id
            """), {
                "tenant_id": tenant_id,
                "google_sub": google_sub,
                "email": email,
                "display_name": display_name or email,
                "role": role,
            })
            user_id = cursor.scalar_one()
        return User(
            id=user_id,
            tenant_id=tenant_id,
            google_sub=google_sub,
            email=email,
            display_name=display_name or email,
            role=role,
        )

    def find_by_google_sub(self, google_sub: str) -> User | None:
        """The identity lookup — one Google account is one user."""
        with self._engine.connect() as conn:
            row = conn.execute(text("""
                SELECT * FROM users
                WHERE google_sub = :sub AND active = 1
            """), {"sub": google_sub}).mappings().first()
        return self._to_user(row) if row else None

    def list_tenant_users(self, tenant_id: str) -> list[User]:
        with self._engine.connect() as conn:
            rows = conn.execute(text("""
                SELECT * FROM users
                WHERE tenant_id = :tenant_id AND active = 1
                ORDER BY id
            """), {"tenant_id": tenant_id}).mappings().all()
        return [self._to_user(r) for r in rows]

    def count_tenant_users(self, tenant_id: str) -> int:
        with self._engine.connect() as conn:
            row = conn.execute(text("""
                SELECT COUNT(*) AS total FROM users
                WHERE tenant_id = :tenant_id AND active = 1
            """), {"tenant_id": tenant_id}).one()
        return int(row.total)

    def set_role(self, tenant_id: str, user_id: int, role: str) -> User:
        if role not in (r.value for r in Role):
            raise ValueError(f"unknown role: {role}")
        with self._engine.begin() as conn:
            result = conn.execute(text("""
                UPDATE users SET role = :role
                WHERE id = :id AND tenant_id = :tenant_id AND active = 1
            """), {"role": role, "id": user_id, "tenant_id": tenant_id})
            if result.rowcount == 0:
                raise LookupError(f"user {user_id} not found in tenant")
        user = self.get_by_id(tenant_id, user_id)
        assert user is not None
        return user

    def deactivate(self, tenant_id: str, user_id: int) -> None:
        """Deactivate — never delete: history keeps its authorship."""
        with self._engine.begin() as conn:
            result = conn.execute(text("""
                UPDATE users SET active = 0
                WHERE id = :id AND tenant_id = :tenant_id
            """), {"id": user_id, "tenant_id": tenant_id})
            if result.rowcount == 0:
                raise LookupError(f"user {user_id} not found in tenant")

    def get_by_id(self, tenant_id: str, user_id: int) -> User | None:
        with self._engine.connect() as conn:
            row = conn.execute(text("""
                SELECT * FROM users
                WHERE id = :id AND tenant_id = :tenant_id AND active = 1
            """), {"id": user_id, "tenant_id": tenant_id}).mappings().first()
        return self._to_user(row) if row else None

    @staticmethod
    def _to_user(row) -> User:
        return User(
            id=row["id"],
            tenant_id=row["tenant_id"],
            google_sub=row["google_sub"],
            email=row["email"],
            display_name=row["display_name"] or "",
            role=row["role"],
            active=bool(row["active"]),
            created_at=row["created_at"] or "",
        )


class SessionManager:
    """12-hour server-side sessions — revocable, hashed at rest."""

    def __init__(self, engine: Engine, session_hours: int = SESSION_HOURS) -> None:
        self._engine = engine
        self._hours = session_hours

    def login(self, user: User) -> tuple[str, UserSession]:
        """Open a session: returns (raw_token, session).

        The raw token goes to the cookie; only its hash persists.
        """
        raw_token = secrets.token_urlsafe(32)
        now = time.time()
        with self._engine.begin() as conn:
            cursor = conn.execute(text("""
                INSERT INTO user_sessions
                    (user_id, tenant_id, token_hash, expires_at, created_at)
                VALUES
                    (:user_id, :tenant_id, :token_hash, :expires_at, :created_at)
                RETURNING id
            """), {
                "user_id": user.id,
                "tenant_id": user.tenant_id,
                "token_hash": hash_token(raw_token),
                "expires_at": now + self._hours * 3600,
                "created_at": now,
            })
            session_id = cursor.scalar_one()
        session = UserSession(
            id=session_id,
            user_id=user.id,
            tenant_id=user.tenant_id,
            token_hash=hash_token(raw_token),
            expires_at=now + self._hours * 3600,
            created_at=now,
        )
        return raw_token, session

    def resolve(self, raw_token: str) -> UserSession | None:
        """Validate a token: unexpired, unrevoked — or None."""
        if not raw_token:
            return None
        with self._engine.connect() as conn:
            row = conn.execute(text("""
                SELECT * FROM user_sessions
                WHERE token_hash = :hash AND revoked = 0
            """), {"hash": hash_token(raw_token)}).mappings().first()
        if row is None:
            return None
        if row["expires_at"] < time.time():
            return None  # expired sessions are dead, even if not yet purged
        return UserSession(
            id=row["id"],
            user_id=row["user_id"],
            tenant_id=row["tenant_id"],
            token_hash=row["token_hash"],
            expires_at=row["expires_at"],
            revoked=bool(row["revoked"]),
            created_at=row["created_at"] or 0.0,
        )

    def logout(self, raw_token: str) -> bool:
        """Revoke one session. Idempotent: unknown tokens return False."""
        with self._engine.begin() as conn:
            result = conn.execute(text("""
                UPDATE user_sessions SET revoked = 1
                WHERE token_hash = :hash AND revoked = 0
            """), {"hash": hash_token(raw_token)})
        return result.rowcount > 0

    def revoke_all_for_user(self, tenant_id: str, user_id: int) -> int:
        """Deactivating a user must kill their sessions — defense in depth."""
        with self._engine.begin() as conn:
            result = conn.execute(text("""
                UPDATE user_sessions SET revoked = 1
                WHERE user_id = :user_id AND tenant_id = :tenant_id
                  AND revoked = 0
            """), {"user_id": user_id, "tenant_id": tenant_id})
        return result.rowcount

    def renew(self, raw_token: str) -> UserSession | None:
        """Extend the session another full cycle (still 12h max ahead)."""
        session = self.resolve(raw_token)
        if session is None:
            return None
        new_expiry = time.time() + self._hours * 3600
        with self._engine.begin() as conn:
            conn.execute(text("""
                UPDATE user_sessions SET expires_at = :expires
                WHERE id = :id AND revoked = 0
            """), {"expires": new_expiry, "id": session.id})
        from dataclasses import replace
        return replace(session, expires_at=new_expiry)

    def purge_expired(self) -> int:
        """Housekeeping: delete long-dead sessions (keeps the table small)."""
        with self._engine.begin() as conn:
            result = conn.execute(text("""
                DELETE FROM user_sessions
                WHERE expires_at < :cutoff OR revoked = 1
            """), {"cutoff": time.time() - 24 * 3600})
        return result.rowcount
