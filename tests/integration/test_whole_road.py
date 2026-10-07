"""THE integration test — the whole road in one pass, real seams only.

The chain the acceptance criteria spell out:

    MarketContext → product (search) → SKU pin → freight (real quote)
    → arbitrage decision (live fx + freight + single commission)
    → DropshipOrchestrator.create (idempotent, persisted)
    → CRASH (engine disposed, facts already on disk)
    → fresh process resumes (NO re-place)
    → OrderFlow.pay reconciles against the platform (no blind re-pay)
    → OrderFlow.sync_tracking persists SHIPPED → DELIVERED (no regress)

Every layer is the REAL module — AliexpressTranslator,
DropshipOrchestrator, OrderFlow, SqliteOrderRepository over a real
sqlite file. Only the HTTP boundary is faked, with payloads in the
EXACT doc shapes (ds.text.search, ds.product.get, ds.freight.query,
ds.order.create, ds.order.tracking.get, trade.ds.order.get).
"""

import json
import time

from mape.core.contracts import (
    FulfillmentState, PaymentState, StoredOrder,
)
from mape.market.arbitrage import scan_products
from mape.market.context import market_of
from mape.market.freight import (
    choose_delivery_option, freight_quoter_for, parse_freight_options,
)
from mape.persistence import (
    SqliteOrderRepository, create_engine_from_config, run_migrations,
)
from mape.runtime.dropship import DropshipOrchestrator
from mape.runtime.order_flow import OrderFlow
from mape.security.audit import AuditLog  # noqa: F401 — Tracer deps
from mape.debug.trace import Tracer
from mape.translator.aliexpress import AliexpressTranslator


# ── the doc-shaped platform (only the HTTP boundary is fake) ───────────

PRODUCT_ID = "1005006034467040"
SKU_PINNED = "12000023999200390"          # the blue mug, 250 left


class DocPlatform:
    """Answers in the EXACT shapes the captured docs define."""

    def __init__(self):
        self.creates = []
        self.afterpays = []

    # -- the raw GOP seam (what the real client dials) ---------------
    def _post(self, method, params):
        if method == "aliexpress.ds.product.get":
            return self.get_product(params["product_id"])
        if method == "aliexpress.ds.text.search":
            return self.search_products(params.get("keyWord", ""))
        raise RuntimeError(f"unexpected method: {method}")

    # -- aliexpress.ds.text.search -----------------------------------
    def search_products(self, keywords, page_size=20, ship_to="BR", **_):
        return {"code": "0", "data": {"products": [{
            "itemId": PRODUCT_ID,
            "subject": "Caneca Ceramica Personalizada",
            "targetSalePrice": "25.90",
            "orders": "3000", "score": "4.9",
            "image_urls": ["http://img/1.jpg"],
        }]}}

    # -- aliexpress.ds.product.get ----------------------------------
    def get_product(self, product_id):
        return {"result": {
            "ae_item_base_info_dto": {
                "subject": "Caneca Ceramica Personalizada",
                "product_id": product_id,
            },
            "ae_item_sku_info_dtos": [
                {"sku_id": "111", "sku_attr": "14:100#193#X",
                 "offer_sale_price": "31.00",
                 "sku_available_stock": 40, "currency_code": "BRL"},
                {"sku_id": SKU_PINNED, "sku_attr": "14:100#193#AZUL",
                 "offer_sale_price": "25.90",
                 "sku_available_stock": 250, "currency_code": "BRL"},
                {"sku_id": "333", "sku_attr": "14:100#193#VERM",
                 "offer_sale_price": "12.00",
                 "sku_available_stock": 0, "currency_code": "BRL"},
            ],
            "logistics_info_dto": {"delivery_time": 18},
            "package_info_dto": {},
        }}

    # -- aliexpress.ds.freight.query (doc 1579) ----------------------
    def freight_query(self, product_id, quantity, *, ship_to_country,
                      sku_id="", province="", language="", locale="",
                      currency=""):
        return {"result": {
            "code": "200", "success": True, "msg": "ok",
            "delivery_options": [
                {"code": "UNTRACKED_CHEAP", "company": "Post",
                 "shipping_fee_cent": "180",
                 "shipping_fee_currency": currency,
                 "min_delivery_days": 30, "max_delivery_days": 60,
                 "tracking": "false", "free_shipping": "false",
                 "ship_from_country": "CN"},
                {"code": "CAINIAO_STD", "company": "CAINIAO",
                 "shipping_fee_cent": "340",
                 "shipping_fee_currency": currency,
                 "min_delivery_days": 12, "max_delivery_days": 21,
                 "tracking": "true", "free_shipping": "false",
                 "ship_from_country": "CN"},
            ],
        }}

    # -- aliexpress.ds.order.create (doc DTO) ------------------------
    def place_order(self, params, currency="", try_to_pay=False, birthday=""):
        self.creates.append(json.dumps(params, sort_keys=True))
        return {"result": {
            "is_success": True, "error_code": "", "error_msg": "",
            "order_list": [{"number": "90012345678901"}],
        }}

    # -- aliexpress.trade.ds.order.get (scenario C truth) ------------
    def get_order(self, ae_order_id):
        return {"result": {"order_status": 6}}     # WAIT_SELLER_SEND_GOODS

    # -- aliexpress.ds.order.afterpay --------------------------------
    def order_afterpay(self, ae_order_id):
        self.afterpays.append(ae_order_id)
        return {"result": True}

    # -- aliexpress.ds.order.tracking.get ---------------------------
    def get_order_tracking(self, ae_order_id, language="pt_BR"):
        return {"result": {"ret": True, "data": {"tracking_detail_line_list": [{
            "mail_no": "BR00123456789", "carrier_name": "CAINIAO",
            "detail_node_list": [
                {"time_stamp": int(time.time()) - 3600,
                 "tracking_detail_desc": "Package accepted"},
                {"time_stamp": int(time.time()),
                 "tracking_detail_desc": "In transit to Brazil"},
            ],
        }]}}}


