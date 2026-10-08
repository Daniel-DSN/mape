"""UserApiStore — the per-user API credentials hub (the "APIs" account).

Each user carries their OWN supplier API keys — today AliExpress, the
hub grows provider by provider. Keys and tokens are the user's
identity toward the platform: they live in ``user_apis`` (one row per
user+provider), and the SECRETS never touch the database in clear:

    app_secret_enc / tokens_enc = Fernet(key, secret)

The Fernet key comes from ``MAPE_API_ENC_KEY`` (base64, environment:
set it once on Vercel/local shell). When unset (local dev), a key is
generated and persisted at ``data_dir/api_enc.key`` — serverless MUST
set the env var because /tmp dies with the instance.

Tokens (access/refresh/expiry) are stored through the same
``AliexpressTokenStore`` interface the gateway expects —
``DbAliexpressTokenStore`` binds ONE user's row to the client, so the
gateway refreshes/persists tokens transparently in the database.
"""

from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.engine import Engine

from ..gateway.aliexpress import AliexpressToken, AliexpressTokenStore


class _Crypto:
    """Fernet seal/open — one key, one file fallback, zero clear text."""

    def __init__(self, data_dir: Path) -> None:
        from cryptography.fernet import Fernet

        env_key = os.environ.get("MAPE_API_ENC_KEY", "").strip()
        if env_key:
            self._fernet = Fernet(env_key.encode())
            return
        key_path = data_dir / "api_enc.key"
        if key_path.exists():
            self._fernet = Fernet(key_path.read_text(encoding="utf-8").strip())
            return
        key = Fernet.generate_key()
        key_path.parent.mkdir(parents=True, exist_ok=True)
        key_path.write_text(key.decode(), encoding="utf-8")
        os.chmod(key_path, 0o600)
        self._fernet = Fernet(key)

    def seal(self, plain: str) -> str:
        return self._fernet.encrypt(plain.encode()).decode()

    def open(self, sealed: str) -> str:
        if not sealed:
            return ""
        return self._fernet.decrypt(sealed.encode()).decode()


@dataclass
class UserApi:
    """One user's connection to one provider — secrets DECRYPTED."""

    user_id: int
    tenant_id: str
    provider: str
    app_key: str
    app_secret: str
    status: str
    last_error: str
    last_check_at: str
    token: AliexpressToken | None

    @property
    def authorized(self) -> bool:
        return self.token is not None and bool(self.token.access_token)


def _token_from_raw(raw: dict) -> AliexpressToken:
    """Rebuild a token — the stored stamp IS wall clock, used as-is.

    Tokens persist in the database across machines/instances —
    ``time.monotonic()`` resets per boot, so the stored stamp is
    WALL CLOCK (``time.time()``) and the gateway's default clock is
    wall clock too (``aliexpress.py: time.time``): no domain shift,
    the expiry math works in every instance — serverless included.
    """
    return AliexpressToken(
        access_token=raw.get("access_token", ""),
        refresh_token=raw.get("refresh_token", ""),
        account_id=raw.get("account_id", ""),
        seller_id=raw.get("seller_id", ""),
        expires_in_seconds=int(raw.get("expires_in_seconds", 0) or 0),
        refresh_expires_in_seconds=int(
            raw.get("refresh_expires_in_seconds", 0) or 0
        ),
        obtained_at=float(raw.get("obtained_at_wall", 0) or 0),
    )


