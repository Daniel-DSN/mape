"""Admin commands — status, schedule, report, control, panel."""

import json

from ..env import project_root, wire_vault

def cmd_status(args) -> int:
    vault = wire_vault()
    status = {"mercadolivre": vault.status()}
    try:
        from ..env import aliexpress_client

        client = aliexpress_client(require_tokens=False)
        status["aliexpress"] = (
            client.token_status() if client is not None
            else {"connected": False}
        )
    except Exception as exc:  # never let a status probe crash the CLI
        status["aliexpress"] = {"connected": False, "error": str(exc)}
    print(json.dumps(status, indent=2))
    return 0


def cmd_schedule(args) -> int:
    """Run the periodic recheck loop: verify every active product.

    The doctrine: "passou 10 min, verificou". Each cycle rebuilds
    snapshots with FRESH supplier costs and quarantines anything
    whose margin floor broke.
    """
    from ...persistence import (
        SqliteProductRepository, create_engine_from_config, run_migrations,
    )
    from ...runtime.orchestrator import Orchestrator
    from ...runtime.scheduler import Scheduler
    from ...supplier import CsvSupplier

    data = project_root() / "data"
    supplier_csv = data / "supplier.csv"
    if not supplier_csv.exists():
        print(f"ERROR: {supplier_csv} not found.")
        return 1

    supplier = CsvSupplier(supplier_csv)
    engine = create_engine_from_config(db_path=data / "mape.db")
    run_migrations(engine)
    product_repo = SqliteProductRepository(engine)

    orch = Orchestrator(supplier=supplier, product_store=product_repo)
    scheduler = Scheduler(
        product_store=product_repo,
        recheck_fn=orch.recheck_product,
        interval_seconds=args.interval,
    )

    print(f"Scheduler: recheck every {args.interval}s (Ctrl+C to stop)\n")
    cycles = 0
    try:
        while True:
            cycles += 1
            results = scheduler.run_once()
            print(
                f"  [cycle {cycles}] checked {results['checked']} | "
                f"proceed {results['proceed']} | recheck {results['recheck']} | "
                f"quarantine {results['quarantine']}"
            )
            if args.cycles and cycles >= args.cycles:
                print("\nReached cycle limit. Stopping.")
                break
            import time
            time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nScheduler stopped.")
    return 0


def cmd_report(args) -> int:
    """Print the books: DRE (income statement) and the trial balance.

    Reads the persisted ledger, rebuilds the postings, and derives:
    - DRE: revenue, COGS, commission, shipping, net profit
    - Balancete: every account with debit/credit totals
    Zero-sum invariant: the sum of all balances is zero.
    """
    
    from ...core.accounting import (
        Account, income_statement, trial_balance, trial_balance_is_zero,
    )
    from ...core.money import format_brl
    from ...persistence import (
        SqlitePostingRepository, create_engine_from_config,
    )

    data = project_root() / "data"
    engine = create_engine_from_config(db_path=data / "mape.db")
    repo = SqlitePostingRepository(engine)
    stored = repo.list_all()
    if not stored:
        print("The ledger is empty — run `python -m mape run` first.")
        return 0

    # Rebuild pure Posting objects from the stored JSON lines
    from ...core.accounting import Posting, PostingLine
    postings = []
    for s in stored:
        lines = tuple(
            PostingLine(
                account=Account(line["account"]),
                amount_cents=int(line.get("amount_cents", line.get("amount", 0))),
                is_debit=bool(line.get("is_debit", line.get("debit", False))),
            )
            for line in json.loads(s.lines_json)
        )
        postings.append(Posting(description=s.description, lines=lines))

    dre = income_statement(postings)
    balances = trial_balance(postings)

    print("=== DRE (INCOME STATEMENT) ===\n")
    print(f"  Receita:            {format_brl(dre.revenue_cents):>14}")
    print(f"  Custo (COGS):       {format_brl(dre.cost_of_goods_cents):>14}")
    print(f"  Comissões:          {format_brl(dre.commission_cents):>14}")
    print(f"  Taxas cartão (PDV): {format_brl(dre.payment_fee_cents):>14}")
    print("  Frete:              {frete:>14}".format(
        frete=format_brl(dre.shipping_cents)))
    if dre.acquisition_fee_cents:
        # The world's cut on the acquisition chain — visible, never
        # dissolved: câmbio + tarifas bancárias + importação
        print(f"  Câmbio (spread):    {format_brl(dre.fx_fee_cents):>14}")
        print(f"  Tarifa bancária:    "
              f"{format_brl(dre.transfer_fee_cents):>14}")
        print(f"  Imposto importaç.:  "
              f"{format_brl(dre.import_tax_cents):>14}")
    print(f"  Perdas (devolução): {format_brl(dre.return_loss_cents):>14}")
    print("  --------------------------")
    print(f"  Lucro bruto:        {format_brl(dre.gross_profit_cents):>14}")
    print(f"  Lucro líquido:      {format_brl(dre.net_profit_cents):>14}")
    print(f"  Margem líquida:     {dre.net_margin_percent}%")

    print("\n=== BALANCETE (TRIAL BALANCE) ===\n")
    print(f"  {'Account':<28} {'Debit':>12} {'Credit':>12} {'Balance':>12}")
    for tb in balances:
        print(
            f"  {tb.account.value:<28} "
            f"{tb.debit_total_cents:>12} {tb.credit_total_cents:>12} "
            f"{tb.balance_cents:>12}"
        )
    zero_ok = trial_balance_is_zero(postings)
    print(f"\n  Zero-sum invariant: {'OK — the books balance' if zero_ok else 'BROKEN!'}")
    return 0 if zero_ok else 1


