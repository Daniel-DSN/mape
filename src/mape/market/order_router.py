"""Multi-country order router — the atravessador's global brain.

The model:
1. ONE listing on AliExpress POP → visible in ALL countries
2. Customer from ANY country buys YOUR product
3. The system INSTANTLY finds the cheapest LIVING supplier
   who can deliver to THAT customer's country
4. Places the DS order → product ships directly to the customer
5. Your margin = your listing price − cheapest supplier cost for that country

The key insight (the user's own):
    "nossos anuncios cobrem todos os paises, o sistema é capaz de
    selecionar o fornecedor mais vantajoso para aquela ocasiao
    de compra quando o cliente compra o produto"

This router is PURE LOGIC — no I/O. The runtime feeds it data
(order + supplier options), the router decides.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from .arbitrage import MARGIN_FLOOR_PERCENT
from .cash_flow import POP_COMMISSION_RATE
from .supplier_health import SupplierHealth, SupplierStatus


# ---------------------------------------------------------------------------
# The delivery context: WHERE the customer is
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DeliveryContext:
    """Everything about where the product needs to go."""

    country_code: str
    """Two-letter ISO: BR, US, DE, VN, MA..."""

    city: str = ""
    province: str = ""
    zip_code: str = ""


@dataclass(frozen=True)
class SupplierCandidate:
    """One supplier's offer for delivery to a specific country."""

    product_id: str
    supplier_name: str = ""
    cost_cents: int = 0
    """Cost to deliver to the customer's country."""

    shipping_days: int = 0
    health: SupplierHealth | None = None
    available_units: int | None = None
    """Units the supplier can ship; None = unknown (dropship with
    no stock feed — allowed, but flagged for the margin rules)."""

    deliverable: bool = True
    """False when NO delivery option exists to the destination
    (ds.freight.query answered nothing for this supplier+SKU).
    A cheap supplier who can't deliver is NOT a candidate."""
    logistics_code: str = ""
    """The chosen delivery option (freight) — carried for the order."""
    freight_cents: int = 0
    min_delivery_days: int = 0
    max_delivery_days: int = 0
    sku_id: str = ""
    """The variant this candidate quotes for."""

    @property
    def is_buyable(self) -> bool:
        return self.health is None or self.health.is_buyable

    @property
    def trust(self) -> float:
        if self.health is None:
            return 0.0
        if self.health.status == SupplierStatus.DEAD:
            return 0.0
        import math
        base = self.health.health_score * math.log1p(
            self.health.orders_count
        )
        if self.health.status == SupplierStatus.WARNING:
            return base * 0.5
        return base


@dataclass(frozen=True)
class RoutingDecision:
    """The router's verdict for ONE order."""

    selected: SupplierCandidate | None
    """The chosen supplier — None if nobody can deliver."""

    alternatives: tuple[SupplierCandidate, ...] = ()
    """Other viable suppliers, sorted by cost."""

    rejected: tuple[SupplierCandidate, ...] = ()
    """Suppliers eliminated (dead or too expensive)."""

    savings_cents: int = 0
    """What the routing saved vs the most expensive viable option."""

    @property
    def routed(self) -> bool:
        return self.selected is not None


# ---------------------------------------------------------------------------
# The multi-country price optimizer
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CountryPricing:
    """The optimal listing price for one country's market."""

    country_code: str
    local_retail_cents: int
    """Average retail price in this market (competitor analysis)."""

    supplier_cost_cents: int
    """Cheapest living supplier cost for delivery to this country."""

    suggested_price_cents: int
    """What you should list at — competitive but profitable."""

    margin_cents: int
    """Your expected profit per sale in this market."""

    commission_rate: Decimal = POP_COMMISSION_RATE
    """AliExpress POP commission — from cash_flow.FEES, never a copy."""

    margin_floor_percent: Decimal = MARGIN_FLOOR_PERCENT
    """The 9-laws floor (MARGIN_FLOOR_PERCENT) this market must clear."""

    @property
    def is_viable(self) -> bool:
        """Viable when margin > the shared margin floor of the price."""
        if self.suggested_price_cents == 0:
            return False
        return self.margin_cents > int(
            Decimal(self.suggested_price_cents)
            * (self.margin_floor_percent / Decimal("100"))
        )


