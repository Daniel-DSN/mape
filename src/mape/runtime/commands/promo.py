"""Promotion runner — the sequence that turns margin into a discount.

Two design decisions worth stating, because both protect money:

1. **Dry-run by default.** This command spends margin. `--apply` is an
   explicit, deliberate act; without it the command only prints the
   verdict. A promotion that quietly halved a price because someone
   typed a product id is the kind of bug nobody notices for a month.

2. **The gate runs BEFORE the network.** `evaluate_discount` decides
   first, and a refusal never reaches AliExpress. Creating a promotion
   and then discovering the margin does not hold would leave a live
   promotion nobody can afford.

The sequence is the documented one: create the promotion, then add the
products to it (a promotion with no products is not a discount). The
final step is a RE-READ: `product_promotions` confirms the platform now
reports the product inside an Ongoing promotion. Trusting the write's
own success flag is exactly the assumption that lost margin before —
`conflict_products` can accompany `is_success: true`.
"""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal

from ..env import aliexpress_client
from ...core.money import to_cents
from ...gateway.aliexpress import AliexpressApiError
from ...market.cash_flow import Channel
from ...market.promotions import (
    DiscountVerdict, PromotionWrite, evaluate_discount,
    max_safe_discount_percent, parse_promotions, promotion_object,
)


def _fmt(cents: int) -> str:
    return f"{cents / 100:.2f}"


def _plan_window(days: int) -> tuple[str, str]:
    """The doc's time format "yyyy-MM-dd HH:mm:ss".

    Starts an hour out, not now: GMP-F-0005 refuses a start time in the
    past, and clock skew between here and the platform is a real way to
    trip it.
    """
    now = datetime.now()
    start = now + timedelta(hours=1)
    end = start + timedelta(days=max(1, days))
    fmt = "%Y-%m-%d %H:%M:%S"
    return start.strftime(fmt), end.strftime(fmt)


def _to_cents(value, default: int = 0) -> int:
    """Money typed on a terminal → integer cents.

    ONE reading, no special cases: every value is a CURRENCY AMOUNT,
    exactly like `to_cents` and like every price field in the docs
    ("19.99", and a bare "10" meaning R$ 10,00 — the same convention
    the Marketplace APIs use). An earlier version treated a bare int as
    cents and a string as currency; that inconsistency would have made
    `--freight 300` mean R$ 3,00 in one call and 300 cents in another.

    An unparseable value is "absent", not a crash: the input is a human
    typing, not an API payload. Only a genuinely non-numeric value is
    tolerated — a NameError or a typo here must NOT become a silent
    "0 cents", which would price a promotion from a broken price.
    """
    if isinstance(value, bool):        # True is not R$ 1,00
        return default
    try:
        return to_cents(str(value))
    except (ValueError, ArithmeticError, TypeError):
        return default


