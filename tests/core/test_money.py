"""Money — the cents boundary.

The marketplace APIs return floats (``50`` meaning R$ 50.00, ``446.7``
meaning R$ 446.70). Everything inside Mape is integer cents. These tests
prove the conversion is exact, half-up, and drift-free.
"""

from decimal import Decimal

from mape.core.money import format_brl, from_cents, to_cents


def test_converts_integer_amounts():
    assert to_cents(50) == 5000


def test_converts_float_amounts_from_the_api():
    # Real value from the ML orders doc: unit_price 446.7 (MXN example)
    assert to_cents(446.7) == 44670


def test_converts_string_amounts():
    assert to_cents("25.00") == 2500


def test_rounds_half_up_like_commerce():
    assert to_cents("0.005") == 1      # half-up: rounds to the seller's favor
    assert to_cents("12.345") == 1235  # 1234.5 -> 1235


def test_never_drifts():
    # The classic float trap: 0.1 + 0.2
    assert to_cents(0.1) + to_cents(0.2) == to_cents(0.3) == 30


def test_from_cents_displays_two_decimals():
    assert from_cents(2500) == Decimal("25.00")
    assert from_cents(5) == Decimal("0.05")


def test_format_brl():
    assert format_brl(2500) == "R$ 25.00"
    assert format_brl(0) == "R$ 0.00"
    assert format_brl(-1040) == "R$ -10.40"


# ── parse_money_cents: money from the WILD ─────────────────────────────

from mape.core.money import parse_money_cents


class TestParseMoneyCents:
    def test_live_brazilian_formatted_threshold(self):
        """The live free_shipping_threshold (2026-10-09, BR)."""
        assert parse_money_cents("R$0,00") == 0
        assert parse_money_cents("R$24,00") == 2400

    def test_doc_formatted_fee(self):
        assert parse_money_cents("US $172.71") == 17271

    def test_thousands_separators_both_conventions(self):
        assert parse_money_cents("R$ 1.234,56") == 123456
        assert parse_money_cents("US $1,234.56") == 123456

    def test_machine_shapes_still_work(self):
        assert parse_money_cents(24.0) == 2400
        assert parse_money_cents("172.71") == 17271
        assert parse_money_cents(50) == 5000

    def test_double_encoded_wholesale_price(self):
        """The doc's wholesale tiers carry "\"5.78\""."""
        assert parse_money_cents('"5.78"') == 578

    def test_garbage_is_zero_never_a_crash(self):
        assert parse_money_cents(None) == 0
        assert parse_money_cents("") == 0
        assert parse_money_cents("grátis") == 0
        assert parse_money_cents("N/A") == 0
