"""Market benchmarking — opportunity vs competition, honest math.

The question: "the market sells X for R$ Y — can we win?"

The comparator never invents market data. It compares ONLY numbers
it owns: the supplier cost (AliExpress/local), our minimum viable
price (the formula + the floor), and ONE market price (the operator's
measured intel — the ML search endpoint is app-gated today; until it
opens, the price comes from the operator's browser or an explicit
competitor quote).

For every SKU the benchmark answers:
- Our minimum viable price (the formula — never sell below)
- CAN WE WIN at the market price (the honest gate: market ≥ minimum)
- Headroom: market price − minimum viable (how deep we can undercut)
- The margin kept if we match the market price

Verdict semantics (OUR position, never the competitor's):
- CAN_WIN        market > our minimum viable (margin at market ≥ floor)
- TIGHT_FLOOR    market ≈ our minimum viable (±1 cent of liquid slack)
- CANNOT_COMPETE market < our minimum viable (evaluating this market
                 at that price means losing money — honest refusal)
- UNKNOWN_MARKET no market price measured

The module is pure: no I/O. The runtime feeds the numbers.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from ..core.formula import SaleSnapshot, compute_margin
from ..core.laws import MarginFloors
from .cash_flow import ML_COMMISSION_RATE, ML_PLANNING_SHIPPING_CENTS


class CompetitiveVerdict(str, Enum):
    """Our ability to fight at the market price."""

    CAN_WIN = "can_win"
    TIGHT_FLOOR = "tight_floor"
    CANNOT_COMPETE = "cannot_compete"
    UNKNOWN_MARKET = "unknown_market"
    NO_PRODUCT = "no_product"  # SKU is nowhere — nothing to benchmark


@dataclass(frozen=True)
class BenchmarkResult:
    """One product's competitive X-ray."""

    sku: str
    supplier: str
    cost_cents: int

    minimum_viable_price_cents: int
    """The formula + the floors — never sell below this."""

    market_price_cents: int | None

    verdict: CompetitiveVerdict
    margin_at_market_cents: int | None
    """The margin kept if we charge the market price."""

    margin_at_market_percent: Decimal | None
    headroom_cents: int | None
    """market − minimum viable: depth to undercut (negative when we lose)."""

    flagship_price_cents: int | None
    """The price to list: the market price when competitive, our floor when not."""

    @property
    def summary(self) -> str:
        if self.verdict in (CompetitiveVerdict.UNKNOWN_MARKET, CompetitiveVerdict.NO_PRODUCT):
            return f"{self.sku}: mínimo R$ {self.minimum_viable_price_cents/100:.2f} (mercado não medido)"
        if self.verdict == CompetitiveVerdict.CANNOT_COMPETE:
            return (
                f"{self.sku}: mercado R$ {self.market_price_cents/100:.2f} "
                f"< nosso mínimo R$ {self.minimum_viable_price_cents/100:.2f} "
                f"— NÃO entra (lucro negativo em {abs(self.margin_at_market_cents or 0)/100:.2f})"
            )
        return (
            f"{self.sku}: mercado R$ {self.market_price_cents/100:.2f} | "
            f"mínimo nossos R$ {self.minimum_viable_price_cents/100:.2f} | "
            f"margem no mercado: R$ {(self.margin_at_market_cents or 0)/100:.2f} "
            f"({self.margin_at_market_percent or 0}%)"
        )


def benchmark_product(
    sku: str,
    supplier: str,
    cost_cents: int,
    minimum_viable_price_cents: int,
    market_price_cents: int | None,
    channel_commission_rate: Decimal = ML_COMMISSION_RATE,
    shipping_net_cents: int = ML_PLANNING_SHIPPING_CENTS,
    floors: MarginFloors | None = None,
) -> BenchmarkResult:
    """Ask the law: can we fight at this market price?"""
    floors = floors or MarginFloors()
    minimum = minimum_viable_price_cents

    if market_price_cents is None:
        return BenchmarkResult(
            sku=sku, supplier=supplier, cost_cents=cost_cents,
            minimum_viable_price_cents=minimum, market_price_cents=None,
            verdict=CompetitiveVerdict.UNKNOWN_MARKET,
            margin_at_market_cents=None, margin_at_market_percent=None,
            headroom_cents=None, flagship_price_cents=minimum,
        )

    if market_price_cents < minimum:
        # The market price is BELOW our floor: selling at the market
        # would break the absolute margin floor → CANNOT_COMPETE.
        snapshot = SaleSnapshot(
            sku=sku, channel="mercadolivre",
            unit_price_cents=market_price_cents,
            registered_price_cents=market_price_cents,
            quantity=1, unit_cost_cents=cost_cents,
            commission_cents=int(Decimal(market_price_cents) * channel_commission_rate),
            shipping_cost_cents=shipping_net_cents,
            minimum_margin_cents=floors.minimum_margin_cents,
            minimum_margin_percent=floors.marketplace_percent,
        )
        margin_cents = compute_margin(snapshot).real_margin_cents
        return BenchmarkResult(
            sku=sku, supplier=supplier, cost_cents=cost_cents,
            minimum_viable_price_cents=minimum, market_price_cents=market_price_cents,
            verdict=CompetitiveVerdict.CANNOT_COMPETE,
            margin_at_market_cents=margin_cents, margin_at_market_percent=None,
            headroom_cents=market_price_cents - minimum,
            flagship_price_cents=None,
        )

    # Market tolerates our floor — measure reality at the market price.
    snapshot = SaleSnapshot(
        sku=sku, channel="mercadolivre",
        unit_price_cents=market_price_cents,
        registered_price_cents=market_price_cents,
        quantity=1, unit_cost_cents=cost_cents,
        commission_cents=int(Decimal(market_price_cents) * channel_commission_rate),
        shipping_cost_cents=shipping_net_cents,
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.marketplace_percent,
    )
    breakdown = compute_margin(snapshot)
    margin_cents = breakdown.real_margin_cents
    margin_pct = breakdown.real_margin_percent
    headroom = market_price_cents - minimum

    verdict = (
        CompetitiveVerdict.TIGHT_FLOOR
        if headroom <= 1
        else CompetitiveVerdict.CAN_WIN
    )
    return BenchmarkResult(
        sku=sku, supplier=supplier, cost_cents=cost_cents,
        minimum_viable_price_cents=minimum, market_price_cents=market_price_cents,
        verdict=verdict, margin_at_market_cents=margin_cents,
        margin_at_market_percent=margin_pct, headroom_cents=headroom,
        flagship_price_cents=market_price_cents,
    )


class MarketBenchmark:
    """Batch benchmarking across the whole catalog."""

    @staticmethod
    def batch(
        entries: dict[str, tuple[str, int, int, int | None]],
    ) -> list[BenchmarkResult]:
        """entries: sku → (supplier, cost_cents, minimum_viable_cents, market_price_cents)."""
        return [
            benchmark_product(
                sku=sku, supplier=supplier, cost_cents=cost,
                minimum_viable_price_cents=minimum, market_price_cents=market,
            )
            for sku, (supplier, cost, minimum, market) in sorted(entries.items())
        ]

    @staticmethod
    def winners(results: list[BenchmarkResult]) -> list[BenchmarkResult]:
        """Competitive SKUs only, headroom descending (deep room first)."""
        winnable = [r for r in results if r.verdict == CompetitiveVerdict.CAN_WIN]
        winnable.sort(key=lambda r: -(r.headroom_cents or 0))
        return winnable
