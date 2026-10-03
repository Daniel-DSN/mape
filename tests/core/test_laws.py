"""The laws — each invariant isolated, plus the severity aggregation.

Every law is proven on its own: the case that fires it, and the case
that passes it. The checkpoint tests then prove the aggregation.
"""

from decimal import Decimal

from mape.core.checkpoint import Verdict, evaluate_checkpoint
from mape.core.formula import SaleSnapshot, compute_margin
from mape.core.laws import (
    ALL_LAWS,
    CostKnown,
    CostTrusted,
    FraudFree,
    MarginFloor,
    NoDuplicates,
    PriceMatches,
    PricePositive,
    StockAvailable,
)


def _snapshot(**overrides) -> SaleSnapshot:
    """Canonical healthy mug sale at the counter."""
    base = dict(
        sku="MUG-01", channel="counter",
        unit_price_cents=2500, registered_price_cents=2500,
        quantity=1, unit_cost_cents=1200,
        minimum_margin_cents=200, minimum_margin_percent=Decimal("10"),
    )
    base.update(overrides)
    return SaleSnapshot(**base)


def _breakdown(**overrides):
    return compute_margin(_snapshot(**overrides))


# ------------------------------------------------------- law: price_positive
def test_price_positive_quarantines_zero_price():
    checkpoint = evaluate_checkpoint(_snapshot(unit_price_cents=0))
    assert checkpoint.verdict == Verdict.QUARANTINE
    assert any(v.law == "price_positive" for v in checkpoint.violations)


def test_price_positive_passes_healthy_sale():
    assert PricePositive().check(_snapshot(), _breakdown()) is None


# --------------------------------------------------------- law: cost_known
def test_cost_known_demands_recheck_when_cost_missing():
    checkpoint = evaluate_checkpoint(_snapshot(unit_cost_cents=0))
    assert checkpoint.verdict == Verdict.RECHECK
    assert any(v.law == "cost_known" for v in checkpoint.violations)


def test_cost_known_passes_when_cost_exists():
    assert CostKnown().check(_snapshot(), _breakdown()) is None


# ------------------------------------------------------- law: cost_trusted
def test_cost_trusted_detects_supplier_price_change():
    checkpoint = evaluate_checkpoint(_snapshot(
        unit_cost_cents=1500, previous_unit_cost_cents=1200,
    ))
    assert checkpoint.verdict == Verdict.RECHECK
    violation = next(
        v for v in checkpoint.violations if v.law == "cost_trusted")
    assert "1200 -> 1500" in violation.detail


def test_cost_trusted_passes_when_cost_stable():
    snapshot = _snapshot(previous_unit_cost_cents=1200)
    assert CostTrusted().check(snapshot, _breakdown()) is None


def test_cost_trusted_passes_without_previous():
    assert CostTrusted().check(_snapshot(), _breakdown()) is None


# ------------------------------------------------------ law: price_matches
def test_price_matches_detects_divergence():
    checkpoint = evaluate_checkpoint(_snapshot(
        unit_price_cents=1990,  # charged != registered 2500
    ))
    assert checkpoint.verdict == Verdict.RECHECK
    assert any(v.law == "price_matches" for v in checkpoint.violations)


def test_price_matches_passes_when_identical():
    assert PriceMatches().check(_snapshot(), _breakdown()) is None


def test_price_matches_skips_when_registered_unknown():
    # No registered price: the law cannot judge — silence.
    assert PriceMatches().check(
        _snapshot(registered_price_cents=0), _breakdown()) is None


# --------------------------------------------------- law: stock_available
def test_stock_available_demands_recheck_on_shortage():
    checkpoint = evaluate_checkpoint(_snapshot(
        channel="marketplace", stock_available=0, quantity=1,
    ))
    assert checkpoint.verdict == Verdict.RECHECK
    assert any(v.law == "stock_available" for v in checkpoint.violations)


def test_stock_available_passes_when_none_means_dropship():
    """None = the check does not apply (supplier holds the goods)."""
    assert StockAvailable().check(_snapshot(stock_available=None), _breakdown()) is None


# ------------------------------------------------------- law: margin_floor
def test_margin_floor_quarantines_prejuizo():
    """Price 10.00, cost 12.00: real loss — the sacred law speaks."""
    checkpoint = evaluate_checkpoint(_snapshot(unit_price_cents=1000))
    assert checkpoint.verdict == Verdict.QUARANTINE
    violation = next(
        v for v in checkpoint.violations if v.law == "margin_floor")
    assert "absolute floor" in violation.detail


