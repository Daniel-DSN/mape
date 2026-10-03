"""Dropship orchestrator — the atravessador flow automated.

THE BUSINESS MODEL (the user's original vision):
    1. Trend detected → list on ML (NO stock purchased)
    2. Customer buys on ML → payment confirmed
    3. NOW order from AliExpress → AliExpress ships directly to customer
    4. Margin = ML price − AliExpress cost − ML fees
    5. We NEVER hold stock, NEVER pay upfront

This module automates step 3: when an order is verified (checkpoint
PROCEED), it places the AliExpress order with the customer's shipping
address. The checkpoint already validated the economics BEFORE the
purchase — the margin is proven before we spend a cent.

Safety guarantees:
- Only VERIFIED orders are dropped (checkpoint must pass first)
- The supplier order includes the customer's address (direct shipment)
- The cost is within the expected margin (validated by checkpoint)
- If the supplier order fails, the product is quarantined
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from ..core.checkpoint import Verdict
from ..core.contracts import StoredProduct
from ..debug.trace import Tracer


@dataclass
class DropshipResult:
    """The outcome of an automated dropship fulfillment."""

    order_id: str
    """The ML order ID that triggered this."""
    supplier_order_id: str
    """The AliExpress order ID."""
    supplier_cost_cents: int
    """What we paid the supplier."""
    expected_margin_cents: int
    """The margin we expect after ML settles."""
    tracking_number: str | None = None
    status: str = "placed"
    """placed | failed | skipped"""


class DropshipOrchestrator:
    """Automates the atravessador: verified ML order → AliExpress order.

    The flow:
    1. Check the order passed the core's checkpoint (VERIFIED)
    2. Find the supplier entry (from the Alibaba supplier or CSV)
    3. Call the supplier's order endpoint with the customer's address
    4. Record the supplier order ID and tracking
    5. If anything fails → quarantine the product (human investigates)

    This module NEVER places an order for a product that hasn't been
    verified by the core's checkpoint. The checkpoint is the gatekeeper.
    """

    def __init__(
        self,
        order_store=None,
        product_store=None,
        tracer: Tracer | None = None,
        order_placer=None,
    ) -> None:
        """Args:
        order_placer: a callable that places the supplier order.
            In production: AlibabaClient.place_order()
            In tests: a lambda that returns a mock response.
        """
        self._orders = order_store
        self._products = product_store
        self._tracer = tracer or Tracer()
        self._place_order = order_placer

    def fulfill(self, external_order_id: str, shipping_address: dict) -> DropshipResult | None:
        """Fulfill a VERIFIED order by placing the AliExpress dropship order.

        Args:
            external_order_id: the ML order ID (must be VERIFIED)
            shipping_address: the customer's address (goes to AliExpress directly)
                ML shape {"full_name", "phone", "address1", "city", "zip",
                "province/state", "country"} or the AE shape directly —
                to_logistics_address() normalizes both (missing required
                country/province/city/address are surfaced by the API).

        Returns:
            DropshipResult with the supplier order ID, or None if:
            - the order doesn't exist
            - the order hasn't passed the checkpoint (not VERIFIED)
            - no supplier entry is found for this SKU
        """
        if self._orders is None or self._place_order is None:
            return None

        order = self._orders.find_by_external_id(external_order_id)
        if order is None:
            self._tracer.step("dropship", "order_not_found", order=external_order_id)
            return None

        if order.verdict != Verdict.PROCEED.value:
            self._tracer.step(
                "dropship", "not_verified",
                order=external_order_id, verdict=order.verdict,
            )
            return None

        # Find the product to get supplier info
        product = self._products.find_by_sku(order.sku) if self._products else None
        if product is None:
            self._tracer.step("dropship", "no_product", sku=order.sku)
            return None

        # Build the AliExpress order (dropshipping: ship directly to customer).
        # out_order_id is the API's idempotency key: a retry of the SAME
        # order must reuse it or AliExpress creates a second order.
        supplier_order_params = {
            "out_order_id": external_order_id,
            "logistics_address": to_logistics_address(shipping_address),
            "product_items": json_product_items(order),
        }

        # Place the order
        try:
            response = self._place_order(supplier_order_params)
        except Exception as exc:
            self._tracer.step("dropship", "failed", order=external_order_id, error=str(exc))
            # Quarantine the product on fulfillment failure
            self._quarantine_product(product, f"dropship failed: {exc}")
            return DropshipResult(
                order_id=external_order_id,
                supplier_order_id="",
                supplier_cost_cents=0,
                expected_margin_cents=0,
                status="failed",
            )

        # Extract the supplier order info. The MOCK answers
        # {order_id, order_amount, tracking_number}; the real API
        # (doc) answers {result: {is_success, order_list[]}} with NO
        # amount and NO tracking — those arrive later by message push.
        data = response.get("data") if isinstance(response.get("data"), dict) else {}
        api_result = response.get("result") if isinstance(response.get("result"), dict) else {}
        order_list = api_result.get("order_list") or []
        supplier_order_id = str(
            response.get("order_id")
            or (order_list[0] if order_list else "")
            or data.get("order_id")
            or ""
        )
        from ..core.money import to_cents

        raw_amount = (
            response.get("order_amount")
            or data.get("pay_amount")
            or ""
        )
        if raw_amount:
            cost = to_cents(str(raw_amount))
        else:
            # ds.order.create returns no amount: the honest cost is
            # what the catalog says the supplier charges.
            cost = product.unit_cost_cents * order.quantity
        tracking = response.get("tracking_number") or data.get("tracking_number")

        result = DropshipResult(
            order_id=external_order_id,
            supplier_order_id=supplier_order_id,
            supplier_cost_cents=cost,
            expected_margin_cents=order.real_margin_cents,
            tracking_number=tracking,
        )

        self._tracer.step(
            "dropship", "placed",
            order=external_order_id,
            supplier_order=supplier_order_id,
            cost=cost,
        )
        return result

    def _quarantine_product(self, product: StoredProduct, reason: str) -> None:
        """Quarantine a product after a fulfillment failure."""
        from ..core.pipeline import Stage
        updated = StoredProduct(
            **{
                **product.__dict__,
                "stage_before_quarantine": product.stage,
                "stage": Stage.QUARANTINED.value,
            }
        )
        if self._products is not None:
            self._products.save(updated)


#: The EXACT `logistics_address` field names of aliexpress.ds.order.create
#: (docs/aliexpress/api/ae-dropshipper/aliexpressdsordercreate.md). Anything
#: outside this set is an unknown field to the API.
AE_LOGISTICS_FIELDS = (
    "address", "address2", "city", "contact_person", "country", "cpf",
    "full_name", "foreigner_passport_no", "is_foreigner", "locale",
    "location_tree_address_id", "mobile_no", "passport_no",
    "passport_no_date", "passport_organization", "phone_country",
    "province", "rut_no", "tax_company", "tax_number", "vat_no", "zip",
)


def to_logistics_address(shipping_address: dict) -> dict:
    """Map the Mercado Livre address onto the AE `logistics_address` DTO.

    Doc: country, province, city and address are REQUIRED and the names
    are fixed — ML sends address1/phone/state. The API answers
    B_DROPSHIPPER_DELIVERY_ADDRESS_VALIDATE_FAIL (or rejects the unknown
    field), so the translation happens here, once, before anything ships.

    An already-AE-shaped payload passes through field by field, so
    AE-only extras (rut_no, locale, ...) survive untouched.
    """
    src = dict(shipping_address or {})
    out = {
        key: src[key] for key in AE_LOGISTICS_FIELDS
        if src.get(key) not in (None, "")
    }

    def pick(*keys, default=""):
        for key in keys:
            value = src.get(key)
            if value not in (None, ""):
                return str(value)
        return default

    def put(field, *aliases, default=""):
        if out.get(field):
            return
        value = pick(*aliases, default=default)
        if value:
            out[field] = value

    name = pick("full_name", "contact_person", "name", "buyer")
    if name:
        out.setdefault("full_name", name)
        out.setdefault("contact_person", name)
    put("country", "country_code", default="BR")
    out["country"] = out["country"].upper()          # AE expects ISO upper
    put("province", "state", "region", "state_name")
    put("city", "municipality")
    put("address", "address1", "street", "address_line1")
    put("address2", "address_line2")
    put("zip", "zipcode", "postcode", "cep")
    put("phone_country", default="55")
    # AE wants bare digits: "(11) 99999-8888" → "11999998888"
    if not out.get("mobile_no"):
        digits = re.sub(r"[^0-9+]", "", pick("mobile_no", "phone", "phone_number", "tel"))
        if digits:
            out["mobile_no"] = digits
    put("cpf", "document", "tax_id")

    return out


def json_product_items(order) -> list[dict]:
    """Build the AliExpress order items from our stored order.

    ONLY the documented fields travel: product_id, product_count,
    sku_attr, logistics_service_name, order_memo. `product_price` is
    NOT part of the contract (the price we pay is decided by AE, not
    by us) — an undocumented field makes the API reject the order.
    """
    return [{
        "product_id": order.sku,
        "product_count": order.quantity,
    }]
