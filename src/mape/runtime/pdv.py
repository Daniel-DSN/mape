"""PDV (point of sale) — the counter cart with honest margins.

The counter sale model:
- No marketplace commission, no marketplace shipping
- Margin floor: 10% (counter) instead of 15% (marketplace)
- Cost comes from the supplier router (never hardcoded)
- Every item passes the 9-law checkpoint before the sale closes
- Payment fees (maquininha) are REAL costs: the checkpoint judges
  the margin AFTER the acquirer's cut — never the fantasy margin

The cart flow:
1. Operator adds items (sku, quantity, unit price)
2. Optional cart-level discount (percent or fixed cents)
3. `pay(method)` — fee applied, checkpoints re-run with the fee,
   change computed (cash), sale persisted:
   - StoredOrder per item (channel=counter)
   - posting_counter_sale in the ledger (balanced by construction)
   - product stage → settled
   - receipt text (cupom não fiscal)
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum

from ..core.accounting import posting_counter_sale
from ..core.checkpoint import Verdict, evaluate_checkpoint
from ..core.formula import SaleSnapshot
from ..core.laws import MarginFloors
from ..core.money import format_brl
from ..supplier.router import SupplierRouter


# ---------------------------------------------------------------------------
# Payment: methods and the acquirer's real fees
# ---------------------------------------------------------------------------


class PaymentMethod(str, Enum):
    """How the customer paid at the counter."""

    DINHEIRO = "dinheiro"
    PIX = "pix"
    DEBITO = "debito"
    CREDITO_1X = "credito"
    CREDITO_NX = "credito_parcelado"
    """Installments: CREDITO_NX with installments > 1."""


@dataclass(frozen=True)
class PaymentFees:
    """The acquirer's fee table — configure with YOUR maquininha.

    Defaults are Brazilian market averages; replace with the real
    rates from your contract (Mercado Pago, Stone, SumUp, etc.).
    """

    dinheiro_percent: Decimal = Decimal("0")
    """Cash has no acquirer — but count the drawer honestly."""

    pix_percent: Decimal = Decimal("0")
    """Most BR acquirers charge 0.99%–1.99% for PIX received via
    machine; 0 if received as a plain PIX transfer."""

    debito_percent: Decimal = Decimal("1.99")
    credito_1x_percent: Decimal = Decimal("3.99")
    credito_nx_percent: Decimal = Decimal("4.49")
    """Base rate for installments (2x–12x)."""

    credito_installment_extra_percent: Decimal = Decimal("0")
    """Extra percent per installment ABOVE the first (some
    acquirers charge 2.99%/parcela on top of the base)."""

    def __post_init__(self) -> None:
        """Accept Decimal, str or float for every rate — normalize."""
        for name in (
            "dinheiro_percent", "pix_percent", "debito_percent",
            "credito_1x_percent", "credito_nx_percent",
            "credito_installment_extra_percent",
        ):
            value = getattr(self, name)
            if not isinstance(value, Decimal):
                object.__setattr__(self, name, Decimal(str(value)))

    def fee_cents(
        self,
        method: PaymentMethod,
        net_revenue_cents: int,
        installments: int = 1,
    ) -> int:
        """The acquirer's cut for this sale, in integer cents."""
        if method == PaymentMethod.DINHEIRO:
            rate = self.dinheiro_percent
        elif method == PaymentMethod.PIX:
            rate = self.pix_percent
        elif method == PaymentMethod.DEBITO:
            rate = self.debito_percent
        elif method == PaymentMethod.CREDITO_1X:
            rate = self.credito_1x_percent
        elif method == PaymentMethod.CREDITO_NX:
            extra = self.credito_installment_extra_percent * max(
                0, installments - 1
            )
            rate = self.credito_nx_percent + extra
        else:  # pragma: no cover — enum is closed
            raise ValueError(f"unknown payment method: {method}")

        fee = (
            Decimal(net_revenue_cents) * rate / Decimal(100)
        ).to_integral_value(rounding="ROUND_HALF_UP")
        return int(fee)


# ---------------------------------------------------------------------------
# Errors and results
# ---------------------------------------------------------------------------


class PdvBlockedError(Exception):
    """The sale cannot close: a law would be broken.

    Carries the violations so the operator sees exactly WHAT broke
    (usually margin_floor after the payment fee) and can fix the price.
    """

    def __init__(self, violations: list[str], totals=None, suggestions=None) -> None:
        self.violations = violations
        self.totals = totals
        self.suggestions = suggestions or []
        """Per-item minimum prices: [{sku, minimum_price_cents}]."""
        super().__init__("; ".join(violations))


