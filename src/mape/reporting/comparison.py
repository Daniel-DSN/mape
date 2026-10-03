"""Comparison engine — two daily reports side by side."""

from __future__ import annotations

from .metrics import DailyMetrics


def compare_periods(
    current: DailyMetrics,
    baseline: DailyMetrics | None,
) -> dict:
    """Compare two daily reports — growth, trends, anomalies."""
    if baseline is None:
        return {
            "comparison": "first_day",
            "current": current.to_dict(),
            "message": "No baseline data — this is the first day with data.",
        }

    revenue_diff = current.total_net_cents - baseline.total_net_cents
    revenue_pct = (
        revenue_diff / baseline.total_net_cents * 100
        if baseline.total_net_cents else 0.0
    )
    sales_diff = current.total_sales - baseline.total_sales
    margin_diff = current.total_margin_cents - baseline.total_margin_cents
    ticket_diff = current.average_ticket_cents - baseline.average_ticket_cents

    # Anomaly detection
    anomalies = []
    if baseline.total_sales > 0 and current.total_sales == 0:
        anomalies.append("ZERO sales today (had sales yesterday)")
    if current.cash_difference_cents != 0:
        anomalies.append(
            f"Cash discrepancy: R$ {current.cash_difference_cents / 100:.2f}"
        )
    if revenue_pct < -50:
        anomalies.append(f"Revenue dropped {abs(revenue_pct):.0f}% vs baseline")
    if revenue_pct > 100:
        anomalies.append(f"Revenue spiked {revenue_pct:.0f}% vs baseline")

    return {
        "comparison": "day_vs_day",
        "current_date": current.date,
        "baseline_date": baseline.date,
        "revenue_current_cents": current.total_net_cents,
        "revenue_baseline_cents": baseline.total_net_cents,
        "revenue_growth_cents": revenue_diff,
        "revenue_growth_percent": round(revenue_pct, 2),
        "sales_current": current.total_sales,
        "sales_baseline": baseline.total_sales,
        "sales_growth": sales_diff,
        "margin_current_cents": current.total_margin_cents,
        "margin_baseline_cents": baseline.total_margin_cents,
        "margin_growth_cents": margin_diff,
        "average_ticket_current_cents": current.average_ticket_cents,
        "average_ticket_baseline_cents": baseline.average_ticket_cents,
        "average_ticket_growth_cents": ticket_diff,
        "anomalies": anomalies,
    }
