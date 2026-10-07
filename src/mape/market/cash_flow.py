"""Real cash flow — every cent, every fee, every gap.

The doctrine: "tudo isso tem que ser calculado, até essa comissão
que o aliexpress come, para vermos o que vamos realmente gastar
e o que vamos receber no final."

The calculator answers EXACTLY:
1. How much do I PAY the supplier? (DS cost + payment processing)
2. How much do I RECEIVE from the sale? (sale price − all fees)
3. When does the money arrive? (escrow timeline)
4. How much working capital do I need? (the cash flow gap)
5. What's my NET after everything?

The fee stack (every layer, no hiding):
- AliExpress DS supplier cost     (what you pay upfront)
- Payment processing (DS)          ~2.5% on your purchase
- Marketplace commission (POP)    ~8% on the sale
- Marketplace commission (ML)     ~14% + R$ fixed per sale
- Currency conversion             ~2.5% embedded in FX
- Escrow gap                      7-60 days (capital cost)
- Withdrawal fee                  ~1-2% via Payoneer
- Return provision                ~5% of sales (CDC safety)
- Formula floor                   15% minimum margin
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class Channel(str, Enum):
    """Where you SELL (determines the fee stack)."""

    ALIEXPRESS_POP = "aliexpress_pop"
    MERCADO_LIVRE = "mercado_livre"
    OWN_STORE = "own_store"
    """Your own domain: no marketplace commission, but payment fees."""


# The fee table — honest, from docs and market data
FEES = {
    Channel.ALIEXPRESS_POP: {
        "commission_percent": Decimal("8"),     # ~8% by category
        "fixed_fee_cents": 0,
        "withdrawal_percent": Decimal("1.5"),  # Payoneer/bank
        # HONEST TIMING: depends on buyer behavior + seller level
        # Buyer confirms: ~5-20 days total (delivery + confirm + processing)
        # Auto-timeout: 15-60 days (category dependent)
        # New sellers: longer holds (15-30 days)
        "escrow_days_min": 5,    # buyer confirms fast
        "escrow_days_max": 45,   # auto-timeout worst case
        "escrow_days_typical": 15,  # most common (buyer confirms within a week)
        "label": "AliExpress POP",
    },
    Channel.MERCADO_LIVRE: {
        "commission_percent": Decimal("14"),   # ~14% classic listing
        "fixed_fee_cents": 0,                  # varies, R$0 for classic
        "withdrawal_percent": Decimal("0"),    # free to Brazilian bank
        # ML documented: money available ~14-21 days after sale
        # ML actually releases the money (vendedor recebe) after this period
        "escrow_days_min": 14,
        "escrow_days_max": 21,
        "escrow_days_typical": 17,
        "label": "Mercado Livre",
    },
    Channel.OWN_STORE: {
        "commission_percent": Decimal("0"),   # no marketplace
        "fixed_fee_cents": 0,
        "payment_processing_percent": Decimal("3.99"),  # Mercado Pago
        "withdrawal_percent": Decimal("1"),   # MP withdrawal
        "escrow_days_min": 1,                # instant to 1 day
        "escrow_days_max": 3,
        "escrow_days_typical": 2,
        "label": "Sua Loja Própria",
    },
}

#: The commission RATES (fractions) — the FEES table divided ONCE, so
#: every consumer imports a rate instead of re-dividing the percent.
ML_COMMISSION_RATE = (
    FEES[Channel.MERCADO_LIVRE]["commission_percent"] / Decimal("100")
)
POP_COMMISSION_RATE = (
    FEES[Channel.ALIEXPRESS_POP]["commission_percent"] / Decimal("100")
)

#: The ML domestic shipping ESTIMATE used only for planning floors (the
#: local catalog carries no freight quote). A real quote always beats it;
#: the name marks it as an assumption, never a quote.
ML_PLANNING_SHIPPING_CENTS = 1990


#: The single source of truth for market pricing params:
#: ISO-2 → (currency, language). Adding a market here unlocks it in
#: every context-aware flow; absence raises instead of guessing.
COUNTRY_CURRENCIES: dict[str, tuple[str, str]] = {
    "BR": ("BRL", "pt_BR"),
    "US": ("USD", "en_US"),
    "DE": ("EUR", "de_DE"),
    "PT": ("EUR", "pt_PT"),
    "ES": ("EUR", "es_ES"),
    "FR": ("EUR", "fr_FR"),
    "IT": ("EUR", "it_IT"),
    "GB": ("GBP", "en_GB"),
    "CA": ("CAD", "en_CA"),
    "MX": ("MXN", "es_MX"),
    "AR": ("ARS", "es_AR"),
    "CL": ("CLP", "es_CL"),
    "CO": ("COP", "es_CO"),
    "PE": ("PEN", "es_PE"),
    "AU": ("AUD", "en_AU"),
    "JP": ("JPY", "ja_JP"),
    "NL": ("EUR", "nl_NL"),
    "BE": ("EUR", "fr_BE"),
    "CH": ("CHF", "de_CH"),
    "SE": ("SEK", "sv_SE"),
}


@dataclass(frozen=True)
class CashFlowResult:
    """The complete financial X-ray of ONE sale."""

    # Revenue side
    sale_price_cents: int
    """What the customer pays you."""

    channel: str
    """Where you sell."""

    # Every fee, itemized
    marketplace_commission_cents: int
    """What the platform takes from the sale."""

    payment_processing_cents: int
    """What the payment processor takes (if selling on own store)."""

    # Cost side
    supplier_cost_cents: int
    """What you pay the DS supplier for the PRODUCT (freight is the
    separate `freight_cents` when a real quote exists)."""

    supplier_payment_fee_cents: int
    """FX/payment fee on your purchase (~2.5% of the LANDED cost)."""

    # Results
    gross_margin_cents: int
    """sale_price − supplier_cost (before fees)."""

    net_margin_cents: int
    """After EVERY fee — what's left in your pocket."""

    net_margin_percent: Decimal
    """net_margin ÷ sale_price."""

    # Cash flow timing
    pay_supplier_day: int
    """Day you pay the supplier (always day 0)."""

    receive_payment_day_min: int
    """Earliest day you receive the money (escrow release)."""

    receive_payment_day_max: int
    """Latest day (timeout auto-confirm)."""

    capital_gap_days: int
    """Days your money is floating (receive − pay)."""

    working_capital_cents: int
    """How much YOU front per sale (supplier cost + fees)."""

    # Provisions (the honest reserves)
    return_provision_cents: int
    """5% reserved for CDC returns."""

    withdrawal_fee_cents: int
    """Cost to get money to your bank."""

    final_pocket_cents: int
    """After withdrawal fee and return provision — THE real number."""

    freight_cents: int = 0
    """The REAL freight quote included in the cost (0 = none quoted —
    never a fabricated estimate)."""

    landed_cost_cents: int = 0
    """supplier_cost + freight — the actual acquisition cost the fee
    and margin math above already use."""

    @property
    def summary(self) -> str:
        return (
            f"Vende R$ {self.sale_price_cents / 100:.2f} | "
            f"Custa R$ {self.supplier_cost_cents / 100:.2f} | "
            f"Taxas R$ {(self.marketplace_commission_cents + self.payment_processing_cents + self.supplier_payment_fee_cents + self.withdrawal_fee_cents) / 100:.2f} | "
            f"Bolso R$ {self.final_pocket_cents / 100:.2f} "
            f"({self.net_margin_percent}%)"
        )


