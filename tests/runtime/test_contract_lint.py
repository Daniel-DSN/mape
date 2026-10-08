"""Contract lint — what it proves and, more importantly, what it does not.

This linter checks our `_post(...)` calls against the official corpus
in `docs/aliexpress/raw/`. It exists because that check runs OFFLINE:
the access matrix needs credentials, this does not.

The tests below are mostly about the FALSE POSITIVES this kind of tool
produces. The first version of it reported fourteen confident bugs that
were all its own mistakes — and a linter that invents bugs gets
ignored, which makes it worse than no linter at all.
"""

import pathlib

import pytest

from mape.runtime.commands.contract_lint import (
    CallSite, check_call, collect_calls, lint_gateway, load_contract,
    report,
)

CORPUS = pathlib.Path("docs/aliexpress/raw")
GATEWAY = pathlib.Path("src/mape/gateway/aliexpress.py")


def _write(tmp_path, body: str) -> pathlib.Path:
    f = tmp_path / "sample.py"
    f.write_text(body, encoding="utf-8")
    return f


# ── it finds real divergence ───────────────────────────────────────────

def test_an_unknown_path_is_an_error():
    findings = check_call(CallSite(api_path="aliexpress.does.not.exist"), None)
    assert len(findings) == 1
    assert findings[0].level == "ERROR"
    assert "404" in findings[0].detail


def test_a_param_the_doc_does_not_declare_is_an_error():
    contract = {"parameters": {"data": [
        {"name": "item_id", "type": "String", "required": True},
    ]}}
    findings = check_call(
        CallSite(api_path="x", param_names={"item_id", "currency"}),
        contract,
    )
    assert any(f.kind == "param-inexistente" and "currency" in f.detail
               for f in findings)


def test_a_missing_required_param_is_an_error():
    contract = {"parameters": {"data": [
        {"name": "item_id", "type": "String", "required": True},
        {"name": "task_id", "type": "String", "required": True},
    ]}}
    findings = check_call(
        CallSite(api_path="x", param_names={"item_id"}), contract)
    assert any(f.kind == "param-obrigatorio" and "task_id" in f.detail
               for f in findings)


def test_dto_children_are_not_mistaken_for_body_params():
    """`promotion_type` lives INSIDE `promotion_query_dto`; it is not a
    body param. The first version compared body params against
    flattened child names and demanded fourteen things the doc never
    asked for."""
    contract = {"parameters": {"data": [{
        "name": "promotion_query_dto", "type": "Object", "required": False,
        "children": [
            {"name": "promotion_type", "type": "String", "required": True},
            {"name": "current_page", "type": "Number", "required": True},
        ],
    }]}}
    findings = check_call(
        CallSite(api_path="x", param_names={"promotion_query_dto"}),
        contract,
    )
    assert not any(f.kind == "param-obrigatorio" for f in findings)
    assert not any(f.kind == "param-inexistente" for f in findings)


def test_grandchildren_are_not_demanded_at_the_dto_top_level():
    """`buy_max_num` is a child of `product_objects`, two levels down."""
    contract = {"parameters": {"data": [{
        "name": "dto", "type": "Object", "required": False,
        "children": [{
            "name": "product_objects", "type": "Object[]", "required": True,
            "children": [
                {"name": "buy_max_num", "type": "Number", "required": True},
            ],
        }],
    }]}}
    findings = check_call(
        CallSite(api_path="x", param_names={"dto"}, json_keys={"dto": {"product_objects"}}),
        contract,
    )
    assert not any("buy_max_num" in f.detail for f in findings)


# ── and it does not invent bugs ────────────────────────────────────────

def test_a_commented_out_call_is_not_reported():
    src = _write(pathlib.Path("/tmp"), '''
# self._post("aliexpress.fake.api", {})
''')
    assert collect_calls(src) == []


