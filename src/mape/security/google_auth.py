"""Google Identity verification — "Sign in with Google" on the backend.

The client (web panel, future) runs Google Identity Services, gets a
credential (an ID token — a JWT), and POSTs it here. We verify:

1. RS256 signature against Google's JWKS (public keys, cached)
2. aud == OUR OAuth client id (the token was issued for Mape)
3. iss == accounts.google.com
4. exp — not expired (PyJWT checks this)

The STABLE identity is `sub` (never changes); the email is display
only (Google may change it, and users may have multiple emails).

In tests, the JWKS is served from a fake (RSA keys generated in
memory) — sandbox-first: the same code path, different keys.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import httpx
import jwt

JWKS_URL = "https://www.googleapis.com/oauth2/v3/certs"
VALID_ISSUERS = ("accounts.google.com", "https://accounts.google.com")
JWKS_CACHE_SECONDS = 3600  # Google rotates keys; one hour is safe


@dataclass(frozen=True)
class GoogleIdentity:
    """The verified Google user."""

    sub: str
    """Google's unique, stable user id — THE identity."""

    email: str
    """Display email — never trusted as the unique key."""

    name: str = ""


class GoogleAuthError(Exception):
    """The credential is invalid — the login is refused.

    The message is safe to show: it never contains the token.
    """


class GoogleTokenVerifier:
    """Verifies Google ID tokens against the live JWKS."""

    def __init__(
        self,
        client_id: str,
        http: httpx.Client | None = None,
        jwks_url: str = JWKS_URL,
    ) -> None:
        if not client_id:
            raise ValueError("MAPE_GOOGLE_CLIENT_ID is required for Google auth")
        self._client_id = client_id
        self._http = http
        self._jwks_url = jwks_url
        self._jwks: dict | None = None
        self._jwks_fetched_at: float = 0.0

    def verify(self, credential: str) -> GoogleIdentity:
        """Verify one ID token → the identity, or GoogleAuthError.

        Never raises anything else: every failure mode (network down,
        garbage token, expired, wrong audience, forged signature)
        becomes a GoogleAuthError with a safe message.
        """
        if not credential or not isinstance(credential, str):
            raise GoogleAuthError("credential is missing")

        try:
            header = jwt.get_unverified_header(credential)
            token = jwt.decode(
                credential,
                key=self._jwks_key(header.get("kid")),
                algorithms=["RS256"],
                audience=self._client_id,
                options={"verify_iss": False},  # issuer checked below (two valid forms)
            )
        except jwt.PyJWTError as exc:
            raise GoogleAuthError(f"invalid credential: {exc.__class__.__name__}") from exc

        issuer = token.get("iss", "")
        if issuer not in VALID_ISSUERS:
            raise GoogleAuthError("credential was not issued by Google")

        sub = token.get("sub")
        if not sub:
            raise GoogleAuthError("credential carries no subject")

        return GoogleIdentity(
            sub=sub,
            email=token.get("email", ""),
            name=token.get("name", ""),
        )

    # ------------------------------------------------------------------
    # JWKS handling
    # ------------------------------------------------------------------

    def _jwks_key(self, kid: str):
        """The RSA public key for a key id, from the cached JWKS."""
        jwks = self._load_jwks()
        for key_data in jwks.get("keys", []):
            if key_data.get("kid") == kid:
                from jwt.algorithms import RSAAlgorithm

                return RSAAlgorithm.from_jwk(key_data)
        raise GoogleAuthError("credential was signed with an unknown key")

    def _load_jwks(self) -> dict:
        """Fetch (and cache) Google's public keys."""
        if (
            self._jwks is not None
            and time.time() - self._jwks_fetched_at < JWKS_CACHE_SECONDS
        ):
            return self._jwks

        owned_http = self._http is None
        client = self._http or httpx.Client(timeout=10)
        try:
            response = client.get(self._jwks_url)
            response.raise_for_status()
            self._jwks = response.json()
            self._jwks_fetched_at = time.time()
        except httpx.HTTPError as exc:
            raise GoogleAuthError(
                "cannot reach Google's public keys — try again"
            ) from exc
        finally:
            if owned_http:
                client.close()
        return self._jwks
