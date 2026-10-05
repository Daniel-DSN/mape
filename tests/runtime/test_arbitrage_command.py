"""cmd_arbitrage over a faked AliExpress — the CLI's scan wiring.

Proves the command's kwargs reach market.arbitrage.scan_products
without a real API call (the old call passed parameters the scanner
never accepted and died with a TypeError).
"""

import json
from types import SimpleNamespace

from mape.runtime.commands.sourcing import cmd_arbitrage


class FakeAliExpress:
    """search_products (translator) + _post (price scan) faked."""

    def search_products(self, keywords, page_size=20, **_ignored):
        return {
            "code": "0",
            "data": {"products": [{
                "itemId": "2001",
                "subject": "Fone Bluetooth Pro",
                "targetSalePrice": "9.90",
                "orders": "5000",
                "score": "4.8",
            }]},
        }

    def _post(self, method, params):
        if method == "aliexpress.ds.product.get":
            country = params.get("ship_to_country")
            prices = {"BR": "50.00", "US": "20.00"}
            if country not in prices:
                raise RuntimeError(f"no price for {country}")
            return {
                "code": "0",
                "result": {
                    "ae_item_sku_info_dtos": [
                        {"offer_sale_price": prices[country]}
                    ],
                    "logistics_info_dto": {"delivery_time": 7},
                },
            }
        return {"code": "0"}


def _args(**overrides):
    defaults = dict(
        keyword="fone bluetooth", buy="BR", sell="US",
        buy_currency="BRL", sell_currency="USD",
        fx=5.50, shipping=1500, limit=10,
    )
    defaults.update(overrides)
    return SimpleNamespace(**defaults)


def test_arbitrage_scans_both_markets(monkeypatch, capsys):
    monkeypatch.setattr(
        "mape.runtime.env.aliexpress_client", lambda **_kw: FakeAliExpress()
    )

    assert cmd_arbitrage(_args()) == 0

    out = capsys.readouterr().out
    assert "ARBITRAGEM" in out
    assert "BR" in out and "US" in out
    assert "Fone Bluetooth Pro" in out
    # viability line: at least one viable candidate in the fake data
    assert "Viáveis:" in out


def test_arbitrage_stops_without_tokens(monkeypatch, capsys):
    monkeypatch.setattr(
        "mape.runtime.env.aliexpress_client", lambda **_kw: None
    )

    assert cmd_arbitrage(_args()) == 1


def test_market_payload_shape_matches_the_panel():
    """The JSON the CLI would print in --json form keeps panel keys."""
    from mape.market.arbitrage import ArbitrageOpportunity, MarketPrice
    from mape.api.routers.market import _opportunity_out
    from decimal import Decimal

    opportunity = ArbitrageOpportunity(
        product_id="2001",
        title="Fone Bluetooth Pro",
        buy_market=MarketPrice(country="BR", currency="BRL",
                               price=Decimal("50.00"), shipping_days=5),
        sell_market=MarketPrice(country="US", currency="USD",
                                price=Decimal("20.00"), shipping_days=12),
        fx_rate=Decimal("5.50"),
        shipping_cost_cents=1500,
        spread_cents=6000,
        spread_percent=Decimal("60.0"),
        net_margin_cents=3950,
        viable=True,
    )
    out = _opportunity_out(opportunity)

    assert out["buy_market"]["price"] == "50.00"
    assert out["spread_percent"] == "60.0"
    assert out["viable"] is True
    # decodable exactly as the frontend type reads it
    assert json.loads(json.dumps(out))["product_id"] == "2001"
