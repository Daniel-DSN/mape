"""ML webhook endpoint — marketplace notifications into the pipeline.

POST /v1/webhook/ml receives the ML notification payloads (orders,
shipments) and routes them into the orchestrator — the same
`handle_webhook` the CLI uses.

SECURITY (production note): Mercado Livre signs notifications with
`X-Signature` (HMAC of the body with the application secret). The
endpoint accepts an ADMIN session now; when the ML app is live, add
signature verification BEFORE trusting any payload.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ...runtime.orchestrator import Orchestrator
from ...security.auth import User
from ...security.rbac import Action
from ..deps import action_user, get_repos, get_state
from ..state import AppState, TenantRepos

router = APIRouter(prefix="/v1/webhook", tags=["webhook"])


class WebhookPayload(BaseModel):
    """ML notification — flexible: orders, shipments, or raw orders."""

    topic: str = ""
    """orders | shipments | orders_v2 | created_orders"""

    resource: str = ""
    """e.g. /orders/123456"""

    # Inline data (sandbox mode): the payload carries the order itself
    sku: str = ""
    unit_price_cents: int | None = None
    quantity: int = 1
    commission_cents: int = 0
    external_order_id: str = ""


@router.post("/ml")
def ml_webhook(
    payload: WebhookPayload,
    user: User = Depends(action_user(Action.VIEW_ORDERS)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    """One notification → the orchestrator decides what happens."""
    supplier_csv = state.data_dir / "supplier.csv"
    if not supplier_csv.exists():
        from fastapi import HTTPException

        raise HTTPException(status_code=503, detail="no supplier catalog")

    from ...supplier import CsvSupplier

    orchestrator = Orchestrator(
        supplier=CsvSupplier(supplier_csv),
        product_store=repos.products,
        order_store=repos.orders,
        posting_store=repos.postings,
    )

    raw = payload.model_dump()
    if payload.unit_price_cents is None:
        raw.pop("unit_price_cents")
    action = orchestrator.handle_webhook(raw)

    state.audit.record(
        "webhook_ml",
        {"topic": payload.topic, "action": action},
        user=user.email, tenant=user.tenant_id,
    )
    return {"received": True, "action": action}