class UserApiStore:
    """Persistence for per-user API credentials (SQLAlchemy Core)."""

    def __init__(self, engine: Engine, data_dir: Path) -> None:
        self._engine = engine
        self._crypto = _Crypto(data_dir)

    # ------------------------------------------------------------------
    # Keys
    # ------------------------------------------------------------------

    def save_keys(
        self, user_id: int, tenant_id: str, provider: str,
        app_key: str, app_secret: str,
    ) -> UserApi:
        """Upsert the user's keys — secrets sealed at rest."""
        with self._engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO user_apis
                    (user_id, tenant_id, provider, app_key, app_secret_enc,
                     status, last_error, last_check_at, updated_at)
                VALUES
                    (:user_id, :tenant_id, :provider, :app_key, :app_secret,
                     'keys_saved', '', '', :now)
                ON CONFLICT(user_id, provider) DO UPDATE SET
                    app_key = excluded.app_key,
                    app_secret_enc = excluded.app_secret_enc,
                    status = 'keys_saved',
                    last_error = '',
                    updated_at = excluded.updated_at
            """), {
                "user_id": user_id, "tenant_id": tenant_id,
                "provider": provider, "app_key": app_key,
                "app_secret": self._crypto.seal(app_secret),
                "now": time.strftime("%Y-%m-%d %H:%M:%S"),
            })
        row = self.get(user_id, provider)
        assert row is not None
        return row

    def delete(self, user_id: int, provider: str) -> bool:
        """Wipe the user's connection (keys + tokens)."""
        with self._engine.begin() as conn:
            result = conn.execute(text(
                "DELETE FROM user_apis WHERE user_id = :u AND provider = :p"
            ), {"u": user_id, "p": provider})
            return result.rowcount > 0

    def update_status(
        self, user_id: int, provider: str,
        status: str, last_error: str = "",
    ) -> None:
        """Health bookkeeping after each check — never the secret."""
        with self._engine.begin() as conn:
            conn.execute(text(
                "UPDATE user_apis SET status = :s, last_error = :e, "
                "last_check_at = :c, updated_at = :c "
                "WHERE user_id = :u AND provider = :p"
            ), {
                "s": status, "e": last_error[:500],
                "c": time.strftime("%Y-%m-%d %H:%M:%S"),
                "u": user_id, "p": provider,
            })

    # ------------------------------------------------------------------
    # Reading — one row, decrypted in memory only
    # ------------------------------------------------------------------

    def get(self, user_id: int, provider: str) -> UserApi | None:
        with self._engine.connect() as conn:
            row = conn.execute(text(
                "SELECT * FROM user_apis "
                "WHERE user_id = :u AND provider = :p"
            ), {"u": user_id, "p": provider}).mappings().first()
        if row is None:
            return None
        return self._to_user_api(row)

    def get_by_app_key(self, app_key: str, provider: str) -> UserApi | None:
        """Resolve a connection by its PUBLIC app key.

        The Message Push endpoint receives pushes signed by a user's
        app — the app_key rides the URL (``/v1/webhook/aliexpress/
        {app_key}``) and identifies whose secret verifies the
        signature. Newest row wins when the same key was saved twice.
        """
        if not app_key:
            return None
        with self._engine.connect() as conn:
            row = conn.execute(text(
                "SELECT * FROM user_apis "
                "WHERE app_key = :k AND provider = :p "
                "ORDER BY updated_at DESC, id DESC LIMIT 1"
            ), {"k": app_key, "p": provider}).mappings().first()
        if row is None:
            return None
        return self._to_user_api(row)

    def list_for_user(self, user_id: int) -> list[UserApi]:
        with self._engine.connect() as conn:
            rows = conn.execute(text(
                "SELECT * FROM user_apis WHERE user_id = :u ORDER BY provider"
            ), {"u": user_id}).mappings().all()
        return [self._to_user_api(r) for r in rows]

    def _to_user_api(self, row) -> UserApi:
        token: AliexpressToken | None = None
        sealed_tokens = row["tokens_enc"]
        if sealed_tokens:
            try:
                raw = json.loads(self._crypto.open(sealed_tokens))
                token = _token_from_raw(raw)
            except (ValueError, TypeError):
                token = None  # undecryptable blob = re-authorize, never crash
        return UserApi(
            user_id=row["user_id"],
            tenant_id=row["tenant_id"],
            provider=row["provider"],
            app_key=row["app_key"],
            app_secret=self._crypto.open(row["app_secret_enc"]),
            status=row["status"],
            last_error=row["last_error"],
            last_check_at=row["last_check_at"],
            token=token,
        )

    # ------------------------------------------------------------------
    # Tokens — the gateway's AliexpressTokenStore interface, DB-backed
    # ------------------------------------------------------------------

    def token_store(self, user_id: int, provider: str) -> "DbAliexpressTokenStore":
        """A live token store bound to this user's row."""
        return DbAliexpressTokenStore(self, user_id, provider)


class DbAliexpressTokenStore(AliexpressTokenStore):
    """``AliexpressTokenStore`` backed by the user's ``user_apis`` row.

    The gateway calls save/load/clear on every refresh — this pipes
    them into the encrypted ``tokens_enc`` column, so tokens survive
    restarts AND instance recycling on serverless.
    """

    def __init__(
        self, store: UserApiStore, user_id: int, provider: str,
    ) -> None:
        self._store = store
        self._user_id = user_id
        self._provider = provider

    def _write(self, token: AliexpressToken | None) -> None:
        sealed = ""
        status = "keys_saved"
        if token is not None:
            # WALL CLOCK at rest: cross-instance safe (converted on load)
            sealed = self._store._crypto.seal(json.dumps({
                "access_token": token.access_token,
                "refresh_token": token.refresh_token,
                "account_id": token.account_id,
                "seller_id": token.seller_id,
                "expires_in_seconds": token.expires_in_seconds,
                "refresh_expires_in_seconds": token.refresh_expires_in_seconds,
                "obtained_at_wall": time.time(),
            }))
            status = "connected"
        with self._store._engine.begin() as conn:
            conn.execute(text(
                "UPDATE user_apis SET tokens_enc = :t, status = :s, "
                "updated_at = :c "
                "WHERE user_id = :u AND provider = :p"
            ), {
                "t": sealed, "s": status,
                "c": time.strftime("%Y-%m-%d %H:%M:%S"),
                "u": self._user_id, "p": self._provider,
            })

    def save(self, token: AliexpressToken) -> None:
        self._write(token)

    def load(self) -> AliexpressToken | None:
        row = self._store.get(self._user_id, self._provider)
        return row.token if row else None

    def clear(self) -> None:
        self._write(None)
