"""The arbitrage flow — the frozen-dataclass regression, real freight
and real FX deciding, errors VISIBLE, and the router decisions that
separate a cheap-but-undeliverable candidate from a real one.
"""

from decimal import Decimal as D

from mape.market.arbitrage import (
    ArbitrageOpportunity, MARGIN_FLOOR_PERCENT, compute_spread,
    scan_products,
)
from mape.market.cash_flow import FEES, Channel
from mape.market.order_router import (
    DeliveryContext, MultiCountryRouter, SupplierCandidate,
)


# ── the frozen-dataclass regression (the old code was DEAD) ───────────

class _ProductGetClient:
    """ds.product.get with per-country prices."""

    def __init__(self, prices):
        self._prices = prices

    def _post(self, method, params):
        if method == "aliexpress.ds.product.get":
            country = params.get("ship_to_country")
            return {"code": "0", "result": {
                "ae_item_sku_info_dtos": [
                    {"offer_sale_price": self._prices[country]}
                ],
                "logistics_info_dto": {"delivery_time": 5},
            }}
        return {"code": "0"}


def test_the_frozen_regression_now_returns_opportunities():
    """The old scan stashed `_in_local` on a FROZEN MarketPrice —
    FrozenInstanceError, swallowed by `except: continue`, ZERO
    opportunities ever. This is the regression: two markets, live
    prices, and the scan RETURNS the spread."""
    client = _ProductGetClient({"BR": "50.00", "US": "20.00"})
    opportunities, errors = scan_products(
        client,
        [("2001", "Fone")],
        countries=[("BR", "BRL"), ("US", "USD")],
        freight_quoter=lambda *a: 300,       # the real shape: cents
        fx_rates={"BRL": D("1"), "USD": D("5.50")},
    )
    assert errors == []
    assert len(opportunities) == 1           # the old code: 0, always
    op = opportunities[0]
    assert op.buy_market.country == "BR"
    assert op.sell_market.country == "US"
    assert op.spread_cents == 1091           # 50 BRL → $ 9.09 vs $ 20
    assert op.net_margin_cents == 631        # − 300 freight − 160 (8%)


def test_errors_are_visible_never_swallowed():
    """One country fails → the error rides back; the OTHERS still
    scan (the loop never dies, the failure never hides)."""
    class _HalfBroken:
        def _post(self, method, params):
            if params.get("ship_to_country") == "US":
                raise RuntimeError("AE_DS_TIMEOUT")
            return {"code": "0", "result": {
                "ae_item_sku_info_dtos": [{"offer_sale_price": "50.00"}],
                "logistics_info_dto": {},
            }}

    opportunities, errors = scan_products(
        _HalfBroken(),
        [("2001", "Fone"), ("2002", "Capa")],
        countries=[("BR", "BRL"), ("US", "USD")],
        fx_rates={"BRL": D("1"), "USD": D("5.50")},
    )
    assert opportunities == []  # one market alone is no comparison
    assert len(errors) == 2     # both products' US failure VISIBLE
    assert all("AE_DS_TIMEOUT" in e["error"] for e in errors)
    assert all(e["country"] == "US" for e in errors)


def test_commission_comes_from_the_single_source():
    """compute_spread's default commission = cash_flow.FEES[POP] —
    never a local copy (the old scan invented 5%)."""
    op = compute_spread(
        "1", "X",
        buy_price=_mp("BR", "BRL", D("100.00")),
        sell_price=_mp("US", "USD", D("30.00")),
        fx_rate=D("1") / D("5.50"),
        shipping_cost_cents=0,
    )
    expected = FEES[Channel.ALIEXPRESS_POP]["commission_percent"]
    assert op.commission_percent == expected == D("8")
    # the floor constant is ONE line, imported everywhere
    assert MARGIN_FLOOR_PERCENT == D("15")


def _mp(country, currency, price):
    from mape.market.arbitrage import MarketPrice
    return MarketPrice(country=country, currency=currency, price=price)


def test_planning_fx_never_decides():
    """No fetcher, no explicit rates → planning constants → the
    numbers report, viability REFUSES (the freight doctrine,
    applied to currency)."""
    client = _ProductGetClient({"BR": "50.00", "US": "20.00"})
    opportunities, _ = scan_products(
        client,
        [("2001", "Fone")],
        countries=[("BR", "BRL"), ("US", "USD")],
        freight_quoter=lambda *a: 300,
    )
    op = opportunities[0]
    assert op.fx_real is False
    assert op.viable is False     # fiction never decides
    assert op.net_margin_cents > 0  # ...but the numbers still report


