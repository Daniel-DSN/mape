"""PDV endpoints — the counter, over HTTP.

The cart is SERVER-SIDE: one per session token, built with the
tenant's repositories. The web panel only exchanges JSON.

POST   /v1/pdv/cart/items          add (sku, qty, price?)
DELETE /v1/pdv/cart/items/{sku}    remove (qty?)
POST   /v1/pdv/cart/discount       percent or fixed cents
GET    /v1/pdv/cart                preview (verdicts, totals)
POST   /v1/pdv/pay                 close the sale (method, troco)
GET    /v1/pdv/receipts/{sale_id}  the cupom, reprintable

POST /v1/pdv/session/open          abertura (fundo de troco)
GET  /v1/pdv/session               current session summary
POST /v1/pdv/session/sangria      withdraw
POST /v1/pdv/session/reforco       add cash
POST /v1/pdv/session/close        fechamento (counted cash)

GET  /v1/stock                     local stock + rupture alerts
POST /v1/stock/{sku}               record units in hand
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from ...runtime.pdv import PdvBlockedError, PaymentMethod
from ...security.auth import User
from ...security.rbac import Action
from ..deps import action_user, get_repos, get_state
from ..state import AppState, COOKIE_NAME, TenantRepos

router = APIRouter(prefix="/v1/pdv", tags=["pdv"])


# ---------------------------------------------------------------------------
# Requests and responses
# ---------------------------------------------------------------------------


class AddItemRequest(BaseModel):
    sku: str
    quantity: int = 1
    unit_price_cents: int | None = None
    """None = the suggested price (counter floor respected)."""


class RemoveItemRequest(BaseModel):
    quantity: int = 1


class DiscountRequest(BaseModel):
    percent: float | None = None
    """0–100; mutually exclusive with fixed_cents."""

    fixed_cents: int | None = None


class PayRequest(BaseModel):
    method: str
    """dinheiro | pix | debito | credito | credito-parcelado"""

    installments: int = 1
    received_cents: int | None = None
    """For dinheiro: what the customer gave — computes the troco."""


class OpenSessionRequest(BaseModel):
    opening_cents: int


class MovementRequest(BaseModel):
    cents: int
    note: str = ""


class CloseSessionRequest(BaseModel):
    counted_cents: int


class SetStockRequest(BaseModel):
    units: int


def _method_from_text(text: str) -> PaymentMethod:
    table = {
        "dinheiro": PaymentMethod.DINHEIRO,
        "pix": PaymentMethod.PIX,
        "debito": PaymentMethod.DEBITO,
        "credito": PaymentMethod.CREDITO_1X,
        "credito-parcelado": PaymentMethod.CREDITO_NX,
    }
    key = text.strip().lower()
    if key not in table:
        raise HTTPException(
            status_code=422,
            detail="method must be: dinheiro, pix, debito, credito, "
                   "credito-parcelado",
        )
    return table[key]


def _token_hash(request: Request) -> str:
    """The cart's key: the session token hash (not the raw token)."""
    from ...security.auth import hash_token

    raw = request.cookies.get(COOKIE_NAME, "")
    return hash_token(raw)


# ---------------------------------------------------------------------------
# Cart
# ---------------------------------------------------------------------------


@router.post("/cart/items", status_code=201)
def add_item(
    body: AddItemRequest,
    request: Request,
    user: User = Depends(action_user(Action.PDV_SELL)),
    state: AppState = Depends(get_state),
):
    # NO 503 gate: the cart always carries a cost source — the CSV
    # router when the operator has one, the DB products when they
    # don't (serverless). A missing SKU is the honest 404 below.
    cart = state.cart_for(_token_hash(request), user.tenant_id)
    try:
        item = cart.add(body.sku, body.quantity, body.unit_price_cents)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return {
        "sku": item.sku,
        "quantity": item.quantity,
        "unit_price_cents": item.unit_price_cents,
        "unit_cost_cents": item.unit_cost_cents,
    }


@router.delete("/cart/items/{sku}")
def remove_item(
    sku: str,
    body: RemoveItemRequest,
    request: Request,
    user: User = Depends(action_user(Action.PDV_SELL)),
    state: AppState = Depends(get_state),
):
    cart = state.cart_for(_token_hash(request), user.tenant_id)
    try:
        cart.remove(sku, body.quantity)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    return {"removed": True}