def cmd_promo(args) -> int:
    """Price a promotion, and (with --apply) create it.

    Without --apply this prints what the discount would do and stops —
    the decision is computed, not spent.
    """
    product_id = str(getattr(args, "product_id", "") or "").strip()
    list_price = getattr(args, "list_price", None)
    supplier_cost = getattr(args, "supplier_cost", None)
    freight = getattr(args, "freight", 0) or 0
    days = int(getattr(args, "days", 3) or 3)
    apply_changes = bool(getattr(args, "apply", False))

    if not product_id or list_price is None or supplier_cost is None:
        print("Usage: python -m mape promo --product-id 1000005237852 "
              "--list-price 19.99 --supplier-cost 7.50 [--freight 3.00] "
              "[--days 3] [--apply]")
        return 1

    freight_cents = _to_cents(freight)
    cost_cents = _to_cents(supplier_cost)

    # Missing inputs are named as such. Reporting them as "unsellable"
    # would send the operator to fix the price when the truth is that
    # nobody filled in the cost.
    list_cents = _to_cents(list_price)
    if not list_cents:
        print(f"  ✗ preço de lista ausente ou ilegível: {list_price!r}")
        print("    Sem preço de lista não há o que descontar.")
        return 1
    if cost_cents <= 0:
        print(f"  ✗ custo do fornecedor ausente: {supplier_cost!r}")
        print("    Sem custo conhecido a margem é indefinida — nenhum "
              "veredito honesto é possível.")
        return 1

    # ── the gate, before any network call ────────────────────────────
    best = max_safe_discount_percent(
        list_price=list_price, supplier_cost_cents=cost_cents,
        freight_cents=freight_cents, channel=Channel.ALIEXPRESS_POP,
    )
    print(f"\n  Produto {product_id} | lista {list_price} "
          f"| custo {_fmt(cost_cents)} | frete {_fmt(freight_cents)}")

    if best is None:
        print("  ✗ INVENDEVÁVEL: nem o preço cheio passa do piso de margem.")
        print("    Nenhuma promoção corrige um preço que já não fecha — "
              "repense custo, frete ou preço de lista.")
        return 1

    asked = getattr(args, "discount", None)
    target = best if asked is None else int(asked)
    verdict: DiscountVerdict = evaluate_discount(
        list_price=list_price, supplier_cost_cents=cost_cents,
        freight_cents=freight_cents, discount_percent=target,
        channel=Channel.ALIEXPRESS_POP,
    )

    print(f"  desconto máximo seguro: {best}% (o comprador paga {best}%, "
          f"ou seja {100 - best}% off)")
    print(f"  {verdict.summary}")
    if asked is not None and not verdict.allowed:
        print(f"  ✗ o desconto pedido ({target}%) não passa no piso — "
              f"o máximo é {best}%")

    if not apply_changes:
        print("\n  (dry-run — nada foi criado. Use --apply para criar.)")
        return 0 if verdict.allowed else 1

    if not verdict.allowed:
        print("  ✗ recusado: a margem não fecha. Nada foi criado.")
        return 1

    # ── only now does the platform get involved ───────────────────────
    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    start, end = _plan_window(days)
    name = getattr(args, "name", "") or f"MAPE {product_id} {start[:10]}"

    print(f"\n  Criando promoção '{name}' {start} → {end}")
    try:
        created = client.create_promotion(name, start, end)
    except AliexpressApiError as exc:
        print(f"  ✗ criação recusada: {exc}")
        return 1
    promotion_id = str((created.get("target") or "") if isinstance(created, dict) else "")
    if not promotion_id:
        # Doc: result.target is the id. A creation with no id is not a
        # promotion we can add products to — say so instead of guessing.
        print(f"  ✗ a plataforma não devolveu o promotion_id: {created}")
        return 1
    print(f"  ✓ promotion_id={promotion_id}")

    objects = [promotion_object(
        int(product_id), target, terminal=getattr(args, "terminal", "ALL") or "ALL",
    )]
    print(f"  Adicionando produto com discount={target} "
          f"({100 - target}% off)")
    try:
        raw = client.add_promotion_products(
            promotion_id, objects,
            store_club_discount_rate=getattr(args, "fans_discount", None),
        )
    except AliexpressApiError as exc:
        outcome = PromotionWrite.from_error(exc)
        print(f"  ✗ {outcome.reason}")
        return 1

    outcome = PromotionWrite.from_raw(raw)
    if not outcome.applied:
        print(f"  ✗ {outcome.reason}")
        return 1

    # ── the confirmation that is not the write's own word ────────────
    try:
        current = parse_promotions(
            client.product_promotions(product_id), kind="ProductDiscount"
        )
    except AliexpressApiError as exc:
        print(f"  ⚠ adicionado, mas a confirmação falhou: {exc}")
        print("    (não conclua sucesso: verifique no painel da plataforma)")
        return 1

    joined = [p for p in current if p.promotion_id == promotion_id]
    if not joined:
        print("  ⚠ a plataforma não lista o produto nesta promoção.")
        print("    Trate como NÃO aplicado — o desconto pode não estar valendo.")
        return 1
    active = joined[0]
    print(f"  ✓ confirmado: {active.summary}")
    if not active.is_active:
        print(f"  ⚠ status '{active.status}' — o desconto só vale quando "
              f"for 'Ongoing' (começa em {start})")
    return 0