def calculate_cash_flow(
    sale_price_cents: int,
    supplier_cost_cents: int,
    channel: Channel = Channel.MERCADO_LIVRE,
    return_rate_percent: Decimal = Decimal("5"),
    freight_cents: int = 0,
) -> CashFlowResult:
    """The complete calculation: every cent, every fee, every timing.

    `freight_cents` is the REAL quoted delivery cost (ds.freight.query)
    when the caller has one; it joins the supplier cost into the
    LANDED cost every fee and margin uses. Omitted → 0, never an
    invented estimate.

    The return_rate_percent is a provision for CDC returns (Brazilian
    law: 7-day right of regret). 5% is the honest market default.
    """
    fees = FEES[channel]
    landed_cost = int(supplier_cost_cents) + int(freight_cents or 0)

    # ── REVENUE SIDE (what you get from the sale) ─────────────────
    marketplace_commission = int(
        Decimal(sale_price_cents) * fees["commission_percent"] / Decimal(100)
    )
    payment_processing = int(
        Decimal(sale_price_cents)
        * fees.get("payment_processing_percent", Decimal("0"))
        / Decimal(100)
    )

    # ── COST SIDE (what you pay upfront) ──────────────────────────
    # DS landed cost + payment processing fee (~2.5% on your purchase)
    supplier_payment_fee = int(Decimal(landed_cost) * Decimal("0.025"))

    # ── MARGINS ─────────────────────────────────────────────────────
    gross_margin = sale_price_cents - landed_cost
    net_margin = (
        sale_price_cents
        - marketplace_commission
        - payment_processing
        - landed_cost
        - supplier_payment_fee
    )
    net_margin_pct = (
        Decimal(net_margin) / Decimal(sale_price_cents) * Decimal(100)
        if sale_price_cents
        else Decimal("0")
    ).quantize(Decimal("0.01"))

    # ── CASH FLOW TIMING ───────────────────────────────────────────
    pay_day = 0  # you pay the supplier immediately
    receive_min = fees["escrow_days_min"]
    receive_max = fees["escrow_days_max"]
    gap = receive_max  # worst case for capital planning
    working_capital = landed_cost + supplier_payment_fee

    # ── PROVISIONS & FINAL POCKET ──────────────────────────────────
    return_provision = int(
        Decimal(sale_price_cents) * return_rate_percent / Decimal("100")
    )
    withdrawal_fee = int(
        Decimal(net_margin) * fees["withdrawal_percent"] / Decimal(100)
    )
    final_pocket = net_margin - withdrawal_fee - return_provision

    return CashFlowResult(
        sale_price_cents=sale_price_cents,
        channel=fees["label"],
        marketplace_commission_cents=marketplace_commission,
        payment_processing_cents=payment_processing,
        supplier_cost_cents=supplier_cost_cents,
        supplier_payment_fee_cents=supplier_payment_fee,
        gross_margin_cents=gross_margin,
        net_margin_cents=net_margin,
        net_margin_percent=net_margin_pct,
        pay_supplier_day=pay_day,
        receive_payment_day_min=receive_min,
        receive_payment_day_max=receive_max,
        capital_gap_days=gap,
        working_capital_cents=working_capital,
        return_provision_cents=return_provision,
        withdrawal_fee_cents=withdrawal_fee,
        final_pocket_cents=final_pocket,
        freight_cents=int(freight_cents or 0),
        landed_cost_cents=landed_cost,
    )


