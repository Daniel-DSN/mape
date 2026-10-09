"""Freight — the delivery truth, structured.

ds.freight.query answers delivery_options[]: each option carries the
logistics CODE (without it ds.order.create answers
DELIVERY_METHOD_NOT_EXIST), the fee in the market's currency, the
min/max delivery days, tracking availability, and the ship-from
country. This module turns that raw list into FreightQuotes — one
honest object per option — and chooses among them.

The fee's honesty (doc sample, aliexpress.ds.freight.query):
    "shipping_fee_format": "US $172.71"
    "shipping_fee_cent":    "172.71"
Despite the name, shipping_fee_cent is a DECIMAL AMOUNT — the format
string is the proof. Both are read as money → integer cents.

Free shipping decision tree (doc Common errors):
    free_shipping true                      → free
    else mayHavePFS true, threshold 0       → free
    else mayHavePFS true, threshold > 0    → free when the order
                                             total meets the threshold
    else                                   → not free

The choice rule: TRACKED options first (a package you can't follow
is a support ticket waiting), then cheapest EFFECTIVE fee (a
conditionally-free option counts as 0 when the threshold is met).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

from ..core.money import parse_money_cents, to_cents

# "US $172.71" → "172.71" (the format string's number is the truth)
_FORMAT_NUMBER = re.compile(r"(\d+(?:[.,]\d+)?)")


@dataclass(frozen=True)
class FreightQuote:
    """One delivery option for one SKU to one destination."""

    code: str
    """The logistics service code — travels as logistics_service_name
    into ds.order.create (doc flow). NEVER discard it."""

    freight_cents: int
    """The shipping fee, in the QUOTED currency's cents."""

    currency: str
    """The fee's currency (shipping_fee_currency — the market's)."""

    min_delivery_days: int = 0
    max_delivery_days: int = 0
    ship_from_country: str = ""
    """The ORIGIN — where the SKU ships from (≠ destination)."""
    company: str = ""
    """Human-readable carrier name (display only)."""
    tracking: bool = False
    free_shipping: bool = False
    may_have_pfs: bool = False
    """True = platform-free-shipping is possible (doc: mayHavePFS)."""
    free_shipping_threshold_cents: int | None = None
    """The order total (cents) at which PFS kicks in; 0 = always."""
    available_stock: int | None = None
    """Per-SKU stock as the freight API sees it, when reported."""
    guaranteed_delivery_days: str = ""
    estimated_delivery_time: str = ""

    def is_free(self, order_total_cents: int | None = None) -> bool:
        """The doc's free-shipping decision tree."""
        if self.free_shipping:
            return True
        if self.may_have_pfs:
            threshold = self.free_shipping_threshold_cents
            if threshold is None or threshold == 0:
                return True
            if order_total_cents is not None \
                    and order_total_cents >= threshold:
                return True
        return False

    def effective_freight_cents(
        self, order_total_cents: int | None = None,
    ) -> int:
        """What the shipping really costs given the order total."""
        return 0 if self.is_free(order_total_cents) else self.freight_cents


def _fee_cents(option: dict) -> int:
    """The honest fee: decimal money → integer cents.

    The CURRENT doc sample answers shipping_fee_cent "172.71" next
    to shipping_fee_format "US $172.71" — a misnamed DECIMAL AMOUNT,
    not cents. The format string, when present, is the cross-check:
    its number IS the fee — and LIVE (2026-10-09, BR) it arrives
    Brazilian-formatted ("R$24,00"), so both go through the tolerant
    money parser.
    """
    match = _FORMAT_NUMBER.search(str(option.get("shipping_fee_format") or ""))
    if match:
        try:
            return parse_money_cents(match.group(1))
        except Exception:  # noqa: BLE001 — fall through to the raw value
            pass
    return to_cents(str(option.get("shipping_fee_cent") or "0"))


