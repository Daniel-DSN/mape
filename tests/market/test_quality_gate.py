"""The quality gate — the marketplace's own verdict on our listings.

What is pinned here:

- `operate_status` 3 (ignored by the seller) does NOT block. The
  platform already recorded a human decision to accept the product; a
  gate that refuses it would overrule that.
- Absence of a diagnosis is not approval. It is reported as unknown and
  publishes — but says so, because a broken quality check must not halt
  a working pipeline either way.
- A gate that RAISES must not take the publisher down with it.
"""

import pytest

from mape.gateway.aliexpress import AliexpressApiError
from mape.market.quality import (
    BEING_CHECKED, BLOCKING_STATUSES, DELISTED, DELETED,
    IGNORED_BY_SELLER, OPTIMIZED, PENDING_OPTIMIZATION,
    ProductDiagnosis, QualityVerdict, gate_many, parse_diagnoses,
    parse_problem_types, publish_gate, queue_gate,
)


# ── parsing, in the doc's exact shape ──────────────────────────────────

def test_parse_reads_the_documented_row():
    raw = {
        "code": "0",
        "result": {"success": True, "total_count": 1,
                   "problematic_product_list": [{
                       "product_title": "Thermal Bottle",
                       "product_id": 100500,
                       "operate_status": 0,
                       "product_impact": "traffic",
                       "main_picture": "https://ae.com/x.jpg",
                       "optimization_suggestion": "Add more main images",
                       "product_problem": {
                           "problem_description": "imagem principal fraca",
                       },
                   }]},
    }
    diagnoses = parse_diagnoses(raw)
    assert len(diagnoses) == 1
    d = diagnoses[0]
    assert d.product_id == "100500"
    assert d.operate_status == PENDING_OPTIMIZATION
    assert d.optimization_suggestion == "Add more main images"
    assert d.problem_description == "imagem principal fraca"
    assert d.needs_work


def test_parse_accepts_the_root_envelope_and_a_lone_object():
    row = {"product_id": 5, "operate_status": 0,
           "optimization_suggestion": "fix"}
    for raw in (
        {"problematic_product_list": [row]},
        {"result": {"problematic_product_list": [row]}},
        row,
    ):
        assert len(parse_diagnoses(raw)) == 1


def test_parse_ignores_rows_without_a_product_id():
    assert parse_diagnoses({"problematic_product_list": [{"title": "x"}]}) == []
    assert parse_diagnoses({}) == []
    assert parse_diagnoses(None) == []


def test_a_non_numeric_status_does_not_crash_the_parser():
    d = parse_diagnoses({"problematic_product_list": [
        {"product_id": 1, "operate_status": "pendente"},
    ]})
    assert d[0].operate_status == OPTIMIZED   # no invented refusal


def test_problem_types_are_read():
    types = parse_problem_types({"product_problem_type_list": [
        {"problem_type": "IMAGE", "problem_description": "imagem ruim"},
    ]})
    assert types[0].problem_type == "IMAGE"
    assert "imagem ruim" in types[0].summary


# ── the gate ───────────────────────────────────────────────────────────

@pytest.mark.parametrize("status", sorted(BLOCKING_STATUSES))
def test_unreviewed_statuses_block(status):
    d = ProductDiagnosis("1", operate_status=status)
    verdict = publish_gate(d)
    assert verdict.publish is False
    assert verdict.known is True
    assert verdict.reason


def test_optimized_publishes():
    verdict = publish_gate(ProductDiagnosis("1", operate_status=OPTIMIZED))
    assert verdict.publish is True
    assert verdict.known is True


def test_ignored_by_the_seller_does_not_block():
    """Status 3 means the seller already looked and accepted. Refusing
    it would overrule a human decision the platform has on record."""
    d = ProductDiagnosis("1", operate_status=IGNORED_BY_SELLER)
    verdict = publish_gate(d)
    assert verdict.publish is True
    assert "decidiu" in verdict.reason or "seller" in verdict.reason


def test_deleted_does_not_silently_publish():
    """4 (deleted) is not in the blocking set on purpose — a deleted
    product cannot be posted anyway — but the gate must not claim the
    platform approved it."""
    verdict = publish_gate(ProductDiagnosis("1", operate_status=DELETED))
    assert verdict.publish is True
    assert "aprov" not in verdict.reason.lower()


