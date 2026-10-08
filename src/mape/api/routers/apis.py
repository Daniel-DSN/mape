"""APIs router — the per-user API hub (AliExpress first).

Every user manages THEIR OWN supplier API connection:

    PUT    /v1/apis/aliexpress/keys      save keys (probe first)
    POST   /v1/apis/aliexpress/test      probe WITHOUT saving
    POST   /v1/apis/aliexpress/check     LIVE detection (real dial)
    GET    /v1/apis/aliexpress/status    stored health (no dialing)
    GET    /v1/apis                      the hub dashboard (health list)
    GET    /v1/apis/aliexpress/authorize-url   start OAuth (user's keys)
    GET    /v1/apis/aliexpress/callback OAuth code → tokens → /system
    DELETE /v1/apis/aliexpress           disconnect (keys + tokens)

SECURITY: keys are sealed (Fernet) at rest; the API NEVER returns the
secret again — only fingerprints (first/last 4 chars). The OAuth
callback carries the browser session cookie (same-origin navigation),
so the exchanged tokens land in the row of the user who authorized.

The REDIRECT URI the platform must have registered:
    {base}/v1/apis/aliexpress/callback
"""

from __future__ import annotations

import os
from urllib.parse import quote, urlencode

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field

from ...gateway.aliexpress import AliexpressApiError, AliexpressClient

from ...security.auth import User
from ..deps import get_current_user, get_state
from ..hub import ApiNotConfigured, ProbeResult, aliexpress_client_for, test_keys
from ..state import AppState

router = APIRouter(prefix="/v1/apis", tags=["apis"])


class KeysBody(BaseModel):
    app_key: str = Field(min_length=4, max_length=64)
    app_secret: str = Field(min_length=8, max_length=256)


PROVIDER = "aliexpress"


def _fingerprint(secret: str) -> str:
    if len(secret) <= 6:
        return "***"
    return f"{secret[:3]}***{secret[-3:]}"


def _redirect_uri(request: Request) -> str:
    """Where the platform sends the OAuth code back.

    MAPE_AE_REDIRECT_URI (env) wins — register THAT exact URI in the
    app console. Otherwise we derive it from the request host, so
    localhost dev and the deployed domain both work with zero config.
    """
    env_uri = os.environ.get("MAPE_AE_REDIRECT_URI", "").strip()
    if env_uri:
        return env_uri
    base = str(request.base_url).rstrip("/")
    return f"{base}{router.prefix}/{PROVIDER}/callback"


# ----------------------------------------------------------------------
# Health
# ----------------------------------------------------------------------

def _status_dict(user: User, state: AppState) -> dict:
    """Stored health — fast, no dialing. `check` does the live probe."""
    row = state.user_apis.get(user.id, PROVIDER)
    configured = row is not None
    source = "user" if configured else ""
    authorized = bool(row and row.authorized)
    token = row.token if row else None
    return {
        "provider": PROVIDER,
        "configured": configured,
        "source": source,
        "authorized": authorized,
        "status": row.status if row else "disconnected",
        "app_key": row.app_key if row else "",
        "app_secret_hint": _fingerprint(row.app_secret) if row else "",
        "account_id": token.account_id if token else "",
        "seller_id": token.seller_id if token else "",
        "access_expires_in_seconds": token.expires_in_seconds if token else 0,
        "refresh_expires_in_seconds": token.refresh_expires_in_seconds if token else 0,
        "last_error": row.last_error if row else "",
        "last_check_at": row.last_check_at if row else "",
    }


@router.get("")
@router.get("/")
def hub_health(
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
) -> list[dict]:
    """The account's API connections — one entry per provider."""
    return [_status_dict(user, state)]


@router.get(f"/{PROVIDER}/status")
def aliexpress_status(
    request: Request,
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
) -> dict:
    """The stored health of THIS user's AliExpress connection.

    ``push_url`` rides along when keys exist: the Message Push
    endpoint THIS user must register in the AppConsole (one push
    endpoint per AppKey — the app_key in the path is what routes the
    signature to this user's secret).
    """
    status = _status_dict(user, state)
    if status["configured"]:
        base = str(request.base_url).rstrip("/")
        status["push_url"] = (
            f"{base}/v1/webhook/aliexpress/{status['app_key']}"
        )
    return status


