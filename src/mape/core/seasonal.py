"""Seasonal analysis — trend scoring by time of year.

Some products spike at specific times (Natal, Dia das Mães, volta às
aulas). This module adjusts a trend's score based on the current
month, so the aggregator boosts what's hot NOW and cools what's hot
in December.

Pure logic: months in, multipliers out. The trends aggregator applies
the multipliers.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date


# Brazilian retail calendar — months are 1-12.
# Each entry: month → keywords that spike in that month.
# The multiplier caps at 2.0 (a trend perfectly in season gets ×2).
_SEASONAL_KEYWORDS: dict[int, list[str]] = {
    1: ["termica", "guarda chuva", "cobertor", "blusa frio", "moletom"],
    2: ["carnaval", "abada", "fantasia", "confete", "serpentina"],
    3: ["volta as aulas", "mochila", "caderno", "estojo", "caneta", "escolar"],
    4: ["pascoa", "ovo pascoa", "chocolate pascoa"],
    5: ["dia das maes", "presente mae", "perfume mae", "dia dos namorados"],
    6: ["dia dos namorados", "festa junina", "junino", "bandeirinha", "churrasco"],
    7: ["festa julina", "ferias", "praia", "piscina", "bikini", "verao"],
    8: ["dia dos pais", "presente pai", "ferias", "praia"],
    9: ["primavera", "volta as aulas", "flor", "jardim"],
    10: ["dia das criancas", "brinquedo", "halloween", "dias das criancas"],
    11: ["black friday", "promocao", "natal", "papai noel", "piso natal"],
    12: ["natal", "papai noel", "presente natal", "ceia", "arvore natal", "ano novo", "reveillon"],
}


def seasonal_multiplier(keyword: str, month: int) -> float:
    """Score boost for a keyword in a given month.

    Returns:
        1.0 = neutral (no seasonal signal)
        up to 2.0 = strong seasonal match (keyword listed for this month)
        0.5 = anti-seasonal (keyword is hot in another month, not this one)

    The multiplier is proportional to how close the current month is to
    the keyword's peak month: exact month = 2.0, one month away = 1.5,
    two months = 1.25, else 0.5 (decay).
    """
    keyword = keyword.lower().strip()
    month = int(month)
    if not 1 <= month <= 12:
        raise ValueError(f"month must be 1-12, got {month}")

    peak_months = [
        m for m, kws in _SEASONAL_KEYWORDS.items()
        if any(kw in keyword or keyword in kw for kw in kws)
    ]
    if not peak_months:
        return 1.0  # no seasonal signal — neutral

    # Distance from the current month to the nearest peak (circular)
    def month_distance(a: int, b: int) -> int:
        d = abs(a - b)
        return min(d, 12 - d)  # December→January is 1, not 11

    nearest = min(month_distance(month, peak) for peak in peak_months)
    if nearest == 0:
        return 2.0
    if nearest == 1:
        return 1.5
    if nearest == 2:
        return 1.25
    return 0.5  # far from peak — cool it down


@dataclass(frozen=True)
class SeasonalReport:
    """The seasonal reading of one trend keyword."""

    keyword: str
    month: int
    multiplier: float
    peak_months: list[int]
    """When this keyword sells best."""


def seasonal_report(keyword: str, month: int) -> SeasonalReport:
    """Full seasonal analysis for a keyword."""
    keyword_lower = keyword.lower().strip()
    peaks = [
        m for m, kws in _SEASONAL_KEYWORDS.items()
        if any(kw in keyword_lower or keyword_lower in kw for kw in kws)
    ]
    return SeasonalReport(
        keyword=keyword,
        month=month,
        multiplier=seasonal_multiplier(keyword, month),
        peak_months=sorted(peaks),
    )


def is_seasonal(keyword: str) -> bool:
    """True if the keyword has any seasonal pattern at all."""
    return bool(seasonal_report(keyword, 1).peak_months)


def today_multiplier(keyword: str, today: date | None = None) -> float:
    """Convenience: the multiplier for today's month."""
    month = (today or date.today()).month
    return seasonal_multiplier(keyword, month)
