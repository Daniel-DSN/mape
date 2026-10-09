"""Auth commands — OAuth ML + AliExpress flow."""

import json

from ...runtime.env import aliexpress_client, load_env, wire_vault

def cmd_auth(args) -> int:
    vault = wire_vault()
    env = load_env()
    if not env.get("MAPE_ML_CLIENT_ID"):
        print("ERROR: .env missing MAPE_ML_CLIENT_ID")
        return 1

    from ...gateway import OAuthCredentials, OAuthFlow

    credentials = OAuthCredentials(
        client_id=env["MAPE_ML_CLIENT_ID"],
        client_secret=env.get("MAPE_ML_CLIENT_SECRET", ""),
        redirect_uri=env.get("MAPE_ML_REDIRECT_URI", ""),
    )
    flow = OAuthFlow(credentials, vault)
    print("1. Open this URL:\n")
    print(f"   {flow.authorization_url()}\n")
    # --code makes the step scriptable: the authorize redirect lands on
    # whatever callback the console has registered (for this project, a
    # deployed panel), so the code usually has to be copied out of the
    # address bar. The copy is manual; the exchange is not.
    code = (getattr(args, "code", "") or "").strip()
    if code:
        print(f"2. Using the supplied code ({len(code)} chars).\n")
    else:
        print("2. Authorize, then paste the code from the redirect URL:\n")
        code = input("   Code: ").strip()
    if not code:
        return 1
    try:
        tokens = flow.exchange_code(code)
        print(f"\n   Connected! User ID: {tokens.user_id}")
        return 0
    except PermissionError as exc:
        print(f"ERROR: {exc}")
        return 1


def cmd_refresh_aliexpress(args) -> int:
    """Renew the AliExpress access token right now (semi-automatic).

    The client already refreshes on every call when the token nears
    expiry; this command forces a reload on demand — useful from cron,
    before a long sourcing run, or to surface an expired refresh token
    (which requires re-running auth-aliexpress).
    """
    from ..env import aliexpress_client

    client = aliexpress_client(require_tokens=False)
    if client is None:
        return 1
    try:
        status = client.token_status()
    except Exception:
        status = {"connected": False}
    if not status.get("connected"):
        print("Not connected to AliExpress. "
              "Run: python -m mape auth-aliexpress")
        return 1
    try:
        client.refresh()
    except Exception as exc:
        print(f"ERROR: {exc}")
        if "token" in str(exc).lower():
            print("Re-authorize: python -m mape auth-aliexpress")
        return 1
    status = client.token_status()
    print("AliExpress token reloaded.")
    print(json.dumps(status, indent=2))
    return 0


def cmd_auth_aliexpress(args) -> int:
    """Authorize with AliExpress (OAuth code → tokens in the vault).

    1. Open the printed URL, log in with the BUYER account that
       will place the dropship orders
    2. Grant permission — AliExpress redirects with ?code=...
    3. Paste the code here; it becomes access + refresh tokens
    """
    if getattr(args, "browser", False):
        from ...runtime.commands.auth_browser import \
            cmd_auth_aliexpress_browser

        return cmd_auth_aliexpress_browser(args)

    client = aliexpress_client(require_tokens=False)
    if client is None:
        return 1

    env = load_env()
    redirect = env.get("MAPE_AE_REDIRECT_URI", "http://localhost:8888/callback")
    from urllib.parse import urlencode

    url = ("https://api-sg.aliexpress.com/oauth/authorize?"
           "response_type=code&force_auth=true&" + urlencode({
        "client_id": env.get("MAPE_AE_APP_KEY", ""),
        "redirect_uri": redirect,
    }))
    code = (getattr(args, "code", "") or "").strip()
    if not code:
        print("1. Open this URL (log in with the BUYER account):\n")
        print(f"   {url}\n")
        print("2. Authorize, then paste the code from the redirect URL:\n")
        code = input("   Code: ").strip()
    if not code:
        return 1

    try:
        token = client.create_token(code)
    except PermissionError as exc:
        print(f"ERROR: {exc}")
        return 1
    print(f"\n   Connected! Account: {token.account_id} | "
          f"seller: {token.seller_id or '—'}")
    if token.expires_in_seconds <= 60:
        print("\n   ⚠  AMBIENTE DE TESTE (sandbox) detectado:")
        print(f"      access token de {token.expires_in_seconds}s, "
              f"refresh de {token.refresh_expires_in_seconds}s")
        print("      Produção (após aprovação do app) dá 24h + CNPJ.")
        print("      No teste: autorize e faça a busca EM SEGUIDA"
              " — use catalog-aliexpress logo após este comando.")
    else:
        print(f"   Access expires in {token.expires_in_seconds}s "
              f"(auto-refreshed on every call)")
    return 0
