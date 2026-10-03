"""Money — integer cents, always.

Every monetary value inside Mape is an integer number of cents. Floats are
a portal bug: they live only at the API boundary (Marketplace returns
``50`` meaning R$ 50.00) and are converted here, exactly once, on the way
in. The core never sees a float.

Why not Decimal everywhere? Because cents are exact, fast, and readable:
``2500`` cannot drift. ``25.00`` can.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

_HUNDREDTH = Decimal("0.01")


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