def test_no_diagnosis_publishes_but_says_it_is_unknown():
    """A broken quality check must not halt a working pipeline — and
    must never be reported as an approval."""
    verdict = publish_gate(None)
    assert verdict.publish is True
    assert verdict.known is False
    assert "sem diagnóstico" in verdict.reason
    assert "aprov" not in verdict.reason.lower()


def test_the_blocking_reason_carries_the_platforms_own_advice():
    suggestion = "Adicione 5 imagens principais"
    d = ProductDiagnosis(
        "1", operate_status=PENDING_OPTIMIZATION,
        optimization_suggestion=suggestion,
    )
    verdict = publish_gate(d)
    assert verdict.publish is False
    assert suggestion in verdict.reason
    # the advice is carried verbatim, not summarized — it is the
    # platform telling us what to fix
    assert verdict.suggestion == suggestion


# ── the queue gate (one fetch, many lookups) ───────────────────────────

def test_queue_gate_indexes_one_fetch():
    flagged = [ProductDiagnosis("100", operate_status=PENDING_OPTIMIZATION),
               ProductDiagnosis("200", operate_status=OPTIMIZED)]
    gate = queue_gate(flagged)
    assert gate("100").publish is False
    assert gate("200").publish is True


def test_a_product_outside_the_queue_is_unknown_not_approved():
    gate = queue_gate([ProductDiagnosis("100")])
    verdict = gate("999")
    assert verdict.publish is True
    assert verdict.known is False
    # absence is not a pass
    assert "não" in verdict.reason.lower()


def test_gate_many_is_the_per_product_shape():
    verdicts = gate_many([ProductDiagnosis("1", operate_status=0)])
    assert set(verdicts) == {"1"}


# ── the publisher integration ──────────────────────────────────────────

class _Factory:
    """The minimal ListingFactory surface the gate touches."""

    def __init__(self, gate):
        from mape.designer.listing_factory import ListingFactory
        self._quality_gate = gate
        self.factory = ListingFactory

    def run(self, factory, pid):
        return factory._run_quality_gate(pid)


def test_no_gate_configured_means_no_verdict():
    from mape.designer.listing_factory import ListingFactory

    factory = ListingFactory(client=object())
    assert factory._run_quality_gate("1") == ("", "")


def test_a_blocking_gate_is_reported_not_raised():
    from mape.designer.listing_factory import ListingFactory

    gate = queue_gate([ProductDiagnosis(
        "1", operate_status=PENDING_OPTIMIZATION,
        optimization_suggestion="mais imagens",
    )])
    factory = ListingFactory(client=object(), quality_gate=gate)
    label, reason = factory._run_quality_gate("1")
    assert label == "blocked"
    assert "mais imagens" in reason


def test_a_gate_that_explodes_does_not_take_the_pipeline_down():
    """A broken quality check is an unknown, not an outage. The
    alternative — the gate halting every listing — is worse than no
    gate at all, and would make people bypass the gate entirely."""
    from mape.designer.listing_factory import ListingFactory

    def exploding_gate(product_id):
        raise AliexpressApiError("SYSTEM_ERROR", category="SYSTEM")

    factory = ListingFactory(client=object(), quality_gate=exploding_gate)
    label, reason = factory._run_quality_gate("1")
    assert label == "unknown"
    assert "falhou" in reason


def test_a_gate_returning_none_is_treated_as_no_opinion():
    from mape.designer.listing_factory import ListingFactory

    factory = ListingFactory(client=object(), quality_gate=lambda pid: None)
    assert factory._run_quality_gate("1") == ("", "")


def test_a_verdict_object_without_attributes_still_publishes():
    """Duck-typed verdicts from a caller must not crash the publisher."""
    from mape.designer.listing_factory import ListingFactory

    class _V:
        publish = True

    factory = ListingFactory(client=object(), quality_gate=lambda pid: _V())
    label, reason = factory._run_quality_gate("1")
    assert label == "publish"
    assert reason == ""


def test_the_verdict_is_immutable_evidence():
    with pytest.raises(Exception):
        QualityVerdict(publish=True).publish = False