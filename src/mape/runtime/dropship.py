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
from ..core.contracts import (
    FulfillmentState, PaymentState, StoredProduct,
)
from ..debug.trace import Tracer


@dataclass
class DropshipResult:
    """The outcome of an automated dropship fulfillment."""

    order_id: str
    """The ML order ID that triggered this."""
    supplier_order_id: str
    """The AliExpress order ID."""
    supplier_cost_cents: int
    """What we paid the supplier for the PRODUCT (freight is separate)."""
    expected_margin_cents: int
    """The margin the checkpoint expected when it approved the sale."""
    tracking_number: str | None = None
    status: str = "placed"
    """placed | failed | skipped"""
    reason: str = ""
    """On failure: WHY (incomplete address, out of stock, …) — the
    caller prints it; a silent '✓' on a failed order lies."""
    freight_cents: int = 0
    """The REAL freight quote used in the order (0 = unknown/not quoted)."""
    landed_cost_cents: int = 0
    """The ACTUAL acquisition cost: product + real freight."""
    realized_margin_cents: int = 0
    """The margin corrected by the landed cost — the honest number
    once the acquisition closed (0 = acquisition not placed)."""


class DropshipOrchestrator:
    """Automates the atravessador: verified ML order → AliExpress order.

    The DOC flow (dropshipper quick-start), in order:
    1. Validate the address (country/province/city/address required —
       fails HERE instead of after the money moved)
    2. ds.product.get → the sku_attr + live stock of the SKU we ship
    3. ds.freight.query → delivery options; the chosen `code` becomes
       `logistics_service_name` (without it AE answers
       DELIVERY_METHOD_NOT_EXIST)
    4. ds.order.create with the customer's address (direct shipment)
    5. Parse the answer (order_list may be a list or {number: [...]};
       REPEATED_ORDER_ERROR with out_order_id = the SAME order)

    The core's checkpoint stays the gatekeeper: this module NEVER
    places an order for a product that wasn't VERIFIED. Failures
    quarantine the product (supplier problem) — except address/CPF
    problems, which are OUR data and must not hide the product.
    """

    def __init__(
        self,
        order_store=None,
        product_store=None,
        tracer: Tracer | None = None,
        order_placer=None,
        product_info=None,
        freight_quoter=None,
        cost_composer=None,
        on_placed=None,
    ) -> None:
        """Args:
        order_placer: places the supplier order. Production:
            AliexpressClient.place_order(); tests: a lambda/mock.
        product_info: optional (product_id) → {"sku_attr", "sku_id",
            "available_stock"} — the ds.product.get truth AT ORDER TIME.
        freight_quoter: optional (product_id, quantity, province,
            sku_id) → the chosen delivery option (ds.freight.query)
            with its `code` = logistics_service_name.
        cost_composer: optional (supplier_cost_cents, freight_cents)
            → AcquisitionCost — the FX/fees/import composition (core.
            costs) when the supplier charges in ANOTHER currency
            (ds.order.create: USD). Absent = the cost already speaks
            the books' currency (legacy/simulation path).
        """
        self._orders = order_store
        self._products = product_store
        self._tracer = tracer or Tracer()
        self._place_order = order_placer
        self._product_info = product_info
        self._freight = freight_quoter
        self._cost_composer = cost_composer
        self._on_placed = on_placed

    def fulfill(self, external_order_id: str, shipping_address: dict) -> DropshipResult | None:
        """Fulfill a VERIFIED order by placing the AliExpress dropship order.

        IDEMPOTENT: a retry never re-buys. The moment the supplier
        order id exists it is persisted on the row; a retry READS it
        and resumes (skips creation, answers the known result). The
        platform's out_order_id is the second wall — together a
        crash between steps cannot produce a second purchase.

        Args:
            external_order_id: the ML order ID (must be VERIFIED)
            shipping_address: the customer's address (goes to AliExpress directly)
                ML shape {"full_name", "phone", "address1", "city", "zip",
                "province/state", "country"} or the AE shape directly —
                to_logistics_address() normalizes both.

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

        # ── RESUME: the order was already placed in a previous run.
        # Persisted supplier_order_id = the step is DONE — answering
        # it again, never re-creating.
        if order.supplier_order_id:
            self._tracer.step(
                "dropship", "resume_existing_order",
                order=external_order_id,
                supplier_order=order.supplier_order_id,
            )
            return DropshipResult(
                order_id=external_order_id,
                supplier_order_id=order.supplier_order_id,
                supplier_cost_cents=order.supplier_cost_cents,
                expected_margin_cents=order.real_margin_cents,
                tracking_number=order.tracking_number or None,
                status="placed",
                freight_cents=order.freight_cents,
                landed_cost_cents=(
                    order.landed_cost_cents
                    or order.supplier_cost_cents + order.freight_cents
                ),
                realized_margin_cents=(
                    order.realized_margin_cents or order.real_margin_cents
                ),
            )

        # Find the product to get supplier info
        product = self._products.find_by_sku(order.sku) if self._products else None
        if product is None:
            self._tracer.step("dropship", "no_product", sku=order.sku)
            return None

        # 1. Address FIRST (doc FAQ 1775: AE answers
        #    B_DROPSHIPPER_DELIVERY_ADDRESS_VALIDATE_FAIL for a missing
        #    province/city/address — we say it BEFORE ordering).
        address = to_logistics_address(shipping_address)
        missing = missing_address_fields(address)
        if missing:
            self._persist_flow(
                external_order_id,
                destination_country=address.get("country", ""),
            )
            return self._fail(
                order, product,
                reason="incomplete address: " + ", ".join(missing),
                quarantine=False,
                step="invalid_address",
                missing=",".join(missing),
            )

        # The destination is part of the order's truth from here on.
        self._persist_flow(
            external_order_id,
            destination_country=address.get("country", ""),
            fulfillment_state=FulfillmentState.QUOTE_CONFIRMED,
        )

        # 2. Product truth at order time: sku_attr + stock (doc flow).
        #    The ORDERED VARIANT is a contract: when order.sku_id pins
        #    a variant, only THAT one may ship — no substitution.
        sku_attr = ""
        stock: int | None = None
        sku_id = order.sku_id
        import_charges_cents = 0
        info: dict = {}
        if self._product_info is not None:
            try:
                info = self._product_info(order.sku, sku_id=sku_id) or {}
            except Exception as exc:  # catalog unreachable ≠ cannot ship
                self._tracer.step("dropship", "product_info_failed", error=str(exc))
                info = {}
            sku_attr = str(info.get("sku_attr") or "")
            sku_id = str(info.get("sku_id") or sku_id or "")
            stock = info.get("available_stock")
            # AE's estimated_import_charges (product.get, per-SKU):
            # duties/taxes at destination when the platform reports
            # them — the honest source beats our own estimate
            import_charges_cents = int(info.get("import_charges_cents") or 0)
            if stock is not None and int(stock) <= 0:
                return self._fail(
                    order, product, reason="supplier out of stock",
                    quarantine=True, step="out_of_stock",
                    sku_id=sku_id,
                )

        # 3. Freight BEFORE the order: the delivery code the create API
        #    expects as logistics_service_name (doc flow). The FULL
        #    freight truth (fee, days, code) is persisted — decisions
        #    and reports read the same number the order paid.
        service_code = ""
        freight_cents = 0
        if self._freight is not None:
            try:
                quote = self._freight(
                    order.sku, order.quantity, address.get("province", ""), sku_id
                ) or {}
                service_code = str(quote.get("code") or "")
                freight_cents = int(quote.get("freight_cents") or 0)
                self._persist_flow(
                    external_order_id,
                    freight_cents=freight_cents,
                    logistics_code=service_code,
                )
            except Exception as exc:
                # Not deliverable to THIS address: our data problem, not
                # the product's — fail fast without quarantine.
                if any(marker in str(exc) for marker in (
                    "DELIVERY_NOT_AVAILABLE", "DELIVERY_INFO_EMPTY",
                )):
                    return self._fail(
                        order, product, reason=f"freight: {exc}",
                        quarantine=False, step="not_deliverable",
                    )
                # Otherwise proceed: logistics_service_name is optional
                # and ds.order.create re-checks it anyway.
                self._tracer.step("dropship", "freight_unavailable", error=str(exc))

        # Build the AliExpress order (dropshipping: ship directly to customer).
        # out_order_id is the API's idempotency key: a retry of the SAME
        # order must reuse it or AliExpress creates a second order.
        supplier_order_params = {
            "out_order_id": external_order_id,
            "logistics_address": address,
            "product_items": json_product_items(
                order, sku_attr=sku_attr, logistics_service_name=service_code,
            ),
        }

        # 4. ORDER_CREATING persisted BEFORE the API call: a crash in
        #    flight leaves a trace that the step started (the resume
        #    path still relies on supplier_order_id/REPEATED_ORDER).
        self._persist_flow(
            external_order_id,
            sku_id=sku_id,
            fulfillment_state=FulfillmentState.ORDER_CREATING,
        )

        # 5. Place the order
        try:
            response = self._place_order(supplier_order_params)
            parsed = parse_create_response(response)
        except Exception as exc:
            self._persist_flow(
                external_order_id,
                fulfillment_state=FulfillmentState.FAILED,
            )
            # Address/CPF/name/city problems are OUR input data — the
            # platform's B_DROPSHIPPER_DELIVERY_ADDRESS* family says
            # the FORM rejected the payload, not that the product is
            # bad. Quarantining here buries the real fix (the address)
            # — learned live: CPF-not-match and city-accent failures
            # quarantined a healthy product twice (2026-10-09).
            is_address_problem = (
                "B_DROPSHIPPER_DELIVERY_ADDRESS" in str(exc)
            )
            return self._fail(
                order, product, reason=str(exc),
                quarantine=not is_address_problem, step="failed",
            )

        if parsed.get("warning"):
            self._tracer.step(
                "dropship", "supplier_warning",
                order=external_order_id, warning=str(parsed["warning"]),
            )

        # Extract the supplier order info. The MOCK answers
        # {order_id, order_amount, tracking_number}; the real API
        # (doc) answers {result: {is_success, order_list[]}} with NO
        # amount and NO tracking — those arrive later by message push.
        supplier_order_id = parsed.get("order_id", "")
        from ..core.money import to_cents

        raw_amount = parsed.get("order_amount", "")
        if raw_amount:
            # the platform's OWN amount — beats every estimate
            cost = to_cents(str(raw_amount))
        elif int(info.get("unit_cost_supplier_cents") or 0):
            # ds.order.create answers NO amount (doc) — the USD list
            # price at order time is the honest supplier truth; the
            # composer converts it. The CATALOG cost (market ccy)
            # would double-convert and lie.
            cost = int(info["unit_cost_supplier_cents"]) * order.quantity
        else:
            # no product_info (simulation) — the catalog's cost, in
            # the BOOKS' currency: no composer should be wired there
            cost = product.unit_cost_cents * order.quantity
        tracking = parsed.get("tracking_number")

        # The LANDED cost. With a cost_composer the supplier charges
        # ANOTHER currency (ds.order.create: USD): the composition
        # converts with the LIVE fx rate, adds the conversion spread,
        # the bank transfer fee and the import charges — every layer
        # VISIBLE, persisted, auditable. FX down at composition time
        # (AFTER the order placed) must NOT crash and must NOT invent:
        # fall back to the raw amount with fx_rate='' — the gap is
        # EXPOSED on the row, the report can flag it.
        composed_layers = None
        if self._cost_composer is not None and cost:
            try:
                composed = self._cost_composer(
                    cost, int(freight_cents or 0),
                    import_charges_cents=import_charges_cents,
                )
                composed_layers = composed.breakdown()
                landed = composed.landed_cents()
                cost = composed.product_in_market_cents()
            except Exception as exc:
                # FX down AFTER the order placed must NOT crash and
                # must NOT invent: raw amount lands with fx_rate=''
                # — the gap is EXPOSED on the row, auditable
                self._tracer.step(
                    "dropship", "fx_composition_unavailable",
                    order=external_order_id, error=str(exc),
                )
                landed = cost + int(freight_cents or 0) + import_charges_cents
        else:
            landed = cost + int(freight_cents or 0)
            if import_charges_cents:
                # no composer (same-currency world), but the platform
                # still reported import duties: they are REAL cost
                landed += import_charges_cents
        realized = (
            order.real_margin_cents
            + product.unit_cost_cents * order.quantity
            - landed
        )

        # 6. ORDER_CREATED + supplier_order_id persisted THE MOMENT
        # they exist — the idempotency anchor for every retry.
        persist_fields = dict(
            supplier_order_id=supplier_order_id,
            supplier_cost_cents=cost,
            landed_cost_cents=landed,
            realized_margin_cents=realized,
            fulfillment_state=FulfillmentState.ORDER_CREATED,
            payment_state=PaymentState.PENDING,
        )
        if composed_layers:
            persist_fields.update(
                fx_rate=composed_layers["fx_rate"],
                fx_fee_cents=composed_layers["fx_fee_cents"],
                transfer_fee_cents=composed_layers["transfer_fee_cents"],
                import_charges_cents=composed_layers["import_charges_cents"],
                destination_currency=composed_layers["market_currency"],
            )
        if tracking:
            persist_fields["tracking_number"] = tracking
        self._persist_flow(external_order_id, **persist_fields)

        # 7. The acquisition journal hook — FIRES ONCE, only on a
        # FRESH placement (the resume path answers long before
        # reaching here). The cmd wires it to posting_acquisition:
        # the ledger sees the acquisition the MOMENT it exists.
        if self._on_placed is not None:
            try:
                self._on_placed(
                    order_id=external_order_id,
                    supplier_order_id=supplier_order_id,
                    product_in_market_cents=(composed_layers or {}).get(
                        "product_in_market_cents", cost,
                    ),
                    freight_cents=int(freight_cents or 0),
                    fx_fee_cents=(composed_layers or {}).get(
                        "fx_fee_cents", 0,
                    ),
                    transfer_fee_cents=(composed_layers or {}).get(
                        "transfer_fee_cents", 0,
                    ),
                    import_charges_cents=(
                        (composed_layers or {}).get(
                            "import_charges_cents", import_charges_cents,
                        )
                    ),
                )
            except Exception as exc:  # journal failure ≠ order failure
                self._tracer.step(
                    "dropship", "acquisition_journal_failed",
                    order=external_order_id, error=str(exc),
                )

        result = DropshipResult(
            order_id=external_order_id,
            supplier_order_id=supplier_order_id,
            supplier_cost_cents=cost,
            expected_margin_cents=order.real_margin_cents,
            tracking_number=tracking,
            freight_cents=int(freight_cents or 0),
            landed_cost_cents=landed,
            realized_margin_cents=realized,
        )

        self._tracer.step(
            "dropship", "placed",
            order=external_order_id,
            supplier_order=supplier_order_id,
            cost=cost,
            freight=freight_cents,
            landed=landed,
            realized_margin=realized,
        )
        return result

    def _persist_flow(self, external_order_id: str, **fields) -> None:
        """Persist a flow fact the MOMENT it exists.

        The real repo has update_fulfillment (surgical UPDATE that
        never touches the sale's economic columns); simpler stores
        (the fakes in tests) get the same truth via save() with a
        replaced immutable order.
        """
        if self._orders is None:
            return
        updater = getattr(self._orders, "update_fulfillment", None)
        if updater is not None:
            updater(external_order_id, **fields)
            return
        current = self._orders.find_by_external_id(external_order_id)
        if current is None:
            return
        import dataclasses

        self._orders.save(dataclasses.replace(current, **fields))

    def _fail(
        self,
        order,
        product: StoredProduct,
        *,
        reason: str,
        quarantine: bool,
        step: str,
        **trace,
    ) -> DropshipResult:
        """Record a fulfillment failure; quarantine only SUPPLIER faults.

        Address/CPF/birthday problems are OUR input data — hiding the
        product in quarantine would bury the real fix (the address).
        """
        self._tracer.step("dropship", step, order=order.external_order_id,
                          error=reason, **trace)
        if quarantine:
            self._quarantine_product(product, f"dropship failed: {reason}")
        return DropshipResult(
            order_id=order.external_order_id,
            supplier_order_id="",
            supplier_cost_cents=0,
            expected_margin_cents=order.real_margin_cents,
            status="failed",
            reason=reason,
        )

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

#: Doc-required logistics_address fields (ds.order.create parameter
#: table: country/province/city/address = "yes").
AE_REQUIRED_ADDRESS_FIELDS = ("country", "province", "city", "address")


def missing_address_fields(address: dict) -> list[str]:
    """Required address fields absent from the payload (checked BEFORE ordering).

    Doc FAQ 1775: AE answers B_DROPSHIPPER_DELIVERY_ADDRESS_VALIDATE_FAIL
    ("Please select a State/Province/County", "Please enter a City") only
    AFTER the order attempt — we fail fast instead.

    BR extras (captured doc DS_ORDER_FIELDS + address rules): the name
    must have 2-32 chars around a space (the CPF check reads it) and the
    CPF travels in BARE DIGITS (11).
    """
    missing = [
        field for field in AE_REQUIRED_ADDRESS_FIELDS
        if not str(address.get(field) or "").strip()
    ]
    if str(address.get("country") or "").upper() == "BR":
        name = str(address.get("full_name") or address.get("contact_person") or "")
        parts = name.split()
        if not parts or len(parts) < 2 or not (2 <= len(name.strip()) <= 200):
            missing.append("full_name")
        digits = re.sub(r"[^0-9]", "", str(address.get("cpf") or ""))
        if len(digits) != 11:
            missing.append("cpf")
    return missing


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
    def fold(field: str) -> None:
        """ASCII-fold a place name — AE's tree keeps them folded.

        Live proof (2026-10-09): the tree answers 'Goias'/'Luziania'
        and ds.order.create rejects 'Luziânia' with VALIDATE_FAIL
        ("Please enter a City"). The fold is one-way honest: what the
        platform publishes is what we send.
        """
        import unicodedata

        value = str(out.get(field) or "")
        folded = unicodedata.normalize("NFKD", value)
        folded = "".join(c for c in folded if not unicodedata.combining(c))
        if folded:
            out[field] = folded

    put("province", "state", "region", "state_name")
    put("city", "municipality")
    fold("province")
    fold("city")
    put("address", "address1", "street", "address_line1")
    put("address2", "address_line2")
    put("zip", "zipcode", "postcode", "cep")
    # The phone's country code follows the DESTINATION (doc: "country
    # code of the phone") — the old fixed "55" rang Brazil for every
    # customer. An explicit phone_country from the caller always wins;
    # an unknown destination omits the OPTIONAL field instead of lying.
    from ..market.context import COUNTRY_PHONE_PREFIX

    put(
        "phone_country", "phone_country_code",
        default=COUNTRY_PHONE_PREFIX.get(out.get("country", ""), ""),
    )
    # AE wants bare LOCAL digits: "(11) 99999-8888" → "11999998888".
    # The country prefix lives in phone_country — "+55 61 98183-9037"
    # must become "61981839037" or AE answers VALIDATE_FAIL "Please
    # enter 10 - 11 numbers" (learned live 2026-10-09). A number that
    # is already local length (a BR DDD can BE 55 — Pelotas) stays.
    if not out.get("mobile_no"):
        digits = re.sub(r"[^0-9]", "", pick("mobile_no", "phone", "phone_number", "tel"))
        prefix = out.get("phone_country", "")
        if prefix and digits.startswith(prefix) and len(digits) > 11:
            digits = digits[len(prefix):]
        if digits:
            out["mobile_no"] = digits
    put("cpf", "document", "tax_id")
    if out.get("cpf"):
        # Doc: cpf in BARE digits ("03105468188", never "031.054.681-88")
        out["cpf"] = re.sub(r"[^0-9]", "", out["cpf"])

    return out


def ae_product_id(sku: str) -> str:
    """The platform's numeric product id from any of OUR sku spellings.

    Catalog skus travel as ``AE-<product_id>``; the API wants the bare
    digits. A sku that is NEITHER pure digits nor AE-prefixed has NO
    AliExpress backing — the honest answer is EMPTY (ordering the
    ``MUG-01`` digits as product_id 1 would buy garbage).
    """
    s = str(sku or "").strip()
    if s.isdigit():
        return s
    if s.upper().startswith("AE-"):
        return "".join(c for c in s if c.isdigit())
    return ""


def json_product_items(
    order, sku_attr: str = "", logistics_service_name: str = ""
) -> list[dict]:
    """Build the AliExpress order items from our stored order.

    ONLY the documented fields travel: product_id, product_count,
    sku_attr, logistics_service_name, order_memo (ds.order.create
    parameter table). `product_price` is NOT part of the contract (the
    price we pay is decided by AE, not by us) — an undocumented field
    makes the API reject the order.
    """
    item = {
        "product_id": order.sku,
        "product_count": order.quantity,
    }
    if sku_attr:
        item["sku_attr"] = sku_attr
    if logistics_service_name:
        item["logistics_service_name"] = logistics_service_name
    return [item]


def _truthy(value) -> bool:
    """The API answers booleans as bools OR strings ('true'/'1')."""
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes")
    return bool(value)


def _order_ids(order_list) -> list[str]:
    """order_list arrives as a list, a scalar or {"number": [...]}.

    The doc shows Number[]; the live answer sometimes wraps the ids
    under `number` — as the TOP object OR as items INSIDE the list
    ([{number: [...]}], seen in the wild) — indexing blindly would
    yield the dict's str() as the "id".
    """
    if order_list in (None, ""):
        return []

    def _unwrap(candidate):
        if isinstance(candidate, dict):
            nested = candidate.get("number") or candidate.get("order_ids") or []
            if isinstance(nested, dict):
                nested = list(nested.values())
            return _unwrap(nested) if nested else []
        if isinstance(candidate, (list, tuple)):
            out: list[str] = []
            for item in candidate:
                out.extend(_unwrap(item))
            return out
        return [str(candidate)] if candidate not in (None, "") else []

    return _unwrap(order_list)


def parse_create_response(response: dict) -> dict:
    """Normalize the ds.order.create answer (mock + real doc shapes).

    Doc: {result: {is_success, error_code, error_msg, order_list}}.
    Traps the doc/FAQ show:
    - is_success can be the STRING "true" while error_msg still carries
      junk → honor the flag, surface the message as a warning
    - REPEATED_ORDER_ERROR means "the same out_order_id already exists"
      → SUCCESS with that id (idempotency), never a double order
    - a falsy is_success with error_msg → raise so the caller can
      quarantine (stock/price/blacklist problems)

    Returns {"order_id", "order_amount", "tracking_number", "warning"}.
    """
    if not isinstance(response, dict):
        raise RuntimeError(f"unexpected supplier answer: {response!r:.200}")

    result = response.get("result")
    if not isinstance(result, dict):
        data = response.get("data")
        if isinstance(data, dict) and isinstance(data.get("result"), dict):
            result = data["result"]
        elif isinstance(data, dict) and "order_id" in data:
            result = data
    if not isinstance(result, dict):
        if "order_id" in response or "order_amount" in response:
            # The MOCK/simulator shape: flat keys at the top level.
            return {
                "order_id": str(response.get("order_id") or ""),
                "order_amount": str(response.get("order_amount") or ""),
                "tracking_number": response.get("tracking_number") or None,
                "warning": "",
            }
        raise RuntimeError("AliExpress answered without a result payload")

    error_code = str(result.get("error_code") or "")
    error_msg = str(result.get("error_msg") or "")
    ids = _order_ids(result.get("order_list"))
    repeated = error_code == "REPEATED_ORDER_ERROR"
    success = _truthy(result.get("is_success")) or (repeated and bool(ids))

    if not success:
        raise RuntimeError(
            f"AE DS order.create failed: {error_code or '?'} — "
            f"{error_msg or 'unknown'}"
        )

    return {
        "order_id": ids[0] if ids else str(result.get("order_id") or ""),
        "order_amount": str(result.get("order_amount") or ""),
        "tracking_number": result.get("tracking_number") or None,
        # is_success=true + error_msg: the doc shows both together
        "warning": error_msg if (error_msg and not repeated) else "",
    }
