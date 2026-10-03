"""Sales commands — orders, returns, counter sales."""

from ..env import load_env, project_root, wire_vault

from ...core.checkpoint import evaluate_checkpoint
from ...core.money import format_brl

def cmd_orders(args) -> int:
    vault = wire_vault()
    tokens = vault.load_tokens()
    if tokens is None:
        print("Not connected. Run: python -m mape auth")
        return 1

    env = load_env()
    from ...gateway import GatewayClient, OAuthCredentials, OAuthFlow
    from ...translator import MercadoLivreTranslator

    credentials = OAuthCredentials(
        client_id=env.get("MAPE_ML_CLIENT_ID", ""),
        client_secret=env.get("MAPE_ML_CLIENT_SECRET", ""),
        redirect_uri=env.get("MAPE_ML_REDIRECT_URI", ""),
    )
    flow = OAuthFlow(credentials, vault)
    client = GatewayClient(vault, flow.refresh)
    translator = MercadoLivreTranslator(client)

    try:
        seller_id = tokens.user_id
        if seller_id is None:
            me = client.get("/users/me")
            seller_id = me.get("id")
        orders = translator.fetch_recent_orders(seller_id)
    except Exception as exc:
        print(f"ERROR: {exc}")
        return 1

    if not orders:
        print("No recent orders.")
        return 0

    from ...core.formula import SaleSnapshot
    from ...core.laws import MarginFloors

    floors = MarginFloors()
    icons = {"proceed": "✓", "recheck": "↻", "quarantine": "✗", "discard": "⊘"}

    print(f"Found {len(orders)} orders:\n")
    for order in orders:
        snapshot = SaleSnapshot(
            sku=order.sku, channel=order.channel,
            external_order_id=order.external_order_id,
            unit_price_cents=order.unit_price_cents,
            quantity=order.quantity,
            commission_cents=order.commission_cents,
            shipping_paid_cents=order.buyer_shipping_cents,
            fraud_flagged=order.fraud_flagged,
            minimum_margin_cents=floors.minimum_margin_cents,
            minimum_margin_percent=floors.marketplace_percent,
        )
        checkpoint = evaluate_checkpoint(snapshot)
        print(
            f"  {icons.get(checkpoint.verdict.value, '?')} {order.external_order_id:>15} | "
            f"{order.sku:>12} | {format_brl(order.unit_price_cents):>10} | "
            f"→ {checkpoint.verdict.value.upper()}"
        )
    return 0


def cmd_return(args) -> int:
    """Process a return (CDC 7-day remorse): record the damage.

    The books must reflect reality: the sale un-happens, the goods
    return to inventory (or are written off), the damage is recorded.
    """
    from ...core.money import format_brl
    from ...persistence import (
        SqliteOrderRepository, SqlitePostingRepository,
        SqliteProductRepository, create_engine_from_config, run_migrations,
    )
    from ...runtime.orchestrator import Orchestrator
    from ...supplier import CsvSupplier

    if not args.order_id:
        print("Usage: python -m mape return --order-id SANDBOX-CHAIR-01 [--return-shipping-cents 1500] [--damaged]")
        return 1

    data = project_root() / "data"
    supplier_csv = data / "supplier.csv"
    if not supplier_csv.exists():
        print(f"ERROR: {supplier_csv} not found.")
        return 1

    engine = create_engine_from_config(db_path=data / "mape.db")
    run_migrations(engine)
    orch = Orchestrator(
        supplier=CsvSupplier(supplier_csv),
        product_store=SqliteProductRepository(engine),
        order_store=SqliteOrderRepository(engine),
        posting_store=SqlitePostingRepository(engine),
    )

    summary = orch.process_return(
        args.order_id,
        return_shipping_cents=args.return_shipping_cents or 0,
        product_resellable=not args.damaged,
        commission_refunded=not args.no_commission_refund,
    )
    if summary is None:
        print(f"ERROR: order '{args.order_id}' not found.")
        return 1

    print(f"\n  ↩ Return processed: {summary['order']} ({summary['sku']})")
    print(f"    Margin lost:      {format_brl(summary['margin_lost_cents'])}")
    print(f"    Net cost:         {format_brl(summary['net_cost_cents'])}")
    print(f"    Total damage:     {format_brl(summary['total_damage_cents'])}")
    print("    Product stage:    returned")
    return 0


def cmd_pdv(args) -> int:
    """Sell at the counter (PDV): the honest cart.

    Interactive (no --sku): the REPL counter — cart, discounts,
    payment with real acquirer fees, troco, cupom, cash session,
    local stock.

    One-shot (--sku): preview, or a full sale with --pay.
    """
    from ...runtime.pdv_cli import PdvDependencies, run_one_shot, run_repl

    deps = PdvDependencies(project_root())

    if not args.sku:
        return run_repl(deps)

    return run_one_shot(args, deps)