def calculate_monthly_cash_flow(
    sale_price_cents: int,
    supplier_cost_cents: int,
    monthly_sales: int,
    channel: Channel = Channel.MERCADO_LIVRE,
    freight_cents: int = 0,
) -> dict:
    """The monthly view: total revenue, total costs, working capital needed."""
    per_sale = calculate_cash_flow(
        sale_price_cents, supplier_cost_cents, channel,
        freight_cents=freight_cents,
    )
    fees = FEES[channel]

    total_revenue = sale_price_cents * monthly_sales
    total_supplier_cost = (
        per_sale.landed_cost_cents + per_sale.supplier_payment_fee_cents
    ) * monthly_sales
    total_fees = (
        (per_sale.marketplace_commission_cents
         + per_sale.payment_processing_cents
         + per_sale.withdrawal_fee_cents
         + per_sale.return_provision_cents)
        * monthly_sales
    )
    total_net = per_sale.final_pocket_cents * monthly_sales

    # Working capital: you pay suppliers TODAY, receive over escrow period
    # Average gap: (min + max) / 2 days worth of supplier costs
    avg_gap = (fees["escrow_days_min"] + fees["escrow_days_max"]) / 2
    daily_sales_rate = monthly_sales / 30
    capital_needed = int(
        daily_sales_rate * avg_gap
        * (per_sale.landed_cost_cents + per_sale.supplier_payment_fee_cents)
    )

    return {
        "channel": per_sale.channel,
        "monthly_sales": monthly_sales,
        "per_sale": per_sale,
        "total_revenue_cents": total_revenue,
        "total_supplier_cost_cents": total_supplier_cost,
        "total_fees_cents": total_fees,
        "total_net_cents": total_net,
        "working_capital_needed_cents": capital_needed,
        "avg_escrow_days": int(avg_gap),
        "roi_percent": str(
            (Decimal(total_net) / Decimal(total_supplier_cost) * 100).quantize(Decimal("0.1"))
            if total_supplier_cost
            else "0"
        ),
    }
