"""The Mape API — one factory, all routers, all walls.

create_app() wires:
1. The AppState (engine, identity, suppliers, PDV)
2. The rate-limit middleware (the first wall)
3. Every router under /v1
4. TLS is terminated by uvicorn (--ssl-keyfile/--ssl-certfile) or a
   reverse proxy; the app sets HSTS when it sees HTTPS.

Local: `python -m mape panel` → http://127.0.0.1:8000
"""

from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Request

from ..security.google_auth import GoogleTokenVerifier
from .rate_limit import RateLimiter, rate_limit_middleware
from ..security.sanitize import InjectionDetected, InputSanitizer
from .routers import (
    ae_catalog, ae_search, apis, auth, catalog, market,
    orders_reports, pdv, users, webhook,
)
from .state import AppState


def resolve_google_client_id(google_client_id: str = "") -> str:
    """Where the Google OAuth client id comes from — one place, 3 layers.

    1. the explicit argument (tests and embedders pass it directly)
    2. the process environment (systemd / shell export)
    3. the project ``.env`` — ``runtime.env.load_env()`` only RETURNS a
       dict, it never exports into ``os.environ``, so reading only the
       environment silently misses the file everyone actually edits.

    Empty string means "not configured" → the app falls back to DEV
    MODE (DevVerifier), which is exactly the old behaviour.
    """
    if google_client_id:
        return google_client_id
    value = os.environ.get("MAPE_GOOGLE_CLIENT_ID", "")
    if value:
        return value
    from ..runtime.env import load_env  # local: runtime imports this app

    return load_env().get("MAPE_GOOGLE_CLIENT_ID", "")


def resolve_aliexpress_webhook_verifier(
    aliexpress_app_key: str = "", aliexpress_app_secret: str = ""
):
    """The AE Message Push verifier — same 3 layers as the Google id.

    1. the explicit argument (tests pass their own pair)
    2. the process environment (MAPE_AE_APP_KEY / MAPE_AE_APP_SECRET)
    3. the project ``.env``

    Returns None when the pair is incomplete → the endpoint answers
    503 instead of silently accepting unsigned pushes.
    """
    key = aliexpress_app_key or os.environ.get("MAPE_AE_APP_KEY", "")
    secret = aliexpress_app_secret or os.environ.get("MAPE_AE_APP_SECRET", "")
    if not key or not secret:
        from ..runtime.env import load_env

        env = load_env()
        key = key or env.get("MAPE_AE_APP_KEY", "")
        secret = secret or env.get("MAPE_AE_APP_SECRET", "")
    if not key or not secret:
        return None
    from ..gateway.aliexpress import AliexpressWebhookVerifier

    return AliexpressWebhookVerifier(key, secret)


