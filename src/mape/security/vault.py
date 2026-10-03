"""Vault — secure storage for API tokens and credentials.

Tokens are persisted as JSON with file mode 0600 (owner read/write
only). The vault NEVER logs, prints, or returns the raw secret in
any repr — what goes in stays sealed.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from ..gateway.oauth import TokenPair


class Vault:
    """File-based token storage with restrictive permissions."""

    def __init__(self, path: Path) -> None:
        self._path = Path(path)

    def save_tokens(self, tokens: TokenPair) -> None:
        """Persist tokens to disk with 0600 permissions."""
        self._path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "access_token": tokens.access_token,
            "refresh_token": tokens.refresh_token,
            "user_id": tokens.user_id,
            "expires_in_seconds": tokens.expires_in_seconds,
        }
        self._path.write_text(
            json.dumps(payload, indent=2), encoding="utf-8"
        )
        os.chmod(self._path, 0o600)

    def load_tokens(self) -> TokenPair | None:
        """Load tokens from disk; None if not stored yet."""
        if not self._path.exists():
            return None
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            return TokenPair(
                access_token=raw["access_token"],
                refresh_token=raw.get("refresh_token", ""),
                user_id=raw.get("user_id"),
                expires_in_seconds=raw.get("expires_in_seconds", 21600),
            )
        except (json.JSONDecodeError, KeyError):
            return None

    def clear_tokens(self) -> None:
        """Remove stored tokens (logout)."""
        if self._path.exists():
            self._path.unlink()

    def status(self) -> dict:
        """Human-safe status: shows presence, never the secret itself."""
        tokens = self.load_tokens()
        if tokens is None:
            return {"connected": False}
        return {
            "connected": True,
            "user_id": tokens.user_id,
            "has_refresh_token": bool(tokens.refresh_token),
        }
