"""AliExpress auth via the user's own Chrome session (semi-automatic).

Mechanism mimics what a human does: the browser already holds the
AliExpress BUYER session (logged in with Google, email, or password),
so when the Open Platform authorize page opens it recognizes the
account and the user only clicks "Sign in And Authorize" — the page
returns ?code=... on the redirect URI, and we exchange it for tokens.

First run: use --setup to log in inside the persistent profile.
Later runs: launches the same profile and goes straight to the
authorize page (the cached session skips manual login).
"""

from __future__ import annotations

import time
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from ...gateway.aliexpress import AliexpressClient, FileAliexpressTokenStore
from ..env import aliexpress_client, data_dir, load_env

AUTHORIZE_URL = "https://api-sg.aliexpress.com/oauth/authorize"


def _instructions() -> str:
    return """
AliExpress — primeiro acesso (passo a passo):

1. Conta de comprador (quem vai comprar/dropshipar):
   - Crie em https://www.aliexpress.com (pode usar "Continue with Google")

2. Conta de API (Open Platform):
   - Acesse https://open.aliexpress.com e entre com a MESMA conta
   - My Applications → Create App → preencha nome/descrição
   - Copie App Key e App Secret para o .env:
       MAPE_AE_APP_KEY=...
       MAPE_AE_APP_SECRET=...
       MAPE_AE_REDIRECT_URI=http://localhost:8888/callback
     (o redirect URI precisa ser o mesmo configurado no app)

3. Perfil de browser autenticado (uma vez só):
       python -m mape auth-aliexpress --browser --setup
   - Faça login no AliExpress dentro da janela que abrir
     (pode ser com a conta Google) e FAÇA UMA COMPRA-teste ou
     navegue na página inicial — só para o cookie de sessão fixar
   - Feche a janela; rode de novo sem --setup para autorizar a API

4. Autorizar a API:
       python -m mape auth-aliexpress --browser
"""


def _profile_dir() -> Path:
    return data_dir() / "browser-profile"


def _authorize_url(env: dict[str, str], setup: bool) -> str:
    redirect = env.get("MAPE_AE_REDIRECT_URI", "http://localhost:8888/callback")
    params = {
        "response_type": "code",
        # Without force_auth the page reuses the cached buyer session —
        # that is the whole point of this flow.
        "redirect_uri": redirect,
        "client_id": env.get("MAPE_AE_APP_KEY", ""),
    }
    if setup:
        # Setup opens the buyer home page instead: we want the user to
        # build the session, not to authorize yet.
        return "https://www.aliexpress.com/"
    return f"{AUTHORIZE_URL}?{urlencode(params)}"


def cmd_auth_aliexpress_browser(args) -> int:
    env = load_env()
    if not env.get("MAPE_AE_APP_KEY") or not env.get("MAPE_AE_APP_SECRET"):
        print(_instructions())
        print("ERROR: defina MAPE_AE_APP_KEY e MAPE_AE_APP_SECRET no .env "
              "primeiro.")
        return 1

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Instale o driver do browser:\n"
              "  uv pip install playwright && playwright install chrome\n"
              + _instructions())
        return 1

    setup = bool(getattr(args, "setup", False))
    use_system = bool(getattr(args, "system_profile", False))
    if use_system:
        # Reuse the user's REAL Chrome profile: the Google login and
        # any AliExpress session there are injected as-is. Chrome must
        # be CLOSED — it locks the profile while running.
        import os

        profile = Path(os.path.expanduser("~/.config/google-chrome"))
        if not profile.exists():
            print("Perfil do Chrome do sistema não encontrado em", profile)
            return 1
    else:
        profile = _profile_dir()
        profile.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            str(profile),
            channel="chrome",
            headless=False,
            args=["--no-default-browser-check"],
        )
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            captured = {}

            def _maybe_capture(req):
                url = req.url
                if "code=" in url and captured.get("code") is None:
                    qs = parse_qs(urlparse(url).query)
                    if "code" in qs:
                        captured["code"] = qs["code"][0]

            ctx.on("request", _maybe_capture)
            page.goto(_authorize_url(env, setup),
                      wait_until="domcontentloaded", timeout=60_000)

            if setup:
                print("Faça login no AliExpress nesta janela do Chrome")
                print("(pode usar a conta Google) e feche a janela quando")
                print("terminar. O perfil fica salvo em:", profile)
                # Wait until the window is closed by the user.
                deadline = time.time() + 3600
                while ctx.pages and time.time() < deadline:
                    try:
                        time.sleep(1)
                    except KeyboardInterrupt:
                        break
                return 0

            print("Na janela do Chrome: entre/autorize quando pedir.")
            print("Aguardando o redirecionamento com ?code=... (5 min máx.)")
            deadline = time.time() + 300
            while captured.get("code") is None and time.time() < deadline:
                if not ctx.pages:
                    print("Janela fechada antes da autorização.")
                    return 1
                time.sleep(0.5)

            code = captured.get("code")
            if not code:
                print("Timeout esperando o código de autorização.")
                print(_instructions())
                return 1
        finally:
            ctx.close()

    client = aliexpress_client(require_tokens=False)
    if client is None:
        return 1
    try:
        token = client.create_token(code)
    except PermissionError as exc:
        print(f"ERROR: {exc}")
        return 1
    print(f"\n   Connected! Account: {token.account_id} | "
          f"seller: {token.seller_id or '—'}")
    print(f"   Access expires in {token.expires_in_seconds}s "
          "(auto-refreshed on every call)")
    return 0
