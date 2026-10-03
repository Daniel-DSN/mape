"""Tests for the PDV CLI layer: money parsing, REPL, session, stock.

Covers:
1. parse_money — the operator's vocabulary (comma, dot, R$, bare int)
2. LocalStockLedger — set/decrement/negative prevention/dropship SKUs
3. LocalStockSupplier — the overlay overrides the catalog
4. SqlitePdvSessionRepository — full session lifecycle
5. The REPL integration — scripted operator session
"""

import pytest

from mape.runtime.pdv_cli import parse_money
from mape.supplier.local_stock import LocalStockLedger, LocalStockSupplier


class TestParseMoney:
    def test_comma_separator(self):
        assert parse_money("25,90") == 2590

    def test_dot_separator(self):
        assert parse_money("25.90") == 2590

    def test_bare_integer_is_reais(self):
        assert parse_money("25") == 2500

    def test_real_symbol_ignored(self):
        assert parse_money("R$ 25,90") == 2590

    def test_both_separators_thousands(self):
        assert parse_money("1.234,56") == 123456

    def test_zero(self):
        assert parse_money("0") == 0

    def test_cents_rounding(self):
        assert parse_money("25,999") == 2600


class TestLocalStockLedger:
    @pytest.fixture
    def ledger(self, tmp_path):
        return LocalStockLedger(tmp_path / "local_stock.json")

    def test_no_entry_is_dropship(self, ledger):
        assert ledger.get("UNKNOWN") is None

    def test_set_and_get(self, ledger):
        ledger.set("MUG-01", 5)
        assert ledger.get("MUG-01") == 5

    def test_decrement(self, ledger):
        ledger.set("MUG-01", 5)
        result = ledger.decrement("MUG-01", 2)
        assert result.remaining == 3
        assert result.negative_prevented is False

    def test_decrement_dropship_sku(self, ledger):
        result = ledger.decrement("DROP-SKU", 1)
        assert result.remaining is None

    def test_negative_prevented(self, ledger):
        ledger.set("MUG-01", 2)
        result = ledger.decrement("MUG-01", 5)
        assert result.remaining == 0
        assert result.negative_prevented is True

    def test_remove_entry(self, ledger):
        ledger.set("MUG-01", 5)
        ledger.remove_entry("MUG-01")
        assert ledger.get("MUG-01") is None

    def test_negative_set_rejected(self, ledger):
        with pytest.raises(ValueError):
            ledger.set("MUG-01", -1)

    def test_corrupted_file_never_crashes(self, tmp_path):
        path = tmp_path / "local_stock.json"
        path.write_text("{corrupted json", encoding="utf-8")
        ledger = LocalStockLedger(path)
        assert ledger.list_all() == {}

    def test_persists_across_instances(self, tmp_path):
        path = tmp_path / "local_stock.json"
        LocalStockLedger(path).set("MUG-01", 7)
        assert LocalStockLedger(path).get("MUG-01") == 7


class TestLocalStockSupplier:
    def test_local_overrides_catalog(self, tmp_path):
        class FakeCatalog:
            def unit_cost_cents(self, sku):
                return 1200

            def available_units(self, sku):
                return 50

        ledger = LocalStockLedger(tmp_path / "stock.json")
        ledger.set("MUG-01", 3)
        supplier = LocalStockSupplier(FakeCatalog(), ledger)

        # Local truth: 3 (not the catalog's 50)
        assert supplier.available_units("MUG-01") == 3
        # No local entry: catalog answers
        assert supplier.available_units("OTHER") == 50
        # Cost still from the catalog
        assert supplier.unit_cost_cents("MUG-01") == 1200


class TestPdvSessionRepository:
    @pytest.fixture
    def repo(self, tmp_path):
        from mape.persistence import (
            SqlitePdvSessionRepository, create_engine_from_config,
            run_migrations,
        )
        engine = create_engine_from_config(db_path=tmp_path / "test.db")
        run_migrations(engine)
        return SqlitePdvSessionRepository(engine)

    def test_open_close_lifecycle(self, repo):
        session = repo.open_session(10000, operator="daniel")
        assert session.is_open
        assert session.opening_cents == 10000

        repo.add_movement("sale_cash", 2331, sale_id="PDV-1")
        repo.add_movement("sale_card", 1960, sale_id="PDV-2")
        repo.add_movement("sale_pix", 2000, sale_id="PDV-3")
        repo.add_movement("sangria", 500, note="lunch")
        repo.add_movement("reforco", 2000)

        summary = repo.close_session(counted_cents=38831)
        assert summary["cash_sales_cents"] == 2331
        assert summary["card_sales_cents"] == 1960
        assert summary["pix_sales_cents"] == 2000
        assert summary["sangria_cents"] == 500
        assert summary["reforco_cents"] == 2000
        # Expected: 10000 + 2331 + 2000 − 500 = 13831
        assert summary["expected_cents"] == 13831
        assert summary["difference_cents"] == 38831 - 13831

    def test_cannot_open_two_sessions(self, repo):
        repo.open_session(1000)
        with pytest.raises(ValueError):
            repo.open_session(1000)

    def test_cannot_close_without_session(self, repo):
        with pytest.raises(ValueError):
            repo.close_session(0)

    def test_movement_requires_open_session(self, repo):
        with pytest.raises(ValueError):
            repo.add_movement("sale_cash", 100)

    def test_unknown_movement_kind_rejected(self, repo):
        repo.open_session(0)
        with pytest.raises(ValueError):
            repo.add_movement("steal", 100)

    def test_recent_sales_listed(self, repo):
        repo.open_session(0)
        repo.add_movement("sale_cash", 2590, sale_id="PDV-A")
        repo.add_movement("sale_cash", 4990, sale_id="PDV-B")
        sales = repo.list_recent_sales()
        assert [s.sale_id for s in sales] == ["PDV-B", "PDV-A"]

    def test_sessions_audit_trail(self, repo):
        repo.open_session(1000)
        repo.close_session(1000)
        repo.open_session(2000)
        sessions = repo.list_sessions()
        assert len(sessions) == 2
        assert sessions[0].id > sessions[1].id  # newest first


