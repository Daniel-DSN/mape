"""Acquisition costs — the REAL chain from supplier to landed BRL.

The dropship order charges in the SUPPLIER currency (the AE doc's
FAQ 1640 is explicit: "please leave pay_currency as USD"), while the
sale and the books are in the MARKET currency (BRL). Between the two
live the costs the world actually charges — each one a VISIBLE layer,
never a number dissolved into "cost":

    product (USD) ──fx_rate──▶ product in BRL
                       + fx_spread    (the bank/card margin on the
                                       conversion — percent of the
                                       converted amount)
                       + transfer fee (the FIXED bank/wire cost of
                                       MOVING money, per payment)
    freight (BRL) ────────────▶ the quoted delivery fee
    import charges ──────────▶ AE's estimated_import_charges (the
                                product.get field — DDP/tax paid at
                                destination, when reported)
                       ════════ LANDED COST (BRL)

The fx rate is NEVER invented here: the caller passes a REAL quote
(``market.fx.FxService`` — live, cached, honest refusal). No rate
means no composition — the caller refuses, the margin stays
unjudged rather than lied to.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal as D

_HUNDREDTH = D("0.01")


@dataclass(frozen=True)
class AcquisitionCost:
    """One acquisition's cost composition — pure math, real inputs.

    All ``*_cents`` in MARKET currency unless the name says otherwise.
    """

    product_supplier_cents: int = 0
    """The product cost in the SUPPLIER's currency (ds.order.create
    answers USD — the doc's law)."""
    supplier_currency: str = "USD"

    freight_cents: int = 0
    """The REAL quoted delivery fee (market currency)."""
    import_charges_cents: int = 0
    """AE's estimated_import_charges for the destination (the
    product.get field) — import duties/taxes paid at destination."""

    fx_rate: D | None = None
    """Market units per 1 supplier unit (5.42 → 1 USD = R$ 5.42).
    LIVE quote from FxService — None means the composition REFUSES."""
    fx_spread_percent: D = D("0")
    """The bank/card conversion spread, percent of the converted
    amount (config MAPE_FX_SPREAD_PERCENT)."""
    transfer_fee_cents: int = 0
    """The FIXED cost of moving the money (wire/Payoneer/boleto) —
    per payment, config MAPE_TRANSFER_FEE_CENTS."""

    market_currency: str = "BRL"

    # ------------------------------------------------------------------
    # The composition
    # ------------------------------------------------------------------

    def __post_init__(self) -> None:
        for name in ("product_supplier_cents", "freight_cents",
                     "import_charges_cents", "transfer_fee_cents"):
            if getattr(self, name) < 0:
                raise ValueError(
                    f"AcquisitionCost.{name} cannot be negative "
                    f"(got {getattr(self, name)}) — corrupted data "
                    "is rejected at birth"
                )
        needs_conversion = (
            self.supplier_currency != self.market_currency
        )
        if needs_conversion and self.product_supplier_cents \
                and self.fx_rate is None:
            raise ValueError(
                "fx_rate is required to compose a supplier-currency "
                "cost — never invent a rate (FxService refuses, so "
                "does the composition)"
            )

    def product_in_market_cents(self) -> int:
        """The product cost converted — rate × (1 + spread).

        Same currency = nothing to convert (rate 1.0 implicit, the
        honest zero-cost conversion)."""
        if not self.product_supplier_cents:
            return 0
        if self.supplier_currency == self.market_currency:
            return self.product_supplier_cents
        rate = D(self.fx_rate)
        gross = (D(self.product_supplier_cents) / 100) * rate
        with_spread = gross * (D(1) + self.fx_spread_percent / D(100))
        return int(
            (with_spread.quantize(_HUNDREDTH, ROUND_HALF_UP)) * 100
        )

    def fx_fee_cents(self) -> int:
        """The spread's cost alone — a VISIBLE layer, never hidden in
        the converted product cost."""
        if not self.product_supplier_cents or not self.fx_spread_percent:
            return 0
        gross = (D(self.product_supplier_cents) / 100) * D(self.fx_rate)
        fee = gross * self.fx_spread_percent / D(100)
        return int((fee.quantize(_HUNDREDTH, ROUND_HALF_UP)) * 100)

    def landed_cents(self) -> int:
        """What the acquisition REALLY costs the books (market ccy)."""
        return (
            self.product_in_market_cents()
            + self.freight_cents
            + self.import_charges_cents
            + self.transfer_fee_cents
        )

    def breakdown(self) -> dict:
        """The layers, named — for persistence (orders row) and the
        report: every cent has an address, margins are auditable."""
        return {
            "product_supplier_cents": self.product_supplier_cents,
            "supplier_currency": self.supplier_currency,
            "product_in_market_cents": self.product_in_market_cents(),
            "fx_rate": str(self.fx_rate) if self.fx_rate is not None else "",
            "fx_fee_cents": self.fx_fee_cents(),
            "transfer_fee_cents": self.transfer_fee_cents,
            "freight_cents": self.freight_cents,
            "import_charges_cents": self.import_charges_cents,
            "landed_cents": self.landed_cents(),
            "market_currency": self.market_currency,
        }
