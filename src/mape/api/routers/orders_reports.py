"""Orders, returns, and the books — the back office's rearview.

GET  /v1/orders                    recent orders (tenant-scoped)
POST /v1/orders/{id}/return        process a return (CDC damage)
GET  /v1/reports/dre               the income statement
GET  /v1/reports/trial-balance     every account, debit/credit
GET  /v1/reports/control           the control panel (one JSON)
POST /v1/scheduler/run-once        recheck every active product
GET  /v1/audit                     the audit trail (ADMIN)
"""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...core.accounting import (
    Account, Posting, PostingLine, income_statement, trial_balance,
    trial_balance_is_zero,
)
from ...runtime.orchestrator import Orchestrator
from ...runtime.scheduler import Scheduler
from ...security.auth import User
from ...security.rbac import Action
from ..deps import action_user, get_repos, get_state
from ..state import AppState, TenantRepos

router = APIRouter(prefix="/v1", tags=["orders"])


class ReturnRequest(BaseModel):
    return_shipping_cents: int = 0
    damaged: bool = False
    """Goods NOT resellable — the cost is written off."""
    no_commission_refund: bool = False


class OrderOut(BaseModel):
    external_order_id: str
    channel: str
    sku: str
    quantity: int
    unit_price_cents: int
    verdict: str
    created_at: str


def _tenant_postings(repos: TenantRepos) -> list[Posting]:
    """Rebuild the pure postings from the tenant-scoped ledger."""
    postings: list[Posting] = []
    for stored in repos.postings.list_all():
        lines = tuple(
            PostingLine(
                account=Account(line["account"]),
                amount_cents=int(line.get("amount_cents", line.get("amount", 0))),
                is_debit=bool(line.get("is_debit", line.get("debit", False))),
            )
            for line in json.loads(stored.lines_json)
        )
        postings.append(Posting(description=stored.description, lines=lines))
    return postings


@router.get("/orders", response_model=list[OrderOut])
def list_orders(
    user: User = Depends(action_user(Action.VIEW_ORDERS)),
    repos: TenantRepos = Depends(get_repos),
):
    return [
        OrderOut(
            external_order_id=o.external_order_id,
            channel=o.channel,
            sku=o.sku,
            quantity=o.quantity,
            unit_price_cents=o.unit_price_cents,
            verdict=o.verdict,
            created_at=o.created_at or "",
        )
        for o in repos.orders.list_recent(limit=100)
    ]


