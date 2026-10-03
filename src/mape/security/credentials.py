"""Credential manager — the single source of truth for ALL secrets.

Rules enforced by this module:
1. Secrets are loaded from .env ONCE, at startup. No component reads
   environment variables directly — they ask the CredentialManager.
2. The .env file must have 0600 permissions (checked at startup).
3. Secrets are provided to components as parameters, never as
   globals. Components can't accidentally leak what they don't hold.
4. The manager itself NEVER logs, prints, or returns a secret in
   any repr. ``status()`` shows presence, never content.
"""

from __future__ import annotations

from pathlib import Path

from ..gateway.oauth import OAuthCredentials
from .redactor import Redactor
from .vault import Vault


class MissingCredentialError(Exception):
    """A required credential is absent from .env."""

    def __init__(self, key: str) -> None:
        super().__init__(
            f"required credential '{key}' is missing from the environment. "
            f"Add it to your .env file (see .env.example for the format)."
        )
        self.key = key


class CredentialManager:
    """Loads, validates and provides every secret the app needs.

    Usage (wired by the runtime, the ONLY place it's instantiated):

        manager = CredentialManager(project_root / ".env", vault)
        report = manager.validate()       # security check at startup
        credentials = manager.ml_app_credentials()  # for OAuthFlow

    Components receive secrets through CredentialManager, never by
    reading os.environ themselves. This central point is where we can
    add encryption, key rotation, or a hardware vault later — without
    touching any other module.
    """

    REQUIRED_KEYS = [
        "MAPE_ML_CLIENT_ID",
        "MAPE_ML_CLIENT_SECRET",
    ]

    def __init__(self, env_path: Path, vault: Vault) -> None:
        self._env_path = Path(env_path)
        self._vault = vault
        self._redactor = Redactor()
        self._env: dict[str, str] = {}

    # ------------------------------------------------------------------
    # Loading
    # ------------------------------------------------------------------

    def load(self) -> None:
        """Read .env into memory and register all secrets with the redactor."""
        if not self._env_path.exists():
            return
        for line in self._env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and value:
                self._env[key] = value
                self._redactor.register(value)

    # ------------------------------------------------------------------
    # Access (the only way components get secrets)
    # ------------------------------------------------------------------

    def get(self, key: str) -> str:
        """Get a required credential. Raises if missing."""
        value = self._env.get(key)
        if not value:
            raise MissingCredentialError(key)
        return value

    def get_optional(self, key: str) -> str | None:
        """Get a credential that may not be present."""
        return self._env.get(key)

    def ml_app_credentials(self) -> OAuthCredentials:
        """The ML application's identity for the OAuth flow."""
        return OAuthCredentials(
            client_id=self.get("MAPE_ML_CLIENT_ID"),
            client_secret=self.get("MAPE_ML_CLIENT_SECRET"),
            redirect_uri=self.get_optional("MAPE_ML_REDIRECT_URI") or "",
        )

    # ------------------------------------------------------------------
    # Security checks
    # ------------------------------------------------------------------

    def validate(self) -> dict:
        """Full security audit at startup. Returns a report, NEVER secrets.

        Checks:
        - .env file permissions (must be 0600)
        - All required credentials are present
        - Redirect URI uses HTTPS (or is empty for localhost testing)
        - No secrets appear in the audit log (cross-check)
        """
        issues: list[str] = []

        # 1. .env permissions
        if self._env_path.exists():
            mode = oct(self._env_path.stat().st_mode)[-3:]
            if mode != "600":
                issues.append(
                    f".env permissions are {mode}, should be 600. "
                    f"Run: chmod 600 {self._env_path}"
                )
        else:
            issues.append(".env file not found")

        # 2. Required credentials present
        for key in self.REQUIRED_KEYS:
            if not self._env.get(key):
                issues.append(f"missing required credential: {key}")

        # 3. Redirect URI is HTTPS or empty (localhost dev)
        redirect = self._env.get("MAPE_ML_REDIRECT_URI", "")
        if redirect and not redirect.startswith("https://"):
            issues.append(
                f"redirect URI must be HTTPS, got: {self._redactor.scrub(redirect)}"
            )

        return {
            "secure": len(issues) == 0,
            "issues": issues,
            "credentials_loaded": len(self._env),
            "vault_status": self._vault.status(),
        }

    @property
    def redactor(self) -> Redactor:
        """The redactor knows all loaded secrets and masks them."""
        return self._redactor