def cmd_control(args) -> int:
    """The control panel: everything the operator must see at a glance.

    One command, the whole business:
    - Products by pipeline stage (where is everything?)
    - Orders by verdict (what was approved, rechecked, quarantined?)
    - Stock alerts (what is running out?)
    - Financials: DRE summary + ledger balance
    - Quarantined products (what needs human release?)
    """
    from collections import Counter

    from ...core.accounting import (
        Account, Posting, PostingLine, income_statement,
        trial_balance_is_zero,
    )
    from ...core.money import format_brl
    from ...core.stock import StockManager, StockPolicy
    from ...persistence import (
        SqliteOrderRepository, SqlitePostingRepository,
        SqliteProductRepository, create_engine_from_config, run_migrations,
    )

    data = project_root() / "data"
    engine = create_engine_from_config(db_path=data / "mape.db")
    run_migrations(engine)
    product_repo = SqliteProductRepository(engine)
    order_repo = SqliteOrderRepository(engine)
    posting_repo = SqlitePostingRepository(engine)

    products = product_repo.list_all()
    orders = order_repo.list_recent(limit=500)
    stored_postings = posting_repo.list_all()

    print("=== CONTROL PANEL ===\n")

    # 1. Products by stage
    stages = Counter(p.stage for p in products)
    print("  PIPELINE (products by stage):")
    for stage in ("sourced", "priced", "listed", "sold", "verified",
                  "dispatched", "delivered", "settled",
                  "quarantined", "returned", "cancelled"):
        if stages.get(stage):
            print(f"    {stage:<14} {stages[stage]:>4}")
    print(f"    {'TOTAL':<14} {len(products):>4}")

    # 2. Orders by verdict
    verdicts = Counter(o.verdict for o in orders)
    print("\n  ORDERS (by verdict):")
    for verdict, count in verdicts.most_common():
        print(f"    {verdict:<12} {count:>4}")

    # 3. Quarantined products — need human release
    quarantined = product_repo.find_by_stage("quarantined")
    print("\n  QUARANTINE (needs human release):")
    if not quarantined:
        print("    (empty — all clear)")
    else:
        for p in quarantined:
            print(f"    ✗ {p.sku}: cost {format_brl(p.unit_cost_cents)}, "
                  f"price {format_brl(p.suggested_price_cents)}")

    # 4. Stock alerts against every supplier catalog.
    # Dropship SKUs (stock unknown) never alert — no stock is the model.
    print("\n  STOCK (vs supplier catalogs):")
    from ...supplier.multi_csv import build_router

    try:
        router = build_router(data)
    except FileNotFoundError:
        router = None
    policies = {
        p.sku: StockPolicy(sku=p.sku, minimum=5, reorder_point=10)
        for p in products
    }
    levels: dict[str, int] = {}
    if router is not None:
        for p in products:
            stock = None
            for catalog in router._catalogs.values():  # noqa: SLF001
                units = catalog.available_units(p.sku)
                if units is not None:
                    stock = units if stock is None else max(stock, units)
            if stock is not None:
                levels[p.sku] = stock
    alerts = StockManager.batch_check(levels, policies)
    if not alerts:
        print("    (no local stock to watch — dropship SKUs ship direct)")
    else:
        for alert in alerts:
            icon = {"info": "✓", "warning": "⚠", "critical": "✗",
                    "out_of_stock": "⊘"}.get(alert.severity.value, "?")
            line = (f"    {icon} {alert.sku}: {alert.available} units "
                    f"(min {alert.minimum})")
            if alert.reorder_quantity:
                line += f" → order {alert.reorder_quantity} more"
            print(line)

    # 5. Financials from the ledger
    print("\n  FINANCIALS (from the ledger):")
    if not stored_postings:
        print("    (ledger empty — run `python -m mape run` first)")
    else:
        postings = []
        for sp in stored_postings:
            lines = tuple(
                PostingLine(
                    account=Account(line["account"]),
                    amount_cents=int(line.get("amount_cents",
                                              line.get("amount", 0))),
                    is_debit=bool(line.get("is_debit",
                                           line.get("debit", False))),
                )
                for line in json.loads(sp.lines_json)
            )
            postings.append(Posting(description=sp.description, lines=lines))
        dre = income_statement(postings)
        print(f"    Revenue:        {format_brl(dre.revenue_cents):>12}")
        print(f"    COGS:           {format_brl(dre.cost_of_goods_cents):>12}")
        print(f"    Commissions:    {format_brl(dre.commission_cents):>12}")
        print(f"    Net profit:     {format_brl(dre.net_profit_cents):>12}")
        print(f"    Net margin:     {dre.net_margin_percent}%")
        balanced = trial_balance_is_zero(postings)
        print(f"    Books:          {'balanced ✓' if balanced else 'BROKEN ✗'}")

    print()
    return 0


