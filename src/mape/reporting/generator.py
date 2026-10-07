"""Report generator — reads the existing stores and builds DailyMetrics."""

from __future__ import annotations

import json
from datetime import datetime

from .metrics import DailyMetrics


def generate_daily_report(
    order_repo,
    posting_repo,
    pdv_session_repo,
    date_str: str | None = None,
) -> DailyMetrics:
    """Build the daily report from the existing repositories.

    Args:
        order_repo: SqliteOrderRepository
        posting_repo: SqlitePostingRepository
        pdv_session_repo: SqlitePdvSessionRepository
        date_str: YYYY-MM-DD or None (today)
    """
    target_date = date_str or datetime.now().strftime("%Y-%m-%d")
    start_ts = f"{target_date} 00:00:00"
    end_ts = f"{target_date} 23:59:59"

    # Collect data into plain dicts/lists (the frozen dataclass is built last)
    total_sales = 0
    total_revenue = 0
    total_net = 0
    sales_by_sku: dict[str, int] = {}
    revenue_by_sku: dict[str, int] = {}

    # ── SALES ───────────────────────────────────────────────────────
    orders = order_repo.list_recent(limit=500)
    for order in orders:
        if not (start_ts <= (order.created_at or "") <= end_ts):
            continue
        if order.verdict != "proceed":
            continue

        total_sales += 1
        gross = order.unit_price_cents * order.quantity
        total_revenue += gross
        total_net += gross  # PDV orders don't have marketplace discounts

        sales_by_sku[order.sku] = sales_by_sku.get(order.sku, 0) + 1
        revenue_by_sku[order.sku] = revenue_by_sku.get(order.sku, 0) + gross

    # ── LEDGER (margins, COGS, fees) ────────────────────────────────
    from ..core.accounting import (
        Account, Posting, PostingLine, income_statement,
    )
    postings = []
    for sp in posting_repo.list_all():
        if not (start_ts <= (sp.created_at or "") <= end_ts):
            continue
        try:
            lines = tuple(
                PostingLine(
                    account=Account(line["account"]),
                    amount_cents=int(line.get("amount_cents", line.get("amount", 0))),
                    is_debit=bool(line.get("is_debit", line.get("debit", False))),
                )
                for line in json.loads(sp.lines_json)
            )
            postings.append(Posting(description=sp.description, lines=lines))
        except (json.JSONDecodeError, KeyError):
            continue

    total_cost = 0
    total_payment_fees = 0
    total_margin = 0
    if postings:
        dre = income_statement(postings)
        total_revenue = dre.revenue_cents
        total_cost = dre.cost_of_goods_cents
        total_payment_fees = dre.payment_fee_cents
        total_margin = dre.net_profit_cents

    # ── CASH SESSIONS ──────────────────────────────────────────────
    sessions_opened = 0
    sessions_closed = 0
    cash_counted = 0
    try:
        sessions = pdv_session_repo.list_sessions()
        for s in sessions:
            if target_date not in (s.opened_at or ""):
                continue
            sessions_opened += 1
            if s.closed_at:
                sessions_closed += 1
                cash_counted += s.counted_cents or 0
    except Exception as exc:
        # REPORTED: a cash-report half-read is a counting problem —
        # the operator must see WHICH part failed, never a silent 0.
        import logging

        logging.getLogger("mape.reporting").error(
            "pdv session scan failed — %s: %s", type(exc).__name__, exc,
        )

    # Build the frozen metrics (single source of truth, no mutation)
    return DailyMetrics(
        date=target_date,
        total_sales=total_sales,
        total_revenue_cents=total_revenue,
        total_net_cents=total_net,
        total_cost_cents=total_cost,
        total_payment_fees_cents=total_payment_fees,
        total_margin_cents=total_margin,
        sales_by_sku=sales_by_sku,
        revenue_by_sku_cents=revenue_by_sku,
        cash_sessions_opened=sessions_opened,
        cash_sessions_closed=sessions_closed,
        cash_counted_cents=cash_counted,
    )
