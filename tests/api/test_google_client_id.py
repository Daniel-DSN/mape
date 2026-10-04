"""Where the Google OAuth client id comes from — the 3-layer resolution.

Two bugs this locks down:
1. `load_env()` never exports into `os.environ`, so reading only the
   process environment missed the `.env` everyone edits (the panel kept
   answering `Google auth: NOT configured (503 on login)` with a
   configured file on disk).
2. The resolution must live in ONE place: the panel banner and the app
   factory have to agree, or you debug a login that the banner already
   declared broken.
"""

from __future__ import annotations

import pytest

from mape.api import create_app, resolve_google_client_id

ENV_KEY = "MAPE_GOOGLE_CLIENT_ID"


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch):
    """Neither the real shell nor the real .env may leak into a layer test."""
    monkeypatch.delenv(ENV_KEY, raising=False)
    import mape.runtime.env as env_mod
    monkeypatch.setattr(env_mod, "load_env", lambda: {})


class TestResolveLayerByLayer:
    def test_explicit_argument_wins(self, monkeypatch):
        monkeypatch.setenv(ENV_KEY, "from-env")
        import mape.runtime.env as env_mod
        monkeypatch.setattr(env_mod, "load_env",
                            lambda: {ENV_KEY: "from-dotenv"})
        assert resolve_google_client_id("explicit") == "explicit"

    def test_process_environment_is_second_layer(self, monkeypatch):
        monkeypatch.setenv(ENV_KEY, "from-env")
        assert resolve_google_client_id("") == "from-env"

    def test_dotenv_is_the_third_layer(self, monkeypatch):
        import mape.runtime.env as env_mod
        monkeypatch.setattr(env_mod, "load_env",
                            lambda: {ENV_KEY: "from-dotenv"})
        assert resolve_google_client_id() == "from-dotenv"

    def test_nothing_configured_is_empty_string(self):
        assert resolve_google_client_id() == ""


class TestAppBuiltFromTheResolvedId:
    def test_create_app_uses_dotenv_layer(self, tmp_path, monkeypatch):
        import mape.runtime.env as env_mod
        monkeypatch.setattr(env_mod, "load_env",
                            lambda: {ENV_KEY: "client-from-dotenv"})

        app = create_app(data_dir=tmp_path)

        from mape.security.google_auth import GoogleTokenVerifier

        assert isinstance(app.state.mape.verifier, GoogleTokenVerifier)

    def test_create_app_stays_in_dev_mode_when_unconfigured(
        self, tmp_path,
    ):
        app = create_app(data_dir=tmp_path)

        # DEV MODE is the documented fallback: no id → dev credentials
        verifier = app.state.mape.verifier
        assert verifier is not None
        assert type(verifier).__name__ == "DevVerifier"
        identity = verifier.verify("dev:elena@mape.local:Elena:admin")
        assert identity.email == "elena@mape.local"

    def test_health_reports_the_configured_state(self, tmp_path, monkeypatch):
        from fastapi.testclient import TestClient

        import mape.runtime.env as env_mod
        monkeypatch.setattr(env_mod, "load_env",
                            lambda: {ENV_KEY: "client-from-dotenv"})
        client = TestClient(create_app(data_dir=tmp_path))
        assert client.get("/health").json()["google_auth_configured"] is True