@router.post("/cart/discount")
def apply_discount(
    body: DiscountRequest,
    request: Request,
    user: User = Depends(action_user(Action.PDV_SELL)),
    state: AppState = Depends(get_state),
):
    if (body.percent is None) == (body.fixed_cents is None):
        raise HTTPException(
            status_code=422,
            detail="send exactly one: percent OR fixed_cents",
        )
    cart = state.cart_for(_token_hash(request), user.tenant_id)
    try:
        if body.percent is not None:
            cart.apply_percent_discount(body.percent)
        else:
            cart.apply_fixed_discount(body.fixed_cents)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return {"discounted": True}


@router.get("/cart")
def cart_preview(
    request: Request,
    user: User = Depends(action_user(Action.PDV_SELL)),
    state: AppState = Depends(get_state),
):
    """The honest preview: verdicts BEFORE choosing the payment."""
    cart = state.cart_for(_token_hash(request), user.tenant_id)
    totals = cart.close()
    items = [
        {
            "sku": i.sku,
            "quantity": i.quantity,
            "unit_price_cents": i.unit_price_cents,
            "unit_cost_cents": i.unit_cost_cents,
        }
        for i in cart.items
    ]
    return {
        "items": items,
        "gross_cents": totals.gross_cents,
        "discount_cents": totals.discount_cents,
        "net_revenue_cents": totals.net_revenue_cents,
        "total_cost_cents": totals.total_cost_cents,
        "total_margin_cents": totals.total_margin_cents,
        "margin_percent": str(totals.margin_percent),
        "verdicts": {sku: v.value for sku, v in totals.verdicts.items()},
        "blocked": totals.blocked,
        "violations": totals.violations,
    }


@router.post("/pay")
def pay(
    body: PayRequest,
    request: Request,
    user: User = Depends(action_user(Action.PDV_SELL)),
    state: AppState = Depends(get_state),
):
    """Close the sale: fees judged, troco computed, books written."""
    cart = state.cart_for(_token_hash(request), user.tenant_id)
    method = _method_from_text(body.method)
    try:
        result = cart.pay(
            method,
            installments=body.installments,
            received_cents=body.received_cents,
        )
    except PdvBlockedError as error:
        state.audit.record(
            "pdv_blocked",
            {"violations": error.violations[:5]},
            user=user.email, tenant=user.tenant_id,
        )
        raise HTTPException(
            status_code=409,
            detail={
                "message": "the margin does not survive the payment fee",
                "violations": error.violations,
                # Per blocked item: the fee-aware minimum price —
                # "raise to at least R$ X" is the operator's next move.
                "suggestions": error.suggestions,
            },
        ) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    # Persisted side effects: receipt, drawer, local stock
    receipt_path = state.save_receipt(result) if result.persisted else None
    if result.persisted:
        state.record_sale_movements(user.tenant_id, result)
        stock_notes = []
        for sku, qty, _ in result.items:
            movement = state.stock_ledger.decrement(sku, qty)
            if movement.remaining is not None:
                stock_notes.append(
                    {"sku": sku, "remaining": movement.remaining,
                     "recount_needed": movement.negative_prevented}
                )

    state.audit.record(
        "pdv_sale",
        {"sale_id": result.sale_id, "method": result.method.value,
         "net_cents": result.net_revenue_cents},
        user=user.email, tenant=user.tenant_id,
    )
    state.drop_cart(_token_hash(request))

    return {
        "sale_id": result.sale_id,
        "net_revenue_cents": result.net_revenue_cents,
        "payment_fee_cents": result.payment_fee_cents,
        "total_margin_cents": result.total_margin_cents,
        "change_cents": result.change_cents,
        "receipt_text": result.receipt_text,
        "receipt_path": str(receipt_path) if receipt_path else None,
        "stock": stock_notes if result.persisted else [],
        "persisted": result.persisted,
    }


