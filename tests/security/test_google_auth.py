"""Tests for Google Identity verification.

The whole JWKS flow is exercised with a REAL RSA key pair generated
in memory — the same code path as production, different keys:

1. Valid token → identity extracted (sub is the key)
2. Forged signature (wrong key) → refused
3. Wrong audience (token for another app) → refused
4. Expired token → refused
5. Wrong issuer → refused
6. Garbage/empty credential → refused
7. JWKS network down → safe error, never a crash
8. JWKS caching (one fetch, many verifications)
9. Key rotation: kid not in cache → refused, cache refresh works
"""

import time

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa

from mape.security.google_auth import (
    GoogleAuthError,
    GoogleIdentity,
    GoogleTokenVerifier,
)


def generate_rsa():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


class FakeJwksServer:
    """Serves the JWKS for the generated key — like Google's endpoint."""

    def __init__(self, private_key):
        self.private_key = private_key
        self.requests = 0
        from jwt.algorithms import RSAAlgorithm

        self.public_jwk = RSAAlgorithm.to_jwk(
            private_key.public_key(), as_dict=True
        )
        # The standard JWKS shape
        self.public_jwk = {
            **self.public_jwk,
            "alg": "RS256",
            "use": "sig",
            "kid": "test-key-1",
        }

    def json(self):
        return {"keys": [self.public_jwk]}

    def raise_for_status(self):
        return self


class FakeHttp:
    """httpx.Client stand-in backed by the fake JWKS server."""

    def __init__(self, server, fail=False):
        self._server = server
        self._fail = fail

    def get(self, url):
        self._server.requests += 1
        if self._fail:
            import httpx

            raise httpx.ConnectError("network down")
        return self._server


def make_verifier(private_key, fail=False):
    server = FakeJwksServer(private_key)
    http = FakeHttp(server, fail=fail)
    return GoogleTokenVerifier("mape-client-id", http=http), server


def make_token(private_key, **overrides):
    payload = {
        "sub": "google-user-12345",
        "email": "daniel@gmail.com",
        "name": "Daniel",
        "aud": "mape-client-id",
        "iss": "accounts.google.com",
        "exp": int(time.time()) + 3600,
    }
    payload.update(overrides)
    return jwt.encode(payload, private_key, algorithm="RS256", headers={"kid": "test-key-1"})


class TestValidCredentials:
    def test_valid_token_verifies(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key)
        identity = verifier.verify(make_token(key))
        assert identity == GoogleIdentity(
            sub="google-user-12345", email="daniel@gmail.com", name="Daniel"
        )

    def test_sub_is_the_identity(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key)
        identity = verifier.verify(make_token(key))
        assert identity.sub == "google-user-12345"

    def test_https_issuer_also_accepted(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key)
        identity = verifier.verify(
            make_token(key, iss="https://accounts.google.com")
        )
        assert identity.sub == "google-user-12345"


class TestRefusals:
    def test_forged_signature_refused(self):
        real_key = generate_rsa()
        attacker_key = generate_rsa()
        verifier, _ = make_verifier(real_key)
        with pytest.raises(GoogleAuthError):
            verifier.verify(make_token(attacker_key))

    def test_wrong_audience_refused(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key)
        with pytest.raises(GoogleAuthError):
            verifier.verify(make_token(key, aud="someone-elses-app"))

    def test_expired_token_refused(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key)
        with pytest.raises(GoogleAuthError):
            verifier.verify(make_token(key, exp=int(time.time()) - 10))

    def test_wrong_issuer_refused(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key)
        with pytest.raises(GoogleAuthError):
            verifier.verify(make_token(key, iss="evil.example.com"))

    def test_garbage_refused(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key)
        with pytest.raises(GoogleAuthError):
            verifier.verify("not.a.jwt")

    def test_empty_refused(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key)
        with pytest.raises(GoogleAuthError):
            verifier.verify("")

    def test_network_down_is_safe_error(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key, fail=True)
        with pytest.raises(GoogleAuthError) as excinfo:
            verifier.verify(make_token(key))
        assert "cannot reach" in str(excinfo.value)

    def test_error_never_leaks_the_token(self):
        key = generate_rsa()
        token = make_token(key)
        verifier, _ = make_verifier(key)
        try:
            verifier.verify(token + "tampered")
        except GoogleAuthError as error:
            assert token not in str(error)


class TestJwksCache:
    def test_one_fetch_many_verifications(self):
        key = generate_rsa()
        verifier, server = make_verifier(key)
        for _ in range(10):
            verifier.verify(make_token(key))
        assert server.requests == 1

    def test_unknown_kid_refused(self):
        key = generate_rsa()
        verifier, _ = make_verifier(key)
        token = make_token(key)
        # Sign with a kid Google never served
        token = jwt.encode(
            jwt.decode(token, options={"verify_signature": False}),
            key, algorithm="RS256", headers={"kid": "unknown-kid"},
        )
        with pytest.raises(GoogleAuthError):
            verifier.verify(token)


class TestConstruction:
    def test_empty_client_id_rejected(self):
        with pytest.raises(ValueError):
            GoogleTokenVerifier("")
