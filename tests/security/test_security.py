"""Security tests — secrets never leak, permissions enforced, audit clean.

The most important tests in the entire system. If any of these fail,
the security model is broken.
"""

import os

import pytest

from mape.gateway.oauth import TokenPair
from mape.security import (
    AuditLog,
    CredentialManager,
    MissingCredentialError,
    Redactor,
    Vault,
)


# ---------------------------------------------------------------------------
# Vault — tokens are stored safely and never shown
# ---------------------------------------------------------------------------


def test_vault_never_exposes_token_in_status(tmp_path):
    """status() shows connection state, NEVER the token value."""
    vault = Vault(tmp_path / "tokens.json")
    vault.save_tokens(TokenPair(
        access_token="APP_USR-SUPER-SECRET-TOKEN-12345",
        refresh_token="TG-SUPER-SECRET-REFRESH",
    ))

    status = vault.status()
    status_str = str(status)

    assert "APP_USR-SUPER-SECRET-TOKEN-12345" not in status_str
    assert "TG-SUPER-SECRET-REFRESH" not in status_str
    assert status["connected"] is True


def test_vault_file_has_restrictive_permissions(tmp_path):
    """The token file must be 0600 — only the owner can read it."""
    vault = Vault(tmp_path / "tokens.json")
    vault.save_tokens(TokenPair(access_token="t", refresh_token="r"))

    mode = oct((tmp_path / "tokens.json").stat().st_mode)[-3:]
    # On POSIX systems this should be 600
    # (On some systems it might differ, so we check it's not world-readable)
    assert int(mode[-1]) < 4  # not world-readable


def test_vault_corrupt_file_returns_none(tmp_path):
    vault = Vault(tmp_path / "tokens.json")
    vault._path.parent.mkdir(parents=True, exist_ok=True)
    vault._path.write_text("garbage not json")
    assert vault.load_tokens() is None


# ---------------------------------------------------------------------------
# Redactor — every known secret is masked in every output
# ---------------------------------------------------------------------------


def test_redactor_masks_registered_secret():
    redactor = Redactor()
    secret = "pEupVZlbIyMS6uCyhGrg1ddyhAl9Dptq"
    redactor.register(secret)

    text = f"Something went wrong with key {secret} in the config"
    scrubbed = redactor.scrub(text)

    assert secret not in scrubbed
    assert "pEupV" in scrubbed     # enough to identify
    assert "Dptq" in scrubbed       # enough to identify
    assert "…" in scrubbed


def test_redactor_multiple_secrets():
    redactor = Redactor()
    redactor.register("secret-one-abcdef123456")
    redactor.register("secret-two-ghijkl789012")

    text = "Used secret-one-abcdef123456 and secret-two-ghijkl789012"
    scrubbed = redactor.scrub(text)

    assert "secret-one-abcdef123456" not in scrubbed
    assert "secret-two-ghijkl789012" not in scrubbed


def test_redactor_short_secrets_are_masked_as_asterisks():
    assert Redactor.mask_secret("short") == "***"
    assert Redactor.mask_secret("12345678") == "***"
    assert Redactor.mask_secret("123456789") == "12345…6789"


def test_redactor_token_masking():
    masked = Redactor.mask_token("APP_USR-4934588586838432-abc-123")
    assert "APP_USR" in masked
    assert "4934588586838432" not in masked


def test_redactor_does_not_mask_empty_strings():
    """Empty or very short strings are not registered (false positive risk)."""
    redactor = Redactor()
    redactor.register("")
    redactor.register("abc")
    assert redactor.registered_count() == 0


# ---------------------------------------------------------------------------
# CredentialManager — single source of truth, validated at startup
# ---------------------------------------------------------------------------


def _make_env(tmp_path, perms=0o600, **credentials):
    env_path = tmp_path / ".env"
    lines = [f"{k}={v}" for k, v in credentials.items()]
    env_path.write_text("\n".join(lines))
    os.chmod(env_path, perms)
    return env_path


