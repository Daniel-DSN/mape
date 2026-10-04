"""POP CLI commands — the guards that must fire BEFORE any API call."""

from types import SimpleNamespace

from mape.runtime.commands.sourcing import (
    cmd_listing_delete,
    cmd_listing_edit,
    cmd_listing_update,
)


class TestListingUpdateGuards:
    def test_needs_price_or_inventory(self, capsys):
        args = SimpleNamespace(product_id="1", sku_code=None,
                               price=None, inventory=None)
        assert cmd_listing_update(args) == 1
        assert "Usage" in capsys.readouterr().out

    def test_needs_product_id(self, capsys):
        args = SimpleNamespace(product_id="", sku_code=None,
                               price=10.0, inventory=None)
        assert cmd_listing_update(args) == 1
        assert "Usage" in capsys.readouterr().out

    def test_missing_listing_file_is_reported(self, tmp_path, capsys):
        args = SimpleNamespace(product_id="999999", sku_code=None,
                               price=10.0, inventory=None)
        assert cmd_listing_update(args) == 1
        assert "listing not found" in capsys.readouterr().out


class TestListingEditGuards:
    def test_missing_file_is_reported(self, capsys):
        args = SimpleNamespace(product_id="1000005237852",
                               file="no/such/file.json")
        assert cmd_listing_edit(args) == 1
        assert "file not found" in capsys.readouterr().out

    def test_usage_without_product_id(self, capsys):
        args = SimpleNamespace(product_id="", file="x.json")
        assert cmd_listing_edit(args) == 1
        assert "Usage" in capsys.readouterr().out


class TestListingDeleteGuards:
    def test_refuses_without_yes(self, capsys):
        """Doc: deletion is irreversible — no --yes, no deletion."""
        args = SimpleNamespace(product_id="1000005237852", yes=False)
        assert cmd_listing_delete(args) == 1
        out = capsys.readouterr().out
        assert "IRREVERSIBLE" in out
        assert "--yes" in out

    def test_usage_without_product_id(self, capsys):
        args = SimpleNamespace(product_id="", yes=True)
        assert cmd_listing_delete(args) == 1
        assert "Usage" in capsys.readouterr().out