# ── the fixtures of the REAL persistence ────────────────────────────────

def _catalog(tmp_path):
    """A real engine + repos over a real file (crashable)."""
    engine = create_engine_from_config(db_path=tmp_path / "flow.sqlite")
    run_migrations(engine)
    from mape.persistence import SqliteProductRepository

    from mape.core.contracts import StoredProduct

    products = SqliteProductRepository(engine, tenant_id="default")
    products.save(StoredProduct(
        sku=f"AE-{PRODUCT_ID}", title="Caneca Ceramica Personalizada",
        unit_cost_cents=2590, stage="sold",
    ))
    orders = SqliteOrderRepository(engine, tenant_id="default")
    orders.save(StoredOrder(
        external_order_id="ML-1001", channel="mercado_livre",
        sku=f"AE-{PRODUCT_ID}", quantity=1, unit_price_cents=4590,
        commission_cents=690, buyer_paid_shipping_cents=0,
        verdict="proceed", real_margin_cents=1200,
        sku_id=SKU_PINNED,
    ))
    return engine, products, orders


def test_the_whole_road(tmp_path):
    platform = DocPlatform()
    translator = AliexpressTranslator(platform)
    engine, products, orders = _catalog(tmp_path)
    address = {
        "full_name": "João Silva", "phone": "31999990000",
        "address1": "Rua das Flores, 123", "city": "Belo Horizonte",
        "zip": "30130-000", "province": "Minas Gerais", "country": "BR",
        "cpf": "03105468188",
    }

    # ── 1. MarketContext decides the market's truth ─────────────────
    br = market_of("BR")
    assert (br.country, br.currency, br.language) == ("BR", "BRL", "pt_BR")

    # ── 2. Product found (the real translator, doc payload) ────────
    found = translator.search_by_keyword("caneca personalizada", 10)
    assert found and found[0].product_id == PRODUCT_ID

    # ── 3. The SKU contract: the PINNED variant, not the cheapest ────
    product = translator.get_product_details(PRODUCT_ID, sku_id=SKU_PINNED)
    assert product.sku_id == SKU_PINNED
    assert product.cost_cents == 2590           # NOT the cheap dead 333
    assert product.sku_count == 3

    # ── 4. Freight: the real quote, code preserved ──────────────────
    quoter = freight_quoter_for(platform, br)
    quote = quoter(PRODUCT_ID, 1, "Minas Gerais", sku_id=SKU_PINNED)
    assert quote["code"] == "CAINIAO_STD"       # tracked beats cheap
    assert quote["freight_cents"] == 340         # cents, doc-honest

    # ── 5. The decision data: arbitrage over live fx + real freight ─
    class FxFetcher:
        def rates_to(self, quote_, bases):
            return {"BRL": __import__("decimal").Decimal("1"),
                    "USD": __import__("decimal").Decimal("5.50")}

    opportunities, errors = scan_products(
        platform,
        [(PRODUCT_ID, product.title)],
        countries=[("BR", "BRL"), ("US", "USD")],
        freight_quoter=quoter,
        fx_fetcher=FxFetcher(),
    )
    assert errors == [] and opportunities       # the scan WALKS

    # ── 6. ORDER: the orchestrator, real persistence ────────────────
    def product_info(product_id, sku_id=""):
        detail = translator.get_product_details(product_id, sku_id=sku_id)
        if detail is None:
            return {"sku_attr": "", "sku_id": sku_id, "available_stock": 0}
        return {"sku_attr": detail.sku_attr, "sku_id": detail.sku_id,
                "available_stock": detail.sku_stock}

    orch = DropshipOrchestrator(
        order_store=orders, product_store=products, tracer=Tracer(),
        order_placer=platform.place_order,
        product_info=product_info,
        freight_quoter=quoter,
    )
    result = orch.fulfill("ML-1001", address)
    assert result.status == "placed"
    assert result.supplier_order_id == "90012345678901"
    assert len(platform.creates) == 1

    placed = orders.find_by_external_id("ML-1001")
    assert placed.sku_id == SKU_PINNED          # the variant SURVIVED
    assert placed.logistics_code == "CAINIAO_STD"
    assert placed.freight_cents == 340
    assert placed.fulfillment_state == FulfillmentState.ORDER_CREATED
    assert placed.payment_state == PaymentState.PENDING
    create_payload = json.loads(platform.creates[0])
    assert create_payload["product_items"][0]["sku_attr"] == "14:100#193#AZUL"
    assert create_payload["product_items"][0]["logistics_service_name"] \
        == "CAINIAO_STD"
    assert create_payload["logistics_address"]["cpf"] == "03105468188"

    # ── 7. THE CRASH: everything below runs on a FRESH process ─────
    engine.dispose()

    # ── 8. Resume: the retry reads the row, never re-creates ───────
    fresh_engine = create_engine_from_config(db_path=tmp_path / "flow.sqlite")
    fresh_orders = SqliteOrderRepository(fresh_engine, tenant_id="default")
    from mape.persistence import SqliteProductRepository as PR

    replays = []
    fresh_orch = DropshipOrchestrator(
        order_store=fresh_orders, product_store=PR(fresh_engine, "default"),
        tracer=Tracer(),
        order_placer=lambda p: replays.append(p) or {"order_id": "X"},
    )
    resumed = fresh_orch.fulfill("ML-1001", address)
    assert resumed.supplier_order_id == "90012345678901"
    assert replays == []                        # ONE create, ever

    # ── 9. PAY: reconciles with the platform (scenario C) ───────────
    flow = OrderFlow(
        fresh_orders, afterpay=platform.order_afterpay,
        tracking_get=platform.get_order_tracking,
        order_get=platform.get_order,
    )
    paid = flow.pay("ML-1001")
    assert paid.ok and "no afterpay call" in paid.detail
    assert platform.afterpays == []             # the platform said PAID
    assert fresh_orders.find_by_external_id("ML-1001").payment_state \
        == PaymentState.PAID

    # ── 10. TRACK: persists, advances, never regresses ──────────────
    tracked = flow.sync_tracking("ML-1001")
    assert tracked.ok
    row = fresh_orders.find_by_external_id("ML-1001")
    assert row.tracking_number == "BR00123456789"
    assert row.tracking_carrier == "CAINIAO"
    assert row.fulfillment_state == FulfillmentState.SHIPPED

    platform._delivered = True                   # the package lands

    class Delivered(DocPlatform):
        pass

    def delivered_tracking(ae, language="pt_BR"):
        raw = platform.get_order_tracking(ae)
        line = raw["result"]["data"]["tracking_detail_line_list"][0]
        line["detail_node_list"].append({
            "time_stamp": int(time.time()),
            "tracking_detail_desc": "Delivered — entregue ao comprador",
        })
        return raw

    flow._tracking = delivered_tracking
    flow.sync_tracking("ML-1001")
    assert fresh_orders.find_by_external_id("ML-1001").fulfillment_state \
        == FulfillmentState.DELIVERED

    # a stale poll never walks it back
    flow._tracking = platform.get_order_tracking
    flow.sync_tracking("ML-1001")
    assert fresh_orders.find_by_external_id("ML-1001").fulfillment_state \
        == FulfillmentState.DELIVERED

    fresh_engine.dispose()