def suggested_minimum_price(
    unit_cost_cents: int,
    fee_percent: Decimal,
    floors: MarginFloors,
    discount_share_cents: int = 0,
    quantity: int = 1,
) -> int | None:
    """The minimum price that survives the fee AND the floors.

    The diagnostic for a blocked sale: "raise to at least R$ X".
    Solves for P in:

        P × quantity − cost × quantity − discount_share
        − fee_percent% × P ≥ max(floor_percent% × P, abs_floor)

    Two constraints, two candidate prices; the answer is the LARGER
    (both must hold). None when no price can satisfy the percent
    floor (fee ≥ floor: the acquirer eats more than the law allows).
    """
    cost_total = unit_cost_cents * quantity
    floor_percent = floors.counter_percent / Decimal(100)
    fee_rate = fee_percent / Decimal(100)
    headroom = Decimal(1) - fee_rate

    # Absolute-floor constraint:
    #   P×(1−fee) − cost − ds ≥ abs_floor
    absolute_candidate = (
        (Decimal(cost_total + discount_share_cents + floors.minimum_margin_cents)
         / headroom)
    )

    # Percent-floor constraint:
    #   P×(1−fee−floor%) ≥ cost + ds
    denom = Decimal(1) - fee_rate - floor_percent
    if denom <= 0:
        # The fee is so big the percent floor is unreachable — the
        # absolute floor is all we can suggest (and we say so: None
        # from the percent side means "no price ever satisfies it").
        percent_candidate = None
    else:
        percent_candidate = (
            Decimal(cost_total + discount_share_cents) / denom
        )

    if percent_candidate is None:
        # The fee eats more than the floor allows: NO price survives
        # this payment method. The honest answer is None — the
        # operator must choose another method, not a magic price.
        return None
    minimum = max(absolute_candidate, percent_candidate)

    price = int(minimum.to_integral_value(rounding="ROUND_CEILING"))
    # The price is PER UNIT (quantity scales both sides — but the
    # discount share is a cart-level chunk; we return per unit).
    return max(price, 1)


@dataclass(frozen=True)
class PdvSaleResult:
    """The finished sale: everything the operator and the books need."""

    sale_id: str
    """PDV-<timestamp> — shared by all items of this sale."""

    gross_cents: int
    discount_cents: int
    net_revenue_cents: int
    total_cost_cents: int
    total_margin_cents: int
    """The honest margin: after discount AND payment fee."""

    method: PaymentMethod
    payment_fee_cents: int
    change_cents: int
    """Troco — only for DINHEIRO when the customer overpays."""

    items: tuple = field(default_factory=tuple)
    """(sku, quantity, unit_price_cents) per line."""

    verdicts: dict = field(default_factory=dict)

    persisted: bool = False
    """True if order/ledger/product stores were wired and written."""

    @property
    def receipt_text(self) -> str:
        """The cupom não fiscal — transparent, line by line."""
        from ..designer.brand import Brand
        brand = Brand()
        lines = [
            f"======== {brand.name} ========",
            "     CUPOM NAO FISCAL",
            f"  Venda: {self.sale_id}",
            f"  Data: {time.strftime('%d/%m/%Y %H:%M:%S')}",
            "",
        ]
        for sku, qty, price in self.items:
            total = qty * price
            lines.append(f"  {sku:<20} {qty:>3}x {format_brl(price):>10} = {format_brl(total):>10}")
        lines += [
            "",
            f"  Subtotal:                  {format_brl(self.gross_cents):>12}",
        ]
        if self.discount_cents:
            lines.append(f"  Desconto:                −{format_brl(self.discount_cents):>12}")
        lines.append(f"  Total (liquido):           {format_brl(self.net_revenue_cents):>12}")
        method_label = {
            "dinheiro": "Dinheiro", "pix": "PIX", "debito": "Debito",
            "credito": "Credito 1x", "credito_parcelado": "Credito parcelado",
        }.get(self.method.value, self.method.value)
        lines.append(f"  Pagamento: {method_label}")
        if self.payment_fee_cents:
            lines.append(
                f"    Taxa do cartao:         −{format_brl(self.payment_fee_cents):>12}"
            )
        if self.change_cents:
            lines.append(f"  Troco:                     {format_brl(self.change_cents):>12}")
        lines += [
            "",
            f"  Margem desta venda:        {format_brl(self.total_margin_cents):>12}",
            "==================================",
            f"    {brand.receipt_footer}    ",
        ]
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# The cart
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CartItem:
    """One line in the cart."""

    sku: str
    quantity: int
    unit_price_cents: int
    unit_cost_cents: int