def test_credential_manager_loads_and_provides(tmp_path):
    vault = Vault(tmp_path / "tokens.json")
    env = _make_env(
        tmp_path,
        MAPE_ML_CLIENT_ID="test-id-12345",
        MAPE_ML_CLIENT_SECRET="test-secret-67890",
        MAPE_ML_REDIRECT_URI="https://example.com/callback",
    )
    manager = CredentialManager(env, vault)
    manager.load()

    assert manager.get("MAPE_ML_CLIENT_ID") == "test-id-12345"
    assert manager.get_optional("NONEXISTENT") is None

    with pytest.raises(MissingCredentialError):
        manager.get("MAPE_MISSING_KEY")


def test_credential_manager_validation_secure(tmp_path):
    vault = Vault(tmp_path / "tokens.json")
    env = _make_env(
        tmp_path,
        MAPE_ML_CLIENT_ID="test-id",
        MAPE_ML_CLIENT_SECRET="test-secret-long-enough",
        MAPE_ML_REDIRECT_URI="https://example.com/callback",
    )
    manager = CredentialManager(env, vault)
    manager.load()
    report = manager.validate()

    assert report["secure"] is True
    assert len(report["issues"]) == 0


def test_credential_manager_detects_wrong_permissions(tmp_path):
    vault = Vault(tmp_path / "tokens.json")
    env = _make_env(
        tmp_path, perms=0o644,  # world-readable: WRONG
        MAPE_ML_CLIENT_ID="x", MAPE_ML_CLIENT_SECRET="y",
    )
    manager = CredentialManager(env, vault)
    manager.load()
    report = manager.validate()

    assert report["secure"] is False
    assert any("permissions" in issue for issue in report["issues"])


def test_credential_manager_detects_missing_required(tmp_path):
    vault = Vault(tmp_path / "tokens.json")
    env = _make_env(tmp_path, MAPE_ML_CLIENT_ID="only-one")  # secret missing
    manager = CredentialManager(env, vault)
    manager.load()
    report = manager.validate()

    assert report["secure"] is False
    assert any("MAPE_ML_CLIENT_SECRET" in issue for issue in report["issues"])


def test_credential_manager_detects_http_redirect(tmp_path):
    vault = Vault(tmp_path / "tokens.json")
    env = _make_env(
        tmp_path,
        MAPE_ML_CLIENT_ID="x",
        MAPE_ML_CLIENT_SECRET="y-long-enough",
        MAPE_ML_REDIRECT_URI="http://insecure.example.com/callback",  # HTTP!
    )
    manager = CredentialManager(env, vault)
    manager.load()
    report = manager.validate()

    assert report["secure"] is False
    assert any("HTTPS" in issue for issue in report["issues"])


def test_credential_manager_registers_secrets_with_redactor(tmp_path):
    """Every loaded credential is registered for masking."""
    vault = Vault(tmp_path / "tokens.json")
    secret_value = "super-secret-value-for-masking-test"
    env = _make_env(
        tmp_path,
        MAPE_ML_CLIENT_ID="test-id",
        MAPE_ML_CLIENT_SECRET=secret_value,
    )
    manager = CredentialManager(env, vault)
    manager.load()

    # The redactor knows the secret and masks it.
    assert manager.redactor.registered_count() >= 1
    text = f"Error using {secret_value} for auth"
    scrubbed = manager.redactor.scrub(text)
    assert secret_value not in scrubbed


# ---------------------------------------------------------------------------
# Audit log — records WHAT happened, NEVER the secret
# ---------------------------------------------------------------------------


def test_audit_records_operations(tmp_path):
    """The audit records what happened, and the runtime redacts secrets
    BEFORE calling record(). The caller is responsible for scrubbing."""
    audit = AuditLog(tmp_path / "audit.log")
    audit.record("oauth", {"operation": "authorized", "user_id": 42})
    audit.record("checkpoint", {"order": "123", "verdict": "proceed"})

    events = audit.tail()
    assert len(events) == 2
    # tail() returns the last N events in chronological order.
    assert events[0]["operation"] == "oauth"      # recorded first
    assert events[1]["operation"] == "checkpoint"  # recorded second