def test_fx_failure_is_visible_never_swallowed():
    """A dead FX provider must land in `errors` — the old duplicate
    initialization wiped the FX error before the caller ever saw it."""
    class _DeadFx:
        def rates_to(self, quote, bases):
            raise ConnectionError("cambio fora do ar")

    client = _ProductGetClient({"BR": "50.00", "US": "20.00"})
    opportunities, errors = scan_products(
        client,
        [("2001", "Fone")],
        countries=[("BR", "BRL"), ("US", "USD")],
        freight_quoter=lambda *a: 300,
        fx_fetcher=_DeadFx(),
    )
    assert len(opportunities) == 1
    assert opportunities[0].fx_real is False   # planning fallback refuses
    assert opportunities[0].viable is False
    assert any(e.get("stage") == "fx" for e in errors)


def test_arbitrage_opportunity_is_immutable():
    """The audit spec's immutability rule: the frozen dataclass
    REFUSES late mutation (the old bug's root)."""
    op = compute_spread(
        "1", "X",
        buy_price=_mp("BR", "BRL", D("1.00")),
        sell_price=_mp("US", "USD", D("1.00")),
        fx_rate=D("1"),
    )
    try:
        op.net_margin_cents = 999999  # type: ignore[misc]
    except Exception:
        return
    raise AssertionError("ArbitrageOpportunity must be frozen")


# ── router decisions ──────────────────────────────────────────────────

def _candidate(name, cost, **extra):
    return SupplierCandidate(product_id=name, supplier_name=name,
                             cost_cents=cost, **extra)


def test_cheap_but_undeliverable_is_rejected():
    """A supplier with NO delivery option to the destination is not
    a candidate — cheap means nothing if nothing ships."""
    decision = MultiCountryRouter.route(
        DeliveryContext(country_code="MA"),
        candidates=[
            _candidate("cheap_ghost", 100, deliverable=False),
            _candidate("real", 500, deliverable=True),
        ],
    )
    assert decision.selected is not None
    assert decision.selected.supplier_name == "real"
    assert any(c.supplier_name == "cheap_ghost" for c in decision.rejected)


def test_insufficient_stock_is_rejected():
    decision = MultiCountryRouter.route(
        DeliveryContext(country_code="BR"),
        candidates=[
            _candidate("too_few", 100, available_units=2),
            _candidate("enough", 300, available_units=50),
        ],
        quantity=5,
    )
    assert decision.selected.supplier_name == "enough"
    assert decision.rejected[0].supplier_name == "too_few"


def test_unknown_stock_dropship_stays_eligible():
    """available_units None = dropship with no feed — eligible (the
    stock flows from the quote at order time)."""
    decision = MultiCountryRouter.route(
        DeliveryContext(country_code="BR"),
        candidates=[_candidate("ghost", 100, available_units=None)],
        quantity=99,
    )
    assert decision.selected.supplier_name == "ghost"


def test_nobody_eligible_means_no_selection():
    decision = MultiCountryRouter.route(
        DeliveryContext(country_code="BR"),
        candidates=[
            _candidate("dead", 100, available_units=0),
            _candidate("blind", 200, deliverable=False),
        ],
    )
    assert decision.selected is None
    assert decision.routed is False
    assert len(decision.rejected) == 2


def test_pricing_optimizer_reads_the_single_fee_source():
    """optimize_pricing's defaults come from cash_flow.FEES and the
    shared MARGIN_FLOOR_PERCENT — the old local 0.08/15 copies were a
    fourth and fifth copy of the same policy."""
    listing = MultiCountryRouter.optimize_pricing(
        retail_prices={"BR": 10000}, supplier_costs={"BR": 2000},
    )
    cp = listing.country_pricing["BR"]
    assert cp.commission_rate == (
        FEES[Channel.ALIEXPRESS_POP]["commission_percent"] / D("100")
    )
    assert cp.margin_floor_percent == MARGIN_FLOOR_PERCENT
    # an explicit caller override stays honored (no silent rewrite)
    custom = MultiCountryRouter.optimize_pricing(
        retail_prices={"BR": 10000}, supplier_costs={"BR": 2000},
        commission_rate=D("0.20"), floor_percent=D("25"),
    ).country_pricing["BR"]
    assert custom.commission_rate == D("0.20")
    assert custom.margin_floor_percent == D("25")