@dataclass
class CartTotals:
    """The cart's final numbers, after discounts."""

    gross_cents: int = 0
    discount_cents: int = 0
    net_revenue_cents: int = 0
    total_cost_cents: int = 0
    total_margin_cents: int = 0
    margin_percent: Decimal = Decimal("0")

    # Per-item checkpoint results (sku → verdict)
    verdicts: dict[str, Verdict] = field(default_factory=dict)
    blocked: bool = False
    """True if ANY item is blocked (QUARANTINE/DISCARD)."""
    violations: list[str] = field(default_factory=list)


class PdvCart:
    """The counter cart. Add items, apply discount, pay to close."""

    def __init__(
        self,
        router: SupplierRouter,
        floors: MarginFloors | None = None,
        order_store=None,
        posting_store=None,
        product_store=None,
        fees: PaymentFees | None = None,
        sale_id: str | None = None,
    ) -> None:
        """Stores are optional: wired = the sale persists; None = preview.

        The same cart class serves the REPL (stores wired) and the
        one-shot CLI/tests (preview only).
        """
        self._router = router
        self._floors = floors or MarginFloors()
        self._fees = fees or PaymentFees()
        self._items: list[CartItem] = []
        self._discount_percent = Decimal("0")
        self._discount_cents = 0
        self._order_store = order_store
        self._posting_store = posting_store
        self._product_store = product_store
        self._sale_id = sale_id

    # -- Building the cart -------------------------------------------------

    def add(self, sku: str, quantity: int = 1, unit_price_cents: int | None = None) -> CartItem:
        """Add an item; cost is looked up from the suppliers automatically."""
        if quantity <= 0:
            raise ValueError(f"quantity must be positive, got {quantity}")
        if unit_price_cents is not None and unit_price_cents < 0:
            raise ValueError("unit price cannot be negative")

        decision = self._router.route(sku)
        if decision is None:
            raise LookupError(f"no supplier has '{sku}' in stock")

        # Default price: supplier cost with counter floor pricing applied
        if unit_price_cents is None:
            unit_price_cents = self._suggested_price(decision.chosen.unit_cost_cents)

        item = CartItem(
            sku=sku,
            quantity=quantity,
            unit_price_cents=unit_price_cents,
            unit_cost_cents=decision.chosen.unit_cost_cents,
        )
        self._items.append(item)
        return item

    def remove(self, sku: str, quantity: int = 1) -> None:
        """Remove items from the cart; clears the line when qty hits 0."""
        for index, item in enumerate(self._items):
            if item.sku != sku:
                continue
            if quantity >= item.quantity:
                self._items.pop(index)
            else:
                replaced = CartItem(
                    sku=item.sku,
                    quantity=item.quantity - quantity,
                    unit_price_cents=item.unit_price_cents,
                    unit_cost_cents=item.unit_cost_cents,
                )
                self._items[index] = replaced
            return
        raise LookupError(f"'{sku}' is not in the cart")

    def apply_percent_discount(self, percent: Decimal | float | int) -> None:
        """Cart-level discount as a percentage (0–100)."""
        percent = Decimal(str(percent))
        if not Decimal("0") <= percent <= Decimal("100"):
            raise ValueError(f"discount percent must be 0-100, got {percent}")
        self._discount_percent = percent

    def apply_fixed_discount(self, cents: int) -> None:
        """Cart-level discount as a fixed amount in cents."""
        if cents < 0:
            raise ValueError("discount cannot be negative")
        self._discount_cents = cents

    # -- Preview: totals without payment -------------------------------------

    def close(self) -> CartTotals:
        """Checkpoint every item and compute the totals (NO payment fee).

        This is the PREVIEW: what the operator sees on the cart
        screen before choosing the payment method. The discount's
        per-item share enters the snapshot — the verdicts here are
        honest. Only the acquirer's fee is unknown until `pay()`.
        """
        totals = CartTotals()
        if not self._items:
            return totals

        gross = sum(i.unit_price_cents * i.quantity for i in self._items)
        percent_discount = int((gross * self._discount_percent / Decimal(100)).to_integral_value())
        discount = min(percent_discount + self._discount_cents, gross)  # never below zero
        net = gross - discount
        cost = sum(i.unit_cost_cents * i.quantity for i in self._items)

        # Proportional discount allocation per item (integer cents, no drift)
        allocation = self._allocate(gross, discount, self._items)

        totals.gross_cents = gross
        totals.discount_cents = discount
        totals.net_revenue_cents = net
        totals.total_cost_cents = cost

        blocked = False
        for item, item_discount in zip(self._items, allocation):
            snapshot = SaleSnapshot(
                sku=item.sku,
                channel="counter",
                unit_price_cents=item.unit_price_cents,
                registered_price_cents=item.unit_price_cents,
                quantity=item.quantity,
                unit_cost_cents=item.unit_cost_cents,
                seller_discount_cents=item_discount,
                minimum_margin_cents=self._floors.minimum_margin_cents,
                minimum_margin_percent=self._floors.counter_percent,
            )
            checkpoint = evaluate_checkpoint(snapshot)
            verdict = checkpoint.verdict
            totals.verdicts[item.sku] = verdict
            if verdict in (Verdict.QUARANTINE, Verdict.DISCARD):
                blocked = True
            for violation in checkpoint.violations:
                totals.violations.append(f"{item.sku}: {violation.law}: {violation.detail}")
            # Margin per item after its share of the discount
            totals.total_margin_cents += (
                item.unit_price_cents * item.quantity
                - item_discount
                - item.unit_cost_cents * item.quantity
            )

        totals.blocked = blocked
        if net > 0:
            totals.margin_percent = (
                Decimal(totals.total_margin_cents) / Decimal(net) * Decimal(100)
            ).quantize(Decimal("0.01"))
        return totals

    # -- Pay: the sale closes HERE --------------------------------------------

    def pay(
        self,
        method: PaymentMethod,
        installments: int = 1,
        received_cents: int | None = None,
    ) -> PdvSaleResult:
        """Close the sale with a real payment method.

        The acquirer's fee is applied BEFORE the verdict: the 9 laws
        judge the margin the seller will ACTUALLY keep. A sale that
        only survives without the fee is a fantasy — it blocks.

        For DINHEIRO with `received_cents`, computes the troco
        (change). received < net raises ValueError.
        """
        if not self._items:
            raise ValueError("cart is empty")
        if installments < 1:
            raise ValueError(f"installments must be >= 1, got {installments}")
        if (
            method == PaymentMethod.CREDITO_NX and installments == 1
        ):
            method = PaymentMethod.CREDITO_1X

        preview = self.close()
        if preview.blocked:
            # Even the PREVIEW teaches: the minimum price at the
            # cash baseline (no method chosen yet — fee 0%).
            suggestions = []
            for item in self._items:
                if preview.verdicts.get(item.sku) in (
                    Verdict.QUARANTINE, Verdict.DISCARD
                ):
                    minimum = suggested_minimum_price(
                        unit_cost_cents=item.unit_cost_cents,
                        fee_percent=Decimal("0"),
                        floors=self._floors,
                        quantity=item.quantity,
                    )
                    suggestions.append({
                        "sku": item.sku,
                        "minimum_price_cents": minimum,
                        "note": None if minimum is not None else
                                "no price can survive — choose another payment",
                    })
            raise PdvBlockedError(preview.violations, preview, suggestions)

        net = preview.net_revenue_cents
        fee = self._fees.fee_cents(method, net, installments)

        # Allocate the fee proportionally (same largest-remainder math
        # as the discount — zero cent drift)
        fee_shares = self._allocate(net, fee, self._items)
        discount_shares = self._allocate(
            preview.gross_cents, preview.discount_cents, self._items
        )

        # Re-run every checkpoint with the HONST numbers: the seller
        # discount share and the payment fee share per item.
        verdicts: dict[str, Verdict] = {}
        violations: list[str] = []
        blocked = False
        honest_margin = 0

        for item, fee_share, discount_share in zip(
            self._items, fee_shares, discount_shares
        ):
            snapshot = SaleSnapshot(
                sku=item.sku,
                channel="counter",
                unit_price_cents=item.unit_price_cents,
                registered_price_cents=item.unit_price_cents,
                quantity=item.quantity,
                unit_cost_cents=item.unit_cost_cents,
                seller_discount_cents=discount_share,
                payment_fee_cents=fee_share,
                minimum_margin_cents=self._floors.minimum_margin_cents,
                minimum_margin_percent=self._floors.counter_percent,
            )
            checkpoint = evaluate_checkpoint(snapshot)
            verdicts[item.sku] = checkpoint.verdict
            if checkpoint.verdict in (Verdict.QUARANTINE, Verdict.DISCARD):
                blocked = True
            for violation in checkpoint.violations:
                violations.append(f"{item.sku}: {violation.law}: {violation.detail}")
            honest_margin += checkpoint.breakdown.real_margin_cents

        if blocked:
            # The diagnostic: for every blocked item, the minimum
            # price that survives THIS payment method's fee.
            fee_percent = Decimal(100) * Decimal(fee) / Decimal(max(net, 1))
            suggestions = []
            for item, fee_share, discount_share in zip(
                self._items, fee_shares, discount_shares
            ):
                if verdicts[item.sku] in (Verdict.QUARANTINE, Verdict.DISCARD):
                    minimum = suggested_minimum_price(
                        unit_cost_cents=item.unit_cost_cents,
                        fee_percent=fee_percent,
                        floors=self._floors,
                        discount_share_cents=discount_share,
                        quantity=item.quantity,
                    )
                    suggestions.append({
                        "sku": item.sku,
                        "minimum_price_cents": minimum,
                        "note": None if minimum is not None else
                                "no price can survive this method — choose another",
                    })
            raise PdvBlockedError(violations, preview, suggestions)

        # Cash: the troco is a fact of life
        change = 0
        if method == PaymentMethod.DINHEIRO and received_cents is not None:
            if received_cents < net:
                raise ValueError(
                    f"received {format_brl(received_cents)} is less than "
                    f"the total {format_brl(net)}"
                )
            change = received_cents - net

        sale_id = self._sale_id or f"PDV-{time.strftime('%Y%m%d%H%M%S')}"
        result = PdvSaleResult(
            sale_id=sale_id,
            gross_cents=preview.gross_cents,
            discount_cents=preview.discount_cents,
            net_revenue_cents=net,
            total_cost_cents=preview.total_cost_cents,
            total_margin_cents=honest_margin,
            method=method,
            payment_fee_cents=fee,
            change_cents=change,
            items=tuple(
                (i.sku, i.quantity, i.unit_price_cents) for i in self._items
            ),
            verdicts=verdicts,
            persisted=False,
        )

        if self._order_store is not None or self._posting_store is not None:
            self._persist(result, installments)

        # The cart empties: the sale is done.
        self._items = []
        self._discount_percent = Decimal("0")
        self._discount_cents = 0
        return result

    # -- Internals ---------------------------------------------------------

    def _wired_stores(self) -> tuple:
        """Os stores que o carrinho RECEBEU — identidade intocada."""
        return (self._order_store, self._posting_store, self._product_store)

    def _persist(self, result: PdvSaleResult, installments: int) -> None:
        """Write the sale to every wired store — the books must know.

        The Doctrine: money never moves half-way. When the stores are
        REAL (SQLite), the Unit of Work ADOPTS the cart's own stores —
        the very same objects, tied to one shared connection — and the
        whole block is one transaction: order, posting and product
        stage commit together or none of them do. In-memory stores
        (no engine) take the plain sequential path.
        """
        stores = self._wired_stores()
        real_engine = next(
            (getattr(s, "_engine", None) for s in stores
             if getattr(s, "_engine", None) is not None),
            None,
        )
        if real_engine is not None:
            from ..persistence.uow import UnitOfWork

            tenant = next(
                (getattr(s, "_tenant_id", None) for s in stores
                 if getattr(s, "_tenant_id", None) is not None),
                None,
            )
            with UnitOfWork(
                real_engine,
                tenant_id=tenant,
                orders=self._order_store,
                postings=self._posting_store,
                products=self._product_store,
            ) as uow:
                # adopt() ties each repo to the UoW's connection at the
                # act — uow.orders() IS self._order_store, não um repo
                # novo. Erro em qualquer gravação → rollback dos três.
                self._persist_orders(uow.orders(), result)            # orders
                self._persist_posting(uow.postings(), result)         # ledger
                self._persist_products(uow.products(), result)        # stage
                uow.commit()
            object.__setattr__(result, "persisted", True)
            return

        persisted = False
        if self._posting_store is not None:
            import json

            from ..core.contracts import StoredPosting

            posting = posting_counter_sale(
                net_revenue_cents=result.net_revenue_cents,
                payment_fee_cents=result.payment_fee_cents,
                total_cost_cents=result.total_cost_cents,
                sale_id=result.sale_id,
            )
            self._posting_store.save(StoredPosting(
                description=posting.description,
                lines_json=json.dumps([
                    {"account": line.account.value, "amount": line.amount_cents,
                     "debit": line.is_debit}
                    for line in posting.lines
                ]),
            ))
            persisted = True

        if self._order_store is not None:
            from ..core.contracts import StoredOrder

            for index, (sku, qty, price) in enumerate(result.items):
                self._order_store.save(StoredOrder(
                    external_order_id=f"{result.sale_id}-{index + 1}",
                    channel="counter",
                    sku=sku,
                    quantity=qty,
                    unit_price_cents=price,
                    commission_cents=0,
                    buyer_paid_shipping_cents=0,
                    verdict=result.verdicts[sku].value,
                    real_margin_cents=0,
                    created_at=time.strftime("%Y-%m-%d %H:%M:%S"),
                ))
            persisted = True

        if self._product_store is not None:
            from ..core.contracts import StoredProduct

            for sku, _, _ in result.items:
                product = self._product_store.find_by_sku(sku)
                if product is None:
                    continue
                fields = dict(product.__dict__)
                fields["stage"] = "settled"
                self._product_store.save(StoredProduct(**fields))

        # The result is frozen; the persisted flag is the one mutation
        # it legally receives (after the stores have been written).
        object.__setattr__(result, "persisted", persisted)

    def _persist_orders(self, repo, result: PdvSaleResult) -> None:
        """Each cart line is an order — one per item."""
        from ..core.contracts import StoredOrder

        import time

        for index, (sku, qty, price) in enumerate(result.items):
            repo.save(StoredOrder(
                external_order_id=f"{result.sale_id}-{index + 1}",
                channel="counter",
                sku=sku,
                quantity=qty,
                unit_price_cents=price,
                commission_cents=0,
                buyer_paid_shipping_cents=0,
                verdict=result.verdicts[sku].value,
                real_margin_cents=0,
                created_at=time.strftime("%Y-%m-%d %H:%M:%S"),
            ))

    def _persist_posting(self, repo, result: PdvSaleResult) -> None:
        """The counter sale posting — the ledger's own double-entry."""
        import json

        from ..core.contracts import StoredPosting
        from ..core.accounting import posting_counter_sale

        posting = posting_counter_sale(
            net_revenue_cents=result.net_revenue_cents,
            payment_fee_cents=result.payment_fee_cents,
            total_cost_cents=result.total_cost_cents,
            sale_id=result.sale_id,
        )
        repo.save(StoredPosting(
            description=posting.description,
            lines_json=json.dumps([
                {"account": line.account.value, "amount": line.amount_cents,
                 "debit": line.is_debit}
                for line in posting.lines
            ]),
        ))

    def _persist_products(self, repo, result: PdvSaleResult) -> None:
        """Products in the cart advance to settled — one stage, one truth."""
        from ..core.contracts import StoredProduct

        for sku, _, _ in result.items:
            product = repo.find_by_sku(sku)
            if product is None:
                continue
            fields = dict(product.__dict__)
            fields["stage"] = "settled"
            repo.save(StoredProduct(**fields))

    def _suggested_price(self, unit_cost_cents: int) -> int:
        """Price that clears the counter floor exactly."""
        from ..core.formula import PricingInputs, minimum_viable_price

        return minimum_viable_price(PricingInputs(
            unit_cost_cents=unit_cost_cents,
            commission_rate=Decimal("0"),
            net_shipping_cents=0,
            minimum_margin_cents=self._floors.minimum_margin_cents,
            minimum_margin_percent=self._floors.counter_percent,
        ))

    @staticmethod
    def _allocate(total: int, amount: int, items: list[CartItem]) -> list[int]:
        """Split an amount proportionally by item value — largest remainder.

        Integer cents, zero drift: the sum of allocations equals the amount.
        """
        if total == 0 or amount == 0 or not items:
            return [0] * len(items)
        allocations = []
        for item in items:
            share = item.unit_price_cents * item.quantity
            allocations.append(amount * share // total)
        # Distribute the remainder cents to the first items
        remainder = amount - sum(allocations)
        for i in range(remainder):
            allocations[i % len(allocations)] += 1
        return allocations

    @property
    def items(self) -> list[CartItem]:
        return list(self._items)
