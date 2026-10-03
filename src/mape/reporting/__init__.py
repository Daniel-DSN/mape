"""PDV Reporting — the complete archiving and metrics system.

The doctrine (user): "o pdv ainda não tem arquivologia geral, relatórios
salvos para métricas e comparações, como um sistema de relatórios completo."

Every report is persisted as JSON (the user's choice: JSON everywhere).
The archive lives in data/reports/YYYY/MM/ (organized by year/month).

Report types:
- DailyReport: one day's sales, margins, payment breakdown, cash sessions
- MonthlyReport: aggregated monthly totals + daily breakdown
- ComparisonReport: period A vs period B (growth, trends, anomalies)

The archive is APPEND-ONLY: once saved, a report is never modified.
Comparisons read from the archive — history is immutable.

Modules:
- metrics: DailyMetrics / PeriodComparison (frozen value objects)
- generator: build a DailyMetrics from the repositories
- archive: ReportArchive (JSON persistence)
- comparison: compare_periods (growth, anomalies)
"""

from .archive import ReportArchive
from .comparison import compare_periods
from .generator import generate_daily_report
from .metrics import DailyMetrics, PeriodComparison

__all__ = [
    "DailyMetrics",
    "PeriodComparison",
    "ReportArchive",
    "compare_periods",
    "generate_daily_report",
]
