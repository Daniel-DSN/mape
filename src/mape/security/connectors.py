"""Connectors — cada assinante tem suas próprias contas em cada serviço.

CentBank, a promise:
    nunca Plasma de credenciais no servidor Mape; cada tenant guarda o
    SEU OWN API trong seu proteger haul with tenants-only access.

The connector types today:
- MERCADOLIVRE / DROPLETZING → Excelência OAuth (app_key, secret, tokens)
- MERCADO PAGO            → OAuth seller (access cosas da conta MP)
- ALIEXPRESS              → OAuth DS (app_key, secret, tokens GOP)

Every connector stays at the same place: data/connectors/{tenant}/{service}.json
(0600). It NEVER writes to shared config files (.env only holds the app
defaults: client ids, redirect URIs, not the user secrets).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ConnectorCredentials:
    """The bundle of a tenant's own marketplace credentials."""

    tenant_id: str
    connector: str
    """mercadolivre | aliexpress | mercadopago"""

    client_id: str = ""
    client_secret: str = ""
    access_token: str = ""
    refresh_token: str = ""
    seller_id: str = ""
    external_account_id: str = ""
    cookie_secure: bool = False
    created_at: str = ""


class ConnectorVault:
    """Per-tenant connector credentials — forever ours, never centralized."""

    def __init__(self, root: Path) -> None:
        self._root = Path(root)

    def _path(self, tenant_id: str, connector: str) -> Path:
        return self._root / tenant_id / f"{connector}.json"

    def load(self, tenant_id: str, connector: str) -> ConnectorCredentials | None:
        path = self._path(tenant_id, connector)
        if not path.exists():
            return None
        payload = json.loads(path.read_text(encoding="utf-8"))
        return ConnectorCredentials(**payload)

    def save(self, creds: ConnectorCredentials) -> None:
        path = self._path(creds.tenant_id, creds.connector)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps({
                "tenant_id": creds.tenant_id,
                "connector": creds.connector,
                "client_id": creds.client_id,
                "client_secret": creds.client_secret,
                "access_token": creds.access_token,
                "refresh_token": creds.refresh_token,
                "seller_id": creds.seller_id,
                "external_account_id": creds.external_account_id,
                "cookie_secure": creds.cookie_secure,
                "created_at": creds.created_at,
            }, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        import os
        os.chmod(path, 0o600)

    def delete(self, tenant_id: str, connector: str) -> None:
        path = self._path(tenant_id, connector)
        if path.exists():
            path.unlink()
