"""Reporting tests — daily metrics, archive persistence, comparison engine."""

import json

import pytest

from datetime import datetime

from mape.reporting import (
    DailyMetrics,
    ReportArchive,
    compare_periods,
    generate_daily_report,
)
from mape.persistence import (
    SqliteOrderRepository, SqlitePostingRepository, SqlitePdvSessionRepository,
    create_engine_from_config, run_migrations,
)


@pytest.fixture
def engine(tmp_path):
    e = create_engine_from_config(db_path=tmp_path / "report.db")
    run_migrations(e)
    return e


@pytest.fixture
def archive(tmp_path):
    return ReportArchive(tmp_path / "reports")


class TestDailyMetrics:
    def test_empty_day(self):
        m = DailyMetrics(date="2026-10-01")
        assert m.total_sales == 0
        assert m.average_ticket_cents == 0
        assert m.margin_percent == 0.0

    def test_average_ticket(self):
        m = DailyMetrics(date="2026-10-01", total_sales=4, total_net_cents=10000)
        assert m.average_ticket_cents == 2500

    def test_margin_percent(self):
        m = DailyMetrics(
            date="2026-10-01", total_sales=1, total_net_cents=5000, total_margin_cents=2000
        )
        assert m.margin_percent == 40.0

    def test_to_dict(self):
        m = DailyMetrics(date="2026-10-01", total_sales=5)
        d = m.to_dict()
        assert d["date"] == "2026-10-01"
        assert d["total_sales"] == 5
        assert "average_ticket_cents" in d
        assert "margin_percent" in d


class TestReportArchive:
    def test_save_and_load_daily(self, archive):
        m = DailyMetrics(date="2026-10-01", total_sales=10, total_net_cents=50000)
        path = archive.save_daily(m)
        assert path.exists()
        assert "2026/10" in str(path)

        loaded = archive.load_daily("2026-10-01")
        assert loaded is not None
        assert loaded.total_sales == 10
        assert loaded.total_net_cents == 50000

    def test_load_nonexistent(self, archive):
        assert archive.load_daily("1999-01-01") is None

    def test_immutable(self, archive):
        """Once saved, a report is never overwritten."""
        m1 = DailyMetrics(date="2026-10-01", total_sales=10)
        archive.save_daily(m1)
        m2 = DailyMetrics(date="2026-10-01", total_sales=999)
        archive.save_daily(m2)  # attempt to overwrite
        loaded = archive.load_daily("2026-10-01")
        assert loaded.total_sales == 10  # original preserved

    def test_save_custom(self, archive):
        data = {"period": "october", "revenue": 100000}
        path = archive.save_custom("monthly_2026-10", data)
        assert path.exists()
        loaded = json.loads(path.read_text())
        assert loaded["revenue"] == 100000

    def test_list_reports(self, archive):
        archive.save_daily(DailyMetrics(date="2026-10-01"))
        archive.save_daily(DailyMetrics(date="2026-10-02"))
        reports = archive.list_saved_reports()
        assert len(reports) >= 2


class TestComparison:
    def test_first_day_no_baseline(self):
        today = DailyMetrics(date="2026-10-01", total_sales=5)
        result = compare_periods(today, None)
        assert result["comparison"] == "first_day"

    def test_growth_detected(self):
        today = DailyMetrics(date="2026-10-02", total_sales=10, total_net_cents=50000)
        yesterday = DailyMetrics(date="2026-10-01", total_sales=5, total_net_cents=25000)
        result = compare_periods(today, yesterday)
        assert result["revenue_growth_cents"] == 25000
        assert result["sales_growth"] == 5

    def test_drop_anomaly(self):
        today = DailyMetrics(date="2026-10-02", total_sales=0, total_net_cents=0)
        yesterday = DailyMetrics(date="2026-10-01", total_sales=10, total_net_cents=50000)
        result = compare_periods(today, yesterday)
        assert any("ZERO sales today" in a for a in result["anomalies"])

    def test_cash_discrepancy_anomaly(self):
        today = DailyMetrics(date="2026-10-02", total_sales=1, cash_difference_cents=-500)
        yesterday = DailyMetrics(date="2026-10-01", total_sales=1)
        result = compare_periods(today, yesterday)
        assert any("Cash discrepancy" in a for a in result["anomalies"])


class TestGenerateDailyReport:
    def test_from_repos(self, engine):
        from mape.core.contracts import StoredOrder, StoredPosting

        order_repo = SqliteOrderRepository(engine)
        posting_repo = SqlitePostingRepository(engine)
        session_repo = SqlitePdvSessionRepository(engine)

        # Seed an order
        order_repo.save(StoredOrder(
            external_order_id="TEST-001", channel="counter", sku="MUG-01",
            quantity=2, unit_price_cents=2500, commission_cents=0,
            buyer_paid_shipping_cents=0, verdict="proceed", real_margin_cents=2600,
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ))

        # Seed a posting
        posting_repo.save(StoredPosting(
            description="counter sale TEST-001",
            lines_json=json.dumps([
                {"account": "cash", "amount": 5000, "debit": True},
                {"account": "revenue", "amount": 5000, "debit": False},
                {"account": "cost_of_goods", "amount": 2400, "debit": True},
                {"account": "inventory", "amount": 2400, "debit": False},
            ]),
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ))

        report = generate_daily_report(order_repo, posting_repo, session_repo)
        assert report.date == datetime.now().strftime("%Y-%m-%d")
        assert report.total_revenue_cents > 0
        assert report.total_cost_cents > 0

    def test_empty_day(self, engine):
        order_repo = SqliteOrderRepository(engine)
        posting_repo = SqlitePostingRepository(engine)
        session_repo = SqlitePdvSessionRepository(engine)

        report = generate_daily_report(order_repo, posting_repo, session_repo)
        assert report.total_sales == 0
        assert report.total_revenue_cents == 0