@router.post("/orders/{order_id}/return")
def process_return(
    order_id: str,
    body: ReturnRequest,
    user: User = Depends(action_user(Action.PROCESS_RETURN)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    """A return is a FACT: the damage is computed and recorded."""
    from ...supplier import CsvSupplier

    supplier_csv = state.data_dir / "supplier.csv"
    if not supplier_csv.exists():
        raise HTTPException(status_code=503, detail="no supplier catalog configured")

    orchestrator = Orchestrator(
        supplier=CsvSupplier(supplier_csv),
        product_store=repos.products,
        order_store=repos.orders,
        posting_store=repos.postings,
    )
    summary = orchestrator.process_return(
        order_id,
        return_shipping_cents=body.return_shipping_cents,
        product_resellable=not body.damaged,
        commission_refunded=not body.no_commission_refund,
    )
    if summary is None:
        raise HTTPException(status_code=404, detail=f"unknown order '{order_id}'")

    state.audit.record(
        "return_processed",
        {"order": order_id, "damage": summary["total_damage_cents"]},
        user=user.email, tenant=user.tenant_id,
    )
    return {
        "returned": True,
        "sku": summary["sku"],
        "margin_lost_cents": summary["margin_lost_cents"],
        "net_cost_cents": summary["net_cost_cents"],
        "total_damage_cents": summary["total_damage_cents"],
    }


# ---------------------------------------------------------------------------
# Reports — the books (ADMIN + CONTADOR read-only)
# ---------------------------------------------------------------------------


@router.get("/reports/dre")
def dre_report(
    user: User = Depends(action_user(Action.VIEW_REPORTS)),
    repos: TenantRepos = Depends(get_repos),
):
    statement = income_statement(_tenant_postings(repos))
    return {
        "revenue_cents": statement.revenue_cents,
        "cost_of_goods_cents": statement.cost_of_goods_cents,
        "commission_cents": statement.commission_cents,
        "shipping_cents": statement.shipping_cents,
        "payment_fee_cents": statement.payment_fee_cents,
        "return_loss_cents": statement.return_loss_cents,
        "gross_profit_cents": statement.gross_profit_cents,
        "net_profit_cents": statement.net_profit_cents,
        "net_margin_percent": statement.net_margin_percent,
    }


@router.get("/reports/trial-balance")
def trial_balance_report(
    user: User = Depends(action_user(Action.VIEW_REPORTS)),
    repos: TenantRepos = Depends(get_repos),
):
    postings = _tenant_postings(repos)
    balances = trial_balance(postings)
    return {
        "accounts": [
            {
                "account": tb.account.value,
                "debit_total_cents": tb.debit_total_cents,
                "credit_total_cents": tb.credit_total_cents,
                "balance_cents": tb.balance_cents,
            }
            for tb in balances
        ],
        "zero_sum_invariant_ok": trial_balance_is_zero(postings),
    }


@router.get("/reports/control")
def control_report(
    user: User = Depends(action_user(Action.VIEW_REPORTS)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    """The control panel as one JSON: pipeline, verdicts, quarantine."""
    from collections import Counter

    products = repos.products.list_all()
    orders = repos.orders.list_recent(limit=500)
    stages = Counter(p.stage for p in products)
    verdicts = Counter(o.verdict for o in orders)
    quarantined = repos.products.find_by_stage("quarantined")

    postings = _tenant_postings(repos)
    statement = income_statement(postings)

    return {
        "pipeline": dict(stages),
        "orders_by_verdict": dict(verdicts),
        "quarantine": [
            {
                "sku": p.sku,
                "cost_cents": p.unit_cost_cents,
                "price_cents": p.suggested_price_cents,
            }
            for p in quarantined
        ],
        "financials": {
            "revenue_cents": statement.revenue_cents,
            "net_profit_cents": statement.net_profit_cents,
            "books_balanced": trial_balance_is_zero(postings),
        },
    }


# ---------------------------------------------------------------------------
# System — scheduler and audit (ADMIN)
# ---------------------------------------------------------------------------


@router.post("/scheduler/run-once")
def scheduler_run_once(
    user: User = Depends(action_user(Action.RUN_SCHEDULER)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    """One recheck cycle: fresh costs, honest verdicts, auto-quarantine."""
    supplier_csv = state.data_dir / "supplier.csv"
    if not supplier_csv.exists():
        raise HTTPException(status_code=503, detail="no supplier catalog configured")

    from ...supplier import CsvSupplier

    orchestrator = Orchestrator(
        supplier=CsvSupplier(supplier_csv),
        product_store=repos.products,
    )
    scheduler = Scheduler(
        product_store=repos.products,
        recheck_fn=orchestrator.recheck_product,
    )
    results = scheduler.run_once()
    state.audit.record(
        "scheduler_run",
        {"quarantined": results["quarantine"]},
        user=user.email, tenant=user.tenant_id,
    )
    return results


@router.get("/audit")
def audit_tail(
    user: User = Depends(action_user(Action.VIEW_AUDIT)),
    state: AppState = Depends(get_state),
):
    """The last 100 audit events — who did what, when."""
    events = state.audit.tail(limit=100)
    return {
        "events": [
            {
                "operation": e.get("operation"),
                "user": e.get("user", ""),
                "tenant": e.get("tenant", ""),
                "detail": e.get("detail", {}),
                "timestamp": e.get("timestamp"),
            }
            for e in events
        ]
    }
