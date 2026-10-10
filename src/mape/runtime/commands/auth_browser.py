"""AliExpress auth via the user's own Chrome session (semi-automatic).

Mechanism mimics what a human does: the browser already holds the
AliExpress BUYER session (logged in with Google, email, or password),
so when the Open Platform authorize page opens it recognizes the
account and the user only clicks "Sign in And Authorize" — the page
returns ?code=... on the redirect URI, and we exchange it for tokens.

The capture is VALIDATED: the OAuth code only counts when it rides the
REGISTERED redirect URL and matches the platform's ``3_<appkey>_``
pattern — login pages carry decoy ``code=ym_user_...`` params that
once fooled an eager listener.

What the session seeding buys: ``--browser`` copies the live session
files from the system Chrome into the automation profile — the user's
real AE/Google sessions ride along, their Chrome can stay OPEN (the
profile is copied, never locked).
"""

from __future__ import annotations

import time
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

from ...gateway.aliexpress import AliexpressClient, FileAliexpressTokenStore
from ..env import aliexpress_client, data_dir, load_env

AUTHORIZE_URL = "https://api-sg.aliexpress.com/oauth/authorize"

#: Session-carrying files from the system Chrome (Default profile).
#: Cookies = the sessions themselves; the rest make them decryptable
#: and stable. Copied, never locked — the user's Chrome stays open.
_SESSION_FILES = (
    "Cookies", "Cookies-journal",
    "Local Storage", "Session Storage", "Sessions",
    "Preferences", "Secure Preferences",
    "Login Data", "Login Data For Account", "Web Data",
)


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
       MAPE_AE_REDIRECT_URI=https://seu-painel/v1/apis/aliexpress/callback
     (o redirect URI precisa ser o mesmo configurado no app)

3. Perfil de browser autenticado (uma vez só):
       python -m mape auth-aliexpress --browser --setup
   - Faça login no AliExpress dentro da janela que abrir
     (pode ser com a conta Google) e feche a janela quando terminar

4. Autorizar a API:
       python -m mape auth-aliexpress --browser
"""


def _profile_dir() -> Path:
    return data_dir() / "browser-profile"


def _system_chrome_dir() -> Path:
    import os

    return Path(os.path.expanduser("~/.config/google-chrome"))


def seed_profile_from_system_chrome(profile: Path) -> int:
    """Copy the live session files into the automation profile.

    Returns how many items were copied. The user's Chrome can stay
    OPEN — we copy, we never lock the original profile.

    The Cookies file is SQLite LIVE: a plain cp tears it (the
    unflushed journal gets discarded on the copy — 19 of 65 cookies
    arrived, the session died at the login wall). The SQLite backup
    API reads main+journal COHERENTLY instead.
    """
    source = _system_chrome_dir() / "Default"
    if not source.exists():
        return 0
    copied = 0
    (profile / "Default").mkdir(parents=True, exist_ok=True)
    for name in _SESSION_FILES:
        src = source / name
        if not src.exists():
            continue
        try:
            if name == "Cookies":
                import sqlite3

                dst = profile / "Default" / "Cookies"
                if dst.exists():
                    dst.unlink()
                src_conn = sqlite3.connect(f"file:{src}?immutable=0", uri=True)
                dst_conn = sqlite3.connect(str(dst))
                with dst_conn:
                    src_conn.backup(dst_conn)
                src_conn.close()
                dst_conn.close()
                # the journal is transient state, not portable truth
                stale_journal = profile / "Default" / "Cookies-journal"
                if stale_journal.exists():
                    stale_journal.unlink()
                copied += 1
            elif src.is_dir():
                import shutil

                dst = profile / "Default" / name
                if dst.exists():
                    shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(src, dst)
                copied += 1
            else:
                import shutil

                shutil.copy2(src, profile / "Default" / name)
                copied += 1
        except OSError:
            continue  # locked/half-written: skip, never crash the auth
    return copied


def valid_oauth_code(url: str, redirect_uri: str, app_key: str) -> str | None:
    """The OAuth code, only when the URL is the REAL redirect.

    Two walls, both learned live (2026-10-09):
    - the code must ride the REGISTERED redirect's path (login pages
      carry decoy ``code=ym_user_...`` params on OTHER paths);
    - the platform's code matches ``3_<appkey>_<hash>``.
    """
    if "code=" not in url:
        return None
    try:
        parsed = urlparse(url)
        redirect_path = urlparse(redirect_uri).path if redirect_uri else ""
        if redirect_path and parsed.path != redirect_path:
            return None
        qs = parse_qs(parsed.query, keep_blank_values=True)
        code = (qs.get("code") or [""])[0]
        if code.startswith(f"3_{app_key}_"):
            return code
    except ValueError:
        return None
    return None


def _authorize_url(env: dict[str, str], setup: bool) -> str:
    redirect = env.get("MAPE_AE_REDIRECT_URI", "http://localhost:8888/callback")
    if setup:
        # Setup opens the buyer home page instead: we want the user to
        # build the session, not to authorize yet.
        return "https://www.aliexpress.com/"
    params = {
        "response_type": "code",
        # No force_auth: the doc's token maintenance says users do not
        # reauthorize before expiry — forcing the login page fights the
        # browser's AE session reuse (the whole point of this flow).
        "redirect_uri": redirect,
        "client_id": env.get("MAPE_AE_APP_KEY", ""),
    }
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
        profile = _system_chrome_dir()
        if not profile.exists():
            print("Perfil do Chrome do sistema não encontrado em", profile)
            return 1
    else:
        profile = _profile_dir()
        profile.mkdir(parents=True, exist_ok=True)
        if not setup:
            seeded = seed_profile_from_system_chrome(profile)
            if seeded:
                print(f"Sessões do Chrome copiadas para o perfil "
                      f"({seeded} itens) — seu Chrome pode continuar aberto.")

    redirect = env.get("MAPE_AE_REDIRECT_URI", "")
    app_key = env.get("MAPE_AE_APP_KEY", "")

    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            str(profile),
            channel="chrome",
            headless=False,
            args=["--no-default-browser-check"],
        )
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            captured: dict[str, str] = {}

            def _maybe_capture(req):
                url = req.url
                if captured.get("code"):
                    return
                code = valid_oauth_code(url, redirect, app_key)
                if code:
                    captured["code"] = code

            ctx.on("request", _maybe_capture)
            page.goto(_authorize_url(env, setup),
                      wait_until="domcontentloaded", timeout=60_000)

            if setup:
                print("Faça login no AliExpress nesta janela do Chrome")
                print("(pode usar a conta Google) e feche a janela quando")
                print("terminar. O perfil fica salvo em:", profile)
                deadline = time.time() + 3600
                while ctx.pages and time.time() < deadline:
                    try:
                        time.sleep(1)
                    except KeyboardInterrupt:
                        break
                return 0

            print()
            print("  Janela aberta. Passos esperados (2 cliques):")
            print("   1. 'Buyer login'  (usa sua sessão — Google vale)")
            print("   2. 'Sign in And Authorize' no app Mape")
            print("  O código é capturado e trocado sozinho. 10 min máx.\n")
            deadline = time.time() + 600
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
    window_h = token.refresh_expires_in_seconds / 3600
    print(f"   Janela de reautorização: {window_h:.1f}h")
    if window_h < 72:
        print("   (app em TESTE: 48h por lei da plataforma — peça o LAUNCH")
        print("    no console AEOP para virar 60 DIAS)")
    return 0
