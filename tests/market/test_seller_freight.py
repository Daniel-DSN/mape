"""Seller-side freight — a real quote where there was a named estimate.

The seam under test is `planning_shipping_cents`: a real quote decides,
and with no quote the ESTIMATE is used but labelled. The whole codebase
refuses to invent a freight figure to make a margin look better; this
module does the same, only labelled — because a floor with no shipping
at all would be worse than an honest rough one.

Also pinned: the diagnosis is only ADOPTABLE with a task id, a
diagnosis and the md5hash the detail call returned. That hash is the
doc's "原封不动" — it proves the diagnosis still describes the state we
diagnosed.
"""

from decimal import Decimal

import pytest

from mape.market.cash_flow import ML_PLANNING_SHIPPING_CENTS
from mape.market.seller_freight import (
    FreightDiagnosis, FreightSuggestion, parse_diagnosis, parse_suggestion,
    planning_shipping_cents,
)


# ── the seam: quote decides, estimate is labelled ──────────────────────

def test_a_real_quote_decides():
    basis = planning_shipping_cents(3500)
    assert basis.cents == 3500
    assert basis.is_quote is True
    assert basis.source == "seller_freight"


def test_without_a_quote_the_named_estimate_is_used_but_marked():
    basis = planning_shipping_cents(None)
    assert basis.cents == ML_PLANNING_SHIPPING_CENTS
    assert basis.is_quote is False
    assert basis.source == "planning_estimate"


def test_a_zero_quote_is_not_a_quote():
    """0 could mean free shipping or a missing number; the DS flow
    already treats 0 as 'unknown' for freight, and this keeps one rule
    for both sides."""
    assert planning_shipping_cents(0).is_quote is False
    assert planning_shipping_cents(None).cents == \
        planning_shipping_cents(0).cents


def test_the_summary_says_which_kind_it_is():
    """A cost that does not announce its own provenance becomes a
    quote by the time it reaches a report."""
    assert "COTA" in planning_shipping_cents(3500).summary
    assert "ESTIMATIVA" in planning_shipping_cents(None).summary


def test_the_estimate_is_the_one_the_cash_flow_uses():
    """One constant. If these ever diverge, a report and a floor would
    quote different shipping for the same product."""
    assert planning_shipping_cents(None).cents == ML_PLANNING_SHIPPING_CENTS


# ── diagnosis parsing ──────────────────────────────────────────────────

def test_parse_reads_the_documented_task_detail():
    raw = {"code": "0", "result": {
        "item_id": "100500", "task_id": "T1", "md5hash": "HASH",
        "suggestion_list": ["reduce package height"],
        "price_diagnosis_problem_desc": ["frete acima do similar"],
        "percent": "12.5", "has_judgment": True,
        "new_logistics_template": True,
    }}
    d = parse_diagnosis(raw)
    assert d.item_id == "100500"
    assert d.task_id == "T1"
    assert d.md5hash == "HASH"
    assert d.suggestions == ["reduce package height"]
    assert d.problems == ["frete acima do similar"]
    assert d.percent == Decimal("12.5")
    assert d.new_logistics_template is True
    assert d.adoptable is True
    assert d.adopt_blocker() == ""


def test_adoption_requires_task_hash_and_a_diagnosis():
    """Without the md5hash the finish call would adopt a diagnosis for a
    state that no longer exists."""
    no_hash = parse_diagnosis({"result": {
        "task_id": "T", "has_judgment": True}})
    assert no_hash.adoptable is False
    assert "md5hash" in no_hash.adopt_blocker()

    no_task = parse_diagnosis({"result": {
        "md5hash": "H", "has_judgment": True}})
    assert no_task.adoptable is False
    assert "task_id" in no_task.adopt_blocker()

    judged = parse_diagnosis({"result": {"has_judgment": False}})
    assert judged.adoptable is False
    assert "diagnóstico" in judged.adopt_blocker()


def test_an_absent_has_judgment_is_not_read_as_nothing_to_adopt():
    """The doc says false means 'there is no task'; absent means the
    field was not sent. Reading absent as false would refuse every
    adoption on a build that simply omits it."""
    assert parse_diagnosis({"result": {"task_id": "T", "md5hash": "H"}}
                           ).adoptable is True


def test_a_missing_envelope_is_an_empty_diagnosis_not_a_crash():
    for raw in ({}, None, {"result": {}}):
        d = parse_diagnosis(raw)
        assert d.adoptable is False
        assert d.adopt_blocker()


def test_a_non_numeric_percent_is_dropped_not_zeroed():
    """percent = 0 would read as 'no improvement'; 'n/a' must not
    become a number."""
    d = parse_diagnosis({"result": {"percent": "n/a", "task_id": "T",
                                    "md5hash": "H"}})
    assert d.percent is None


# ── per-SKU suggestion ─────────────────────────────────────────────────

def test_suggestion_reports_the_platforms_own_claim():
    s = parse_suggestion({"result": {
        "suggestion_list": ["reduce height by 2cm"], "percent": "8.5",
        "new_logistics_template": True,
    }}, sku_id="sku-1")
    assert s.usable is True
    assert "reduce height" in s.suggestion
    assert s.percent == Decimal("8.5")
    assert "+8.5%" in s.summary


def test_a_failed_suggestion_is_not_usable_and_says_why():
    s = parse_suggestion({"result": {
        "error_code": "4001", "error_message": "template shape mismatch",
    }}, sku_id="sku-2")
    assert s.usable is False
    assert "template shape mismatch" in s.summary


def test_no_suggestion_is_neutral_not_an_error():
    s = parse_suggestion({"result": {}}, sku_id="sku-3")
    assert s.usable is False
    assert "sem sugestão" in s.summary
    assert "✗" not in s.summary       # it is not a failure


def test_a_list_of_suggestions_is_joined():
    s = parse_suggestion({"result": {
        "suggestion_list": ["reduce weight", "reduce width"]}}, sku_id="s")
    assert s.suggestion == "reduce weight; reduce width"


def test_the_template_shape_flag_is_carried():
    """The doc warns the old and new template shapes are completely
    different, so a suggestion for the wrong shape is not usable."""
    s = parse_suggestion({"result": {
        "suggestion_list": ["x"], "new_logistics_template": True}}, "s")
    assert s.new_logistics_template is True


def test_the_structures_are_immutable_evidence():
    with pytest.raises(Exception):
        FreightSuggestion(sku_id="a").sku_id = "b"
    with pytest.raises(Exception):
        FreightDiagnosis(task_id="a").task_id = "b"