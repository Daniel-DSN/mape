"""POP CLI commands — the guards that must fire BEFORE any API call."""

from types import SimpleNamespace

from mape.runtime.commands.sourcing import (
    cmd_listing_delete,
    cmd_listing_edit,
    cmd_listing_groups,
    cmd_listing_qualifications,
    cmd_listing_status,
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


class TestListingStatusGuards:
    def test_bad_status_before_any_call(self, capsys):
        """The 4 status values are a doc rule (docId 773) — no API call."""
        args = SimpleNamespace(product_id="", status="selling",
                               page=1, limit=20)
        assert cmd_listing_status(args) == 1
        assert "onSelling" in capsys.readouterr().out

    def test_list_page_size_limit_is_reported(self, capsys):
        """page_size must be < 100 (docId 773) — validated before the call."""
        args = SimpleNamespace(product_id="", status="onSelling",
                               page=1, limit=150)
        assert cmd_listing_status(args) == 1
        assert "100" in capsys.readouterr().out


class TestListingGroupsGuards:
    def test_set_without_product_id(self, capsys):
        args = SimpleNamespace(product_id="", set="1,2")
        assert cmd_listing_groups(args) == 1
        assert "Usage" in capsys.readouterr().out

    def test_product_id_without_set(self, capsys):
        args = SimpleNamespace(product_id="1000005237852", set="")
        assert cmd_listing_groups(args) == 1
        assert "Usage" in capsys.readouterr().out


class TestListingQualificationsGuards:
    def test_category_id_required(self, capsys):
        args = SimpleNamespace(category_id=0, product_id="", local="")
        assert cmd_listing_qualifications(args) == 1
        assert "Usage" in capsys.readouterr().out
