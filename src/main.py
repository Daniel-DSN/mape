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

# `mape` lives right next to this file (src/). When Vercel imports
# this module the path is usually already there; this covers every
# other loader.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from mape.api import create_app  # noqa: E402

app = create_app(
    # /tmp is the only writable directory on a serverless function.
    data_dir=os.environ.get("MAPE_DATA_DIR", "/tmp/mape-data"),
    # Vercel terminates TLS for us — cookies ride HTTPS only.
    cookie_secure=True,
)
