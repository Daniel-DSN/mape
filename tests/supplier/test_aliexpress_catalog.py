"""Tests for the AliExpress catalog pipeline.

Covers:
1. FileAliexpressTokenStore: persists across instances, 0600, corrupted
   file = re-login (never a crash)
2. merge_products: the pure catalog builder — add, update, survive,
   keywords from title, stock semantics (empty = dropship)
3. MultiCsvSupplier: the router over local + AliExpress catalogs —
   cheapest wins across catalogs, ties break by shipping
"""

import csv
import json
import os
from dataclasses import dataclass

import pytest

from mape.gateway.aliexpress import AliexpressToken, FileAliexpressTokenStore
from mape.supplier.catalog_builder import (
    FIELDNAMES, clean_keywords, merge_products,
)
from mape.supplier.multi_csv import available_catalogs, build_router


@dataclass
class FakeAeProduct:
    product_id: str
    title: str
    cost_cents: int
    currency: str = "BRL"
    stock: int | None = None
    images: tuple = ()
    keywords: tuple = ()
    dimensions: str = ""
    moq: int = 1
    shipping_days_min: int = 0
    shipping_days_max: int = 0
    orders_count: int | None = None
    rating: float | None = None


def make_token(**overrides):
    base = dict(
        access_token="at-123", refresh_token="rt-456", account_id="100132",
        seller_id="seller-9", expires_in_seconds=86400,
        refresh_expires_in_seconds=259200, obtained_at=123.0,
    )
    base.update(overrides)
    return AliexpressToken(**base)


class TestFileAliexpressTokenStore:
    def test_persists_across_instances(self, tmp_path):
        path = tmp_path / "aliexpress_tokens.json"
        FileAliexpressTokenStore(path).save(make_token())

        # A NEW instance (new process) reads the same token
        reloaded = FileAliexpressTokenStore(path).load()
        assert reloaded.access_token == "at-123"
        assert reloaded.account_id == "100132"

    def test_file_permissions_0600(self, tmp_path):
        path = tmp_path / "aliexpress_tokens.json"
        FileAliexpressTokenStore(path).save(make_token())
        mode = os.stat(path).st_mode & 0o777
        assert mode == 0o600, f"tokens must be 0600, got {oct(mode)}"

    def test_no_secrets_in_json_beyond_tokens(self, tmp_path):
        path = tmp_path / "aliexpress_tokens.json"
        FileAliexpressTokenStore(path).save(make_token())
        data = json.loads(path.read_text())
        assert set(data) == {
            "access_token", "refresh_token", "account_id", "seller_id",
            "expires_in_seconds", "refresh_expires_in_seconds", "obtained_at",
        }

    def test_corrupted_file_never_crashes(self, tmp_path):
        path = tmp_path / "aliexpress_tokens.json"
        path.write_text("{corrupted", encoding="utf-8")
        store = FileAliexpressTokenStore(path)
        assert store.load() is None  # re-login, not a crash

    def test_clear_removes_file(self, tmp_path):
        path = tmp_path / "aliexpress_tokens.json"
        store = FileAliexpressTokenStore(path)
        store.save(make_token())
        store.clear()
        assert not path.exists()
        assert store.load() is None

    def test_missing_file_is_empty(self, tmp_path):
        store = FileAliexpressTokenStore(tmp_path / "nonexistent.json")
        assert store.load() is None


class TestMergeProducts:
    def test_first_search_adds_all(self):
        products = [
            FakeAeProduct("100", "Caneca Ceramica 350ml", 850, stock=None),
            FakeAeProduct("200", "Caneca Personalizada", 990, stock=500),
        ]
        rows, added, updated = merge_products([], products, "caneca")
        assert added == 2
        assert updated == 0
        assert len(rows) == 2
        assert rows[0]["sku"] == "AE-100"

    def test_sku_is_stable(self):
        rows, _, _ = merge_products(
            [], [FakeAeProduct("100", "X", 100)], "kw"
        )
        assert rows[0]["sku"] == "AE-100"
        # The SAME product re-searched updates, never duplicates
        rows2, added, updated = merge_products(
            rows, [FakeAeProduct("100", "X", 150)], "kw"
        )
        assert added == 0
        assert updated == 1
        assert len(rows2) == 1
        assert rows2[0]["cost_cents"] == "150"

    def test_unsearched_rows_survive(self):
        """Searches accumulate: one keyword per day, one catalog."""
        first, _, _ = merge_products(
            [], [FakeAeProduct("100", "Caneca", 850)], "caneca"
        )
        second, added, _ = merge_products(
            first, [FakeAeProduct("300", "Fone Bluetooth", 4500)], "fone"
        )
        skus = [r["sku"] for r in second]
        assert skus == ["AE-100", "AE-300"]
        assert added == 1
        # The caneca row survived the fone search untouched
        assert second[0]["keywords"].startswith("caneca")

    def test_empty_stock_means_dropship(self):
        rows, _, _ = merge_products(
            [], [FakeAeProduct("100", "X", 100, stock=None)], "kw"
        )
        assert rows[0]["stock"] == ""  # empty = unknown = dropship
        rows2, _, _ = merge_products(
            [], [FakeAeProduct("200", "X", 100, stock=750)], "kw"
        )
        assert rows2[0]["stock"] == "750"

    def test_title_truncated(self):
        rows, _, _ = merge_products(
            [], [FakeAeProduct("100", "A" * 500, 100)], "kw"
        )
        assert len(rows[0]["title"]) == 120

    def test_keywords_contain_search_term_first(self):
        rows, _, _ = merge_products(
            [], [FakeAeProduct("100", "Caneca Ceramica Branca 350ml", 850)],
            "caneca personalizada",
        )
        assert rows[0]["keywords"].startswith("caneca personalizada")

    def test_fieldnames_match_csv_supplier_format(self):
        # The catalog MUST plug straight into CsvSupplier
        import io

        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(merge_products(
            [], [FakeAeProduct("100", "Caneca", 850)], "kw"
        )[0])
        buffer.seek(0)
        reader = csv.DictReader(buffer)
        assert list(next(reader).keys()) == FIELDNAMES


