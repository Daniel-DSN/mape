"""Tests for seasonal analysis.

Covers:
1. Peak month detection for Brazilian retail calendar
2. Multiplier gradient: exact, ±1, ±2, far
3. Circular year (December → January = distance 1)
4. Neutral keywords (no seasonal signal)
5. Case insensitivity and partial matching
6. Invalid month rejection
"""

import pytest

from mape.core.seasonal import (
    is_seasonal,
    seasonal_multiplier,
    seasonal_report,
    today_multiplier,
)


class TestPeakDetection:
    def test_natal_peaks_in_december(self):
        assert seasonal_multiplier("arvore natal", 12) == 2.0

    def test_volta_as_aulas_peaks_in_march(self):
        assert seasonal_multiplier("mochila escolar", 3) == 2.0

    def test_black_friday_peaks_in_november(self):
        assert seasonal_multiplier("black friday promocao", 11) == 2.0

    def test_dia_das_maes_peaks_in_may(self):
        assert seasonal_multiplier("presente dia das maes", 5) == 2.0

    def test_carnaval_peaks_in_february(self):
        assert seasonal_multiplier("abada carnaval", 2) == 2.0

    def test_festa_junina_peaks_in_june(self):
        assert seasonal_multiplier("festa junina bandeirinha", 6) == 2.0


class TestMultiplierGradient:
    def test_one_month_before_peak(self):
        # reveillon: peak Dec only; November is 1 away → 1.5
        # (keywords contendo "natal" tambem pico em novembro — Black Friday —
        #  por isso usamos keyword exclusiva de dezembro neste teste)
        assert seasonal_multiplier("reveillon", 11) == 1.5

    def test_two_months_before_peak(self):
        assert seasonal_multiplier("reveillon", 10) == 1.25

    def test_far_from_peak_cools_down(self):
        assert seasonal_multiplier("presente natal", 6) == 0.5

    def test_after_peak_one_month(self):
        # January after December natal → distance 1
        assert seasonal_multiplier("papai noel", 1) == 1.5

    def test_neutral_keyword_untouched(self):
        assert seasonal_multiplier("cadeira gamer", 6) == 1.0

    def test_generic_keyword_neutral_all_year(self):
        for month in range(1, 13):
            assert seasonal_multiplier("ferragem parafuso", month) == 1.0


class TestCircularYear:
    def test_december_to_january_is_one(self):
        # "arvore natal" in January: peak Dec, distance 1 → 1.5
        assert seasonal_multiplier("arvore natal", 1) == 1.5

    def test_january_to_february_carnaval(self):
        # carnaval peaks Feb; January is 1 away
        assert seasonal_multiplier("fantasia carnaval", 1) == 1.5


class TestMatching:
    def test_case_insensitive(self):
        assert seasonal_multiplier("ÁRVORE NATAL", 12) == 2.0

    def test_partial_keyword_match(self):
        # "natal" alone matches all natal-related entries
        assert seasonal_multiplier("natal", 12) == 2.0

    def test_report_lists_all_peak_months(self):
        # "volta as aulas" appears in March AND September
        report = seasonal_report("mochila volta as aulas", 6)
        assert 3 in report.peak_months
        assert 9 in report.peak_months

    def test_is_seasonal_detection(self):
        assert is_seasonal("ovo pascoa") is True
        assert is_seasonal("parafuso inox") is False


class TestValidation:
    def test_month_zero_rejected(self):
        with pytest.raises(ValueError):
            seasonal_multiplier("qualquer", 0)

    def test_month_thirteen_rejected(self):
        with pytest.raises(ValueError):
            seasonal_multiplier("qualquer", 13)


class TestToday:
    def test_today_multiplier_uses_current_month(self):
        import datetime
        # Compare against explicit calculation for today's month
        today = datetime.date.today()
        expected = seasonal_multiplier("presente natal", today.month)
        assert today_multiplier("presente natal", today) == expected
