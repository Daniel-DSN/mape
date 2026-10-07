"""FX — real-time currency conversion, cached and honest.

The arbitrage engine used to run on planning constants ("USD 5.50,
EUR 6.00") — fictional numbers deciding real opportunities. This
module replaces them with LIVE rates from free, keyless providers:

1. AwesomeAPI (economia.awesomeapi.com.br) — Brazilian commercial
   quotes, refreshed ~every minute, one call per pair batch:
       GET /json/last/USD-BRL,EUR-BRL → {"USDBRL": {"bid": "5.42"}}
2. Frankfurter (frankfurter.app) — the ECB's official reference
   rates, the fallback when the primary answers badly:
       GET /latest?from=USD&to=BRL → {"rates": {"BRL": "5.4021"}}

(Why not Google: there is NO official Google FX API — the Google
Finance converter endpoint people scrape is unofficial, ToS-gray
and breaks without notice. Two keyless providers beat one fragile
scrape.)

The service is OFFLINE-SAFE by design:
- TTL cache (default 1h — commercial rates move by the minute, our
  decisions by the hour): a cold start pays one call per batch;
- provider chain: primary fails → fallback → both fail → the LAST
  CACHED rates; no cache and no network → ConversionUnavailable
  (the caller reports "câmbio indisponível" and viability refuses —
  an invented rate must never decide a real margin).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from decimal import Decimal as D

import httpx


class ConversionUnavailable(RuntimeError):
    """No live rate and no cache — the honest refusal."""


@dataclass(frozen=True)
class FxQuote:
    """One pair's live rate."""

    base: str
    quote: str
    rate: D
    """Quote units per 1 base unit (1 USD = 5.42 BRL → 5.42)."""
    fetched_at: float
    source: str

    @property
    def age_seconds(self) -> float:
        return max(0.0, time.time() - self.fetched_at)


_AWESOMEAPI = "https://economia.awesomeapi.com.br/json/last/"
_FRANKFURTER = "https://api.frankfurter.app/latest"
_TIMEOUT = 8.0


class FxService:
    """Live currency rates with a TTL cache and a provider chain."""

    def __init__(self, ttl_seconds: float = 3600.0) -> None:
        self._ttl = ttl_seconds
        self._cache: dict[tuple[str, str], FxQuote] = {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def rate(self, base: str, quote: str) -> FxQuote:
        """1 base in quote units — cached while fresh, else live.

        ``rate("USD", "BRL")`` → 5.42 (one dollar in reais).
        Same base/quote → 1.0 (no call wasted).
        """
        base = base.upper().strip()
        quote = quote.upper().strip()
        if base == quote:
            return FxQuote(base, quote, D("1"), time.time(), "identity")

        cached = self._cache.get((base, quote))
        if cached is not None and cached.age_seconds < self._ttl:
            return cached

        quote_obj = self._from_awesomeapi(base, quote)
        if quote_obj is None:
            quote_obj = self._from_frankfurter(base, quote)
        if quote_obj is None:
            if cached is not None:  # stale beats nothing
                return cached
            raise ConversionUnavailable(
                f"câmbio {base}/{quote} indisponível — nenhum provedor "
                "respondeu e não há cache"
            )
        self._cache[(base, quote)] = quote_obj
        return quote_obj

    def rates_to(
        self, quote: str, bases: list[str] | tuple[str, ...],
    ) -> dict[str, D]:
        """Value of 1 unit of each base in `quote` units.

        ``rates_to("BRL", ["USD", "EUR"])`` → {"BRL": 1, "USD": 5.42,
        "EUR": 6.01} — the exact shape the arbitrage scanner compares
        in (one honest basis for every market).
        """
        out: dict[str, D] = {}
        for base in bases:
            out[base.upper().strip()] = self.rate(base, quote).rate
        return out

    # ------------------------------------------------------------------
    # Providers
    # ------------------------------------------------------------------

    def _from_awesomeapi(self, base: str, quote: str) -> FxQuote | None:
        """Primary: Brazilian commercial quotes, `bid` field."""
        try:
            response = httpx.get(
                _AWESOMEAPI + f"{base}-{quote}",
                timeout=_TIMEOUT,
                follow_redirects=True,
            )
            response.raise_for_status()
            payload = response.json()
            entry = payload.get(f"{base}{quote}") or {}
            rate = D(str(entry.get("bid") or ""))
            if rate <= 0:
                return None
            timestamp = float(entry.get("timestamp") or time.time())
            return FxQuote(base, quote, rate, timestamp, "awesomeapi")
        except Exception:
            return None  # the chain falls through — the NEXT provider
            # is the error handling; a dead primary is normal life.

    def _from_frankfurter(self, base: str, quote: str) -> FxQuote | None:
        """Fallback: the ECB's official reference rates."""
        try:
            response = httpx.get(
                _FRANKFURTER,
                params={"from": base, "to": quote},
                timeout=_TIMEOUT,
                follow_redirects=True,
            )
            response.raise_for_status()
            rates = (response.json() or {}).get("rates") or {}
            rate = D(str(rates.get(quote) or ""))
            if rate <= 0:
                return None
            return FxQuote(base, quote, rate, time.time(), "frankfurter")
        except Exception:
            return None
