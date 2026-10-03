"""Redactor — masks every known secret in every output.

The redactor is registered with every secret that passes through the
CredentialManager. When ANY string is about to be logged, printed,
or included in an error message, ``scrub()`` replaces all known
secrets with masked versions.

This is the LAST LINE OF DEFENSE: even if a developer accidentally
includes a token in a log statement, the redactor catches it before
it reaches the terminal or the log file.

Mask format: keeps the first 5 and last 4 characters, masks the rest
with '…'. Enough to identify WHICH credential leaked (for debugging)
without revealing WHAT it is.
"""

from __future__ import annotations


class Redactor:
    """Knows all active secrets and scrubs them from any string."""

    def __init__(self) -> None:
        self._secrets: set[str] = set()

    def register(self, secret: str) -> None:
        """Register a secret to be masked in all outputs.

        Called by the CredentialManager when loading .env, and by
        the vault when new tokens are stored. Only non-empty,
        sufficiently long secrets are registered (masking a 3-char
        string is pointless and risks false positives).
        """
        if secret and len(secret) >= 8:
            self._secrets.add(secret)

    def unregister(self, secret: str) -> None:
        """Remove a secret (e.g., after token rotation)."""
        self._secrets.discard(secret)

    def scrub(self, text: str) -> str:
        """Replace every known secret in the text with a masked version.

        This is idempotent: already-masked strings pass through
        unchanged (the mask doesn't match the original secret).
        """
        for secret in self._secrets:
            if secret in text:
                text = text.replace(secret, self.mask_secret(secret))
        return text

    @staticmethod
    def mask_secret(secret: str) -> str:
        """Mask a single secret value: 'pEupVZlbIyMS…Dptq'."""
        if len(secret) <= 8:
            return "***"
        return f"{secret[:5]}…{secret[-4:]}"

    @staticmethod
    def mask_token(token: str) -> str:
        """Mask a bearer token: 'APP_USR-abc…xyz'."""
        if len(token) <= 12:
            return "***"
        return f"{token[:8]}…{token[-3:]}"

    def registered_count(self) -> int:
        """How many secrets are being tracked (for the status report)."""
        return len(self._secrets)