def cmd_panel(args) -> int:
    """Run the web panel API (FastAPI/uvicorn) — the back office.

    Local dev:   python -m mape panel                     (http://127.0.0.1:8000)
    With TLS:    python -m mape panel --ssl-keyfile k.pem --ssl-certfile c.pem
    Production:  behind a reverse proxy (caddy/nginx) that terminates TLS;
                 the app sets HSTS when it sees https.

    Google auth: set MAPE_GOOGLE_CLIENT_ID in .env (Google Cloud
    OAuth 2.0 Client ID — free). Without it the /health endpoint
    reports google_auth_configured: false and logins return 503.
    """
    import uvicorn

    from ...api import create_app, resolve_google_client_id

    project = project_root()
    # Same 3-layer resolution create_app() uses (arg > env > .env),
    # otherwise the banner says "NOT configured" while the app says the
    # opposite — both read exactly one layer today.
    client_id = resolve_google_client_id()
    cookie_secure = bool(args.cookie_secure)

    app = create_app(
        data_dir=project / "data",
        google_client_id=client_id,
        cookie_secure=cookie_secure,
    )

    print("=== MAPE PANEL (API) ===")
    print(f"  Docs:    http://{'0.0.0.0' if args.host == '0.0.0.0' else args.host}:"
          f"{args.port}/docs")
    print("  Health:  /health | Google auth: "
          f"{'configured' if client_id else 'NOT configured (503 on login)'}")
    if args.ssl_keyfile and args.ssl_certfile:
        print("  TLS:     enabled (end-to-end encryption in transit)")
    print()

    uvicorn.run(
        app,
        host=args.host,
        port=args.port,
        ssl_keyfile=args.ssl_keyfile,
        ssl_certfile=args.ssl_certfile,
    )
    return 0


