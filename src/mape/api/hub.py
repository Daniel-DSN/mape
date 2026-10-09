"""API Hub — every supplier API resolves through the USER, not the system.

The chain (per provider, per request):

    1. the USER's own keys (``user_apis`` row) — their identity toward
       the platform, tokens sealed in the same row
    2. admin fallback — while the hub is young, the ADMIN may still
       run on the SYSTEM keys (``MAPE_AE_APP_KEY/SECRET`` from the
       environment) with the classic file token vault
    3. nothing → ``ApiNotConfigured`` → the router answers 403 with
       "configure your AliExpress API first"

``test_keys`` is the connection probe: it signs a real request with
the given keys and CLASSIFIES the platform's answer — an invalid app
key, a wrong secret and a valid-but-unauthorized key each fail with
distinct error codes, so the probe tells the user exactly what is
wrong without ever saving a bad credential.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..gateway.aliexpress import AliexpressApiError, AliexpressClient
from ..persistence import UserApiStore
from ..runtime.env import load_env
from ..security.auth import User
from pathlib import Path


class ApiNotConfigured(RuntimeError):
    """The user has no keys for the provider (and no fallback applies)."""


@dataclass
class ApiConnection:
    """The resolved live connection — plus where it came from."""

    client: AliexpressClient
    source: str  # 'user' | 'system-fallback'


# ----------------------------------------------------------------------
# The chain
# ----------------------------------------------------------------------

def aliexpress_client_for(
    user: User, store: UserApiStore, data_dir: Path,
) -> ApiConnection:
    """One user → one live client. Their keys, or the documented fallback."""
    row = store.get(user.id, "aliexpress")
    if row is not None:
        return ApiConnection(
            client=AliexpressClient(
                row.app_key, row.app_secret,
                store=store.token_store(user.id, "aliexpress"),
                proxy=load_env().get("MAPE_AE_PROXY_URL", ""),
            ),
            source="user",
        )

    # Admin fallback: system keys while the hub is young. ONLY admins —
    # everyone else must configure their own API first.
    if user.role == "admin":
        client = _system_client(data_dir)
        if client is not None:
            return ApiConnection(client=client, source="system-fallback")

    raise ApiNotConfigured(
        "configure your AliExpress API first: PUT /v1/apis/aliexpress/keys"
    )


def _system_client(data_dir: Path) -> AliexpressClient | None:
    """The classic global client — env keys + the file token vault."""
    env = load_env()
    app_key = env.get("MAPE_AE_APP_KEY", "")
    app_secret = env.get("MAPE_AE_APP_SECRET", "")
    if not app_key or not app_secret:
        return None
    from ..gateway.aliexpress import FileAliexpressTokenStore

    return AliexpressClient(
        app_key, app_secret,
        store=FileAliexpressTokenStore(data_dir / "aliexpress_tokens.json"),
        proxy=load_env().get("MAPE_AE_PROXY_URL", ""),
    )


# ----------------------------------------------------------------------
# The probe — classify the platform's answer
# ----------------------------------------------------------------------

@dataclass
class ProbeResult:
    keys_valid: bool
    verdict: str          # human sentence for the UI
    code: str = ""        # the platform's error code, when it answered
    reachable: bool = True


def test_keys(
    app_key: str, app_secret: str, transport=None,
) -> ProbeResult:
    """Dial the platform with these keys — save nothing.

    The probe exchanges a deliberately-INVALID OAuth code: the
    ``/auth/token/create`` endpoint needs no session — only the
    signature — so the platform's answer classifies the keys exactly:

      - unknown app key        → the request dies at the FRONT door
      - wrong secret (sign)    → the signature never matches
      - valid keys, bad code   → the answer complains about the CODE
        (or returns no token) — the sign was ACCEPTED: keys are good,
        authorize and the connection lives.
    """
    # transport=None (the panel's REAL dial) must ride the egress
    # proxy — the IP whitelist judges the probe by the same rules as
    # every other call. An injected transport (tests) IS the network.
    client = AliexpressClient(
        app_key, app_secret, transport=transport,
        proxy=load_env().get("MAPE_AE_PROXY_URL", "")
        if transport is None else "",
    )
    try:
        client.create_token("mape-probe-invalid-code")
        # A real token back from a fake code shouldn't happen — but a
        # clean answer IS an answer: the keys dialed through.
        return ProbeResult(
            keys_valid=True,
            verdict="chaves válidas — API respondeu",
        )
    except PermissionError:
        # The platform REFUSED THE CODE — after accepting the sign:
        # the keys themselves are valid, the user just authorizes.
        return ProbeResult(
            keys_valid=True,
            verdict="chaves válidas — autorize para conectar",
        )
    except AliexpressApiError as exc:
        message = str(exc).lower()
        code = exc.code or ""
        # the RAW answer rides every verdict — an IP-whitelist refusal
        # and an unknown key are DIFFERENT diseases that both mention
        # "app key"; the raw code/message is the diagnosis
        if "app" in message and "key" in message:
            return ProbeResult(
                keys_valid=False, code=code,
                verdict=f"app key desconhecido/possível whitelist de IP "
                        f"(resposta crua: {exc})"[:200],
            )
        if "sign" in message or "signature" in message:
            return ProbeResult(
                keys_valid=False, code=code,
                verdict=f"app secret incorreto (resposta crua: {exc})"[:200],
            )
        if "code" in message:
            # "invalid/expired/used code" — the sign passed, only the
            # probe's fake code was rejected: VALID keys.
            return ProbeResult(
                keys_valid=True, code=code,
                verdict="chaves válidas — autorize para conectar",
            )
        return ProbeResult(
            keys_valid=False, code=code,
            verdict=f"plataforma recusou: {exc}"[:200],
        )
    except Exception as exc:  # network down, DNS, TLS...
        return ProbeResult(
            keys_valid=False, reachable=False,
            verdict=f"plataforma inalcançável: {type(exc).__name__}",
        )