def create_app(
    data_dir: Path | str = "data",
    google_client_id: str = "",
    cookie_secure: bool = False,
    rate_limit_general: int | None = None,
    rate_limit_auth: int | None = None,
    aliexpress_app_key: str = "",
    aliexpress_app_secret: str = "",
) -> FastAPI:
    """Build the complete API. One call, everything wired.

    rate_limit_general/auth=None → defaults (120/10 per minute)."""

    google_client_id = resolve_google_client_id(google_client_id)
    verifier = (
        GoogleTokenVerifier(google_client_id)
        if google_client_id
        else None
    )
    state = AppState(
        data_dir=Path(data_dir),
        verifier=verifier,
        cookie_secure=cookie_secure,
        ae_webhook=resolve_aliexpress_webhook_verifier(
            aliexpress_app_key, aliexpress_app_secret
        ),
    )

    app = FastAPI(
        title="Mape API",
        version="1.0.0",
        description=(
            "The atravessador system: honest margins, checkpointed "
            "lifecycle, double-entry books. Google-only auth, 12h "
            "revocable sessions, tenant-isolated data."
        ),
    )
    # CORS: localhost for dev + MAPE_CORS_ORIGINS for custom domains
    # (comma-separated). Same-origin production (Vercel rewrites)
    # never triggers CORS — this is belt AND suspenders.
    from fastapi.middleware.cors import CORSMiddleware

    extra_origins = [
        origin.strip()
        for origin in os.environ.get("MAPE_CORS_ORIGINS", "").split(",")
        if origin.strip()
    ]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            *extra_origins,
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # DEV MODE: when google_client_id is empty or "dev-mode",
    # use a simple credential format instead of Google JWT.
    # Format: "dev:<email>:<name>:<role>"
    if not google_client_id or google_client_id == "dev-mode":
        class DevVerifier:
            """Dev-mode: accepts 'dev:email:name:role' credentials."""
            def verify(self, credential: str):
                if credential.startswith("dev:"):
                    parts = credential.split(":", 3)
                    if len(parts) >= 2:
                        from ..security.google_auth import GoogleIdentity
                        email = parts[1] if len(parts) > 1 else "dev@mape.local"
                        name = parts[2] if len(parts) > 2 else "Developer"
                        return GoogleIdentity(sub=f"dev-{email}", email=email, name=name)
                raise Exception("Invalid dev credential")
        state.verifier = DevVerifier()

    app.state.mape = state
    app.state.mape_rate_limiter = RateLimiter(
        general_rate=rate_limit_general or 120,
        auth_rate=rate_limit_auth or 10,
    )

    # The rate limit + security headers wrap every request
    @app.middleware("http")
    async def _sanitize_and_rate_limit(request: Request, call_next):
        # Gate −1: the API's own map is nobody's map. /docs, /redoc and
        # /openapi.json expose every endpoint's shape — a gift to
        # whoever is probing. Behind an ADMIN session, invisible to
        # the rest of the world (401, same as any /v1 route).
        if request.url.path in ("/docs", "/redoc", "/openapi.json"):
            if not _docs_authorized(request):
                from fastapi.responses import JSONResponse

                return JSONResponse(
                    status_code=401,
                    content={"detail": "docs are for the logged-in admin"},
                )

        # Gate 0: tudo seu (o atacante nunca intimida nosso código)
        try:
            await _normalize_json_body(request)
        except InjectionDetected as injection:
            from fastapi.responses import JSONResponse

            return JSONResponse(
                status_code=422,
                content={
                    "detail": "invalid input — rejected",
                    "field": injection.field,
                },
            )
        except Exception:
            # Binário, multipart, form-urlencoded: OK por agora
            pass
        return await rate_limit_middleware(request, call_next)

    def _docs_authorized(request: Request) -> bool:
        """An active ADMIN session — or the test suite (its OpenAPI
        contract tests walk the schema headlessly)."""
        if os.environ.get("MAPE_TEST_MODE"):
            return True
        raw = request.cookies.get("mape_session", "")
        session = state.sessions.resolve(raw)
        if session is None:
            return False
        user = state.users.get_by_id(session.tenant_id, session.user_id)
        return user is not None and user.role == "admin"

    async def _normalize_json_body(request: Request) -> None:
        """Cucas devem passar pela normalização antes dos manipuladores."""
        if request.method not in ("POST", "PUT", "PATCH"):
            return
        content_type = request.headers.get("content-type", "")
        if "application/json" not in content_type:
            return
        import json
        raw = await request.body()
        if not raw.strip():
            return
        try:
            payload = json.loads(raw)
        except ValueError:
            return  # JSON inválido: o handler dirá
        if not isinstance(payload, dict):
            return  # neste projeto só objetos chegam

        sanitizer = InputSanitizer()
        request.state.sanitized_body = sanitizer.sanitize_dict(payload)

    app.include_router(auth.router)
    app.include_router(users.router)
    app.include_router(catalog.router)
    app.include_router(orders_reports.router)
    app.include_router(pdv.router)
    app.include_router(webhook.router)
    app.include_router(market.router)
    app.include_router(apis.router)
    app.include_router(ae_search.router)
    app.include_router(ae_catalog.router)

    @app.get("/health", tags=["system"])
    def health():
        """Liveness — no session required (the balancer's check)."""
        return {
            "status": "ok",
            "google_auth_configured": state.verifier is not None,
            "supplier_catalog": state.has_supplier,
        }

    # Same probe under /v1: on Vercel the API is a catch-all function
    # serving ONLY /v1/* (no rewrites), so the check lives inside.
    app.router.add_api_route("/v1/health", health, methods=["GET"], tags=["system"])

    return app