def test_an_annotated_dict_body_is_read():
    """`params: dict = {...}` is an AnnAssign, a DIFFERENT ast node from
    `params = {...}`. Reading only Assign made six real calls look like
    they sent nothing."""
    src = _write(pathlib.Path("/tmp"), '''
def f(self):
    params: dict = {"item_id": "1"}
    return self._post("x", params)
''')
    calls = collect_calls(src)
    assert len(calls) == 1
    assert calls[0].param_names == {"item_id"}


def test_keys_added_after_the_literal_count_as_sent():
    """The gateway's dominant shape is a literal plus conditional adds
    (`if x: params["price"] = ...`); missing those invents required
    parameters."""
    src = _write(pathlib.Path("/tmp"), '''
def f(self, price):
    params: dict = {"item_id": "1"}
    if price is not None:
        params["price"] = price
    return self._post("x", params)
''')
    assert collect_calls(src)[0].param_names == {"item_id", "price"}


def test_a_named_dict_is_resolved_against_its_own_function():
    """A global lookup pairs `params` from one method with a `_post` in
    another, manufacturing a `code` body for nine unrelated calls."""
    src = _write(pathlib.Path("/tmp"), '''
def a(self):
    body = {"code": "0"}
    return self._post("x", body)

def b(self):
    body: dict = {"item_id": "1"}
    return self._post("y", body)
''')
    calls = {c.api_path: c.param_names for c in collect_calls(src)}
    assert calls["x"] == {"code"}
    assert calls["y"] == {"item_id"}


def test_each_call_is_reported_once():
    """Walking the tree once (rather than per-function) keeps a method
    from appearing twice in the report."""
    src = GATEWAY.read_text(encoding="utf-8")
    calls = collect_calls(pathlib.Path("/tmp/real.py")) if False else None
    assert calls is None
    from mape.runtime.commands.contract_lint import collect_calls as cc
    parsed = cc(GATEWAY)
    paths = [c.api_path for c in parsed]
    assert len(paths) == len(set(paths)), "uma chamada repetida no arquivo"


def test_a_computed_path_is_skipped_not_guessed():
    src = _write(pathlib.Path("/tmp"), '''
def f(self, path):
    return self._post(path, {})
''')
    assert collect_calls(src) == []


def test_a_json_body_is_checked_only_when_visible():
    """`json.dumps({...})` with literal keys is checkable; a computed
    dict is reported as unverifiable, never as passing."""
    contract = {"parameters": {"data": [{
        "name": "dto", "type": "Object", "required": False,
        "children": [
            {"name": "promotion_id", "type": "Number", "required": True},
            {"name": "product_objects", "type": "Object[]", "required": True},
        ],
    }]}}
    visible = check_call(
        CallSite(api_path="x", param_names={"dto"},
                 json_keys={"dto": {"promotion_id"}}),
        contract,
    )
    assert any("product_objects" in f.detail for f in visible)

    computed = check_call(
        CallSite(api_path="x", param_names={"dto"}), contract)
    assert any(f.kind == "dto-nao-verificavel" for f in computed)
    assert not any(f.kind == "dto-obrigatorio" for f in computed)


def test_gop_system_params_are_not_reported_as_invented():
    contract = {"parameters": {"data": [
        {"name": "item_id", "type": "String", "required": True}]}}
    findings = check_call(
        CallSite(api_path="x", param_names={"item_id", "app_key"}),
        contract, common_params={"app_key", "sign", "timestamp"},
    )
    assert not any(f.kind == "param-inexistente" for f in findings)


# ── the real gateway ───────────────────────────────────────────────────

def test_the_gateway_has_zero_contract_divergences():
    """The regression this tool exists for: our calls match the 557
    official contracts."""
    errors = [f for f in lint_gateway(GATEWAY, CORPUS)
              if f.level == "ERROR"]
    assert not errors, report(errors)


def test_the_contract_corpus_is_present():
    """A linter over a missing corpus would report every path unknown —
    which looks like a total failure rather than a missing input."""
    assert len(list(CORPUS.glob("*.json"))) > 500