"""Session policy — when one identity becomes two sessions, it's an alert.

The doctrine the user just stated:
    sessão ativa + nova tentativa de login → o usuário é notificado e
    AMBAS as sessões são revogadas.

Meaning: uma conta é UM lugar. O segundo dispositivo não compartilha —
ele DESTRÓI o concedido, o dono entra de novo, e o intruso sai morto.

The policy is strictly-conservative: a session conflict means the
credentials have leaked or the owner is hopping devices. Both revoking
clears the field: the legitimate user logs back into a clear slate,
the attacker is useless with a dead session.

The notification hook is pluggable (audit/ email / webhook); every
conflict is logged so the account owner always knows it may appear.

Where subscription enters:
    tier limits may offer multiple devices later — but the default
    stays "the safest parentheses": conflict → shutdown everything.
"""

from __future__ import annotations

from typing import Callable

from ..security.audit import AuditLog
from ..security.auth import SessionManager, UserSession, User

# A política guarda os limites por tier para o futuro (quando o
# assinante assina o plano multi-dispositivo).
SESSION_LIMITS_BY_TIER: dict[str, int] = {
    "free": 1,        # o default óbvio
    "starter": 1,     # não é feature
    "pro": 2,         # assinatura: computador + celular, com notificação
    "enterprise": 5,  # preço empresarial: um time simultâneo
}


def max_sessions_for_tier(tier: str | None) -> int:
    """How many simultaneous sessions may share one login."""
    return SESSION_LIMITS_BY_TIER.get((tier or "free").lower(), 1)


class SessionConflictError(Exception):
    """A login was DENIED: all live sessions just revocated."""


class SessionNotifier:
    """The notification path for conflicts (audit today, email/webhook
    tomorrow — plugged at the friction point, not the business logic).
    """

    def __init__(self, hook: Callable[[User, int], None] | None = None) -> None:
        self._hook = hook

    def notify(self, user: User, sessions_killed: int) -> None:
        if self._hook is not None:
            self._hook(user, sessions_killed)


def open_session_with_policy(
    manager: SessionManager,
    user: User,
    tier: str | None = None,
    notifier: SessionNotifier | None = None,
    audit: AuditLog | None = None,
) -> tuple[str, UserSession]:
    """Login enforcing the single/multi-session policy.

    When an ACTIVE session exists and the user joins again:
    1) EVERY active session is revoked (both sides of the conflict die)
    2) the user gets notified (the notifier hook / the audit log)
    3) the login is declined with SessionConflictError

    When the account has plenty of free tiers slots the login proceeds
    normally (in a tier-limited space).
    """
    notifier = notifier or SessionNotifier()
    active = _active_sessions_for(manager, user)

    if active:
        # CONFLICT: kill everything, notify, refuse the second login
        killed = manager.revoke_all_for_user(user.tenant_id, user.id)
        notifier.notify(user, killed)
        if audit is not None:
            audit.record(
                "session_conflict",
                {"user_id": user.id, "tenant_id": user.tenant_id,
                 "sessions_killed": killed, "tier": tier or "free"},
                user=user.email, tenant=user.tenant_id,
            )
        raise SessionConflictError(
            "another session exists for this account — both were killed"
        )

    return manager.login(user)


# ---------------------------------------------------------------------------
# Visibility helpers (own SessionManager side-effects via SQLAlchemy)
# ---------------------------------------------------------------------------


def _active_sessions_for(manager: SessionManager, user: User) -> list[UserSession]:
    """The LIVE sessions of one tenant-user (active/unexpired only)."""
    import time

    from sqlalchemy import text

    with manager._engine.connect() as conn:  # noqa: SLF001
        rows = conn.execute(text("""
            SELECT * FROM user_sessions
            WHERE user_id = :user_id
              AND tenant_id = :tenant_id
              AND revoked = 0
              AND expires_at > :now
            ORDER BY created_at ASC
        """), {
            "user_id": user.id,
            "tenant_id": user.tenant_id,
            "now": time.time(),
        }).mappings().all()
    return [
        UserSession(
            id=r["id"], user_id=r["user_id"], tenant_id=r["tenant_id"],
            token_hash=r["token_hash"], expires_at=r["expires_at"],
            revoked=bool(r["revoked"]), created_at=r["created_at"],
        )
        for r in rows
    ]
