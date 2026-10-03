"""Gateway OAuth — the Mercado Livre authorization code flow (PKCE).

This is the ONLY module that knows how ML authentication works.
The flow (ML apps now REQUIRE PKCE — the DevCenter enforces it):

    1. ``begin_authorization()`` generates a PKCE pair and returns
       the URL carrying the S256 challenge.
    2. The seller visits that URL in a browser.
    3. ML redirects back to our callback URL with ``?code=TG-XXXX``.
    4. ``exchange_code(code, verifier)`` swaps the code for tokens,
       proving the challenge with the same verifier.
    5. ``refresh(refresh_token)`` renews the access token when it
       expires (~6 hours), keeping the app alive without re-login.

The verifier MUST survive between steps 1 and 4: the CLI keeps it in
memory; when split across processes, save/restore it (see the
``verifier`` parameter).

Tokens are returned as a ``TokenPair`` and stored by the caller
(see ``mape.security.vault`` — never stored here).
"""

from __future__ import annotations

import base64
import hashlib
import secrets
from dataclasses import dataclass
from typing import Protocol

import httpx


@dataclass(frozen=True)
class TokenPair:
    """The result of a successful token exchange."""

    access_token: str
    refresh_token: str
    user_id: int | None = None
    expires_in_seconds: int = 21600  # ML default: ~6 hours


@dataclass(frozen=True)
class OAuthCredentials:
    """The application's identity (from the DevCenter)."""

    client_id: str
    client_secret: str
    redirect_uri: str


class TokenStore(Protocol):
    """Where the vault keeps tokens (implemented in security/vault.py)."""

    def save_tokens(self, tokens: TokenPair) -> None: ...
    def load_tokens(self) -> TokenPair | None: ...
    def clear_tokens(self) -> None: ...


class OAuthFlow:
    """The authorization code flow — ML's standard authentication.

    Usage (see ``mape.runtime.cli`` for the full wiring):

        flow = OAuthFlow(credentials, store)
        url = flow.authorization_url()   # open this in a browser
        # ... user authorizes, ML redirects with ?code=...
        flow.exchange_code(code)         # tokens saved to the vault
    """

    AUTH_URL = "https://auth.mercadolivre.com.br/authorization"
    TOKEN_URL = "https://api.mercadolibre.com/oauth/token"

    def __init__(
        self,
        credentials: OAuthCredentials,
        store: TokenStore,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._credentials = credentials
        self._store = store
        self._transport = transport  # None = real network; MockTransport in tests
        self._verifier: str | None = None

    # ------------------------------------------------------------------ PKCE

    @staticmethod
    def generate_verifier() -> str:
        """A random code_verifier (RFC 7636: 43-128 urlsafe chars)."""
        return secrets.token_urlsafe(64)[:128]

    @staticmethod
    def challenge_for(verifier: str) -> str:
        """S256: base64url(SHA256(verifier)) without padding."""
        digest = hashlib.sha256(verifier.encode("ascii")).digest()
        return base64.urlsafe_b64encode(digest).decode("ascii").rstrip("=")

    def begin_authorization(self, verifier: str | None = None) -> str:
        """The authorization URL WITH the PKCE challenge (S256).

        The verifier stays with the caller (memory or file) and must
        be presented at exchange time — ML checks the pair.
        """
        self._verifier = verifier or self.generate_verifier()
        return self.authorization_url()

    def authorization_url(self) -> str:
        """The URL the seller visits — includes the S256 challenge."""
        from urllib.parse import urlencode

        verifier = self._verifier or self.generate_verifier()
        self._verifier = verifier
        params = urlencode({
            "response_type": "code",
            "client_id": self._credentials.client_id,
            "redirect_uri": self._credentials.redirect_uri,
            "code_challenge": self.challenge_for(verifier),
            "code_challenge_method": "S256",
        })
        return f"{self.AUTH_URL}?{params}"

    @property
    def pending_verifier(self) -> str | None:
        """The verifier of the URL we generated (None = never began)."""
        return self._verifier

    def exchange_code(self, code: str, verifier: str | None = None) -> TokenPair:
        """Swap the authorization code for access + refresh tokens.

        The verifier must be the SAME one that generated the URL's
        challenge — ML rejects anything else (single use, minutes).
        """
        payload = {
            "grant_type": "authorization_code",
            "client_id": self._credentials.client_id,
            "client_secret": self._credentials.client_secret,
            "code": code,
            "redirect_uri": self._credentials.redirect_uri,
        }
        effective_verifier = verifier or self._verifier
        if effective_verifier:
            payload["code_verifier"] = effective_verifier
        response = self._post_token(payload)
        tokens = self._parse(response)
        self._store.save_tokens(tokens)
        self._verifier = None  # PKCE pairs are single use
        return tokens

    def refresh(self, refresh_token: str) -> TokenPair:
        """Renew the access token using the refresh token."""
        response = self._post_token({
            "grant_type": "refresh_token",
            "client_id": self._credentials.client_id,
            "client_secret": self._credentials.client_secret,
            "refresh_token": refresh_token,
        })
        tokens = self._parse(response)
        self._store.save_tokens(tokens)
        return tokens

    # ------------------------------------------------------------ internals

    def _post_token(self, payload: dict) -> dict:
        """POST to the token endpoint and return the raw JSON."""
        with httpx.Client(transport=self._transport, timeout=30.0) as client:
            response = client.post(self.TOKEN_URL, data=payload)
            if response.status_code >= 400:
                raise PermissionError(
                    f"ML OAuth rejected the request "
                    f"(HTTP {response.status_code}): {response.text[:200]}"
                )
            return response.json()

    @staticmethod
    def _parse(raw: dict) -> TokenPair:
        """Extract the TokenPair from the raw token response."""
        return TokenPair(
            access_token=raw["access_token"],
            refresh_token=raw.get("refresh_token", ""),
            user_id=raw.get("user_id"),
            expires_in_seconds=raw.get("expires_in", 21600),
        )
