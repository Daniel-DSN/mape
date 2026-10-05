"""POP CLI commands — the guards that must fire BEFORE any API call."""

from types import SimpleNamespace

from mape.runtime.commands.sourcing import (
    _confirm_status,
    _qualification_blockers,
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


class _FakeClient:
    """Stands in for AliexpressClient — only the read paths under test."""

    def __init__(self, quals=None, info=None, error=None):
        self.quals = quals if quals is not None else {}
        self.info = info if info is not None else {}
        self.error = error
        self.calls = []

    def list_category_qualifications(self, category_id, product_id="", local=""):
        self.calls.append(("quals", category_id, local))
        if self.error is not None:
            raise self.error
        return self.quals

    def get_product_info(self, product_id):
        self.calls.append(("info", product_id))
        if self.error is not None:
            raise self.error
        return self.info


class TestQualificationGate:
    """docId 1017 — block the post when the category demands documents."""

    def test_required_modules_block(self):
        client = _FakeClient(quals={
            "support": True,
            "qualification_module_list": [
                {"key": "CE_CERTIFICATE", "required": True, "type": "image"},
                {"key": "COUNTRY_OF_ORIGIN", "required": False, "type": "text"},
            ],
        })
        blockers = _qualification_blockers(client, 201007448)

        assert [m["key"] for m in blockers] == ["CE_CERTIFICATE"]

    def test_no_support_means_free_to_post(self):
        client = _FakeClient(quals={
            "support": False,
            "qualification_module_list": [
                {"key": "CE_CERTIFICATE", "required": True, "type": "image"},
            ],
        })
        assert _qualification_blockers(client, 201007448) == []

    def test_unknown_category_skips_the_call(self):
        client = _FakeClient()
        assert _qualification_blockers(client, 0) == []
        assert client.calls == []

    def test_read_back_prints_the_status(self, capsys):
        client = _FakeClient(info={"product_status_type": "auditing"})
        _confirm_status(client, "1000005237852", "after post")

        assert "after post status: auditing" in capsys.readouterr().out

    def test_read_back_failure_is_reported_not_raised(self, capsys):
        client = _FakeClient(error=RuntimeError("network down"))
        _confirm_status(client, "1000005237852", "after online")

        assert "read-back failed" in capsys.readouterr().out
