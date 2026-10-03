"""Tests for the licensing layer.

Covers:
1. Session lifecycle: login → 12h → renew
2. LICENSE_LOCK: locked licenses block NEW ops, never reads
3. Tier feature gates (product limits, dropship automation)
4. Device fingerprint: stable, non-reversible
5. Revoked licenses hard-stop
6. Not logged in → nothing new runs
"""

import time

from mape.security.licensing import (
    LicenseClient,
    LicenseSession,
    LicenseState,
    LicenseTier,
    TIER_LIMITS,
    device_fingerprint,
)


class MockLicenseServer:
    """In-memory license server for tests."""

    def __init__(self, tier="pro", state="active"):
        self.tier = tier
        self.state = state

    def validate(self, email, fingerprint):
        return {"tier": self.tier, "state": self.state}


class TestDeviceFingerprint:
    def test_stable_for_same_machine(self):
        assert device_fingerprint("machine-abc") == device_fingerprint("machine-abc")

    def test_differs_for_machines(self):
        assert device_fingerprint("machine-abc") != device_fingerprint("machine-xyz")

    def test_not_reversible(self):
        fp = device_fingerprint("my-secret-machine-id")
        assert "my-secret-machine-id" not in fp
        assert len(fp) == 64  # sha256 hex


class TestSessionLifecycle:
    def test_login_creates_12h_session(self):
        client = LicenseClient(MockLicenseServer(), "machine-1")
        session = client.login("user@gmail.com")
        assert 11 * 3600 < session.seconds_left <= 12 * 3600
        assert session.tier == LicenseTier.PRO
        assert session.is_usable

    def test_session_bound_to_device(self):
        client = LicenseClient(MockLicenseServer(), "machine-1")
        session = client.login("user@gmail.com")
        assert session.device_fingerprint == device_fingerprint("machine-1")

    def test_renew_extends_session(self):
        client = LicenseClient(MockLicenseServer(), "machine-1")
        client.login("user@gmail.com")
        first = client.session.expires_at
        time.sleep(0.01)
        renewed = client.renew()
        assert renewed.expires_at > first


class TestLicenseLock:
    def test_active_license_allows_new_operations(self):
        client = LicenseClient(MockLicenseServer(), "machine-1")
        client.login("user@gmail.com")
        assert client.guard_new_operation("publish") is True
        assert client.guard_new_operation("process_order") is True

    def test_locked_license_blocks_new_operations(self):
        client = LicenseClient(MockLicenseServer(state="locked"), "machine-1")
        client.login("user@gmail.com")
        assert client.session.state == LicenseState.LOCKED
        assert client.guard_new_operation("publish") is False
        assert client.guard_new_operation("process_order") is False

    def test_locked_license_never_blocks_reads(self):
        client = LicenseClient(MockLicenseServer(state="locked"), "machine-1")
        client.login("user@gmail.com")
        assert client.guard_new_operation("read_books") is True
        assert client.guard_new_operation("export") is True

    def test_revoked_license_blocks_everything_new(self):
        client = LicenseClient(MockLicenseServer(state="revoked"), "machine-1")
        client.login("user@gmail.com")
        assert client.guard_new_operation("publish") is False

    def test_not_logged_in_blocks_everything(self):
        client = LicenseClient(MockLicenseServer(), "machine-1")
        # No login: no session, nothing new runs
        assert client.guard_new_operation("publish") is False

    def test_renew_on_locked_downgrades_session(self):
        server = MockLicenseServer()
        client = LicenseClient(server, "machine-1")
        client.login("user@gmail.com")

        # Payment fails while the session is open
        server.state = "locked"
        renewed = client.renew()
        assert renewed.state == LicenseState.LOCKED
        assert renewed.is_usable is False


class TestTierGates:
    def test_free_tier_one_product(self):
        limits = TIER_LIMITS[LicenseTier.FREE]
        assert limits["max_products"] == 1
        assert limits["dropship_automation"] == 0

    def test_pro_tier_dropship_enabled(self):
        assert TIER_LIMITS[LicenseTier.PRO]["dropship_automation"] == 1

    def test_session_allows_under_limit(self):
        client = LicenseClient(MockLicenseServer(tier="pro"), "machine-1")
        session = client.login("user@gmail.com")
        # Pro allows 1000 products; we have 42
        assert session.allows("max_products", current=42) is True

    def test_session_blocks_over_limit(self):
        client = LicenseClient(MockLicenseServer(tier="starter"), "machine-1")
        session = client.login("user@gmail.com")
        # Starter allows 10 products; we have 10 already
        assert session.allows("max_products", current=10) is False

    def test_free_tier_no_dropship(self):
        client = LicenseClient(MockLicenseServer(tier="free"), "machine-1")
        session = client.login("user@gmail.com")
        assert session.allows("dropship_automation") is False

    def test_unknown_feature_denied(self):
        client = LicenseClient(MockLicenseServer(), "machine-1")
        session = client.login("user@gmail.com")
        assert session.allows("nonexistent_feature") is False

    def test_expiring_soon_still_works(self):
        client = LicenseClient(MockLicenseServer(state="expiring_soon"), "machine-1")
        session = client.login("user@gmail.com")
        assert session.is_usable
        assert session.allows("max_products", current=0) is True


class TestSessionExpiry:
    def test_expired_session_not_usable(self):
        session = LicenseSession(
            google_email="x@gmail.com", tier=LicenseTier.PRO,
            state=LicenseState.ACTIVE,
            expires_at=time.time() - 1,  # already expired
            device_fingerprint="abc",
        )
        assert session.is_usable is False
        assert session.seconds_left == 0
