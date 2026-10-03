"""Supplier CSV tests — the sourcing data layer."""

import pytest

from mape.supplier import CsvSupplier


@pytest.fixture
def catalog(tmp_path):
    csv = tmp_path / "supplier.csv"
    csv.write_text(
        "sku,title,cost_cents,category_id,dimensions,stock,keywords\n"
        'CHAIR-01,Cadeira Gamer Ergonômica,45900,MLB193945,"70x80x120,15000",10,"cadeira gamer,cadeira escritorio"\n'
        'MUG-01,Caneca Personalizada,1200,MLB1430,"10x10x15,350",50,"caneca"\n'
        'DESK-01,Mesa de Escritório,25900,MLB1430,"120x60x75,18000",5,"mesa,escritorio"\n'
    )
    return CsvSupplier(csv)


def test_loads_catalog(catalog):
    assert catalog.catalog_size() == 3
    assert "CHAIR-01" in catalog.all_skus()


def test_unit_cost(catalog):
    assert catalog.unit_cost_cents("CHAIR-01") == 45900
    assert catalog.unit_cost_cents("MUG-01") == 1200
    assert catalog.unit_cost_cents("NONEXISTENT") == 0


def test_available_units(catalog):
    assert catalog.available_units("CHAIR-01") == 10
    assert catalog.available_units("MUG-01") == 50
    assert catalog.available_units("NONEXISTENT") is None


def test_search_by_trend_keyword(catalog):
    matches = catalog.search_by_keyword("cadeira gamer")
    assert len(matches) == 1
    assert matches[0].sku == "CHAIR-01"

    # Partial keyword also matches
    matches_escritorio = catalog.search_by_keyword("escritorio")
    assert len(matches_escritorio) == 2
    skus = {m.sku for m in matches_escritorio}
    assert "CHAIR-01" in skus and "DESK-01" in skus


def test_search_no_match(catalog):
    assert catalog.search_by_keyword("playstation") == []


def test_get_entry(catalog):
    entry = catalog.get_entry("MUG-01")
    assert entry is not None
    assert entry.title == "Caneca Personalizada"
    assert entry.category_id == "MLB1430"
    assert entry.keywords == ("caneca",)


def test_empty_catalog(tmp_path):
    supplier = CsvSupplier(tmp_path / "nonexistent.csv")
    assert supplier.catalog_size() == 0
    assert supplier.unit_cost_cents("ANY") == 0
