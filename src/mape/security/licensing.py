"""Licensing — the commercial layer (client-side structure).

Designed for the future SaaS mode, from the previous project's
approved design:

1. Google-only login (no passwords)
2. Online license server (Supabase) — the source of truth
3. Chaves temporárias: mensal / trimestral / anual
4. Sessões de 12h (renováveis com revalidação online)
5. Vínculo: conta Google + fingerprint do dispositivo
6. LICENSE_LOCK: pagamento atrasado trava NOVAS operações,
   nunca corrompe dados existentes

The core rule: licensing NEVER deletes data. An expired license
blocks NEW operations (publish, order, settle) but the operator can
always READ their books and export everything.

This module is the CLIENT structure — the license server lives
elsewhere (Supabase). A MockLicenseServer powers the tests.
"""

from __future__ import annotations

import hashlib
import hmac
import time
from dataclasses import dataclass
from enum import Enum


class LicenseTier(str, Enum):
    FREE = "free"
    STARTER = "starter"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class LicenseState(str, Enum):
    ACTIVE = "active"
    EXPIRING_SOON = "expiring_soon"   # < 24h left
    LOCKED = "locked"                 # payment overdue
    REVOKED = "revoked"               # fraud / chargeback


# What each tier allows (the feature gates)
TIER_LIMITS: dict[LicenseTier, dict[str, int]] = {
    LicenseTier.FREE: {
        "max_products": 1,
        "max_orders_month": 10,
        "dropship_automation": 0,   # off
        "marketplaces": 1,
    },
    LicenseTier.STARTER: {
        "max_products": 10,
        "max_orders_month": 100,
        "dropship_automation": 0,
        "marketplaces": 1,
    },
    LicenseTier.PRO: {
        "max_products": 1000,
        "max_orders_month": 10000,
        "dropship_automation": 1,   # on
        "marketplaces": 2,
    },
    LicenseTier.ENTERPRISE: {
        "max_products": 1000000,
        "max_orders_month": 1000000,
        "dropship_automation": 1,
        "marketplaces": 99,
    },
}


@dataclass(frozen=True)
class LicenseSession:
    """One validated licensing session."""

    google_email: str
    tier: LicenseTier
    state: LicenseState
    expires_at: float
    """Unix timestamp; sessions last 12h and renew online."""
    device_fingerprint: str
    """Binds the session to this machine (anti-sharing)."""

    @property
    def seconds_left(self) -> int:
        return max(0, int(self.expires_at - time.time()))

    @property
    def is_usable(self) -> bool:
        """ACTIVE or EXPIRING_SOON sessions work; LOCKED/REVOKED never."""
        return (
            self.state in (LicenseState.ACTIVE, LicenseState.EXPIRING_SOON)
            and self.seconds_left > 0
        )

    def allows(self, feature: str, current: int = 0) -> bool:
        """Check a feature gate: dropship_automation is 0/1; the
        others are counters (current usage vs the tier's limit)."""
        limits = TIER_LIMITS[self.tier]
        limit = limits.get(feature)
        if limit is None:
            return False
        if feature == "dropship_automation":
            return limit == 1 and self.is_usable
        return self.is_usable and current < limit


def device_fingerprint(machine_id: str, salt: str = "mape-v1") -> str:
    """Stable, non-reversible device identifier.

    The raw machine data never leaves the device — only this hash is
    sent to the license server.
    """
    return hmac.new(
        salt.encode(), machine_id.encode(), hashlib.sha256
    ).hexdigest()


class LicenseClient:
    """The client-side licensing gate.

    Talks to a LicenseServerPort (real: Supabase-backed HTTP;
    tests: MockLicenseServer). The orchestrator consults this gate
    before every NEW operation — reads are always free.
    """

    SESSION_HOURS = 12

    def __init__(self, server, machine_id: str) -> None:
        """server: LicenseServerPort (validate/revoke/renew)."""
        self._server = server
        self._fingerprint = device_fingerprint(machine_id)
        self._session: LicenseSession | None = None

    def login(self, google_email: str) -> LicenseSession:
        """Validate against the server and open a 12h session."""
        raw = self._server.validate(google_email, self._fingerprint)
        expires_at = time.time() + self.SESSION_HOURS * 3600
        self._session = LicenseSession(
            google_email=google_email,
            tier=LicenseTier(raw["tier"]),
            state=LicenseState(raw["state"]),
            expires_at=min(expires_at, raw.get("expires_at", expires_at)),
            device_fingerprint=self._fingerprint,
        )
        return self._session

    @property
    def session(self) -> LicenseSession | None:
        return self._session

    def guard_new_operation(self, operation: str) -> bool:
        """The LICENSE_LOCK: can this NEW operation run?

        Locked licenses block: publish, order processing, settlement,
        dropship. They never block: reading books, exporting data.
        Data is never hostage — an expired license can always export
        everything and leave.
        """
        # Reads and exports are always allowed — logged in or not
        if operation in ("read_books", "export", "status"):
            return True
        if self._session is None:
            return False  # not logged in — nothing new runs
        if not self._session.is_usable:
            return False
        return True

    def renew(self) -> LicenseSession | None:
        """Revalidate online; extends the session another 12h."""
        if self._session is None:
            return None
        raw = self._server.validate(
            self._session.google_email, self._fingerprint
        )
        if raw["state"] not in (LicenseState.ACTIVE.value, LicenseState.EXPIRING_SOON.value):
            self._session = LicenseSession(
                google_email=self._session.google_email,
                tier=LicenseTier(raw["tier"]),
                state=LicenseState(raw["state"]),
                expires_at=time.time(),
                device_fingerprint=self._fingerprint,
            )
            return self._session
        self._session = LicenseSession(
            google_email=self._session.google_email,
            tier=LicenseTier(raw["tier"]),
            state=LicenseState.ACTIVE,
            expires_at=time.time() + self.SESSION_HOURS * 3600,
            device_fingerprint=self._fingerprint,
        )
        return self._session
