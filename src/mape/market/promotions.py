"""Promotions — the margin lever, gated by the margin itself.

A promotion is not an adjustment applied AFTER the numbers: it changes
the price the buyer pays, so it must be an INPUT to the margin. This
module owns three things the rest of the system must not re-invent:

1. The discount semantics. The doc's only definition is its example:
   `product_discount_list: [{"discount": 90, ...}]`. `discount` is the
   PERCENT OF THE LISTED PRICE THE BUYER PAYS (90 = 打9折 = 10% off).
   This is the OPPOSITE of `bulk_discount` in offer.product.post, where
   the doc says outright "打68折则存32" (stores 100−68). One helper, one
   direction, no call site computes it by hand.

2. The gate. `max_safe_discount_cents` answers "how deep may I go?"
   by asking `cash_flow.calculate_cash_flow` — the same function that
   reports every other sale — instead of a second margin formula. If
   the two ever disagree, this module would be wrong; deriving it from
   cash_flow makes that impossible by construction.

3. The refusals. Promotion writes answer `target.conflict_products`:
   the products that did NOT join. Silence there is margin given away
   unwatched, so `PromotionWrite` refuses to report success while a
   conflict is present.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import ROUND_DOWN, Decimal

from ..core.money import to_cents
from .arbitrage import MARGIN_FLOOR_PERCENT
from .cash_flow import Channel, calculate_cash_flow

#: The doc's promotion_type values (storepromotions.list, REQ).
PROMOTION_TYPES = (
    "ProductDiscount",          # 单品折扣 — per-product discount
    "BundleDeals",              # 搭配套餐 — bundle
    "GroupBuy",                 # 拼团 — group buying
    "OrderQuantityDiscount",    # 满件折 — quantity discount
    "OrderPriceDiscount",       # 满立减 — spend-threshold discount
    "FreeShipping",             # 满包邮 — free shipping
)

#: The doc's activity status values.
PROMOTION_STATUSES = (
    "NotStarted",   # 未开始
    "Ongoing",      # 进行中
    "Invalid",      # 已暂停
    "Finished",     # 已结束
)

#: The terminals a product discount can be limited to.
DISCOUNT_TERMINALS = ("MOBILE", "ALL")


def pay_percent(discount_percent: Decimal | int | float) -> int:
    """What the BUYER PAYS, in percent — the doc's `discount` field.

    The doc's example is 90 with `terminal: MOBILE`. In the Chinese
    commerce convention 打9折 means paying 90% — so `discount` IS the
    percentage kept, and the off amount is 100 − it. Sending 10 where
    90 belongs is a 90% price cut, which is why this is a named
    function and never an inline subtraction.
    """
    return int(Decimal(str(discount_percent)).to_integral_value(rounding=ROUND_DOWN))


def off_percent(discount_percent: Decimal | int | float) -> int:
    """The off amount, in percent: 90 → 10."""
    return 100 - pay_percent(discount_percent)


def discounted_price_cents(
    list_price_cents: int, discount_percent: Decimal | int | float
) -> int:
    """What the buyer actually pays, in cents, for a `discount` value.

    Rounded DOWN on purpose: the floor keeps a fraction-of-a-cent
    rounding from eating into the seller's margin on a discount meant
    to be generous.
    """
    pay = Decimal(pay_percent(discount_percent))
    return int((Decimal(list_price_cents) * pay / Decimal(100)).to_integral_value(
        rounding=ROUND_DOWN
    ))


def promotion_object(
    product_id,
    discount_percent: Decimal | int | float,
    terminal: str = "ALL",
    buy_max_num: int | None = None,
    sku_inventory: list[dict] | None = None,
) -> dict:
    """Build one `product_objects` entry in the doc's exact shape.

    `sku_inventory` = [{"sku_attr": "14:29", "quantity": 12}]; the doc
    says quantity 0 EXCLUDES that SKU (shared inventory), so a partial
    promotion is expressed here rather than by omitting the product.
    """
    if terminal not in DISCOUNT_TERMINALS:
        raise ValueError(
            f"terminal {terminal!r} inválido — a doc aceita "
            f"{DISCOUNT_TERMINALS}"
        )
    keep = pay_percent(discount_percent)
    if not (1 <= keep <= 100):
        # Fail at the BUILD site: a `discount` of 0 or >100 is a 100% or
        # negative price cut, and it must never reach the API as a
        # silently accepted number.
        raise ValueError(
            f"discount {discount_percent} fora de 1..100 — o campo é o "
            f"percentual que o comprador PAGA"
        )
    entry: dict = {
        "product_id": int(product_id),
        "product_discount_list": [
            {"discount": keep, "terminal": terminal},
        ],
    }
    if buy_max_num is not None:
        entry["buy_max_num"] = int(buy_max_num)
    if sku_inventory is not None:
        entry["sku_inventory_list"] = [
            {"sku_attr": str(s["sku_attr"]), "quantity": int(s["quantity"])}
            for s in sku_inventory
        ]
    return entry


@dataclass(frozen=True)
class Promotion:
    """One promotion as the platform reports it."""

    promotion_id: str
    name: str = ""
    kind: str = ""
    """The promotion_type (ProductDiscount, FreeShipping, …)."""
    status: str = ""
    start_time: str = ""
    end_time: str = ""

    @property
    def is_active(self) -> bool:
        """Ongoing is the only state where the price is being cut.

        `Invalid` (paused) and `Finished` must not be read as "this
        product is discounted" — a reprice routine that does that
        prices against a discount nobody gets.
        """
        return self.status == "Ongoing"

    @property
    def summary(self) -> str:
        icon = "▶" if self.is_active else "·"
        return (
            f"{icon} {self.name or self.promotion_id} [{self.kind}] "
            f"{self.status} {self.start_time}→{self.end_time}"
        )


def parse_promotions(raw: dict, kind: str = "") -> list[Promotion]:
    """Read a promotion list out of the doc's envelopes.

    Tolerant on purpose: the platform ships three shapes and none of
    them is wrong — `data_list[]` (list endpoint), `promotion_list[]`
    (per-product endpoint), the same nested under `result`, and
    sometimes a single object instead of a list.
    """
    data = raw if isinstance(raw, dict) else {}
    rows = data.get("data_list") or data.get("promotion_list")
    if rows is None and isinstance(data.get("result"), dict):
        inner = data["result"]
        rows = inner.get("data_list") or inner.get("promotion_list")
    if rows is None:
        # A lone promotion object answers with its own keys.
        rows = [data] if data.get("promotion_id") not in (None, "") else []
    if isinstance(rows, dict):
        rows = [rows]
    promotions: list[Promotion] = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        pid = row.get("promotion_id")
        if pid in (None, ""):
            continue
        promotions.append(Promotion(
            promotion_id=str(pid),
            name=str(row.get("promotion_name") or ""),
            kind=str(row.get("promotion_type") or kind or ""),
            status=str(row.get("status") or ""),
            start_time=str(row.get("start_time") or ""),
            end_time=str(row.get("end_time") or ""),
        ))
    return promotions


@dataclass(frozen=True)
class DiscountVerdict:
    """What a proposed discount does to the margin — decided, not assumed."""

    allowed: bool
    reason: str
    list_price_cents: int
    sale_price_cents: int
    discount_cents: int
    net_margin_cents: int
    margin_percent: Decimal
    floor_cents: int

    @property
    def summary(self) -> str:
        icon = "✓" if self.allowed else "✗"
        return (
            f"{icon} {self.sale_price_cents / 100:.2f} "
            f"(−{self.discount_cents / 100:.2f}) | "
            f"net {self.net_margin_cents / 100:.2f} "
            f"({self.margin_percent}%) | {self.reason}"
        )


def evaluate_discount(
    *,
    list_price,
    supplier_cost_cents: int,
    freight_cents: int = 0,
    discount_percent: Decimal | int | float,
    channel: Channel = Channel.ALIEXPRESS_POP,
    margin_floor_percent: Decimal = MARGIN_FLOOR_PERCENT,
) -> DiscountVerdict:
    """Would this discount survive the margin floor?

    The ask is answered by `cash_flow.calculate_cash_flow` — the same
    function that prices every other sale in this system — so a promo
    decision cannot disagree with the books. Freight is part of the
    landed cost: a discount decided without it is a fiction.

    A missing list price or cost yields a REFUSAL, not a guess: with
    no cost there is nothing to protect and any "viable" would be
    invented.
    """
    try:
        list_cents = list_price if isinstance(list_price, int) else to_cents(
            str(list_price)
        )
    except Exception:
        list_cents = None          # unparseable price: no decision
    if list_cents is None:
        list_cents = 0
    sale_cents = discounted_price_cents(list_cents, discount_percent)
    floor_cents = int(
        (Decimal(sale_cents) * margin_floor_percent / Decimal(100)).to_integral_value(
            rounding=ROUND_DOWN
        )
    )

    def verdict(allowed: bool, reason: str) -> DiscountVerdict:
        cash = calculate_cash_flow(
            sale_cents, int(supplier_cost_cents), channel,
            freight_cents=int(freight_cents),
        )
        return DiscountVerdict(
            allowed=allowed, reason=reason,
            list_price_cents=list_cents, sale_price_cents=sale_cents,
            discount_cents=list_cents - sale_cents,
            net_margin_cents=cash.final_pocket_cents,
            margin_percent=cash.net_margin_percent,
            floor_cents=floor_cents,
        )

    if list_cents <= 0:
        return verdict(False, "preço de lista desconhecido — nada a decidir")
    if int(supplier_cost_cents) <= 0:
        return verdict(False, "custo do fornecedor desconhecido — margem inválida")
    if sale_cents <= 0:
        return verdict(False, "o desconto zera o preço — margem negativa por construção")
    if not (0 < pay_percent(discount_percent) <= 100):
        return verdict(
            False,
            f"discount {discount_percent} fora de 1..100 (é o que o "
            f"comprador PAGA, não o desconto)",
        )

    cash = calculate_cash_flow(
        sale_cents, int(supplier_cost_cents), channel,
        freight_cents=int(freight_cents),
    )
    if cash.final_pocket_cents < floor_cents:
        gap = floor_cents - cash.final_pocket_cents
        return verdict(
            False,
            f"margem {cash.net_margin_percent}% fica {(gap / 100):.2f} "
            f"abaixo do piso de {margin_floor_percent}%",
        )
    return verdict(
        True,
        f"sobra {cash.final_pocket_cents / 100:.2f} acima do piso",
    )


def max_safe_discount_percent(
    *,
    list_price,
    supplier_cost_cents: int,
    freight_cents: int = 0,
    channel: Channel = Channel.ALIEXPRESS_POP,
    margin_floor_percent: Decimal = MARGIN_FLOOR_PERCENT,
) -> int | None:
    """The DEEPEST `discount` value the margin floor still allows.

    "Deepest discount" = the smallest `discount` (the buyer keeps the
    least) that still clears the floor. Returns None when even 1% does
    not — which means the product is unsellable at the listed price and
    no promotion can rescue it.

    Solved as a LOWER BOUND, which is the shape of the problem: because
    `discount` is what the buyer PAYS, viability is MONOTONICALLY
    INCREASING in it — keeping more of the price is never worse. So the
    answer is simply the first `d` that passes.

    Solved over `evaluate_discount` rather than a closed form on
    purpose: cash_flow subtracts commission, payment fee, withdrawal
    fee and a return provision, and a hand-derived formula would drift
    from the books the moment any of those changed.
    """
    full = pay_percent(100)

    def passes(discount: int) -> bool:
        return evaluate_discount(
            list_price=list_price,
            supplier_cost_cents=supplier_cost_cents,
            freight_cents=freight_cents,
            discount_percent=discount, channel=channel,
            margin_floor_percent=margin_floor_percent,
        ).allowed

    low, high = 1, full           # buyer keeps between 1% and 100%
    # The unsellable case is decided at the FULL price, not at 1%: a
    # product that fails at full price cannot be rescued by any
    # promotion, and that is the only answer worth reporting as None.
    if not passes(full):
        return None
    while low < high:
        mid = (low + high) // 2
        if passes(mid):
            high = mid             # mid works; try a DEEPER one
        else:
            low = mid + 1          # too deep; the buyer must keep more
    return low


@dataclass(frozen=True)
class PromotionWrite:
    """The outcome of adding products to a promotion.

    `applied` is FALSE while `conflict_products` is non-empty: the doc
    returns per-product conflicts in the same envelope as success, so a
    call that "succeeded" can still have left the product out of the
    promotion. Reporting that as success is how margin disappears
    without anyone noticing.
    """

    applied: bool
    promotion_id: str = ""
    conflict_products: str = ""
    reason: str = ""
    request_id: str = ""
    error_code: str = ""

    @property
    def conflicted(self) -> bool:
        return bool(self.conflict_products.strip())

    @classmethod
    def from_raw(cls, raw: dict) -> "PromotionWrite":
        data = raw if isinstance(raw, dict) else {}
        target = data.get("target")
        if not isinstance(target, dict):
            target = data.get("result") if isinstance(
                data.get("result"), dict
            ) else {}
        conflicts = str(target.get("conflict_products") or "").strip()
        success = target.get("is_success")
        applied = bool(success) if success is not None else bool(target)
        if conflicts:
            return cls(
                applied=False, conflict_products=conflicts,
                reason=f"conflito: {conflicts} não entrou na promoção",
            )
        return cls(
            applied=applied,
            promotion_id=str(target.get("promotion_id") or ""),
            reason="produtos incluídos",
        )

    @classmethod
    def from_error(cls, exc: Exception) -> "PromotionWrite":
        return cls(
            applied=False,
            reason=str(exc),
            error_code=str(getattr(exc, "code", "") or ""),
            request_id=str(getattr(exc, "request_id", "") or ""),
        )