"""Webhook endpoints — marketplace notifications into the pipeline.

POST /v1/webhook/ml          — ML notification (admin session: sandbox)
POST /v1/webhook/aliexpress  — AE Message Push (PUBLIC, signed)

SECURITY:
- ML signs with X-Signature (HMAC of the body) — the endpoint accepts
  an ADMIN session now; add signature verification when the app is live.
- AliExpress Message Push (doc 1478/1679) sends
  `Authorization: hex_lower(HMAC-SHA256(app_key + raw_body))` — the
  endpoint verifies the RAW BYTES (a re-serialized body kills the
  match), answers 401 on mismatch and ACKs in well under the 500ms the
  doc demands. One AppKey = one endpoint; the payload carries
  message_type (53 = dropship order status) + data.
"""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, Request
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


@router.post("/aliexpress")
async def aliexpress_webhook(request: Request, state: AppState = Depends(get_state)):
    """AliExpress Message Push — signed, public, fast ACK (doc 1478/1679).

    Contract:
    - NO session: AE cannot log in — the SIGNATURE is the wall
    - verify the raw bytes against Authorization (hex lowercase HMAC)
    - answer `{"received": true}` in <500ms (the doc's deadline) and
      process afterwards — AE retries on slow/error answers
    - payload: {"data": {...}, "message_type": 53} (dropship order
      status) or the classic {"code": ..., "data": ...} envelope
    """
    verifier = state.ae_webhook
    if verifier is None:
        raise HTTPException(
            status_code=503,
            detail="AliExpress webhook not configured "
                   "(set MAPE_AE_APP_KEY/MAPE_AE_APP_SECRET)",
        )

    raw = await request.body()
    if not verifier.verify(raw, request.headers.get("Authorization", "")):
        raise HTTPException(status_code=401, detail="bad signature")

    try:
        payload = json.loads(raw or b"{}")
    except ValueError:
        raise HTTPException(status_code=400, detail="invalid JSON") from None
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="payload must be an object")

    data = payload.get("data") if isinstance(payload.get("data"), dict) else payload
    message_type = payload.get("message_type", payload.get("code", ""))
    detail = {
        "message_type": message_type,
        "ae_order_id": str(
            data.get("ae_order_id") or data.get("aeOrderId")
            or data.get("order_id") or data.get("orderId") or ""
        ),
        "status": str(
            data.get("order_status") or data.get("status")
            or data.get("logistics_status") or ""
        ),
        "logistics_no": str(
            data.get("logistics_no") or data.get("tracking_number") or ""
        ),
    }
    state.audit.record("webhook_ae", detail, tenant="aliexpress")
    return {"received": True}