@dataclass(frozen=True)
class GlobalListing:
    """A product listed for ALL countries with per-country pricing."""

    product_id: str
    title: str
    base_cost_cents: int
    """The cheapest supplier cost globally (your floor)."""

    country_pricing: dict[str, CountryPricing] = field(default_factory=dict)
    """country_code → optimal price for that market."""

    @property
    def viable_countries(self) -> list[str]:
        return sorted(
            code for code, cp in self.country_pricing.items()
            if cp.is_viable
        )

    @property
    def best_margin_country(self) -> str | None:
        if not self.country_pricing:
            return None
        viable = {
            code: cp for code, cp in self.country_pricing.items() if cp.is_viable
        }
        if not viable:
            return None
        return max(viable, key=lambda c: viable[c].margin_cents)


# ---------------------------------------------------------------------------
# The ROUTER (pure logic)
# ---------------------------------------------------------------------------


class MultiCountryRouter:
    """Routes each order to the cheapest LIVING supplier for that destination."""

    @staticmethod
    def route(
        delivery: DeliveryContext,
        candidates: list[SupplierCandidate],
        quantity: int = 1,
    ) -> RoutingDecision:
        """Select the best supplier for one order.

        Selection rules (in order):
        1. Must DELIVER to the destination — no freight option, no
           candidate, no matter the price (a cheap supplier who
           can't ship there is not a supplier for THIS order)
        2. Must be ALIVE (health check — dead = never)
        3. Must have STOCK for the quantity (when known — None is
           dropship-unknown and stays eligible)
        4. Cheapest cost wins (cost = product + freight — the
           candidate's cost_cents carries what it costs to DELIVER)
        5. Within 10% of cheapest, highest trust wins
        """
        if not candidates:
            return RoutingDecision(selected=None)

        rejected: list[SupplierCandidate] = []
        eligible: list[SupplierCandidate] = []
        for candidate in candidates:
            if not candidate.deliverable:
                rejected.append(candidate)
                continue
            if not candidate.is_buyable:
                rejected.append(candidate)
                continue
            if (
                candidate.available_units is not None
                and candidate.available_units < quantity
            ):
                rejected.append(candidate)
                continue
            eligible.append(candidate)

        if not eligible:
            # Nobody passes — report the cheapest rejected for the
            # caller's diagnosis, but NO selection: a forced pick
            # ships nothing.
            cheapest = (
                min(candidates, key=lambda c: c.cost_cents)
                if candidates else None
            )
            return RoutingDecision(selected=None, rejected=tuple(rejected))

        # Sort by cost
        sorted_alive = sorted(eligible, key=lambda c: c.cost_cents)

        cheapest = sorted_alive[0]
        threshold = cheapest.cost_cents * 1.10  # within 10%

        near_cheapest = [c for c in sorted_alive if c.cost_cents <= threshold]

        # Among near-cheapest, the most trustworthy wins
        selected = max(near_cheapest, key=lambda c: c.trust) if near_cheapest else cheapest

        most_expensive = sorted_alive[-1]
        savings = most_expensive.cost_cents - selected.cost_cents

        return RoutingDecision(
            selected=selected,
            alternatives=tuple(
                c for c in sorted_alive if c != selected
            ),
            rejected=tuple(rejected),
            savings_cents=savings,
        )

    @staticmethod
    def optimize_pricing(
        retail_prices: dict[str, int],
        supplier_costs: dict[str, int],
        commission_rate: Decimal = POP_COMMISSION_RATE,
        floor_percent: Decimal = MARGIN_FLOOR_PERCENT,
    ) -> GlobalListing:
        """Calculate the optimal listing price for EACH country.

        The pricing formula:
          suggested = max(retail_avg * 0.90, supplier_cost * 2.0)
          → 10% below local retail (competitive)
          → but never less than 2x the supplier cost (profitable)
          → margin must clear the shared floor after commission
        """
        pricing = {}
        for country in set(retail_prices) | set(supplier_costs):
            retail = retail_prices.get(country, 0)
            cost = supplier_costs.get(country, 0)
            if cost == 0:
                continue  # nobody delivers there

            # The competitive price: 10% below local retail
            competitive = int(Decimal(retail) * Decimal("0.90"))
            # The profitable floor: never sell below 2x cost
            profitable = cost * 2
            # Take the higher (must be both competitive AND profitable)
            suggested = max(competitive, profitable)

            commission = int(Decimal(suggested) * commission_rate)
            margin = suggested - cost - commission

            pricing[country] = CountryPricing(
                country_code=country,
                local_retail_cents=retail,
                supplier_cost_cents=cost,
                suggested_price_cents=suggested,
                margin_cents=margin,
                commission_rate=commission_rate,
                margin_floor_percent=floor_percent,
            )

        return GlobalListing(
            product_id="",  # caller fills
            title="",  # caller fills
            base_cost_cents=min(supplier_costs.values()) if supplier_costs else 0,
            country_pricing=pricing,
        )
