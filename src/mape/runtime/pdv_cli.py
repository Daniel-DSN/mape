"""PDV CLI — the operator's counter: one-shot and interactive.

Two modes:
1. One-shot (automation/tests): `python -m mape pdv --sku X --pay pix`
2. Interactive REPL (the counter): `python -m mape pdv`

The REPL speaks PT-BR the way an operator does:

    add CHAIR-01            — suggested price (floor respected)
    add CHAIR-01 2          — two units
    add MUG-01 1 25,90      — one unit at R$ 25.90
    rm MUG-01               — remove the line
    desc 10%                — 10% off the cart
    desc 5,00               — R$ 5.00 off the cart
    total                   — preview with verdicts
    pagar dinheiro 50,00    — close the sale, troco computed
    pagar credito-parcelado 6
    cancelar | sair

Cash session:
    abertura 100,00         — open with a R$ 100 change fund
    caixa                   — current session summary
    sangria 50,00 [nota]    — withdraw from the drawer
    reforco 20,00           — add to the drawer
    fechamento 350,00       — close, reconcile counted vs expected
    historico               — last counter sales

Local stock:
    estoque                 — local stock + rupture alerts
    estoque add MUG-01 5    — record units in hand
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from ..core.money import format_brl
from ..core.stock import AlertSeverity, StockManager, StockPolicy
from ..runtime.pdv import (
    CartTotals,
    PaymentMethod,
    PdvBlockedError,
    PdvCart,
    PdvSaleResult,
)
from ..supplier.local_stock import LocalStockLedger, LocalStockSupplier


# ---------------------------------------------------------------------------
# Money parsing: the operator types money the way they speak it
# ---------------------------------------------------------------------------


def parse_money(text: str) -> int:
    """Parse '25,90' | '25.90' | '25' → cents (2590).

    Comma or dot as the decimal separator; a bare integer is REAIS
    (never cents — the operator never thinks in cents).
    """
    cleaned = text.strip().replace("R$", "").replace(" ", "")
    if "," in cleaned and "." in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    else:
        cleaned = cleaned.replace(",", ".")
    value = Decimal(cleaned)
    cents = (value * 100).to_integral_value(rounding="ROUND_HALF_UP")
    return int(cents)


def _method_from_text(text: str) -> PaymentMethod:
    """Operator vocabulary → PaymentMethod."""
    table = {
        "dinheiro": PaymentMethod.DINHEIRO,
        "pix": PaymentMethod.PIX,
        "debito": PaymentMethod.DEBITO,
        "débito": PaymentMethod.DEBITO,
        "credito": PaymentMethod.CREDITO_1X,
        "crédito": PaymentMethod.CREDITO_1X,
        "credito-parcelado": PaymentMethod.CREDITO_NX,
        "crédito-parcelado": PaymentMethod.CREDITO_NX,
        "parcelado": PaymentMethod.CREDITO_NX,
    }
    key = text.strip().lower()
    if key not in table:
        raise ValueError(
            f"unknown payment method '{text}' "
            f"(use: dinheiro, pix, debito, credito, credito-parcelado)"
        )
    return table[key]


# ---------------------------------------------------------------------------
# Wiring: everything the counter needs, built once
# ---------------------------------------------------------------------------


class PdvDependencies:
    """Everything the PDV needs, wired once per command run."""

    def __init__(self, project_root: Path) -> None:
        data = project_root / "data"
        from ..persistence import (
            SqliteOrderRepository, SqlitePdvSessionRepository,
            SqlitePostingRepository, SqliteProductRepository,
            create_engine_from_config, run_migrations,
        )
        from ..supplier import CsvSupplier
        from ..supplier.db_product_supplier import DbProductSupplier
        from ..supplier.router import SupplierRouter

        supplier_csv = data / "supplier.csv"
        self.has_supplier = supplier_csv.exists()
        self.engine = create_engine_from_config(db_path=data / "mape.db")
        run_migrations(self.engine)
        self.session_repo = SqlitePdvSessionRepository(self.engine)
        self.stock_ledger = LocalStockLedger(data / "local_stock.json")
        self.receipts_dir = data / "receipts"
        self.product_repo = SqliteProductRepository(self.engine)

        # The counter sells BOTH worlds: the operator's CSV (with the
        # local stock ledger) AND the catalog DB — AE-backed products
        # (sku AE-<id>, live costs) sell without a CSV entry. CSV
        # wins ties: the operator's explicit list outranks the DB.
        catalogs: dict = {}
        if self.has_supplier:
            base_supplier = CsvSupplier(supplier_csv)
            catalogs["csv"] = LocalStockSupplier(base_supplier, self.stock_ledger)
        catalogs["db"] = DbProductSupplier(self.product_repo)
        self.router = SupplierRouter(catalogs)

        self.order_repo = SqliteOrderRepository(self.engine)
        self.posting_repo = SqlitePostingRepository(self.engine)

    def new_cart(self) -> PdvCart:
        """A cart with all stores wired — the sale persists."""
        if self.router is None:
            raise FileNotFoundError("data/supplier.csv not found")
        return PdvCart(
            self.router,
            order_store=self.order_repo,
            posting_store=self.posting_repo,
            product_store=self.product_repo,
        )

    def save_receipt(self, result: PdvSaleResult) -> Path:
        """The cupom goes to disk — reprintable, auditable."""
        self.receipts_dir.mkdir(parents=True, exist_ok=True)
        path = self.receipts_dir / f"{result.sale_id}.txt"
        path.write_text(result.receipt_text, encoding="utf-8")
        return path

    def record_sale_movements(self, result: PdvSaleResult) -> None:
        """The session must know what entered the drawer.

        Cash enters the drawer at NET (no acquirer). Card/PIX record
        what the acquirer actually deposits (net − fee) — honesty in
        the session book too.
        """
        deposited = result.net_revenue_cents - result.payment_fee_cents
        if result.method == PaymentMethod.DINHEIRO:
            kind, amount = "sale_cash", result.net_revenue_cents
        elif result.method == PaymentMethod.PIX:
            kind, amount = "sale_pix", deposited
        else:
            kind, amount = "sale_card", deposited
        try:
            self.session_repo.add_movement(
                kind=kind, cents=amount,
                sale_id=result.sale_id, method=result.method.value,
            )
        except ValueError:
            pass  # no session open — the sale still happened; the drawer
            # bookkeeping only exists when the operator runs `abertura`

    def decrement_local_stock(self, result: PdvSaleResult) -> list[str]:
        """Goods left the drawer — local stock must reflect it."""
        notes: list[str] = []
        for sku, qty, _ in result.items:
            movement = self.stock_ledger.decrement(sku, qty)
            if movement.remaining is None:
                continue
            line = f"{sku}: {movement.remaining} left in hand"
            if movement.negative_prevented:
                line += " (⚠ entry was wrong — zeroed, recount the drawer)"
            notes.append(line)
        return notes


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


def _print_totals(totals: CartTotals) -> None:
    icons = {"proceed": "✓", "recheck": "↻", "quarantine": "✗", "discard": "⊘"}
    if totals.gross_cents == 0:
        print("  (empty cart)")
        return
    print(f"\n  Subtotal: {format_brl(totals.gross_cents)}")
    if totals.discount_cents:
        print(f"  Desconto: −{format_brl(totals.discount_cents)}")
    print(f"  Líquido:  {format_brl(totals.net_revenue_cents)}")
    print(f"  Margem:   {format_brl(totals.total_margin_cents)} ({totals.margin_percent}%)")
    if totals.violations:
        print("  ⚠ Violações:")
        for violation in totals.violations:
            print(f"    └─ {violation}")
    else:
        verdicts = ", ".join(
            f"{icons.get(v.value, '?')} {v.value}" for v in totals.verdicts.values()
        )
        print(f"  Vereditos: {verdicts}")


def _print_sale_result(
    result: PdvSaleResult, deps: PdvDependencies
) -> None:
    print()
    print(result.receipt_text)
    if result.persisted:
        path = deps.save_receipt(result)
        deps.record_sale_movements(result)
        notes = deps.decrement_local_stock(result)
        for note in notes:
            print(f"  Estoque local: {note}")
        print(f"  Cupom salvo: {path}")
    if result.change_cents:
        print(f"\n  >>> TROCO: {format_brl(result.change_cents)} <<<")


# ---------------------------------------------------------------------------
# One-shot mode (flags) — automation and tests
# ---------------------------------------------------------------------------


def run_one_shot(args, deps: PdvDependencies) -> int:
    """The flag-driven sale: preview, or pay when --pay is given."""
    if not args.sku:
        print("Usage: python -m mape pdv --sku CHAIR-01 [--qty 2] [--price-cents 67000]")
        print("       python -m mape pdv --sku MUG-01 --pay pix")
        print("       python -m mape pdv            (interactive mode)")
        return 1

    try:
        cart = deps.new_cart()
        cart.add(args.sku, quantity=args.qty or 1, unit_price_cents=args.price_cents)
    except (LookupError, ValueError, FileNotFoundError) as exc:
        print(f"ERROR: {exc}")
        return 1

    if args.discount_percent:
        cart.apply_percent_discount(args.discount_percent)

    if not args.pay:
        _print_totals(cart.close())
        return 0

    try:
        method = _method_from_text(args.pay)
        received = args.received_cents  # already cents from the flag
        result = cart.pay(
            method,
            installments=args.installments or 1,
            received_cents=received,
        )
    except PdvBlockedError as error:
        print("  ✗ VENDA BLOQUEADA — a margem não sobrevive à taxa:")
        for violation in error.violations:
            print(f"    └─ {violation}")
        return 2
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1

    _print_sale_result(result, deps)
    return 0


# ---------------------------------------------------------------------------
# Interactive REPL — the counter itself
# ---------------------------------------------------------------------------


def run_repl(deps: PdvDependencies, input_fn=input) -> int:
    """The interactive counter. Returns the exit code."""
    cart = None
    print("\n=== PDV — BALCÃO MAPE ===")
    print("Digite `ajuda` para os comandos; `sair` encerra.\n")

    while True:
        try:
            line = input_fn("pdv> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSaindo do PDV.")
            return 0
        if not line:
            continue

        parts = line.split()
        command, args = parts[0].lower(), parts[1:]

        # -- exit -----------------------------------------------------
        if command in ("sair", "exit", "quit"):
            print("Saindo do PDV.")
            return 0

        # -- help -----------------------------------------------------
        elif command in ("ajuda", "help", "?"):
            _print_help()

        # -- session commands work without a cart ---------------------
        elif command == "abertura":
            _cmd_abertura(deps, args)
        elif command == "fechamento":
            _cmd_fechamento(deps, args)
        elif command in ("sangria", "reforco", "reforo"):
            _cmd_session_movement(deps, command, args)
        elif command == "caixa":
            _cmd_caixa(deps)
        elif command == "historico":
            _cmd_historico(deps)
        elif command == "estoque":
            _cmd_estoque(deps, args)

        # -- cart commands ---------------------------------------------
        else:
            if cart is None:
                cart = deps.new_cart()
            should_exit = _handle_cart_command(command, args, cart, deps)
            if should_exit:
                return 0
            if command in ("add", "rm", "desc", "desconto") and cart.items == []:
                pass  # keep the cart object: `cancelar` empties, not kills


def _handle_cart_command(
    command: str, args: list[str], cart: PdvCart, deps: PdvDependencies
) -> bool:
    """Cart commands. Returns True when the REPL should exit."""
    try:
        if command == "add":
            _cmd_add(cart, args)

        elif command == "rm":
            if not args:
                print("  uso: rm SKU [QTD]")
            else:
                cart.remove(args[0], int(args[1]) if len(args) > 1 else 999)
                print("  removido.")

        elif command in ("ls", "list", "cart", "carrinho"):
            _cmd_list(cart)

        elif command in ("desc", "desconto"):
            if not args:
                print("  uso: desc 10%  ou  desc 5,00")
            elif args[0].endswith("%"):
                cart.apply_percent_discount(args[0][:-1])
                print(f"  desconto: {args[0]}")
            else:
                cart.apply_fixed_discount(parse_money(" ".join(args)))
                print(f"  desconto: −{format_brl(parse_money(' '.join(args)))}")

        elif command == "total":
            _print_totals(cart.close())

        elif command == "pagar":
            _cmd_pagar(cart, args, deps)

        elif command == "cancelar":
            cart_items = cart.items
            for item in cart_items:
                cart.remove(item.sku, item.quantity)
            cart.apply_fixed_discount(0)
            print("  carrinho cancelado.")

        else:
            print(f"  comando desconhecido: {command} — `ajuda` para a lista")

    except (ValueError, LookupError) as exc:
        print(f"  ⚠ {exc}")
    except PdvBlockedError as error:
        print("  ✗ VENDA BLOQUEADA — a margem não sobrevive à taxa:")
        for violation in error.violations:
            print(f"    └─ {violation}")
        print("  Ajuste o preço, troque a forma de pagamento ou `cancelar`.")
    return False


def _cmd_add(cart: PdvCart, args: list[str]) -> None:
    if not args:
        print("  uso: add SKU [QTD] [PREÇO]")
        return
    sku = args[0]
    quantity = int(args[1]) if len(args) > 1 else 1
    price = None
    if len(args) > 2:
        price = parse_money(args[2])
        item = cart.add(sku, quantity=quantity, unit_price_cents=price)
    else:
        item = cart.add(sku, quantity=quantity)
        print(
            f"  preço sugerido (piso balcão): {format_brl(item.unit_price_cents)}"
        )
    print(
        f"  + {item.sku} × {item.quantity} @ {format_brl(item.unit_price_cents)}"
        f" (custo {format_brl(item.unit_cost_cents)})"
    )


def _cmd_list(cart: PdvCart) -> None:
    items = cart.items
    if not items:
        print("  (carrinho vazio)")
        return
    for item in items:
        margin = (
            (item.unit_price_cents - item.unit_cost_cents) * item.quantity
        )
        print(
            f"  {item.sku:<16} × {item.quantity} @ "
            f"{format_brl(item.unit_price_cents):>10}"
            f"  custo {format_brl(item.unit_cost_cents):>10}"
            f"  margem bruta {format_brl(margin):>10}"
        )


def _cmd_pagar(cart: PdvCart, args: list[str], deps: PdvDependencies) -> None:
    if not args:
        print("  uso: pagar dinheiro|pix|debito|credito|credito-parcelado [PARCELAS] [RECEBIDO]")
        return
    method = _method_from_text(args[0])
    installments = 1
    received = None
    rest = args[1:]
    if rest and method == PaymentMethod.CREDITO_NX:
        installments = int(rest[0])
        rest = rest[1:]
    if rest:
        received = parse_money(rest[0])

    result = cart.pay(method, installments=installments, received_cents=received)
    _print_sale_result(result, deps)


def _cmd_abertura(deps: PdvDependencies, args: list[str]) -> None:
    if not args:
        print("  uso: abertura FUNDO_TROCO  (ex.: abertura 100,00)")
        return
    try:
        session = deps.session_repo.open_session(parse_money(args[0]))
    except ValueError as exc:
        print(f"  ⚠ {exc}")
        return
    print(f"  ✓ caixa aberto: sessão #{session.id} às {session.opened_at}")
    print(f"    fundo de troco: {format_brl(session.opening_cents)}")


def _cmd_fechamento(deps: PdvDependencies, args: list[str]) -> None:
    if not args:
        print("  uso: fechamento DINHEIRO_CONTADO  (ex.: fechamento 350,00)")
        return
    try:
        summary = deps.session_repo.close_session(parse_money(args[0]))
    except ValueError as exc:
        print(f"  ⚠ {exc}")
        return
    print(f"\n  === FECHAMENTO — SESSÃO #{summary['session_id']} ===")
    print(f"  Fundo de troco:      {format_brl(summary['opening_cents']):>12}")
    print(f"  Vendas dinheiro:     {format_brl(summary['cash_sales_cents']):>12}")
    print(f"  Vendas cartão:       {format_brl(summary['card_sales_cents']):>12}")
    print(f"  Vendas PIX:          {format_brl(summary['pix_sales_cents']):>12}")
    print(f"  Sangrias:          −{format_brl(summary['sangria_cents']):>12}")
    print(f"  Reforços:            {format_brl(summary['reforco_cents']):>12}")
    print(f"  Esperado na gaveta:  {format_brl(summary['expected_cents']):>12}")
    print(f"  Contado:             {format_brl(summary['counted_cents']):>12}")
    difference = summary["difference_cents"]
    if difference == 0:
        print("  Diferença:           R$ 0.00 — caixa bate ✓")
    else:
        sign = "+" if difference > 0 else ""
        print(f"  Diferença:           {sign}{format_brl(difference)} "
              f"({'sobra' if difference > 0 else 'falta'} — registrar o fato)")


def _cmd_session_movement(deps: PdvDependencies, command: str, args: list[str]) -> None:
    kind = "sangria" if command == "sangria" else "reforco"
    if not args:
        print(f"  uso: {command} VALOR [nota]")
        return
    value = parse_money(args[0])
    note = " ".join(args[1:])
    try:
        deps.session_repo.add_movement(kind=kind, cents=value, note=note)
    except ValueError as exc:
        print(f"  ⚠ {exc}")
        return
    print(f"  ✓ {kind}: {format_brl(value)}" + (f" — {note}" if note else ""))


def _cmd_caixa(deps: PdvDependencies) -> None:
    session = deps.session_repo.current_session()
    if session is None:
        print("  nenhum caixa aberto — use `abertura FUNDO`")
        return
    movements = deps.session_repo.list_movements(session.id)
    cash = sum(m.cents for m in movements if m.kind == "sale_cash")
    sangrias = sum(m.cents for m in movements if m.kind == "sangria")
    reforcos = sum(m.cents for m in movements if m.kind == "reforco")
    cards = sum(m.cents for m in movements if m.kind == "sale_card")
    pix = sum(m.cents for m in movements if m.kind == "sale_pix")
    expected = session.opening_cents + cash + reforcos - sangrias
    print(f"  Caixa aberto às {session.opened_at} (sessão #{session.id})")
    print(f"  Fundo: {format_brl(session.opening_cents)} | "
          f"vendas dinheiro {format_brl(cash)} | "
          f"cartão {format_brl(cards)} | pix {format_brl(pix)}")
    print(f"  Sangrias: {format_brl(sangrias)} | Reforços: {format_brl(reforcos)}")
    print(f"  Esperado na gaveta: {format_brl(expected)}")


def _cmd_historico(deps: PdvDependencies) -> None:
    sales = deps.session_repo.list_recent_sales(limit=20)
    if not sales:
        print("  nenhuma venda no balcão registrada ainda.")
        return
    for sale in sales:
        method = sale.method or sale.kind
        print(
            f"  {sale.created_at}  {sale.sale_id:<24} "
            f"{method:<18} {format_brl(sale.cents):>12}  {sale.note}"
        )


def _cmd_estoque(deps: PdvDependencies, args: list[str]) -> None:
    if args and args[0].lower() in ("add", "set", "definir"):
        if len(args) < 3:
            print("  uso: estoque add SKU UNIDADES")
            return
        deps.stock_ledger.set(args[1], int(args[2]))
        print(f"  ✓ {args[1]}: {args[2]} unidades em mãos")
        return

    levels = deps.stock_ledger.list_all()
    if not levels:
        print("  nenhum estoque local — SKUs são dropship (sem baixa)")
        return
    policies = {
        sku: StockPolicy(sku=sku, minimum=3, reorder_point=5)
        for sku in levels
    }
    alerts = StockManager.batch_check(levels, policies)
    icons = {
        AlertSeverity.INFO.value: "✓", AlertSeverity.WARNING.value: "⚠",
        AlertSeverity.CRITICAL.value: "✗", AlertSeverity.OUT_OF_STOCK.value: "⊘",
    }
    for alert in alerts:
        icon = icons.get(alert.severity.value, "?")
        line = f"  {icon} {alert.sku}: {alert.available} em mãos"
        if alert.reorder_quantity:
            line += f" → repor {alert.reorder_quantity}"
        print(line)


def _print_help() -> None:
    print("""
  CARRINHO
    add SKU [QTD] [PREÇO]   adicionar (preço em reais: 25,90)
    rm SKU [QTD]             remover
    ls                       listar o carrinho
    desc 10% | desc 5,00     desconto no carrinho
    total                    prévia (vereditos das 9 leis)
    pagar METODO [PARC] [RECEBIDO]
        dinheiro|pix|debito|credito|credito-parcelado
        ex.: pagar dinheiro 50,00  |  pagar credito-parcelado 6
    cancelar                 esvaziar o carrinho

  CAIXA
    abertura 100,00          abrir a sessão com fundo de troco
    caixa                    resumo da sessão atual
    sangria 50,00 [nota]     retirada
    reforco 20,00            reforço
    fechamento 350,00        fechar e conferir a gaveta
    historico                últimas vendas no balcão

  ESTOQUE
    estoque                 unidades em mãos + alertas
    estoque add SKU QTD     definir estoque local

  GERAL
    ajuda | sair""")
