"""MarketContext — the destination's truth, ONE object, the whole flow.

Every flow that depends on WHERE the product goes receives a context:

    search → product details → price → sku → freight → arbitrage
    → supplier router → quote → order → payment → fulfillment

Brasil is the DEFAULT (`DEFAULT_MARKET`) — a default, never a limit.
Hardcoded "BR"/"BRL"/"pt_BR" sprinkled through call sites were the
architectural limit; this object replaces them. The gateway methods
keep the same defaults for compatibility, but every multi-market
caller passes a context explicitly.

Country rules (doc-honest):
- ship_to_country / country: ISO-2 (BR, US, DE...)
- currency: ISO-4217 (BRL, USD, EUR...)
- language/locale: IETF-ish (pt_BR, en_US, de_DE...) — the AE ds.*
  family accepts pt_BR/en_US style codes
"""

from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class MarketContext:
    """Where the product ships TO and how prices read there."""

    country: str
    """ISO-2 destination: BR, US, DE, VN, MA..."""

    currency: str
    """ISO-4217 the customer pays in: BRL, USD, EUR..."""

    language: str = "en_US"
    """The ds family's display language (pt_BR/en_US codes)."""

    province: str = ""
    """State/province NAME (doc: 'Minas Gerais', never 'MG')."""

    city: str = ""
    zip_code: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "country", (self.country or "").upper().strip()[:2]
        )
        object.__setattr__(
            self, "currency", (self.currency or "").upper().strip()
        )

    def with_geo(
        self, province: str = "", city: str = "", zip_code: str = "",
    ) -> "MarketContext":
        """The same market, finer geography (freight precision)."""
        return replace(
            self,
            province=province or self.province,
            city=city or self.city,
            zip_code=zip_code or self.zip_code,
        )

    @property
    def is_default(self) -> bool:
        return self.country == DEFAULT_MARKET.country


#: Brasil — the HOME market, the default everywhere a context is absent.
DEFAULT_MARKET = MarketContext(
    country="BR", currency="BRL", language="pt_BR",
)

#: ISO-2 destination → international calling prefix, the value AE's
#: `logistics_address.phone_country` expects (doc: "country code of the
#: phone"). Only the markets COUNTRY_CURRENCIES knows — an unknown
#: destination OMITS the field instead of shipping a Brazilian 55 to a
#: US customer (the old default did exactly that).
COUNTRY_PHONE_PREFIX: dict[str, str] = {
    "BR": "55", "US": "1", "CA": "1",
    "MX": "52", "AR": "54", "CL": "56", "CO": "57", "PE": "51",
    "PT": "351", "ES": "34", "DE": "49", "FR": "33", "IT": "39",
    "NL": "31", "BE": "32", "CH": "41", "SE": "46",
    "GB": "44", "AU": "61", "JP": "81",
}


def market_of(country: str, currency: str = "", language: str = "") -> MarketContext:
    """Build a context from a country code, guessing currency/language
    from the known map when not given. Unknown combos raise — inventing
    support is worse than refusing it (doc-honesty)."""
    from .cash_flow import COUNTRY_CURRENCIES  # local: avoid circular

    code = (country or "").upper().strip()[:2]
    known = COUNTRY_CURRENCIES.get(code)
    if currency:
        return MarketContext(
            country=code, currency=currency,
            language=language or (known[1] if known else "en_US"),
        )
    if known:
        return MarketContext(country=code, currency=known[0], language=known[1])
    raise ValueError(
        f"unknown market {code!r} — no currency mapping. "
        f"Known: {', '.join(sorted(COUNTRY_CURRENCIES))}"
    )
