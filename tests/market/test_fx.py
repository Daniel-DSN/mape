"""FxService tests — every HTTP seam mocked, zero network.

Also: MarketContext construction (BR + other countries, currency and
language per market), the honest refusal when nothing answers.
"""

import time

import pytest

from mape.market.context import DEFAULT_MARKET, market_of
from mape.market.fx import ConversionUnavailable, FxQuote, FxService


class _Resp:
    def __init__(self, payload, status=200):
        self._payload = payload
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


def _awesomeapi_ok(url, **_kw):
    return _Resp({"USDBRL": {
        "bid": "5.4213",
        "timestamp": str(int(time.time())),  # fresh vs the wall clock
    }})


def _frankfurter_ok(url, params=None, **_kw):
    return _Resp({"rates": {"BRL": "5.3987"}})


def _dead(*_a, **_kw):
    raise ConnectionError("no route to host")


# ── provider chain ─────────────────────────────────────────────────────

def test_primary_awesomeapi_quotes_and_caches(monkeypatch):
    monkeypatch.setattr("mape.market.fx.httpx.get", _awesomeapi_ok)
    svc = FxService()
    quote = svc.rate("USD", "BRL")
    assert str(quote.rate) == "5.4213"
    assert quote.source == "awesomeapi"
    # the timestamp is the platform's own (not ours)
    assert abs(quote.fetched_at - time.time()) < 5

    # cache: the second read does NOT hit the network (counter proof)
    calls = []

    def counted(url, **kw):
        calls.append(url)
        return _awesomeapi_ok(url, **kw)

    monkeypatch.setattr("mape.market.fx.httpx.get", counted)
    assert svc.rate("USD", "BRL").rate is not None
    assert calls == []  # served from cache


def test_fallback_to_frankfurter_when_primary_dies(monkeypatch):
    monkeypatch.setattr("mape.market.fx.httpx.get", _frankfurter_ok)
    svc = FxService()
    quote = svc.rate("EUR", "BRL")
    assert str(quote.rate) == "5.3987"
    assert quote.source == "frankfurter"


def test_offline_refuses_when_no_cache(monkeypatch):
    monkeypatch.setattr("mape.market.fx.httpx.get", _dead)
    svc = FxService()
    with pytest.raises(ConversionUnavailable):
        svc.rate("USD", "BRL")


def test_offline_serves_the_last_cached_quote(monkeypatch):
    monkeypatch.setattr("mape.market.fx.httpx.get", _awesomeapi_ok)
    svc = FxService(ttl_seconds=0.01)
    first = svc.rate("USD", "BRL")
    time.sleep(0.02)  # the cache expires...
    monkeypatch.setattr("mape.market.fx.httpx.get", _dead)
    stale = svc.rate("USD", "BRL")  # ...and stale beats nothing
    assert stale.rate == first.rate


def test_identity_pair_never_dials(monkeypatch):
    monkeypatch.setattr("mape.market.fx.httpx.get", _dead)
    svc = FxService()
    quote = svc.rate("BRL", "BRL")
    assert quote.rate == 1 and quote.source == "identity"


def test_rates_to_shape_feeds_the_scanner(monkeypatch):
    monkeypatch.setattr("mape.market.fx.httpx.get", _awesomeapi_ok)
    svc = FxService()
    table = svc.rates_to("BRL", ["BRL", "USD"])
    assert table["BRL"] == 1
    assert str(table["USD"]) == "5.4213"


# ── MarketContext ──────────────────────────────────────────────────────

def test_default_market_is_brasil():
    assert DEFAULT_MARKET.country == "BR"
    assert DEFAULT_MARKET.currency == "BRL"
    assert DEFAULT_MARKET.language == "pt_BR"


def test_market_of_other_country():
    us = market_of("US")
    assert (us.country, us.currency, us.language) == ("US", "USD", "en_US")
    de = market_of("de")  # case-insensitive
    assert de.currency == "EUR" and de.language == "de_DE"


def test_market_of_unknown_country_refuses():
    with pytest.raises(ValueError):
        market_of("XX")


def test_market_geo_refinement():
    base = market_of("BR")
    fine = base.with_geo(province="Minas Gerais", city="Belo Horizonte",
                         zip_code="30130")
    assert fine.country == base.country
    assert fine.province == "Minas Gerais"
    assert base.province == ""  # the original stays immutable