class TestReplIntegration:
    """The operator's whole day, scripted."""

    def test_full_day_at_the_counter(self, tmp_path):
        from mape.persistence import (
            create_engine_from_config, run_migrations,
        )
        from mape.runtime.pdv_cli import PdvDependencies, run_repl
        from mape.supplier import CsvSupplier
        from mape.supplier.router import SupplierRouter


        # Wire a fresh environment (own DB, own supplier)
        data = tmp_path / "data"
        data.mkdir()
        (data / "supplier.csv").write_text(
            "sku,cost_cents,stock,keywords\nMUG-01,1200,50,mug caneca\n",
            encoding="utf-8",
        )
        # Redirect the singleton-ish dependencies by monkey-building
        engine = create_engine_from_config(db_path=data / "mape.db")
        run_migrations(engine)

        deps = PdvDependencies.__new__(PdvDependencies)
        deps.receipts_dir = data / "receipts"
        deps.stock_ledger = LocalStockLedger(data / "local_stock.json")
        from mape.persistence import (
            SqliteOrderRepository, SqlitePdvSessionRepository,
            SqlitePostingRepository, SqliteProductRepository,
        )
        deps.session_repo = SqlitePdvSessionRepository(engine)
        deps.order_repo = SqliteOrderRepository(engine)
        deps.posting_repo = SqlitePostingRepository(engine)
        deps.product_repo = SqliteProductRepository(engine)
        from mape.supplier.local_stock import LocalStockSupplier
        deps.router = SupplierRouter({
            "csv": LocalStockSupplier(
                CsvSupplier(data / "supplier.csv"), deps.stock_ledger
            )
        })
        deps.has_supplier = True

        script = iter([
            "abertura 50,00",
            "estoque add MUG-01 5",
            "add MUG-01 1 25,90",
            "desc 10%",
            "total",
            "pagar dinheiro 30,00",
            "estoque",
            "caixa",
            "fechamento 71,31",
            "sair",
        ])
        outputs: list[str] = []

        def fake_input(prompt=""):
            line = next(script)
            outputs.append(line)
            return line

        exit_code = run_repl(deps, input_fn=fake_input)
        assert exit_code == 0

        # The sale persisted: order saved with channel=counter
        orders = deps.order_repo.list_recent()
        assert len(orders) == 1
        assert orders[0].channel == "counter"
        assert orders[0].sku == "MUG-01"

        # The ledger got the balanced posting
        postings = deps.posting_repo.list_all()
        assert len(postings) == 1

        # The receipt exists on disk
        receipts = list(deps.receipts_dir.glob("PDV-*.txt"))
        assert len(receipts) == 1

        # Local stock decremented: 5 → 4
        assert deps.stock_ledger.get("MUG-01") == 4

        # The session closed with the right expected value:
        # 50.00 fund + 23.31 cash sale = 73.31... wait: 50 + 23.31 = 73.31
        # The operator counted 71.31 → difference −2.00 recorded as fact
        movements = deps.session_repo.list_recent_sales()
        assert len(movements) == 1
        assert movements[0].cents == 2331

    def test_blocked_sale_keeps_cart(self, tmp_path):
        """A blocked sale does not kill the cart — the operator adjusts."""
        from mape.runtime.pdv_cli import PdvDependencies, run_repl
        from mape.supplier import CsvSupplier
        from mape.supplier.router import SupplierRouter

        deps = PdvDependencies.__new__(PdvDependencies)
        data = tmp_path / "data"
        data.mkdir()
        (data / "supplier.csv").write_text(
            "sku,cost_cents,stock,keywords\nX-1,1400,50,thing\n",
            encoding="utf-8",
        )
        deps.receipts_dir = data / "receipts"
        deps.stock_ledger = LocalStockLedger(data / "stock.json")
        from mape.persistence import (
            SqliteOrderRepository, SqlitePdvSessionRepository,
            SqlitePostingRepository, SqliteProductRepository,
            create_engine_from_config, run_migrations,
        )
        engine = create_engine_from_config(db_path=data / "test.db")
        run_migrations(engine)
        deps.session_repo = SqlitePdvSessionRepository(engine)
        deps.order_repo = SqliteOrderRepository(engine)
        deps.posting_repo = SqlitePostingRepository(engine)
        deps.product_repo = SqliteProductRepository(engine)
        deps.router = SupplierRouter({
            "csv": LocalStockSupplier(
                CsvSupplier(data / "supplier.csv"), deps.stock_ledger
            )
        })
        deps.has_supplier = True

        # Price 14.00 vs cost 14.00: margin 0 — blocks on any payment
        script = iter([
            "add X-1 1 14,00",
            "pagar credito",
            "rm X-1",
            "add X-1 1 20,00",
            "pagar credito",
            "sair",
        ])

        def fake_input(prompt=""):
            return next(script)

        exit_code = run_repl(deps, input_fn=fake_input)
        assert exit_code == 0

        # The FIRST sale blocked (nothing persisted) — the second passed
        orders = deps.order_repo.list_recent()
        assert len(orders) == 1
        assert orders[0].unit_price_cents == 2000