def parse_freight_options(raw: dict) -> list[FreightQuote]:
    """The ds.freight.query answer → structured quotes.

    Tolerant to envelope shapes (result at the root or nested once);
    an error envelope raises (the caller fails fast — freight is a
    prerequisite for honest decisions, never a silent zero).
    """
    result = raw
    if isinstance(raw, dict):
        if isinstance(raw.get("result"), dict):
            result = raw["result"]
        elif isinstance(raw.get("data"), dict) and isinstance(
            raw["data"].get("result"), dict
        ):
            # The double-nested envelope: {data: {result: {...}}}
            result = raw["data"]["result"]
        options = result.get("delivery_options") if isinstance(result, dict) else None
        if options is None and isinstance(result, dict):
            for value in result.values():
                if isinstance(value, dict) and "delivery_options" in value:
                    options = value["delivery_options"]
                    break
    else:
        options = None

    quotes: list[FreightQuote] = []
    for option in options or []:
        if not isinstance(option, dict):
            continue
        threshold = option.get("free_shipping_threshold")
        quotes.append(FreightQuote(
            code=str(option.get("code") or ""),
            freight_cents=_fee_cents(option),
            currency=str(option.get("shipping_fee_currency") or ""),
            min_delivery_days=int(option.get("min_delivery_days") or 0),
            max_delivery_days=int(option.get("max_delivery_days") or 0),
            ship_from_country=str(option.get("ship_from_country") or ""),
            company=str(option.get("company") or ""),
            tracking=str(option.get("tracking")).lower() == "true",
            free_shipping=str(option.get("free_shipping")).lower() == "true",
            may_have_pfs=str(option.get("mayHavePFS")).lower() == "true",
            free_shipping_threshold_cents=(
                # LIVE (2026-10-09): the threshold arrives as a
                # FORMATTED money string — "R$0,00" — not a number.
                (
                    parse_money_cents(threshold)
                    if str(threshold or "") != ""
                    else None
                )
            ),
            available_stock=(
                int(option.get("available_stock"))
                if str(option.get("available_stock") or "").strip().lstrip("-").isdigit()
                else None
            ),
            guaranteed_delivery_days=str(option.get("guaranteed_delivery_days") or ""),
            estimated_delivery_time=str(option.get("estimated_delivery_time") or ""),
        ))
    if not quotes:
        msg = (
            (result.get("msg") if isinstance(result, dict) else "")
            or "DELIVERY_INFO_EMPTY"
        )
        code = (result.get("code") if isinstance(result, dict) else "") or "?"
        raise RuntimeError(f"freight: no delivery options — {msg} (code {code})")
    return quotes


def choose_delivery_option(
    quotes: list[FreightQuote], order_total_cents: int | None = None,
) -> FreightQuote:
    """Tracked beats untracked; then cheapest EFFECTIVE fee wins.

    A package without tracking is a dispute waiting to happen — pay
    the small premium when one exists. A conditionally-free option
    (mayHavePFS with the threshold met) costs 0.
    """
    if not quotes:
        raise RuntimeError("freight: nothing to choose from")
    tracked = [q for q in quotes if q.tracking]
    pool = tracked or quotes
    return min(
        pool,
        key=lambda q: q.effective_freight_cents(order_total_cents),
    )


def freight_quoter_for(
    client, market,
) -> Callable[[str, int, str, str], dict]:
    """Build the dropship flow's freight_quoter over a live client.

    Quotes in the MARKET's currency/language (market_of(country) —
    never a hardcoded BRL), preserves the full option, and returns
    the dict shape DropshipOrchestrator persists (code + cents + the
    honest details).
    """
    def quoter(product_id: str, quantity: int, province: str, sku_id: str = "") -> dict:
        raw = client.freight_query(
            product_id, quantity,
            ship_to_country=market.country, sku_id=sku_id,
            province=province,
            language=market.language, locale=market.language,
            currency=market.currency,
        )
        chosen = choose_delivery_option(parse_freight_options(raw))
        return {
            "code": chosen.code,
            "freight_cents": chosen.freight_cents,
            "currency": chosen.currency,
            "min_delivery_days": chosen.min_delivery_days,
            "max_delivery_days": chosen.max_delivery_days,
            "ship_from_country": chosen.ship_from_country,
            "company": chosen.company,
            "tracking": chosen.tracking,
        }

    return quoter