class TestCleanKeywords:
    def test_strips_punctuation_and_case(self):
        result = clean_keywords("Caneca PRETA! (Grande) — 350ml", "base")
        assert result == "base caneca preta grande 350ml"

    def test_deduplicates(self):
        result = clean_keywords("caneca caneca caneca preta", "base")
        assert result.count("caneca") == 1


class TestMultiCsvSupplier:
    def _write_catalog(self, path, rows):
        with open(path, "w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(rows)

    def test_router_combines_both_catalogs(self, tmp_path):
        self._write_catalog(tmp_path / "supplier.csv", [
            {"sku": "MUG-01", "title": "Caneca local", "cost_cents": "1200",
             "category_id": "", "dimensions": "", "stock": "10",
             "keywords": "caneca"},
        ])
        self._write_catalog(tmp_path / "aliexpress_catalog.csv", [
            {"sku": "AE-100", "title": "Caneca AliExpress", "cost_cents": "800",
             "category_id": "aliexpress", "dimensions": "", "stock": "",
             "keywords": "caneca"},
        ])

        router = build_router(tmp_path)
        # SAME keyword in both — the router sees both SKUs
        quotes = router.quote_all("AE-100")
        assert len(quotes) == 1
        # The cheapest (aliexpress, 800) wins for the AliExpress SKU
        decision = router.route("AE-100")
        assert decision.chosen.supplier_name == "aliexpress"

    def test_local_wins_tie_by_shipping(self, tmp_path):
        self._write_catalog(tmp_path / "supplier.csv", [
            {"sku": "TIE-1", "title": "Same price", "cost_cents": "1000",
             "category_id": "", "dimensions": "", "stock": "5",
             "keywords": "tie"},
        ])
        self._write_catalog(tmp_path / "aliexpress_catalog.csv", [
            {"sku": "TIE-1", "title": "Same price", "cost_cents": "1000",
             "category_id": "aliexpress", "dimensions": "", "stock": "5",
             "keywords": "tie"},
        ])
        router = build_router(tmp_path)
        decision = router.route("TIE-1")
        # Same cost, same stock → the local (3 days) beats AliExpress (20d)
        assert decision.chosen.supplier_name == "csv"
        assert decision.chosen.shipping_days == 3

    def test_local_only(self, tmp_path):
        self._write_catalog(tmp_path / "supplier.csv", [
            {"sku": "X", "title": "X", "cost_cents": "100",
             "category_id": "", "dimensions": "", "stock": "1",
             "keywords": "x"},
        ])
        router = build_router(tmp_path)
        assert router.route("X") is not None
        assert router.route("AE-999") is None

    def test_aliexpress_only(self, tmp_path):
        self._write_catalog(tmp_path / "aliexpress_catalog.csv", [
            {"sku": "AE-1", "title": "X", "cost_cents": "100",
             "category_id": "aliexpress", "dimensions": "", "stock": "",
             "keywords": "x"},
        ])
        router = build_router(tmp_path)
        decision = router.route("AE-1")
        assert decision.chosen.shipping_days == 20

    def test_no_catalogs_raises(self, tmp_path):
        with pytest.raises(FileNotFoundError):
            build_router(tmp_path)

    def test_available_catalogs_report(self, tmp_path):
        assert available_catalogs(tmp_path) == {
            "local": False, "aliexpress": False,
        }
        (tmp_path / "supplier.csv").write_text(
            ",".join(FIELDNAMES) + "\n", encoding="utf-8"
        )
        assert available_catalogs(tmp_path)["local"] is True
