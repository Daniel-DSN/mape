"""Mercado Livre translator — raw API JSON ⇄ core DTOs.

Every method here takes raw data from the gateway and returns a core
DTO (from ``mape.core.contracts``), or implements a core Port
(``CommissionQuotePort``, ``ShippingQuotePort``).

The translation rules are grounded in the ML API research:
- ``order_items[].sale_fee`` → the REAL commission (never estimated)
- ``payments[].shipping_cost`` → what the buyer paid for shipping
- ``shipping.tags["mandatory_free_shipping"]`` → above the threshold
- ``discounts.seller`` → the seller-funded campaign share

All monetary conversions use ``mape.core.money.to_cents`` — the
boundary where floats die and integer cents are born.
"""

from __future__ import annotations

from ..core.contracts import OrderEvent, TrendKeyword
from ..core.money import to_cents
from ..gateway.http import GatewayClient


class MercadoLivreTranslator:
    """Implements the core's Port protocols against the ML API.

    Used by the runtime to:
    - Fetch recent orders and normalize them into OrderEvent DTOs
    - Quote the real commission for a hypothetical price
    - Quote the real shipping cost for a product's dimensions
    """

    def __init__(self, client: GatewayClient) -> None:
        self._client = client

    # ------------------------------------------------------------------
    # Order ingestion (feeds the pipeline's SOLD event)
    # ------------------------------------------------------------------

    def fetch_recent_orders(self, seller_id: int) -> list[OrderEvent]:
        """Fetch recent orders and normalize each into a core OrderEvent."""
        raw_orders = self._client.get(
            "/orders/search/recent",
            params={"seller": seller_id, "sort": "date_desc"},
        )
        results = raw_orders.get("results") or []
        return [self.order_to_event(order) for order in results]

    def order_to_event(self, raw_order: dict) -> OrderEvent:
        """Translate one raw ML order into a core OrderEvent.

        The mapping (from the ML API research):
        - ``order_items[0].unit_price`` → unit_price_cents (what was charged)
        - ``order_items[0].sale_fee`` → commission_cents (the REAL fee)
        - ``payments[].shipping_cost`` → buyer_paid_shipping_cents
        - ``tags`` → fraud_flagged if ``fraud_risk_detected`` present
        - ``status`` → paid if status is "paid"
        """
        # Most orders have exactly one item; take the first for now.
        # Multi-item packs are handled by allocate_pack_shipping in the core.
        items = raw_order.get("order_items") or [{}]
        first_item = items[0] if items else {}
        item = first_item.get("item") or {}

        payments = raw_order.get("payments") or [{}]
        buyer_shipping = sum(
            to_cents(p.get("shipping_cost") or 0)
            for p in payments
        )

        tags = raw_order.get("tags") or []
        fraud = "fraud_risk_detected" in tags

        return OrderEvent(
            external_order_id=str(raw_order.get("id", "")),
            sku=str(item.get("seller_sku") or item.get("id", "")),
            channel="marketplace",
            quantity=int(first_item.get("quantity") or 1),
            unit_price_cents=to_cents(first_item.get("unit_price") or 0),
            commission_cents=to_cents(first_item.get("sale_fee") or 0),
            buyer_paid_shipping_cents=buyer_shipping,
            fraud_flagged=fraud,
            paid=raw_order.get("status") == "paid",
        )

    # ------------------------------------------------------------------
    # CommissionQuotePort (for the pricing mode — before listing)
    # ------------------------------------------------------------------

    def quote_commission(
        self,
        price_cents: int,
        category_id: str,
        listing_type_id: str = "gold_special",
        logistic_type: str = "drop_off",
    ) -> int:
        """Query the REAL commission ML would charge at this price.

        Research: GET /sites/MLB/listing_prices returns
        ``sale_fee_amount`` (the total cut: percentage + fixed fee).
        The MLB percentage varies by category, price range and
        commercial factors — ALWAYS query, never hardcode.
        """
        price_brl = price_cents / 100  # ML expects BRL, not cents
        raw = self._client.get(
            "/sites/MLB/listing_prices",
            params={
                "price": price_brl,
                "category_id": category_id,
                "listing_type_id": listing_type_id,
                "logistic_type": logistic_type,
            },
        )
        return to_cents(raw.get("sale_fee_amount") or 0)

    # ------------------------------------------------------------------
    # ShippingQuotePort (for the pricing mode — before listing)
    # ------------------------------------------------------------------

    def quote_shipping(
        self,
        dimensions: str,
        item_price_cents: int,
        logistic_type: str = "drop_off",
        free_shipping: bool = True,
        origin_zip_code: str = "",
    ) -> int:
        """Query the REAL shipping cost the seller would pay.

        Research: GET /users/$SELLER_ID/shipping_options/free with
        dimensions (HxWxL,weight), item_price, logistic_type and
        free_shipping (query BOTH true and false for both scenarios).
        """
        params = {
            "dimensions": dimensions,
            "item_price": item_price_cents / 100,
            "logistic_type": logistic_type,
            "free_shipping": str(free_shipping).lower(),
        }
        if origin_zip_code:
            params["zip_code"] = origin_zip_code

        raw = self._client.get(
            "/users/me/shipping_options/free",
            params=params,
        )
        coverage = raw.get("coverage") or {}
        all_country = coverage.get("all_country") or {}
        return to_cents(all_country.get("list_cost") or 0)

    # ------------------------------------------------------------------
    # Helper: check if a listing has mandatory free shipping
    # ------------------------------------------------------------------

    def is_mandatory_free_shipping(self, item_id: str) -> bool:
        """Check if ML forces free shipping on this listing.

        Research: the ``mandatory_free_shipping`` tag appears when
        the price is above the channel's threshold (TH).
        """
        raw = self._client.get(f"/items/{item_id}")
        shipping = raw.get("shipping") or {}
        tags = shipping.get("tags") or []
        return "mandatory_free_shipping" in tags

    # ------------------------------------------------------------------
    # TrendSource (feeds the sourcing compass — what to sell)
    # ------------------------------------------------------------------

    def fetch_trends(self, category_id: str | None = None) -> list[TrendKeyword]:
        """Fetch trending keywords from ML and normalize to core DTOs.

        ML returns 50 trends organized in three segments:
        - positions 1–10: 'growth' (biggest revenue increase this week)
        - positions 11–30: 'most_wanted' (highest search volume)
        - positions 31–50: 'popular' (significant week-over-week growth)

        The source is 'mercadolivre' — the aggregator combines it
        with other marketplaces for a multi-source signal.
        """
        path = f"/trends/MLB/{category_id}" if category_id else "/trends/MLB"
        raw_trends = self._client.get(path)

        keywords: list[TrendKeyword] = []
        for position, trend in enumerate(raw_trends, start=1):
            segment = (
                "growth" if position <= 10
                else "most_wanted" if position <= 30
                else "popular"
            )
            keywords.append(TrendKeyword(
                keyword=trend.get("keyword", ""),
                source="mercadolivre",
                rank_position=position,
                segment=segment,
            ))
        return keywords

    # ------------------------------------------------------------------
    # Listing publisher (PRICED → LISTED)
    # ------------------------------------------------------------------

    def publish_listing(self, listing_data: dict) -> dict:
        """Publish a listing to Mercado Livre (POST /items).

        Returns the ML response: item_id, permalink, status.
        In sandbox mode (MockTransport), the test provides the response.
        """
        return self._client.post("/items", json_body=listing_data)

    # ------------------------------------------------------------------
    # Shipment tracking (DISPATCHED → DELIVERED)
    # ------------------------------------------------------------------

    def fetch_shipment(self, shipment_id: str) -> dict:
        """Fetch one shipment's status and tracking history.

        Returns: status (pending/handling/shipped/delivered/...),
        tracking_number, base_cost, status_history with timestamps.
        """
        return self._client.get(f"/shipments/{shipment_id}")

    def fetch_order_shipments(self, order_id: str) -> list[dict]:
        """All shipments associated with an order (forward + returns)."""
        return self._client.get(f"/orders/{order_id}/shipments")

    @staticmethod
    def shipment_is_delivered(raw_shipment: dict) -> bool:
        """True when the shipment's status is 'delivered'."""
        return (raw_shipment.get("status") or "").lower() == "delivered"

    @staticmethod
    def shipment_status(raw_shipment: dict) -> str:
        return (raw_shipment.get("status") or "unknown").lower()
