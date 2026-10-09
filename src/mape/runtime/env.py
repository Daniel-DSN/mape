"""The runtime's shared environment — one home for local state."""

from __future__ import annotations

import os
from pathlib import Path

# The project root finds itself: runtime/env.py → mape → src → project.
def project_root() -> Path:
    return Path(__file__).resolve().parent.parent.parent.parent


def load_env() -> dict[str, str]:
    """The project environment — .env file + the OPERATING SYSTEM.

    Same 3-layer doctrine as ``resolve_database_dsn``: the .env file
    is the base, and the process environment WINS (twelve-factor).
    Without the OS layer every variable set in the Vercel console
    (Settings → Environment Variables) was silently dead — the file
    does not exist in serverless, only ambient vars do.

    Only ``MAPE_*`` keys merge from the OS — PATH and friends stay
    out of the project env.
    """
    env_path = project_root() / ".env"
    out: dict[str, str] = {}
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            out[key.strip()] = value.strip().strip('"').strip("'")
    for key, value in os.environ.items():
        if key.startswith("MAPE_") and value:
            out[key] = value
    return out


def data_dir() -> Path:
    """The local state directory — creates it if missing.

    MAPE_DATA_DIR wins (serverless: /tmp, the only writable place);
    otherwise the project's data/ (local dev and CLI). Careful:
    ``Path("")`` is truthy — test the STRING, not the Path.
    """
    import os

    override = os.environ.get("MAPE_DATA_DIR", "").strip()
    path = Path(override) if override else project_root() / "data"
    path.mkdir(parents=True, exist_ok=True)
    return path


def wire_vault():
    """The ML token vault: tokens in data/tokens.json, chmod 0600."""
    from ..security.vault import Vault

    return Vault(data_dir() / "tokens.json")


def aliexpress_client(require_tokens: bool = True):
    """The AliExpress GOP client from .env + the file vault."""
    from ..gateway.aliexpress import AliexpressClient, FileAliexpressTokenStore

    env = load_env()
    app_key = env.get("MAPE_AE_APP_KEY", "")
    app_secret = env.get("MAPE_AE_APP_SECRET", "")
    if not app_key or not app_secret:
        print("ERROR: set MAPE_AE_APP_KEY and MAPE_AE_APP_SECRET in .env")
        print("       (create a free app at https://open.aliexpress.com)")
        return None
    store = FileAliexpressTokenStore(data_dir() / "aliexpress_tokens.json")
    client = AliexpressClient(
        app_key, app_secret, store=store,
        proxy=env.get("MAPE_AE_PROXY_URL", ""),
    )
    if require_tokens and store.load() is None:
        print("Not connected to AliExpress. Run: python -m mape auth-aliexpress")
        return None
    return client
