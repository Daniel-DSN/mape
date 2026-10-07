"""Order risk — what the platform's books say about our money.

`mape order-risk` answers a question the DS side cannot: is the money
there, and can a dispute take it back? It reads
`trade.redefining.findorderbaseinfo` and writes the three states onto
the order row, so a dispute stops being invisible until it turns into
a refund.

`mape order-cancel` is the write side. It is deliberately NOT a button:
accepting a cancellation returns the money, and the caller is asked for
the reason a refusal would carry (the doc makes `memo` required).
"""

from __future__ import annotations

from ...gateway.aliexpress import AliexpressApiError
from ...market.order_risk import assess, parse_order_risk


def cmd_order_risk(args) -> int:
    """Reconcile one order's risk state and persist it."""
    from ...persistence import create_engine_from_config
    from ...persistence.repositories import SqliteOrderRepository
    from ..env import aliexpress_client
    from ..order_flow import OrderFlow

    external_id = (getattr(args, "external_id", "") or "").strip()
    if not external_id:
        print("Usage: python -m mape order-risk --external-id ORDER-123")
        return 1

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    engine = create_engine_from_config()
    try:
        repo = SqliteOrderRepository(engine, tenant_id="default")
        flow = OrderFlow(repo, risk_get=client.order_base_info)
        verdict = flow.sync_risk(external_id)
        order = repo.find_by_external_id(external_id)
    finally:
        engine.dispose()

    if verdict is None:
        print(f"  ✗ order {external_id} not found (or no repository)")
        return 1

    icon = "✓" if verdict.ok else "⚠"
    print(f"  {icon} {verdict.detail}")
    if order is not None:
        print(f"    margem registrada: {order.realized_margin_cents / 100:.2f}"
              f" | landed: {order.landed_cost_cents / 100:.2f}")
        if order.issue_status:
            print(f"    disputa: {order.issue_status} | "
                  f"retenção: {order.frozen_status or '—'} | "
                  f"pagamento: {order.fund_status or '—'}")
    return 0 if verdict.ok else 1


def cmd_order_cancel(args) -> int:
    """Accept or refuse a buyer's cancellation."""
    from ..env import aliexpress_client

    order_id = str(getattr(args, "order_id", "") or "").strip()
    action = (getattr(args, "action", "") or "").strip().lower()
    if not order_id or action not in ("accept", "refuse"):
        print("Usage: python -m mape order-cancel --order-id 123 --action accept")
        print("   ou: python -m mape order-cancel --order-id 123 --action refuse "
              "--buyer ID --memo 'motivo'")
        return 1

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    memo = (getattr(args, "memo", "") or "").strip()
    buyer = (getattr(args, "buyer", "") or "").strip()

    if action == "refuse" and not memo:
        # The doc REQUIRES memo — it is the reason the buyer sees. A
        # refusal without one is a refusal the buyer cannot answer.
        print("  ✗ --memo é obrigatório para recusar (doc: REQ; é o motivo "
              "que o comprador vê)")
        return 1

    if not getattr(args, "apply", False):
        verb = "ACEITAR (devolve o dinheiro)" if action == "accept" \
            else f"RECUSAR (motivo: {memo})"
        print(f"\n  dry-run: {verb} o pedido {order_id}.")
        print("  Sem --apply nada foi enviado.")
        return 0

    try:
        if action == "accept":
            raw = client.accept_order_cancel(order_id, buyer)
        else:
            raw = client.refuse_order_cancel(order_id, buyer, memo)
    except AliexpressApiError as exc:
        print(f"  ✗ {exc}")
        return 1

    result = raw.get("result") if isinstance(raw, dict) else None
    if not isinstance(result, dict):
        print(f"  ✗ resposta sem result.success: {str(raw)[:200]}")
        return 1
    if not result.get("success"):
        print(f"  ✗ recusado: {result.get('error_code')} "
              f"{result.get('error_message')}")
        return 1

    if action == "accept":
        print(f"  ✓ cancelamento aceito (pedido {order_id}).")
        print("    ⚠ O dinheiro volta. A margem registrada deste pedido "
              "não se sustenta mais — reavalie o estoque que ele segurava.")
    else:
        print(f"  ✓ cancelamento recusado (pedido {order_id}).")
        print("    Uma recusa pode gerar disputa; confira com "
              "`mape order-risk --external-id ...`.")
    return 0