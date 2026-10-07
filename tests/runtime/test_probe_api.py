"""Probe classification — the access verdict must never lie.

The probe answers a financial question ("may we reprice this SKU?") by
reading an error envelope. Getting it wrong in either direction is
expensive: a false ACCESS sends us into an integration that 403s at
runtime; a false NO_ACCESS discards a real revenue lever. So the
taxonomy is pinned here, including the two cases that are easy to get
wrong (a denial that contains the word "error", and a platform fault
that must not be mistaken for proof of access).
"""

import pytest

from mape.runtime.commands.probe import (
    PRESETS, classify, probe_one, ProbeResult,
)


class _Err(Exception):
    def __init__(self, message, code="", category=""):
        super().__init__(message)
        self.code = code
        self.category = category
        self.request_id = "req-1"


#: (message, http code, envelope category, expected verdict)
TAXONOMY = [
    # We got through and it complained about the DATA → we may call it.
    ("ProductIdIsIllegal: product not found", "", "ISV", "ACCESS"),
    ("product_id 参数不能为空", "", "ISV", "ACCESS"),
    ("product_id is required", "", "ISV", "ACCESS"),
    ("13080013 It's necessary to add the retail price", "13080013", "ISV",
     "ACCESS"),
    ("weird unknown thing", "", "ISV", "ACCESS"),

    # The door is closed for this app key.
    ("AliExpress HTTP 403: forbidden", "403", "ISV", "NO_ACCESS"),
    ("NoPermission: no permission to call", "", "ISV", "NO_ACCESS"),
    ("NO_PERMISSION", "", "ISV", "NO_ACCESS"),
    ("非法签名 invalid sign", "", "ISV", "NO_ACCESS"),
    ("invalid access_token", "401", "ISV", "NO_ACCESS"),

    # A business decision, not a bug: may become true after enrollment.
    ("ISV_GRAY_CHECK_FAILED: 卖家ID未通过灰度校验", "", "ISV", "ENROLL"),
    ("choice seller required 全托管", "", "ISV", "ENROLL"),

    # Platform faults say NOTHING about authorization — must not be
    # mistaken for access, or we integrate blind.
    ("AliExpress API error SYSTEM_ERROR", "", "SYSTEM", "ERROR"),
    ("AliExpress HTTP 429: too many requests", "429", "ISP", "ERROR"),
    ("ISP ERROR:SKU零售价低于货值", "", "ISP", "ERROR"),
    ("阿里云 platform hiccup", "", "SYSTEM", "ERROR"),
]


@pytest.mark.parametrize("message,code,category,expected", TAXONOMY)
def test_verdict_follows_the_error_taxonomy(message, code, category, expected):
    verdict, note = classify(_Err(message, code=code, category=category))
    assert verdict == expected
    assert note  # every verdict explains itself — the CSV is read by humans


def test_a_denial_is_never_mistaken_for_access():
    """The regression that motivated the ordering: a denial often
    CONTAINS the word 'error', so a naive matcher called it ACCESS."""
    verdict, _ = classify(
        _Err("NoPermission: api error, no permission", category="ISV")
    )
    assert verdict == "NO_ACCESS"


def test_a_platform_fault_is_never_mistaken_for_access():
    """SYSTEM/ISP failures happen before any authorization decision.
    Reporting ACCESS there would green-light an integration untested."""
    for category in ("SYSTEM", "ISP"):
        verdict, _ = classify(_Err("something went wrong", category=category))
        assert verdict == "ERROR"


def test_probe_sends_an_empty_body():
    """The safety property: a write endpoint cannot be mutated by the
    probe, because the probe withholds every parameter it would need.
    Asserted on the recorded call, not on a comment."""
    class _Client:
        def __init__(self):
            self.calls = []

        def _post(self, method, params):
            self.calls.append((method, params))
            return {"code": "0", "result": {}}

    client = _Client()
    probe_one(client, "aliexpress.offer.product.edit", "test")
    assert client.calls == [("aliexpress.offer.product.edit", {})]
    assert client.calls[0][1] == {}, "probe MUST NOT send parameters"


def test_probe_records_a_successful_call_as_OK():
    class _Client:
        def _post(self, method, params):
            return {"code": "0", "result": {"total_count": 0}}

    r = probe_one(_Client(), "aliexpress.ds.product.get", "sanity")
    assert r.verdict == "OK"
    assert r.duration_ms >= 0


def test_probe_captures_the_failure_as_a_verdict():
    """A failure is the measurement — it must be recorded, not raised."""
    class _Client:
        def _post(self, method, params):
            raise _Err("NoPermission", code="403", category="ISV")

    r = probe_one(_Client(), "aliexpress.marketing.storepromotions.list")
    assert r.verdict == "NO_ACCESS"
    assert r.code == "403"
    assert r.request_id == "req-1"
    assert r.as_row()["path"] == "aliexpress.marketing.storepromotions.list"


def test_every_preset_path_exists_in_the_local_corpus():
    """A typo in a preset would silently probe nothing. The corpus is
    the contract we read before listing the path."""
    import pathlib

    raw = pathlib.Path("docs/aliexpress/raw")
    missing = []
    for group, paths in PRESETS.items():
        for path in paths.values():
            for p in path:
                names = (p.replace("/", "_") + ".json",
                         p.lstrip("/").replace("/", "_") + ".json")
                if not any((raw / n).exists() for n in names):
                    missing.append(f"{group}/{p}")
    assert not missing, f"paths sem contrato local: {missing}"


def test_probe_row_has_the_columns_the_report_needs():
    row = ProbeResult(path="x", verdict="ACCESS").as_row()
    for key in ("path", "verdict", "code", "category", "message",
                "request_id", "last_modified", "notes"):
        assert key in row