@router.get("/receipts/{sale_id}")
def get_receipt(
    sale_id: str,
    user: User = Depends(action_user(Action.PDV_SELL)),
    state: AppState = Depends(get_state),
):
    """Reprint the cupom — sales never vanish."""
    path = state.receipts_dir / f"{sale_id}.txt"
    if not path.exists():
        raise HTTPException(status_code=404, detail=f"no receipt '{sale_id}'")
    return {"sale_id": sale_id, "receipt_text": path.read_text(encoding="utf-8")}


# ---------------------------------------------------------------------------
# Cash session — the drawer
# ---------------------------------------------------------------------------


@router.post("/session/open")
def open_cash_session(
    body: OpenSessionRequest,
    user: User = Depends(action_user(Action.PDV_CASH_SESSION)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    try:
        session = repos.pdv_sessions.open_session(
            body.opening_cents, operator=user.email
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    state.audit.record(
        "pdv_session_opened",
        {"fund_cents": body.opening_cents},
        user=user.email, tenant=user.tenant_id,
    )
    return {
        "session_id": session.id,
        "opened_at": session.opened_at,
        "opening_cents": session.opening_cents,
        "operator": session.operator,
    }


@router.get("/session")
def current_cash_session(
    user: User = Depends(action_user(Action.PDV_CASH_SESSION)),
    repos: TenantRepos = Depends(get_repos),
):
    session = repos.pdv_sessions.current_session()
    if session is None:
        return {"open": False}
    movements = repos.pdv_sessions.list_movements(session.id)
    cash = sum(m.cents for m in movements if m.kind == "sale_cash")
    sangrias = sum(m.cents for m in movements if m.kind == "sangria")
    reforcos = sum(m.cents for m in movements if m.kind == "reforco")
    return {
        "open": True,
        "session_id": session.id,
        "opened_at": session.opened_at,
        "opening_cents": session.opening_cents,
        "operator": session.operator,
        "cash_sales_cents": cash,
        "sangria_cents": sangrias,
        "reforco_cents": reforcos,
        "expected_drawer_cents": (
            session.opening_cents + cash + reforcos - sangrias
        ),
    }


@router.post("/session/sangria")
def sangria(
    body: MovementRequest,
    user: User = Depends(action_user(Action.PDV_CASH_SESSION)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    try:
        repos.pdv_sessions.add_movement(
            "sangria", body.cents, note=body.note
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    state.audit.record(
        "pdv_sangria", {"cents": body.cents},
        user=user.email, tenant=user.tenant_id,
    )
    return {"recorded": True}


@router.post("/session/reforco")
def reforco(
    body: MovementRequest,
    user: User = Depends(action_user(Action.PDV_CASH_SESSION)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    try:
        repos.pdv_sessions.add_movement(
            "reforco", body.cents, note=body.note
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return {"recorded": True}


@router.post("/session/close")
def close_cash_session(
    body: CloseSessionRequest,
    user: User = Depends(action_user(Action.PDV_CASH_SESSION)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    """Fechamento: counted vs expected — the difference is a fact."""
    try:
        summary = repos.pdv_sessions.close_session(body.counted_cents)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    state.audit.record(
        "pdv_session_closed",
        {"difference": summary["difference_cents"]},
        user=user.email, tenant=user.tenant_id,
    )
    return summary


# ---------------------------------------------------------------------------
# Stock (local, at the counter)
# ---------------------------------------------------------------------------


@router.get("/stock")
def stock_view(
    user: User = Depends(action_user(Action.VIEW_STOCK)),
    state: AppState = Depends(get_state),
):
    alerts = state.stock_alerts()
    return {
        "levels": state.stock_ledger.list_all(),
        "alerts": [
            {
                "sku": a.sku,
                "available": a.available,
                "minimum": a.minimum,
                "severity": a.severity.value,
                "reorder_quantity": a.reorder_quantity,
            }
            for a in alerts
        ],
    }


@router.post("/stock/{sku}")
def set_stock(
    sku: str,
    body: SetStockRequest,
    user: User = Depends(action_user(Action.SET_STOCK)),
    state: AppState = Depends(get_state),
):
    try:
        state.stock_ledger.set(sku, body.units)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    state.audit.record(
        "stock_set", {"sku": sku, "units": body.units},
        user=user.email, tenant=user.tenant_id,
    )
    return {"sku": sku, "units": body.units}