def test_margin_floor_quarantines_thin_margin_by_percent():
    """R$ 100.00 sale, cost R$ 90.00: margin 10% — passes the absolute
    floor (R$ 2.00) but VIOLATES the marketplace percent floor (15%).
    The most restrictive wins."""
    checkpoint = evaluate_checkpoint(_snapshot(
        channel="marketplace",
        unit_price_cents=10000, registered_price_cents=10000,
        unit_cost_cents=9000,
        minimum_margin_cents=200,
        minimum_margin_percent=Decimal("15"),
    ))
    assert checkpoint.verdict == Verdict.QUARANTINE
    violation = next(
        v for v in checkpoint.violations if v.law == "margin_floor")
    assert "percent floor" in violation.detail


def test_margin_floor_passes_at_exactly_the_floor():
    """Margin EXACTLY at the floor passes — quarantine is for BELOW."""
    breakdown = compute_margin(_snapshot(
        unit_price_cents=1400,  # 1400 - 1200 = 200 = the floor exactly
    ))
    assert MarginFloor().check(_snapshot(unit_price_cents=1400), breakdown) is None


def test_margin_floor_disabled_when_floors_are_zero():
    """Floors at zero (explicitly disabled): only real loss is left for
    other laws; the floor stays silent."""
    breakdown = compute_margin(_snapshot(
        unit_price_cents=2500,
        minimum_margin_cents=0, minimum_margin_percent=Decimal("0"),
    ))
    assert MarginFloor().check(
        _snapshot(
            minimum_margin_cents=0,
            minimum_margin_percent=Decimal("0"),
        ),
        breakdown,
    ) is None


# --------------------------------------------------------- law: fraud_free
def test_fraud_flag_quarantines_immediately():
    """The research: fraud_risk_detected means CANCEL. No recheck."""
    checkpoint = evaluate_checkpoint(_snapshot(fraud_flagged=True))
    assert checkpoint.verdict == Verdict.QUARANTINE
    violation = next(
        v for v in checkpoint.violations if v.law == "fraud_free")
    assert "cancellation" in violation.detail


def test_fraud_free_passes_clean_order():
    assert FraudFree().check(_snapshot(), _breakdown()) is None


# ----------------------------------------------------- law: no_duplicates
def test_duplicate_order_is_discarded():
    checkpoint = evaluate_checkpoint(_snapshot(
        external_order_id="ORDER-42", duplicate_order=True,
    ))
    assert checkpoint.verdict == Verdict.DISCARD
    assert any(v.law == "no_duplicates" for v in checkpoint.violations)


def test_no_duplicates_passes_first_arrival():
    assert NoDuplicates().check(_snapshot(), _breakdown()) is None


# ------------------------------------------------------ the chain + severity
def test_the_chain_has_nine_laws():
    codes = {law.code for law in ALL_LAWS}
    assert codes == {
        "price_positive", "cost_known", "cost_trusted", "price_matches",
        "stock_available", "shipping_cost_known", "margin_floor",
        "fraud_free", "no_duplicates",
    }


def test_quarantine_beats_recheck_beats_discard():
    """Severity aggregation: a duplicate that ALSO has no cost reports
    both violations; QUARANTINE would win if present, RECHECK beats
    DISCARD. Here: cost_known(RECHECK) + no_duplicates(DISCARD) → RECHECK."""
    checkpoint = evaluate_checkpoint(_snapshot(
        unit_cost_cents=0,
        external_order_id="DUP-1", duplicate_order=True,
    ))
    assert checkpoint.verdict == Verdict.RECHECK
    assert {v.law for v in checkpoint.violations} == {
        "cost_known", "no_duplicates",
    }


def test_fraud_beats_everything():
    """Fraud + duplicate + thin margin: the verdict is QUARANTINE —
    the evidence carries all three."""
    checkpoint = evaluate_checkpoint(_snapshot(
        fraud_flagged=True,
        duplicate_order=True,
        unit_price_cents=1000,  # below floor
    ))
    assert checkpoint.verdict == Verdict.QUARANTINE
    assert {v.law for v in checkpoint.violations} == {
        "fraud_free", "no_duplicates", "margin_floor", "price_matches",
    }
