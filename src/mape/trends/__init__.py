"""Trends — the sourcing compass: what to sell, guided by market signals.

The TrendAggregator combines trend data from every configured
marketplace (ML today; Amazon, Shopee tomorrow) into one ranked
signal. The pipeline's SOURCING stage consumes it to decide WHERE
to look for opportunities.

Architecture: the aggregator is pure logic over TrendKeyword lists.
It never touches the network — each marketplace's translator feeds
it through the core's TrendSource Port.
"""

from .aggregator import TrendAggregator

__all__ = ["TrendAggregator"]
