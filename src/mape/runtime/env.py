"""The runtime's shared environment — one home for local state."""

from __future__ import annotations

from pathlib import Path

# The project root finds itself: runtime/env.py → mape → src → project.
def project_root() -> Path:
    return Path(__file__).resolve().parent.parent.parent.parent


def load_env() -> dict[str, str]:
    """Parse the .env file: KEY=VALUE per line, '#'-comments allowed.

    Minimal-zero-dependency loader: no python-dotenv, no surprises.
    """
    env_path = project_root() / ".env"
    out: dict[str, str] = {}
    if not env_path.exists():
        return out
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        out[key.strip()] = value.strip().strip('"').strip("'")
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
