"""Report archive — JSON persistence, append-only, organized by year/month."""

from __future__ import annotations

import json
from pathlib import Path

from .metrics import DailyMetrics


class ReportArchive:
    """Persists reports as JSON, organized by year/month.

    Structure:
        data/reports/
            2026/
                10/
                    daily_2026-10-01.json
                    daily_2026-10-02.json
                    monthly_2026-10.json
                    comparisons/
                        2026-10-01_vs_2026-09-30.json
    """

    def __init__(self, root: Path) -> None:
        self._root = Path(root)
        self._root.mkdir(parents=True, exist_ok=True)

    def save_daily(self, metrics: DailyMetrics) -> Path:
        """Save one day's report (immutable once written)."""
        year, month = metrics.date[:4], metrics.date[5:7]
        dir_path = self._root / year / month
        dir_path.mkdir(parents=True, exist_ok=True)
        file_path = dir_path / f"daily_{metrics.date}.json"
        if not file_path.exists():
            file_path.write_text(
                json.dumps(metrics.to_dict(), indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
        return file_path

    def save_custom(self, name: str, data: dict, subdir: str = "") -> Path:
        """Save any custom report as JSON."""
        dir_path = self._root / subdir if subdir else self._root
        dir_path.mkdir(parents=True, exist_ok=True)
        file_path = dir_path / f"{name}.json"
        file_path.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return file_path

    def load_daily(self, date_str: str) -> DailyMetrics | None:
        """Load a saved daily report."""
        year, month = date_str[:4], date_str[5:7]
        file_path = self._root / year / month / f"daily_{date_str}.json"
        if not file_path.exists():
            return None
        data = json.loads(file_path.read_text(encoding="utf-8"))
        return DailyMetrics(
            date=data["date"],
            total_sales=data["total_sales"],
            total_revenue_cents=data["total_revenue_cents"],
            total_discount_cents=data["total_discount_cents"],
            total_net_cents=data["total_net_cents"],
            total_cost_cents=data["total_cost_cents"],
            total_margin_cents=data["total_margin_cents"],
            total_payment_fees_cents=data["total_payment_fees_cents"],
            sales_by_method=data.get("sales_by_method", {}),
            revenue_by_method_cents=data.get("revenue_by_method_cents", {}),
            sales_by_sku=data.get("sales_by_sku", {}),
            revenue_by_sku_cents=data.get("revenue_by_sku_cents", {}),
            cash_sessions_opened=data.get("cash_sessions_opened", 0),
            cash_sessions_closed=data.get("cash_sessions_closed", 0),
            cash_expected_cents=data.get("cash_expected_cents", 0),
            cash_counted_cents=data.get("cash_counted_cents", 0),
            cash_difference_cents=data.get("cash_difference_cents", 0),
            returns_count=data.get("returns_count", 0),
            returns_damage_cents=data.get("returns_damage_cents", 0),
        )

    def list_saved_reports(self) -> list[Path]:
        """All saved report files, newest first."""
        return sorted(
            self._root.glob("**/*.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
