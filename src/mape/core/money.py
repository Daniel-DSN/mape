"""Money — integer cents, always.

Every monetary value inside Mape is an integer number of cents. Floats are
a portal bug: they live only at the API boundary (Marketplace returns
``50`` meaning R$ 50.00) and are converted here, exactly once, on the way
in. The core never sees a float.

Why not Decimal everywhere? Because cents are exact, fast, and readable:
``2500`` cannot drift. ``25.00`` can.
"""

from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

_HUNDREDTH = Decimal("0.01")

#: Anything that is not a digit/separator — currency symbols, codes,
#: spaces, quotes ("US $", "R$", "€", '"5.78"', the lot).
_MONEY_NOISE = re.compile(r"[^0-9.,-]+")
#: Two separators: the LAST one is the decimal, the rest are thousands
#: ("1.234,56" BR → 1234.56 | "1,234.56" US → 1234.56).
_SEPARATORS = re.compile(r"[.,]")


def parse_money_cents(value) -> int:
    """Money from the WILD — symbols, formats, comma-decimals → cents.

    AliExpress answers both machine numbers ("24.0", 172.71) and
    HUMAN strings ("R$24,00" — the live free_shipping_threshold and
    shipping_fee_format). ``to_cents``/Decimal refuse the formatted
    ones; this parser survives everything the platform has shown:

        "R$0,00"        → 0        "US $172.71"  → 17271
        "R$ 1.234,56"   → 123456   '"5.78"'      → 578
        24.0            → 2400     "172.71"      → 17271

    Unparseable input answers 0 — a threshold we cannot read is NOT a
    reason to crash a freight quote.
    """
    if value in (None, ""):
        return 0
    raw = str(value).strip()
    cleaned = _MONEY_NOISE.sub("", raw).strip()
    if not cleaned or cleaned in {"-", ".", ","}:
        return 0
    parts = _SEPARATORS.findall(cleaned)
    if len(parts) > 1:
        # two separators: the LAST one is the decimal, the others are
        # thousands ("1.234,56" → 1234.56 | "1,234.56" → 1234.56)
        idx = max(cleaned.rfind(","), cleaned.rfind("."))
        head = cleaned[:idx].replace(",", "").replace(".", "")
        tail = cleaned[idx + 1:]
        cleaned = f"{head}.{tail}" if tail else head
    elif len(parts) == 1:
        # a single separator: decimal (AliExpress BR sends "24,00")
        cleaned = cleaned.replace(",", ".")
    try:
        return int(
            Decimal(cleaned).quantize(_HUNDREDTH, rounding=ROUND_HALF_UP) * 100
        )
    except (InvalidOperation, ValueError):
        return 0


def to_cents(amount: float | int | str | Decimal) -> int:
    """Convert an API money value into integer cents.

    The Marketplace APIs return prices like ``50`` (R$ 50.00) or
    ``446.7`` (R$ 446.70). Half-up rounding is used because that is how
    money is actually rounded in commerce.
    """
    exact = Decimal(str(amount)).quantize(_HUNDREDTH, rounding=ROUND_HALF_UP)
    return int(exact * 100)


def from_cents(cents: int) -> Decimal:
    """Render integer cents as a two-decimal Decimal (for display only)."""
    return (Decimal(cents) / 100).quantize(_HUNDREDTH)


def format_brl(cents: int) -> str:
    """Human display: ``2500`` -> ``"R$ 25.00"``."""
    return f"R$ {from_cents(cents)}"
