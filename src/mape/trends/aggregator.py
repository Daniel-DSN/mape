"""TrendAggregator — combines multi-marketplace trends into one signal.

Pure logic: takes lists of TrendKeyword (from any number of sources)
and produces ConsolidatedTrend objects ranked by signal strength.

The scoring model:
- Appearing in MORE sources is a stronger signal (a trend that ML
  AND Amazon AND Shopee all report is more reliable than ML alone).
- A HIGHER position (lower number) is a stronger signal.
- The 'growth' segment (positions 1–10) signals rising revenue —
  the most actionable for dropship sourcing.

Score formula:
    score = 10 × (1 − avg_position / 50) × source_boost
    source_boost = 1 + (source_count − 1) × 0.2

A keyword at position 1 in three sources scores 10 × 0.98 × 1.4 ≈ 13.7.
A keyword at position 40 in one source scores 10 × 0.20 × 1.0 = 2.0.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from ..core.contracts import ConsolidatedTrend, TrendKeyword, TrendSource
from ..core.seasonal import seasonal_multiplier


def _score(average_position: Decimal, source_count: int) -> Decimal:
    """Signal strength: 0–10+ (multi-source can exceed 10)."""
    base = Decimal(10) * (Decimal(1) - average_position / Decimal(50))
    boost = Decimal(1) + Decimal(source_count - 1) * Decimal("0.2")
    return (base * boost).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _seasonal_adjusted(
    base_score: Decimal, keyword: str, month: int | None
) -> Decimal:
    """Apply the seasonal multiplier to a base score.

    Month comes from `today.month` by default (None = auto). A keyword
    in peak season doubles its score; off-season drops it by half.
    """
    if month is None:
        month = date.today().month
    multiplier = seasonal_multiplier(keyword, month)
    return (base_score * Decimal(str(multiplier))).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


class TrendAggregator:
    """Combines trends from all sources into one ranked signal.

    Usage (wired by the runtime):

        ml_trends = MercadoLivreTranslator(client)  # implements TrendSource
        aggregator = TrendAggregator([ml_trends])    # add more sources later
        for trend in aggregator.top(10):
            print(f"{trend.keyword}: score {trend.trend_score}")
    """

    def __init__(self, sources: list[TrendSource]) -> None:
        self._sources = sources

    def fetch_all(
        self,
        category_id: str | None = None,
        month: int | None = None,
    ) -> list[ConsolidatedTrend]:
        """Fetch from every source and merge into one ranked list.

        The final score is seasonally adjusted: keywords in peak
        season rise, off-season keywords cool down.
        """
        all_keywords: list[TrendKeyword] = []
        for source in self._sources:
            all_keywords.extend(source.fetch_trends(category_id))
        return self.consolidate(all_keywords, month=month)

    def consolidate(
        self,
        keywords: list[TrendKeyword],
        month: int | None = None,
    ) -> list[ConsolidatedTrend]:
        """Merge keywords by term and rank by signal strength."""
        grouped: dict[str, list[TrendKeyword]] = defaultdict(list)
        for kw in keywords:
            # Normalize: lowercase, strip whitespace — "Cadeira Gamer" == "cadeira gamer"
            normalized = kw.keyword.strip().lower()
            grouped[normalized].append(kw)

        trends: list[ConsolidatedTrend] = []
        for keyword, kws in grouped.items():
            positions = [kw.rank_position for kw in kws]
            sources = tuple(sorted({kw.source for kw in kws}))
            segments = tuple(sorted({kw.segment for kw in kws}))
            avg = Decimal(sum(positions)) / Decimal(len(positions))
            best = min(positions)

            base_score = _score(avg, len(sources))
            adjusted = _seasonal_adjusted(base_score, keyword, month)

            trends.append(ConsolidatedTrend(
                keyword=keyword,
                sources=sources,
                best_position=best,
                average_position=avg.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP),
                trend_score=adjusted,
                segments=segments,
            ))

        # Rank: highest score first; tie-break by best position.
        trends.sort(key=lambda t: (-t.trend_score, t.best_position))
        return trends

    def top(
        self,
        limit: int = 10,
        category_id: str | None = None,
        month: int | None = None,
    ) -> list[ConsolidatedTrend]:
        """The strongest signals — what to source first."""
        return self.fetch_all(category_id, month=month)[:limit]

    def growth_opportunities(self, limit: int = 10) -> list[ConsolidatedTrend]:
        """Only 'growth' segment trends — the explosive risers."""
        all_trends = self.fetch_all()
        return [
            t for t in all_trends
            if "growth" in t.segments
        ][:limit]