def cmd_db_migrate(args) -> int:
    """SQLite → PostgreSQL (Supabase): copy every row, keep every id.

    Usage:
        mape db-migrate                    # target = MAPE_DATABASE_URL (.env)
        mape db-migrate --dry-run          # the plan, nothing touched
        mape db-migrate --force            # wipe the target tables first
        mape db-migrate --target postgresql://... --source data/mape.db

    The copy preserves every id and resets the identity sequences on
    PostgreSQL (setval) so the next INSERT doesn't collide.
    """
    import re
    from pathlib import Path

    from sqlalchemy import create_engine, text

    from ...persistence import (
        create_engine_from_config,
        reset_identity_sequences,
        resolve_database_dsn,
        run_migrations,
    )
    from ..env import data_dir

    source_path = Path(args.source) if args.source else data_dir() / "mape.db"
    if not source_path.exists():
        print(f"ERROR: source database not found: {source_path}")
        return 1

    target_dsn = resolve_database_dsn(args.target)
    if not target_dsn:
        print("ERROR: no target. Set MAPE_DATABASE_URL in .env — Supabase:")
        print("       Project Settings → Database → Connection string (URI)")
        return 1

    if target_dsn.startswith(("postgresql://", "postgresql+")):
        import importlib.util

        has_driver = any(
            importlib.util.find_spec(name) is not None
            # SQLAlchemy 2.1 dials psycopg (v3) by default;
            # psycopg2 is the battle-tested fallback.
            for name in ("psycopg", "psycopg2")
        )
        if not has_driver:
            print("ERROR: no PostgreSQL driver installed. Run:")
            print('       uv pip install "psycopg[binary]"')
            return 1

    def _mask(dsn: str) -> str:
        return re.sub(r"(//[^:/]+:)[^@]+@", r"\1***@", dsn)

    # Parents before children — the FK order both for inserting and
    # (reversed) for wiping.
    tables = [
        "products", "orders", "postings", "pipeline_states",
        "pdv_sessions", "pdv_movements", "users", "user_sessions",
        "user_apis", "aliexpress_products",
    ]

    # ── The plan: what does the source hold? ─────────────────────
    source = create_engine(f"sqlite:///{source_path}", future=True)
    counts: dict[str, int | None] = {}
    with source.connect() as conn:
        for table in tables:
            try:
                counts[table] = int(
                    conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one()
                )
            except Exception:
                counts[table] = None  # table not in the source yet

    print("=== MAPE DB-MIGRATE ===")
    print(f"  source: sqlite://{source_path}")
    print(f"  target: {_mask(target_dsn)}")
    print()
    for table in tables:
        n = counts[table]
        label = f"{n}" if n is not None else "— (empty source: table skipped)"
        print(f"    {table:22} {label}")
    print()

    if args.dry_run:
        print("dry-run: nothing was written.")
        return 0

    # ── The target: schema + safety ─────────────────────────────
    target = create_engine_from_config(dsn=target_dsn)
    run_migrations(target)

    if args.force:
        with target.begin() as conn:
            for table in reversed(tables):
                conn.execute(text(f"DELETE FROM {table}"))
    else:
        with target.begin() as conn:
            for table in tables:
                n = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar_one()
                if n:
                    print(f"ERROR: target table '{table}' already has {n} rows.")
                    print("       Use --force to wipe the target first.")
                    return 1

    # ── The copy: id-preserving, column-driven (dialect-blind) ──
    total = 0
    for table in tables:
        if counts[table] is None:
            continue
        with source.connect() as conn:
            rows = conn.execute(text(f"SELECT * FROM {table}")).mappings().all()
        if not rows:
            continue
        cols = list(rows[0].keys())
        col_list = ", ".join(cols)
        param_list = ", ".join(f":{c}" for c in cols)
        with target.begin() as conn:
            conn.execute(
                text(f"INSERT INTO {table} ({col_list}) VALUES ({param_list})"),
                [dict(r) for r in rows],
            )
        total += len(rows)
        print(f"  ✓ {table}: {len(rows)} rows")

    reset_identity_sequences(target)
    print()
    print(f"Done — {total} rows migrated. Point MAPE_DATABASE_URL at the")
    print("target and restart the backend; the app switches databases.")
    return 0