@router.post(f"/{PROVIDER}/check")
def aliexpress_check(
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
) -> dict:
    """LIVE detection: dial the platform with the resolved client."""
    try:
        connection = aliexpress_client_for(
            user, state.user_apis, state.data_dir,
        )
    except ApiNotConfigured:
        raise HTTPException(
            status_code=403,
            detail="configure sua API AliExpress primeiro: "
                   "PUT /v1/apis/aliexpress/keys",
        )
    try:
        connection.client.search_products("test", page_size=1)
        state.user_apis.update_status(user.id, PROVIDER, "connected")
        return {**_status_dict(user, state), "live": True, "verdict": "conectado"}
    except AliexpressApiError as exc:
        verdict = str(exc)
        state.user_apis.update_status(
            user.id, PROVIDER, "failed" if "sign" in verdict.lower() else "keys_saved",
            verdict,
        )
        return {
            **_status_dict(user, state),
            "live": False,
            "verdict": verdict[:300],
        }
    except (RuntimeError, PermissionError) as exc:
        # no token / dead refresh — keys fine, needs authorize
        state.user_apis.update_status(user.id, PROVIDER, "keys_saved", str(exc))
        return {
            **_status_dict(user, state),
            "live": False,
            "verdict": f"chaves ok — autorize a conexão ({exc})"[:300],
        }


# ----------------------------------------------------------------------
# Keys
# ----------------------------------------------------------------------

def _probe_or_409(body: KeysBody, state: AppState) -> ProbeResult:
    probe = test_keys(body.app_key, body.app_secret)
    if not probe.keys_valid:
        raise HTTPException(status_code=409, detail=probe.verdict)
    return probe


@router.put(f"/{PROVIDER}/keys")
def save_keys(
    body: KeysBody,
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
) -> dict:
    """Save the user's keys — probe first, refuse invalid, never echo."""
    probe = _probe_or_409(body, state)
    state.user_apis.save_keys(
        user.id, user.tenant_id, PROVIDER,
        body.app_key, body.app_secret,
    )
    return {
        **_status_dict(user, state),
        "keys_valid": True,
        "verdict": probe.verdict,
    }


@router.post(f"/{PROVIDER}/test")
def test_connection(
    body: KeysBody | None = None,
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
) -> dict:
    """Probe keys WITHOUT saving — empty body probes the saved keys."""
    if body is None or not body.app_key or not body.app_secret:
        row = state.user_apis.get(user.id, PROVIDER)
        if row is None:
            raise HTTPException(status_code=404, detail="nenhuma chave salva")
        body = KeysBody(app_key=row.app_key, app_secret=row.app_secret)
    probe = test_keys(body.app_key, body.app_secret)
    return {
        "keys_valid": probe.keys_valid,
        "verdict": probe.verdict,
        "code": probe.code,
        "reachable": probe.reachable,
    }


# ----------------------------------------------------------------------
# OAuth — authorize + callback
# ----------------------------------------------------------------------

@router.get(f"/{PROVIDER}/authorize-url")
def authorize_url(
    request: Request,
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
) -> dict:
    """The OAuth URL for THIS user's keys — open, log in, grant."""
    row = state.user_apis.get(user.id, PROVIDER)
    if row is None:
        raise HTTPException(
            status_code=404,
            detail="salve suas chaves primeiro (PUT /v1/apis/aliexpress/keys)",
        )
    redirect = _redirect_uri(request)
    # NO force_auth: the doc's token maintenance says "users do not
    # need to reauthorize before the token expires" — forcing the
    # login page every time would fight the browser's AE session and
    # turn every re-auth into a manual login.
    url = (
        "https://api-sg.aliexpress.com/oauth/authorize?"
        "response_type=code&"
        + urlencode({
            "client_id": row.app_key,
            "redirect_uri": redirect,
        })
    )
    return {"url": url, "redirect_uri": redirect}


@router.get(f"/{PROVIDER}/callback")
def oauth_callback(
    request: Request,
    code: str = "",
    state_apps: AppState = Depends(get_state),
    user: User = Depends(get_current_user),
):
    """The platform redirects here with ?code= — exchange and store.

    Tokens land in the authorizing user's row (sealed); the browser
    lands back on /system with the outcome in the query string.
    """
    back = str(request.base_url).rstrip("/") + "/apis"
    if not code:
        return RedirectResponse(f"{back}?aliexpress=failed&reason=no-code")
    row = state_apps.user_apis.get(user.id, PROVIDER)
    if row is None:
        return RedirectResponse(f"{back}?aliexpress=failed&reason=no-keys")
    client = AliexpressClient(
        row.app_key, row.app_secret,
        store=state_apps.user_apis.token_store(user.id, PROVIDER),
    )
    try:
        token = client.create_token(code)
    except (AliexpressApiError, PermissionError) as exc:
        return RedirectResponse(
            f"{back}?aliexpress=failed&reason="
            f"{urlencode({'detail': str(exc)[:200]})}"
        )
    return RedirectResponse(
        f"{back}?aliexpress=connected&seller={quote(token.seller_id or '')}"
    )


@router.delete(f"/{PROVIDER}")
def disconnect(
    user: User = Depends(get_current_user),
    state: AppState = Depends(get_state),
) -> dict:
    """Wipe the user's connection — keys AND tokens, gone."""
    removed = state.user_apis.delete(user.id, PROVIDER)
    return {"disconnected": removed}
