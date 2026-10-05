"""Vercel serverless entry — the whole Mape API as one ASGI function.

Vercel's Python runtime speaks ASGI (FastAPI natively). The rewrites
in ``vercel.json`` route ``/v1/*`` and ``/health`` here; every other
path serves the built SPA (frontend/dist).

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

# The repo uses a src/ layout: make `mape` importable from the function.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from mape.api import create_app  # noqa: E402

app = create_app(
    # /tmp is the only writable directory on a serverless function.
    data_dir=os.environ.get("MAPE_DATA_DIR", "/tmp/mape-data"),
    # Vercel terminates TLS for us — cookies ride HTTPS only.
    cookie_secure=True,
)