def cmd_report_pdv(args) -> int:
    """Daily PDV report with comparison vs yesterday.

    Usage:
        mape report-pdv                     → today
        mape report-pdv --date 2026-10-01   → specific date
        mape report-pdv --archive           → save to JSON archive
        mape report-pdv --compare           → today vs yesterday
    """
    from datetime import datetime, timedelta

    from ...reporting import (
        ReportArchive, compare_periods, generate_daily_report,
    )
    from ...persistence import (
        SqliteOrderRepository, SqlitePdvSessionRepository,
        SqlitePostingRepository, create_engine_from_config,
    )
    from ...core.money import format_brl

    data_dir = project_root() / "data"
    engine = create_engine_from_config(db_path=data_dir / "mape.db")
    order_repo = SqliteOrderRepository(engine)
    posting_repo = SqlitePostingRepository(engine)
    session_repo = SqlitePdvSessionRepository(engine)

    target_date = args.date or datetime.now().strftime("%Y-%m-%d")
    report = generate_daily_report(order_repo, posting_repo, session_repo, target_date)

    # Archive if requested
    archive = ReportArchive(data_dir / "reports")
    if args.archive:
        path = archive.save_daily(report)
        print(f"  Archived: {path}")

    # Comparison vs yesterday
    yesterday = (datetime.strptime(target_date, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    baseline = archive.load_daily(yesterday)
    comparison = compare_periods(report, baseline)

    # Print the report
    print(f"\n{'='*60}")
    print(f'  PDV DAILY REPORT — {report.date}')
    print(f'{"="*60}')
    print('\n  SALES:')
    print(f'    Total sales:           {report.total_sales}')
    print(f'    Total revenue:         {format_brl(report.total_revenue_cents)}')
    print(f'    Total cost (COGS):    {format_brl(report.total_cost_cents)}')
    print(f'    Payment fees:          {format_brl(report.total_payment_fees_cents)}')
    print(f'    Net margin:            {format_brl(report.total_margin_cents)}')
    print(f'    Margin percent:        {report.margin_percent}%')
    print(f'    Average ticket:        {format_brl(report.average_ticket_cents)}')

    if report.sales_by_sku:
        print('\n  TOP PRODUCTS:')
        top_skus = sorted(report.sales_by_sku.items(), key=lambda x: -x[1])[:5]
        for sku, count in top_skus:
            print(f'    {sku:<20} {count:>3}x  {format_brl(report.revenue_by_sku_cents.get(sku, 0)):>12}')

    print('\n  CASH:')
    print(f'    Sessions opened:      {report.cash_sessions_opened}')
    print(f'    Sessions closed:      {report.cash_sessions_closed}')
    if report.cash_counted_cents:
        print(f'    Counted:              {format_brl(report.cash_counted_cents)}')

    # Comparison
    if comparison["comparison"] == "day_vs_day":
        print(f'\n  COMPARISON vs {comparison["baseline_date"]}:')
        growth = comparison["revenue_growth_cents"]
        print(f'    Revenue:              {"+" if growth > 0 else ""}{format_brl(growth)} '
              f'({comparison["revenue_growth_percent"]}%)')
        print(f'    Sales:                {comparison["sales_growth"]:+d}')
        if comparison["anomalies"]:
            print('\n  ANOMALIES:')
            for a in comparison["anomalies"]:
                print(f'    ⚠ {a}')
    else:
        print('\n  (First day with data — no baseline to compare)')

    # Export JSON if requested
    if args.export:
        export_data = {"report": report.to_dict(), "comparison": comparison}
        export_path = archive.save_custom(
            f"export_{report.date}", export_data, subdir="exports"
        )
        print(f'\n  Exported: {export_path}')

    print(f'\n{"="*60}')
    return 0


def cmd_report_archive(args) -> int:
    """List saved reports or show one specific report."""
    from ...reporting import ReportArchive

    archive = ReportArchive(project_root() / "data" / "reports")
    reports = archive.list_saved_reports()

    if not reports:
        print("\n  No saved reports yet.")
        print("  Run: mape report-pdv --archive")
        return 0

    print(f'\n  {"Date":<36} {"Size":>8}')
    print(f'  {"-"*50}')
    for path in reports:
        print(f'  {path.stem:<36} {path.stat().st_size:>6}B')

    if args.show:
        # Show a specific report
        target = args.show
        for path in reports:
            if target in path.name:
                data = json.loads(path.read_text(encoding="utf-8"))
                print(f'\n  {path.name}:')
                print(json.dumps(data, indent=2, ensure_ascii=False)[:800])
                break
        else:
            print(f'\n  Report containing "{target}" not found.')
    return 0


def cmd_push_drain(args) -> int:
    """Reconcile the AE Message Push outbox — the doc's pull fallback.

    Pushes that arrived but failed to process stay in
    ``push_messages`` with ``processed_at IS NULL``; this command
    re-applies them (bounded batches) and prints the outbox health.

    Usage:
        mape push-drain              # drain up to 50 pending rows
        mape push-drain --stats      # health only, nothing processed
    """
    from ...core.message_push import parse_message
    from ...persistence import (
        PushStore, SqliteOrderRepository, UserApiStore,
        create_engine_from_config, run_migrations,
    )

    data = project_root() / "data"
    engine = create_engine_from_config(db_path=data / "mape.db")
    run_migrations(engine)
    outbox = PushStore(engine)
    health = outbox.stats()
    if getattr(args, "stats", False):
        print(json.dumps(health, indent=2))
        return 0

    pending = outbox.list_pending(limit=getattr(args, "limit", 50) or 50)
    if not pending:
        print(json.dumps({**health, "drained": 0}, indent=2))
        return 0

    apis = UserApiStore(engine, data)
    orders_cache: dict[str, SqliteOrderRepository] = {}
    drained = failed = 0
    for message in pending:
        update = parse_message(message.payload)
        if update is None:
            outbox.mark_processed(message.message_hash, "unusable payload")
            failed += 1
            continue
        row = apis.get_by_app_key(message.app_key, "aliexpress")
        if row is None:
            outbox.mark_processed(message.message_hash, "unknown app_key")
            failed += 1
            continue
        fields = {
            k: v for k, v in {
                "fulfillment_state": update.fulfillment_state,
                "payment_state": update.payment_state,
                "issue_status": update.issue_status,
                "tracking_number": update.tracking_number,
                "tracking_status": update.tracking_status,
            }.items() if v
        }
        if update.kind not in ("order", "logistics") \
                or not fields or not update.trade_order_id:
            outbox.mark_processed(message.message_hash, "")
            drained += 1
            continue
        try:
            repo = orders_cache.setdefault(
                row.tenant_id,
                SqliteOrderRepository(engine, tenant_id=row.tenant_id),
            )
            order = repo.find_by_supplier_order_id(update.trade_order_id)
            if order is None:
                outbox.mark_processed(
                    message.message_hash,
                    "no matching order — not one we placed",
                )
                failed += 1
                continue
            import time as _time

            if update.tracking_number or update.tracking_status:
                fields["tracked_at"] = _time.strftime("%Y-%m-%d %H:%M:%S")
            repo.update_fulfillment(order.external_order_id, **fields)
            outbox.mark_processed(message.message_hash, "")
            drained += 1
        except Exception as exc:
            outbox.mark_processed(
                message.message_hash, f"{type(exc).__name__}: {exc}"
            )
            failed += 1

    print(json.dumps({
        **outbox.stats(), "drained": drained, "failed": failed,
    }, indent=2))
    return 0 if failed == 0 else 1
