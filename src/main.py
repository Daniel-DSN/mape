"""Vercel entrypoint — the FastAPI app served as the backend framework.

Vercel's Python framework preset loads this file (a default entrypoint
location: ``src/main.py``) and routes EVERY request that isn't a static
file or a rewrite to the ASGI app below — the same paths, the same
routes, no translation.

Serverless realities, handled:

- Filesystem is READ-ONLY except /tmp → ``data_dir`` lives there
  (audit trail, receipts). The DATABASE is Supabase PostgreSQL via
  ``MAPE_DATABASE_URL`` — ephemeral /tmp never holds the books again.
- HTTPS everywhere → ``cookie_secure=True`` (Secure flag on the
  session cookie).
- Cold start runs the (idempotent) migrations — the schema heals
  itself; warm starts pay nothing.
- ``MAPE_GOOGLE_CLIENT_ID`` / ``MAPE_DATABASE_URL`` resolve through
  the 3-layer pattern inside ``create_app`` (arg > env > .env);
  Vercel env vars ARE the process environment — layer 2.
"""

import os
import sys
from pathlib import Path

# /tmp is the only writable directory on a serverless function — set
# BEFORE anything resolves data_dir() (audit, vault, token files).
os.environ.setdefault("MAPE_DATA_DIR", "/tmp/mape-data")

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mape.api import create_app  # noqa: E402

app = create_app(
    # /tmp is the only writable directory on a serverless function.
    data_dir=os.environ.get("MAPE_DATA_DIR", "/tmp/mape-data"),
    # Vercel terminates TLS for us — cookies ride HTTPS only.
    cookie_secure=True,
)

# ── The SPA, served by the same function ─────────────────────────
# In backend-framework mode Vercel routes EVERY request to this app —
# so the built frontend (frontend/dist, pulled into the bundle via
# `includeFiles`) is served right here: assets via StaticFiles, every
# other GET falls back to index.html (the SPA's router takes over).
_DIST = Path(__file__).resolve().parents[1] / "frontend" / "dist"
if _DIST.is_dir():
    from fastapi.responses import FileResponse  # noqa: E402
    from fastapi.staticfiles import StaticFiles  # noqa: E402

    if (_DIST / "assets").is_dir():
        app.mount(
            "/assets", StaticFiles(directory=_DIST / "assets"), name="assets"
        )

    # The PUBLIC front door: the Stitch-designed landing (brand,
    # formula, pipeline) lives at "/" — the panel waits at /catalog.
    # Registered BEFORE the catch-all, so "/" never falls through.
    @app.get("/", include_in_schema=False)
    def landing():
        page = _DIST / "landing.html"
        if not page.is_file():
            page = _DIST / "index.html"
        # no-store: the html references the hashed bundle — a cached
        # html boots yesterday's (possibly broken) JS.
        return FileResponse(
            page, media_type="text/html",
            headers={"Cache-Control": "no-store"},
        )

    @app.get("/{spa_path:path}", include_in_schema=False)
    def spa(spa_path: str):
        """Exact files (favicon, icons) or index.html — the SPA decides.

        The HTML shell is ALWAYS fresh (no-store): the assets it
        points to are content-hashed and immutable, but a stale shell
        means a stale bundle — the "site bugado" that only a hard
        refresh cures. Assets keep default caching.
        """
        target = _DIST / spa_path
        if spa_path and target.is_file():
            if spa_path.endswith(".html"):
                return FileResponse(
                    target, media_type="text/html",
                    headers={"Cache-Control": "no-store"},
                )
            return FileResponse(target)
        return FileResponse(
            _DIST / "index.html", media_type="text/html",
            headers={"Cache-Control": "no-store"},
        )
