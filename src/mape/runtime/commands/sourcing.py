"""Sourcing commands — run, catalog-aliexpress, opportunities, benchmark, dropship."""

import re
from decimal import Decimal as D

from ..env import aliexpress_client, load_env, project_root
from ...market.cash_flow import ML_COMMISSION_RATE, ML_PLANNING_SHIPPING_CENTS
from ...market.context import market_of

def cmd_run(args) -> int:
    """END-TO-END: trend → source → price → publish → order → settle."""
    from ...core.contracts import ConsolidatedTrend, OrderEvent
    from ...core.money import format_brl
    from ...debug import Tracer
    from ...persistence import (
        SqliteOrderRepository, SqlitePostingRepository, SqliteProductRepository,
        create_engine_from_config, run_migrations,
    )
    from ...runtime.orchestrator import Orchestrator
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
    order_repo = SqliteOrderRepository(engine)
    posting_repo = SqlitePostingRepository(engine)

    # Simulated ML (sandbox: no real API calls)
    def fake_publisher(listing_data):
        return {"id": "MLB-SANDBOX", "status": "active"}

    def fake_shipment_checker(shipment_id):
        return {"status": "delivered"}

    orchestrator = Orchestrator(
        supplier=supplier,
        product_store=product_repo,
        order_store=order_repo,
        posting_store=posting_repo,
        tracer=Tracer(),
        listing_publisher=fake_publisher,
        shipment_checker=fake_shipment_checker,
    )

    trends = [
        ConsolidatedTrend(keyword="cadeira gamer", sources=("mercadolivre",),
                          best_position=1, average_position=D("1.0"), trend_score=D("9.80")),
        ConsolidatedTrend(keyword="caneca", sources=("mercadolivre",),
                          best_position=15, average_position=D("15.0"), trend_score=D("7.00")),
        ConsolidatedTrend(keyword="drone", sources=("mercadolivre",),
                          best_position=25, average_position=D("25.0"), trend_score=D("5.00")),
    ]

    print("=== SOURCING ===\n")
    sourced_products = []
    for trend in trends:
        result = orchestrator.source_from_trend(trend)
        if result is None:
            print(f"  ✗ {trend.keyword:>15}: no supplier match")
        else:
            sourced_products.append(result)
            print(
                f"  ✓ {trend.keyword:>15} → {result.sku} | "
                f"cost {format_brl(result.cost_cents):>10} | "
                f"price {format_brl(result.suggested_price_cents):>10} | "
                f"margin {format_brl(result.margin_at_suggested):>10}"
            )

    print("\n=== LISTING ===\n")
    for sourced in sourced_products:
        listing = {"title": sourced.product.title, "category_id": sourced.product.category_id}
        response = orchestrator.publish_product(sourced.product, listing)
        if response:
            print(f"  ✓ {sourced.sku:>12} → published ({response.get('status', '?')})")
        else:
            print(f"  ✗ {sourced.sku:>12} → publish failed")

    print("\n=== ORDER → CHECKPOINT ===\n")
    icons = {"proceed": "✓", "recheck": "↻", "quarantine": "✗", "discard": "⊘"}
    for sourced in sourced_products:
        product = product_repo.find_by_sku(sourced.sku)
        if not product or product.suggested_price_cents == 0:
            continue
        order = OrderEvent(
            external_order_id=f"SANDBOX-{sourced.sku}",
            sku=sourced.sku, channel="marketplace", quantity=1,
            unit_price_cents=product.suggested_price_cents,
            commission_cents=int(D(product.suggested_price_cents) * ML_COMMISSION_RATE),
        )
        checkpoint = orchestrator.process_order(order)
        print(
            f"  {icons.get(checkpoint.verdict.value, '?')} {sourced.sku:>12} | "
            f"→ {checkpoint.verdict.value.upper()} | "
            f"margin {format_brl(checkpoint.breakdown.real_margin_cents):>10}"
        )

    print("\n=== SHIPMENT ===\n")
    for sourced in sourced_products:
        status = orchestrator.check_shipment(f"SANDBOX-{sourced.sku}", f"SHIP-{sourced.sku}")
        if status:
            print(f"  ✓ {sourced.sku:>12} → {status}")

    print("\n=== SETTLEMENT ===\n")
    for sourced in sourced_products:
        result = orchestrator.settle_order(f"SANDBOX-{sourced.sku}")
        if result:
            print(
                f"  ✓ {sourced.sku:>12} | "
                f"margin {format_brl(result['margin_cents']):>10} | "
                f"stage: {result['stage']}"
            )

    print("\n=== FINAL STATE ===\n")
    for product in product_repo.list_all():
        print(
            f"  {product.sku:>12} | {product.stage:>10} | "
            f"price {format_brl(product.suggested_price_cents):>10}"
        )

    all_postings = posting_repo.list_all()
    print(f"\n  Ledger: {len(all_postings)} postings")

    print("\nDone. Database: data/mape.db")
    return 0


def cmd_source_aliexpress(args) -> int:
    """Search AliExpress for products matching a keyword.

    The atravessador flow: show trending products, their AliExpress cost,
    and the minimum viable price for the Brazilian market. Does NOT
    purchase anything — the order to AliExpress only happens AFTER a
    customer buys on ML.
    """
    from ...core.money import format_brl
    from ...core.formula import PricingInputs, minimum_viable_price
    from ...core.laws import MarginFloors
    from ...gateway.aliexpress import AliexpressClient
    from ...translator.aliexpress import AliexpressTranslator
    from ...supplier.aliexpress_supplier import AliexpressSupplier

    env = load_env()

    app_key = args.app_key or env.get("MAPE_AE_APP_KEY", "")
    app_secret = args.app_secret or env.get("MAPE_AE_APP_SECRET", "")
    if not app_key or not app_secret:
        print("ERROR: AliExpress credentials not configured.")
        print("\nOptions:")
        print("  1. Add to .env: MAPE_AE_APP_KEY=... and MAPE_AE_APP_SECRET=...")
        print("  2. Or pass: --app-key KEY --app-secret SECRET")
        return 1

    client = AliexpressClient(app_key, app_secret)
    translator = AliexpressTranslator(client)
    supplier = AliexpressSupplier(translator)

    # First time: exchange auth code
    auth_code = args.auth_code or env.get("MAPE_AE_AUTH_CODE", "")
    if auth_code:
        try:
            token = client.create_token(auth_code)
            print(f"   Authenticated! Account: {token.account_id}")
        except Exception as exc:
            print(f"ERROR auth: {exc}")
            return 1

    keyword = args.keyword
    if not keyword:
        print("Usage: python -m mape source-aliexpress --keyword 'gaming chair'")
        return 1

    print(f"\n=== Searching AliExpress for: {keyword} ===\n")
    try:
        entries = supplier.search_by_keyword(keyword)
    except Exception as exc:
        print(f"ERROR: {exc}")
        return 1

    if not entries:
        print("  No products found.")
        return 0

    floors = MarginFloors()
    print(f"  Found {len(entries)} products:\n")
    for entry in entries:
        if args.max_price and entry.cost_cents > args.max_price:
            continue
        suggested = minimum_viable_price(PricingInputs(
            unit_cost_cents=entry.cost_cents,
            commission_rate=ML_COMMISSION_RATE,
            net_shipping_cents=ML_PLANNING_SHIPPING_CENTS,
            minimum_margin_cents=floors.minimum_margin_cents,
            minimum_margin_percent=floors.marketplace_percent,
        ))
        margin = (
            suggested - entry.cost_cents
            - int(D(suggested) * ML_COMMISSION_RATE)
            - ML_PLANNING_SHIPPING_CENTS
        )
        stock = f"{entry.stock}" if entry.stock is not None else "?"
        print(
            f"  {entry.sku:>12} | {entry.title[:35]:<35} | "
            f"cost {format_brl(entry.cost_cents):>8} | "
            f"price {format_brl(suggested):>8} | "
            f"margin {format_brl(margin):>8} | stock {stock:>6}"
        )

    print("\nNOTE: No purchase made. The order to AliExpress happens only")
    print("      AFTER a customer buys on Mercado Livre (atravessador mode).")
    return 0


def cmd_catalog_aliexpress(args) -> int:
    """Build the REAL catalog from AliExpress searches.

    Searches the Dropshipping API by keyword and merges the results
    into data/aliexpress_catalog.csv — the same format the local
    supplier.csv uses, so the router/opportunities/PDV see it.

    Usage:
        python -m mape catalog-aliexpress --keyword "caneca personalizada"
    """
    from ...core.money import format_brl
    from ...translator.aliexpress import AliexpressTranslator

    if not args.keyword:
        print("Usage: python -m mape catalog-aliexpress --keyword \"caneca personalizada\"")
        return 1

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    import csv

    from ...supplier.catalog_builder import FIELDNAMES, merge_products

    # --best-sellers: the market's own ranking (sortBy=orders,desc);
    # the DEFAULT is also orders — prospecting what already sells.
    sort = args.sort or ("orders,desc" if args.best_sellers else "orders,desc")

    # 1) Persistência: products da API ficam salvas para acesso rápido
    # no nosso DB (aliexpress_products). 2) LRU cache é guardado em
    # data/hotcache-state.json e 3) em produção, o singleflight
    # garante mil threads do cliente não repintem o mesmo request.
    from ...persistence import (create_engine_from_config, run_migrations)

    translator = AliexpressTranslator(client)
    products = translator.search_by_keyword(
        args.keyword, page_size=args.limit or 20
    )
    if not products:
        print(f"No AliExpress products for '{args.keyword}'.")
        return 0

    # --- Capture in our DB (fast access for all sessions) -------------
    engine = create_engine_from_config(db_path=project_root() / "data" / "mape.db")
    run_migrations(engine)
    from ...persistence.ae_product_store import AeProductStore  # noqa: SLF001 — improta todas

    store = AeProductStore(engine)
    persisted = store.upsert_many([
        {
            "product_id": p.product_id, "title": p.title,
            "cost_cents": p.cost_cents, "currency": p.currency,
            "stock": p.stock, "images": list(p.images),
            "dimensions": p.dimensions,
            "shipping_days_min": p.shipping_days_min,
            "shipping_days_max": p.shipping_days_max,
            "moq": p.moq, "orders_count": p.orders_count,
            "rating": p.rating, "sku": f"AE-{p.product_id}",
            "categories": [],
        } for p in products
    ], keyword=args.keyword)
    print(f"  → {persisted} produtos persistidos no DB (rápido acesso)")

    catalog_path = project_root() / "data" / "aliexpress_catalog.csv"
    catalog_path.parent.mkdir(parents=True, exist_ok=True)

    existing_rows: list[dict] = []
    if catalog_path.exists() and not args.replace:
        with open(catalog_path, newline="", encoding="utf-8") as fh:
            existing_rows = list(csv.DictReader(fh))

    rows, added, updated = merge_products(existing_rows, products, args.keyword)

    with open(catalog_path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n=== CATALOGO ALIEXPRESS: {catalog_path.name} ===")
    print(f"  keyword: {args.keyword!r} | ordenação: {sort} "
          f"→ {len(products)} produtos ({added} novos, {updated} atualizados)\n")
    best = sorted(products, key=lambda p: (-(p.orders_count or 0), p.cost_cents))[:8]
    for product in best:
        orders = f"{product.orders_count}+" if product.orders_count else "?"
        stars = f"★{product.rating}" if product.rating else "★?"
        print(f"  AE-{product.product_id:<14} {orders:>7} {stars:<4} "
              f"custo {format_brl(product.cost_cents):>9} "
              f"| {(product.title or '')[:38]}")
    print(f"\n  Total no catálogo: {len(rows)} SKUs")
    print("  O router já pode decidir entre este catálogo e o CSV local:")
    print("    python -m mape opportunities")
    return 0


def cmd_opportunities(args) -> int:
    """Rank sourcing opportunities: trends × suppliers × formula.

    Combines every signal into one ranked list:
    - trend score (multi-source, seasonally adjusted)
    - supplier routing (cheapest catalog wins)
    - the formula's minimum viable price
    - margin health vs the floor
    """
    from ...core.contracts import ConsolidatedTrend
    from ...core.money import format_brl
    from ...supplier.multi_csv import build_router
    from ...trends.opportunities import OpportunityFinder
    from datetime import datetime

    data = project_root() / "data"
    if not (data / "supplier.csv").exists() and \
       not (data / "aliexpress_catalog.csv").exists():
        print("ERROR: no catalog — run catalog-aliexpress or create supplier.csv")
        return 1

    router = build_router(data)
    finder = OpportunityFinder(router)

    # Sandbox trends (production: TrendAggregator over live sources).
    # Mixed languages: the catalog keywords come from AliExpress titles
    # (en_US locale) — PT-BR trends only match PT-BR searches.
    trends = [
        ConsolidatedTrend(keyword="caneca", sources=("mercadolivre",),
                          best_position=1, average_position=D("1.0"), trend_score=D("9.80")),
        ConsolidatedTrend(keyword="fone bluetooth", sources=("mercadolivre",),
                          best_position=2, average_position=D("2.0"), trend_score=D("9.40")),
        ConsolidatedTrend(keyword="suporte celular", sources=("mercadolivre",),
                          best_position=4, average_position=D("4.0"), trend_score=D("8.60")),
        ConsolidatedTrend(keyword="garrafa termica", sources=("mercadolivre",),
                          best_position=5, average_position=D("5.0"), trend_score=D("8.20")),
        ConsolidatedTrend(keyword="cadeira gamer", sources=("mercadolivre",),
                          best_position=9, average_position=D("9.0"), trend_score=D("7.00")),
    ]

    month = args.month or datetime.now().month
    ranked = finder.rank(trends, limit=args.limit)

    print(f"=== OPPORTUNITIES (month={month}) ===\n")
    if not ranked:
        print("  No sourceable trends right now.")
        return 0

    print(f"  {'#':<3} {'Trend':<16} {'SKU':<18} {'Vendas':>8} {'Custo':>10} "
          f"{'Preço':>10} {'Margem':>8} {'Pop':>5} {'Score':>7}")
    for i, o in enumerate(ranked, 1):
        orders = f"{o.orders_count}+" if o.orders_count else "?"
        print(
            f"  {i:<3} {o.trend_keyword:<16} {o.sku:<18} {orders:>8} "
            f"{format_brl(o.cost_cents):>10} {format_brl(o.suggested_price_cents):>10} "
            f"{format_brl(o.expected_margin_cents):>8} {o.popularity_factor:>5} "
            f"{o.opportunity_score:>7}"
        )

    print("\n  Vendas = pedidos reais no AliExpress (campeões de vendas).")
    print("  Pop = fator popularidade: 1.0 desconhecido → 2.0 com 1000+ vendas.")
    print("  Score = trend × health × pop — caça do topo pra baixo.")
    return 0


def cmd_benchmark(args) -> int:
    """Opportunity vs competition — the honest war.

    For each keyword the router finds the CHEAPEST supplier SKU,
    the formula gives the minimum viable price, and the market price
    you measured decides whether we enter it at all.

    Usage:
        python -m mape benchmark --keyword "caneca"  (no market: triagem)
        python -m mape benchmark --keyword "caneca" --market-price 55,00
        python -m mape benchmark --all --market-price 30,00
    """
    from decimal import Decimal as D

    from ...core.money import format_brl
    from ...market.benchmark import benchmark_product
    from ...supplier.multi_csv import build_router

    if not args.keyword and not args.all:
        print('Usage: python -m mape benchmark --keyword "caneca" --market-price 55,00')
        print('       python -m mape benchmark --all --market-price 30,00')
        return 1

    data = project_root() / "data"
    try:
        router = build_router(data)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}")
        return 1

    market_cents = None
    if args.market_price:
        cleaned = args.market_price.replace("R$", "").replace(" ", "").replace(",", ".")
        market_cents = int((D(cleaned) * 100).to_integral_value())

    from ...core.laws import MarginFloors
    floors = MarginFloors()
    from ...core.formula import PricingInputs, minimum_viable_price

    keywords = [args.keyword] if args.keyword else [
        e.keywords[0]
        for catalog in router._catalogs.values()  # noqa: SLF001
        for e in catalog._entries.values()  # noqa: SLF001
        if e.keywords
    ]
    keywords = sorted(set(keywords))

    results: list = []
    seen = set()
    for keyword in keywords:
        found = set()
        for catalog in router._catalogs.values():  # noqa: SLF001
            search = getattr(catalog, "search_by_keyword", None)
            if search is not None:
                found.update(e.sku for e in search(keyword))
        for sku in sorted(found):
            if sku in seen:
                continue
            seen.add(sku)
            decision = router.route(sku)
            if decision is None:
                continue
            quote = decision.chosen
            minimum = minimum_viable_price(PricingInputs(
                unit_cost_cents=quote.unit_cost_cents,
                commission_rate=ML_COMMISSION_RATE,
                net_shipping_cents=ML_PLANNING_SHIPPING_CENTS,
                minimum_margin_cents=floors.minimum_margin_cents,
                minimum_margin_percent=floors.marketplace_percent,
            ))
            results.append(benchmark_product(
                sku=sku, supplier=quote.supplier_name,
                cost_cents=quote.unit_cost_cents,
                minimum_viable_price_cents=minimum,
                market_price_cents=market_cents,
                floors=floors,
            ))

    market_label = format_brl(market_cents) if market_cents else "não informado"
    print(f"\n=== BENCHMARK vs mercado ({market_label}) — {len(results)} SKUs ===\n")
    icons = {
        "can_win": "✓", "tight_floor": "⚠", "cannot_compete": "✗",
        "unknown_market": "?", "no_product": "∅",
    }
    for r in results:
        icon = icons.get(r.verdict.value, "?")
        winner = r.margin_at_market_cents
        winner_str = (
            f"{format_brl(winner):>9}" if winner is not None else " " * 9
        )
        costf = f"{format_brl(r.cost_cents):>9}"
        minf = f"{format_brl(r.minimum_viable_price_cents):>9}"
        mkt = f"{format_brl(r.market_price_cents):>9}" if r.market_price_cents else " " * 9
        detail = winner_str if r.verdict.value in ("can_win",) else ""
        print(
            f"  {icon} {r.sku:<20} custo {costf} min {minf} mkt {mkt} "
            f"margem {detail}"
        )

    # aprendizado honesto
    wins = sum(1 for r in results if r.verdict.value == "can_win")
    tight = sum(1 for r in results if r.verdict.value == "tight_floor")
    lost = sum(1 for r in results if r.verdict.value == "cannot_compete")
    unkown = sum(1 for r in results if r.verdict.value == "unknown_market")
    print(f"\n  Vencendo a competição: {wins} | Tenso (piso): {tight} | "
          f"Não compete: {lost} | Sem dados: {unkown}")
    if market_cents is None:
        print("\n  passe --market-price <cents> para medir contra um "
              "concorrente real.")
    return 0


def cmd_arbitrage(args) -> int:
    """Geographic arbitrage: same product × two countries.

    Scans the catalog for products with positive spread between
    two AliExpress markets (e.g., BR cheap → US expensive).

    Usage:
        python -m mape arbitrage --keyword "caneca" --buy BR --sell US
    """
    from decimal import Decimal as D

    from ...core.money import format_brl
    from ...market.arbitrage import scan_products

    from ..env import aliexpress_client
    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    # 1. Busca produtos no catálogo (país BARATO primeiro)
    if args.keyword:
        from ...translator.aliexpress import AliexpressTranslator
        translator = AliexpressTranslator(client)
        products = translator.search_by_keyword(args.keyword, page_size=args.limit or 10)
        candidates = [(p.product_id, p.title) for p in products]
    else:
        # Usa o catálogo salvo
        from ...supplier.csv_supplier import CsvSupplier
        supplier = CsvSupplier(project_root() / "data" / "aliexpress_catalog.csv")
        candidates = []
        for sku in supplier.all_skus()[:args.limit or 20]:
            entry = supplier.get_entry(sku)
            if entry:
                pid = sku.replace("AE-", "")
                candidates.append((pid, entry.title))

    if not candidates:
        print("No products to scan.")
        return 0

    # 2. Câmbio AO VIVO (AwesomeAPI → ECB; --fx vira override explícito
    # de planejamento — e aí a viabilidade recusa, como manda a regra)
    from ...market.fx import ConversionUnavailable, FxService

    print(f"\n=== ARBITRAGEM: {args.buy} → {args.sell} ({len(candidates)} produtos) ===")
    if args.fx:
        print(f"  câmbio: OVERRIDE DE PLANEJAMENTO 1 {args.sell_currency} = "
              f"{args.fx} (viabilidade desligada — números só)")
        fx_rates = {
            args.buy_currency: D("1"),
            args.sell_currency: D(str(args.fx)),
        }
        fx_fetcher = None
    else:
        try:
            live = FxService().rate(args.sell_currency, args.buy_currency)
            print(f"  câmbio AO VIVO: 1 {args.sell_currency} = "
                  f"{live.rate} {args.buy_currency} ({live.source}, "
                  f"há {int(live.age_seconds)}s)")
            fx_rates = None  # a scan busca as taxas reais dela
            fx_fetcher = FxService()
        except ConversionUnavailable as exc:
            print(f"  câmbio indisponível ({exc}) — números reportados, "
                  "viabilidade desligada")
            fx_rates = {
                args.buy_currency: D("1"),
                args.sell_currency: D("5.50"),
            }
            fx_fetcher = None
    if args.shipping:
        print(f"  frete: NEGOCIADO {format_brl(args.shipping)} (contrato)")
    else:
        print("  frete: cotado por produto (ds.freight.query ao vender mercado)")
    print()

    # 3. Escaneia — frete real por produto, câmbio real, erros visíveis
    opportunities, errors = scan_products(
        client,
        candidates,
        countries=[(args.buy, args.buy_currency), (args.sell, args.sell_currency)],
        fx_rates=fx_rates,
        freight_quoter=None if args.shipping else None,
        shipping_cost_cents=args.shipping or 0,
        fx_fetcher=fx_fetcher,
        fx_basis=args.buy_currency,
    )
    for err in errors[:10]:
        print(f"  ⚠ {err.get('product_id', '?')} [{err.get('country', '?')}] "
              f"{err.get('error', '?')}")

    if not opportunities:
        print("  Nenhum produto com dados em ambos os países.")
        return 0

    # 4. Reporta
    viable = [o for o in opportunities if o.viable]
    print(f"  {'#':<3} {'Produto':<32} {'BUY':>10} {'SELL':>10} {'Spread%':>8} {'Net R$':>10} {'OK?':>4}")
    print(f"  {'-'*80}")
    for i, o in enumerate(opportunities[:15], 1):
        icon = "✓" if o.viable else "⊘"
        print(
            f"  {i:<3} {o.title[:30]:<32} "
            f"{o.buy_market.price} {o.buy_market.currency:>3} "
            f"{o.sell_market.price} {o.sell_market.currency:>3} "
            f"{o.spread_percent:>7.1f}% "
            f"{format_brl(o.net_margin_cents):>10} {icon:>4}"
        )

    print(f"\n  Viáveis: {len(viable)}/{len(opportunities)} "
          f"({len(viable)*100//max(1,len(opportunities))}%)")
    if viable:
        best = viable[0]
        print(f"\n  MELHOR: {best.summary}")
    return 0


def cmd_cheapest(args) -> int:
    """Find the CHEAPEST supplier for the same product.

    Searches AliExpress, groups same-product results by title
    similarity, and shows every supplier sorted by price.

    Usage:
        python -m mape cheapest --keyword "capa iPhone 15"
    """


    from ...core.money import format_brl
    from ...market.cheapest_source import cluster_products

    from ..env import aliexpress_client
    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    if not args.keyword:
        print('Usage: python -m mape cheapest --keyword "capa iPhone 15"')
        return 1

    market = market_of(getattr(args, "country", "") or "BR")
    raw = client._post("aliexpress.ds.text.search", {
        "keyWord": args.keyword,
        # Live probe (2026-10): pt_BR returns Portuguese titles for PT
        # keywords (en_US answers watering cans for "caneca"). The
        # MARKET's language/currency localize the hunt (home = BR).
        "local": market.language,
        "countryCode": market.country,
        "currency": market.currency,
        "pageSize": "50",
        "sortBy": "orders,desc",
    })
    products = raw.get("data", {}).get("products", [])
    if not products:
        print(f"No results for '{args.keyword}'.")
        return 0

    clusters = cluster_products(products, similarity_threshold=0.40)
    multi = [c for c in clusters if len(c.offers) >= 2]

    print(f"\n=== CHEAPEST SOURCE: '{args.keyword}' ===")
    print(f"  {len(products)} products → {len(multi)} groups with multiple suppliers\n")

    for i, c in enumerate(multi[:args.limit or 5], 1):
        best = c.best_offer
        cheap = c.cheapest
        print(f"  GROUP {i}: {cheap.title[:55]}")
        print(f"  {'ID':<20} {'Price':>10} {'Orders':>8} {'Rating':>6} {'Trust':>6}")
        for o in c.offers:
            mark = " ← CHEAPEST" if o == cheap else " ← BEST" if o == best else ""
            print(f"  {o.product_id:<20} {format_brl(o.price_cents):>10} "
                  f"{o.orders_count:>7}+ {o.rating:>5.1f}* {o.trust_score:>5.1f}{mark}")
        print(f"  SAVINGS: {format_brl(c.savings_cents)} ({c.savings_percent:.0f}%)")
        print()
    return 0


def cmd_dropship(args) -> int:
    """Dropship: verified ML order → real AliExpress DS order.

    --real: uses the PROVEN ds.order.create DTO (build_ds_order).
    default: simulation (safe for tests).
    """
    from ...debug import Tracer
    from ...persistence import (
        SqliteOrderRepository, SqlitePostingRepository,
        SqliteProductRepository,
        create_engine_from_config, run_migrations,
    )
    from ...runtime.dropship import DropshipOrchestrator

    if not args.order_id:
        print("Usage: python -m mape dropship --order-id ORDER-123 [--real]")
        return 1

    data_dir = project_root() / "data"
    engine = create_engine_from_config(db_path=data_dir / "mape.db")
    run_migrations(engine)
    order_repo = SqliteOrderRepository(engine)
    product_repo = SqliteProductRepository(engine)
    posting_repo = SqlitePostingRepository(engine)

    if getattr(args, "real", False):
        from ...gateway.aliexpress import AliexpressClient, FileAliexpressTokenStore
        from ..env import load_env

        env = load_env()
        app_key = env.get("MAPE_AE_APP_KEY", "")
        app_secret = env.get("MAPE_AE_APP_SECRET", "")
        if not app_key or not app_secret:
            print("ERROR: MAPE_AE_APP_KEY/SECRET missing in .env")
            return 1

        store = FileAliexpressTokenStore(data_dir / "aliexpress_tokens.json")
        client = AliexpressClient(app_key, app_secret, store=store)

        country = (getattr(args, "country", "") or "BR").upper()
        birthday = getattr(args, "birthday", "") or ""
        # Doc (ds.order.create): birthday (ddMMyyyy) is MANDATORY when
        # the destination is BR — AE rejects the order without it.
        if country == "BR" and not re.fullmatch(r"\d{8}", birthday):
            print("ERROR: BR deliveries require --birthday ddMMyyyy "
                  "(doc: ds_extend_request.trade_extra_param.birthday)")
            return 1

        def real_supplier_order(params):
            """The orchestrator hands over the AE-shaped DTO pieces.

            Returns the RAW ds.order.create answer — the orchestrator
            parses it (order_list shapes, REPEATED_ORDER_ERROR) so every
            caller shares one reading of the doc.
            """
            items = (params.get("product_items") or [{}])[0]
            address = params.get("logistics_address") or {}
            from ...runtime.dropship import ae_product_id

            product_id = ae_product_id(items.get("product_id", 0))
            if not product_id:
                # A sku without AliExpress backing must NEVER place an
                # order — digits like "MUG-01"→1 would buy garbage
                raise ValueError(
                    f"sku {items.get('product_id')!r} has no AliExpress "
                    "product id — refusing to place a real order"
                )
            product_id = int(product_id)

            dto = {
                "out_order_id": params.get("out_order_id") or f"DS-{args.order_id}",
                "logistics_address": address,
                "product_items": [{
                    "product_id": product_id,
                    "product_count": int(items.get("product_count", 1)),
                    **({"sku_attr": items["sku_attr"]}
                       if items.get("sku_attr") else {}),
                    **({"logistics_service_name": items["logistics_service_name"]}
                       if items.get("logistics_service_name") else {}),
                }],
            }
            # Doc (FAQ 1640): "please leave pay_currency as USD";
            # try_to_pay only with a DS-authorized account.
            return client.place_order(
                dto,
                currency="USD",
                try_to_pay=bool(getattr(args, "try_to_pay", False)),
                birthday=birthday,
            )

        def real_product_info(product_id: str, sku_id: str = "") -> dict:
            """ds.product.get AT ORDER TIME → the ORDERED variant.

            The variant is a CONTRACT: when `sku_id` pins a variant,
            only THAT one may ship. Out of stock → stock 0 (the flow
            fails EXPLICITLY — never a silent substitute). Without a
            pin (single-variant products) the cheapest in-stock SKU is
            the identity — AE's INVENTORY_HOLD_ERROR is the last wall.

            The truth is asked for the DESTINATION market: stock and
            availability are per ship-to country (a US order checks
            US stock, in USD/en_US).
            """
            market = market_of(country)
            # Catalog skus travel as "AE-<id>" — the API wants digits.
            from ...runtime.dropship import ae_product_id

            # Availability truth: per ship-to country (a BR order
            # checks BR stock). PAYMENT truth: USD — ds.order.create
            # charges dollars (doc FAQ 1640) and answers NO amount,
            # so the USD list price at order time is the honest cost
            # the composition converts; asking in the market currency
            # here would double-convert BRL→USD→BRL and lie.
            raw = client.get_product(
                ae_product_id(product_id),
                ship_to_country=market.country,
                target_currency="USD",
                target_language=market.language,
            )
            result = raw.get("result") if isinstance(raw.get("result"), dict) else {}
            skus = result.get("ae_item_sku_info_dtos") or []

            chosen: dict = {}
            if sku_id:
                chosen = next(
                    (s for s in skus if str(s.get("sku_id")) == str(sku_id)),
                    {},
                )
                if not chosen:
                    # The pinned variant vanished from the platform:
                    # report it — inventing a fallback ships the wrong
                    # product to a paying customer.
                    return {
                        "sku_attr": "", "sku_id": sku_id,
                        "available_stock": 0,
                    }
            else:
                in_stock = [
                    s for s in skus
                    if int(s.get("sku_available_stock") or 0) > 0
                ]
                pool = in_stock or skus
                if pool:
                    from ...core.money import to_cents

                    chosen = min(
                        pool,
                        key=lambda s: to_cents(
                            str(s.get("offer_sale_price") or "0")
                        ),
                    )
            if not chosen:
                return {"sku_attr": "", "sku_id": "", "available_stock": None}
            # AE's estimated_import_charges (per-SKU, product.get):
            # duties/taxes at destination when the platform reports
            # them — money strings from the wild, tolerant parse
            from ...core.money import parse_money_cents, to_cents

            return {
                "sku_attr": str(chosen.get("sku_attr") or ""),
                "sku_id": str(chosen.get("sku_id") or ""),
                "available_stock": (
                    int(chosen.get("sku_available_stock") or 0)
                    if chosen else None
                ),
                "import_charges_cents": parse_money_cents(
                    chosen.get("estimated_import_charges")
                ),
                # the USD payment truth (1 unit) — the create API
                # answers no amount, this is what we expect to pay
                "unit_cost_supplier_cents": to_cents(
                    str(chosen.get("offer_sale_price") or "0")
                ),
            }

        # ds.freight.query BEFORE the order → the FULL quote. The ONE
        # implementation lives in market.freight (parse + tracked-first
        # choice + the error markers the orchestrator reads); a second
        # copy here was born to drift.
        from ...market.freight import freight_quoter_for

        real_freight_quoter = freight_quoter_for(client, market_of(country))

        # The acquisition composition: ds.order.create charges USD (doc
        # FAQ 1640), the books speak the market currency. LIVE fx via
        # FxService (never invented — unavailable = the flow refuses
        # composition, the order still places with the raw supplier
        # amount visible), spread/transfer/import layers from config.
        from ...market.fx import FxService
        from ...core.costs import AcquisitionCost

        market_ctx = market_of(country)
        env_all = load_env()
        fx_service = FxService()

        def real_cost_composer(
            supplier_cents: int, freight_cents: int, import_charges_cents: int = 0,
        ):
            supplier_currency = "USD"  # doc: pay_currency stays USD
            if supplier_currency == market_ctx.currency:
                return AcquisitionCost(
                    product_supplier_cents=supplier_cents,
                    supplier_currency=supplier_currency,
                    freight_cents=freight_cents,
                    import_charges_cents=import_charges_cents,
                    market_currency=market_ctx.currency,
                )
            # FX down → FxService raises ConversionUnavailable → the
            # orchestrator catches it and EXPOSES the gap (fx_rate=''
            # on the row) — a rate is never invented (lei do FxService)
            quote = fx_service.rate(supplier_currency, market_ctx.currency)
            from decimal import Decimal as D

            return AcquisitionCost(
                product_supplier_cents=supplier_cents,
                supplier_currency=supplier_currency,
                freight_cents=freight_cents,
                import_charges_cents=import_charges_cents,
                market_currency=market_ctx.currency,
                fx_rate=quote.rate,
                fx_spread_percent=D(
                    env_all.get("MAPE_FX_SPREAD_PERCENT", "0") or "0"
                ),
                transfer_fee_cents=int(
                    env_all.get("MAPE_TRANSFER_FEE_CENTS", "0") or 0
                ),
            )

        # The acquisition journal: fires ONCE per fresh placement (the
        # orchestrator guarantees), posting every layer to the
        # double-entry ledger — the DRE sees the acquisition the MOMENT
        # it exists.
        import json as _json

        from ...core.accounting import posting_acquisition
        from ...core.contracts import StoredPosting

        def real_acquisition_journal(**layers):
            posting = posting_acquisition(
                product_cents=layers["product_in_market_cents"],
                freight_cents=layers["freight_cents"],
                fx_fee_cents=layers["fx_fee_cents"],
                transfer_fee_cents=layers["transfer_fee_cents"],
                import_tax_cents=layers["import_charges_cents"],
                order_id=layers["order_id"],
            )
            posting_repo.save(StoredPosting(
                description=posting.description,
                lines_json=_json.dumps([
                    {"account": line.account.value,
                     "amount": line.amount_cents, "debit": line.is_debit}
                    for line in posting.lines
                ]),
            ))

        order_placer = real_supplier_order
        print("  → REAL MODE: freight → product.get → ds.order.create (GOP)")
    else:
        def simulate_supplier_order(params):
            return {
                "order_id": f"AE-{args.order_id}",
                "order_amount": "45.90",
                "tracking_number": "LP00123456789",
            }
        order_placer = simulate_supplier_order
        real_product_info = None
        real_freight_quoter = None

    orchestrator = DropshipOrchestrator(
        order_store=order_repo,
        product_store=product_repo,
        tracer=Tracer(),
        order_placer=order_placer,
        product_info=real_product_info,
        freight_quoter=real_freight_quoter,
        cost_composer=(
            real_cost_composer if getattr(args, "real", False) else None
        ),
        on_placed=(
            real_acquisition_journal if getattr(args, "real", False) else None
        ),
    )

    # country/province/city/address are REQUIRED by ds.order.create
    # (the API answers B_DROPSHIPPER_DELIVERY_ADDRESS_VALIDATE_FAIL
    # without them) — to_logistics_address() maps these onto the DTO.
    address = {
        "full_name": args.customer_name or "Cliente",
        "phone": args.customer_phone or "",
        "address1": args.address or "",
        "city": args.city or "",
        "zip": args.zip or "",
        "province": getattr(args, "province", "") or "",
        "country": getattr(args, "country", "") or "BR",
        "cpf": getattr(args, "cpf", "") or "",
    }

    result = orchestrator.fulfill(args.order_id, address)
    if result and result.status == "failed":
        # An honest ✗: a failed result is TRUTHY — printing ✓ here
        # lied about a real failure (the incomplete-address case ran
        # as a fake success in the wild).
        print(f"\n  ✗ Order {args.order_id}: {result.reason}")
        return 1
    if result:
        from ...core.money import from_cents
        print(f"\n  ✓ Order {args.order_id} → AliExpress "
              f"{result.supplier_order_id or '(id pending)'}")
        print(f"    Supplier cost: {from_cents(result.supplier_cost_cents)}")
        print(f"    Expected margin: {from_cents(result.expected_margin_cents)}")
        if result.landed_cost_cents:
            print(f"    Landed cost: {from_cents(result.landed_cost_cents)} "
                  f"(product + real freight)")
            print(f"    Realized margin: "
                  f"{from_cents(result.realized_margin_cents)}")
        print(f"    Tracking: {result.tracking_number or 'pending'}")
        if result.supplier_order_id:
            # Doc flow: AE indexes the order in ~10s → poll it
            print(f"    Status: python -m mape dropship-status "
                  f"--ae-order-id {result.supplier_order_id} --wait 30")
        return 0
    print(f"\n  ✗ Order {args.order_id} not fulfillable (check verdict/quarantine)")
    return 1


def _qualification_blockers(client, category_id: int) -> list[dict]:
    """Required qualification modules of the category (docId 1017).

    Empty list = free to post. category_id=0 (unknown) = no check.
    Doc: qualifications are the documents the seller must own before
    the package can ship — better to stop BEFORE paying for a post
    than to get an auditing failure nobody explains.
    """
    if not category_id:
        return []
    answer = client.list_category_qualifications(category_id, local="en_US")
    if not answer.get("support"):
        return []
    modules = answer.get("qualification_module_list") or []
    if isinstance(modules, dict):
        modules = [modules]
    return [
        m for m in modules
        if isinstance(m, dict) and m.get("required")
    ]


def _confirm_status(client, product_id: str, label: str) -> None:
    """Read back product_status_type after a write (docId 772)."""
    try:
        info = client.get_product_info(product_id)
    except Exception as exc:
        print(f"    {label} status read-back failed: {str(exc)[:80]}")
        return
    status = info.get("product_status_type") or "?"
    print(f"    {label} status: {status}")


def cmd_listing_factory(args) -> int:
    """Automated listing factory: products → global POP listings.

    Pipeline: product data → photobank → pricing per country →
    LLM translation → POP payload.

    Usage:
        mape listing-factory --sku AE-1005005169097710
        mape listing-factory --keyword "garrafa" --limit 5
        mape listing-factory --sku AE-1005005169097710 --publish
    """
    import json as json_mod

    from ...designer.listing_factory import ListingFactory
    from ...designer.llm_translator import NVIDIA_NIM

    from ..env import aliexpress_client, load_env, project_root
    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    # LLM config from env (NVIDIA NIM free)
    env = load_env()
    llm_config = None
    nvidia_key = env.get("NVIDIA_API_KEY", "")
    if nvidia_key:
        llm_config = NVIDIA_NIM
        llm_config = type(llm_config)(
            base_url=llm_config.base_url,
            api_key=nvidia_key,
            model=llm_config.model,
            rpm_limit=llm_config.rpm_limit,
        )
        print("  → LLM: NVIDIA NIM (free)")
    else:
        print("  → LLM: not configured (using rule-based translation)")

    def _int_env(key: str) -> int:
        try:
            return int(env.get(key, "") or 0)
        except ValueError:
            return 0

    # The quality gate: ONE fetch of the platform's flagged queue,
    # indexed in memory. A blocked listing is still BUILT and saved
    # (the operator can fix it by hand) but is never posted.
    # AI copy: OPT-IN because the endpoints are chargeable (every call
    # spends quota). Opting in explicitly is the only honest default.
    ai_writer = None
    ai_languages = ()
    if getattr(args, "ai_copy", False):
        from ...designer.ai_copy import AiCopyWriter

        ai_writer = AiCopyWriter(
            client, cache_dir=project_root() / "data" / "ai_cache"
        )
        wanted = [x.strip() for x in
                  (getattr(args, "ai_languages", "") or "").split(",")
                  if x.strip()]
        # Never let it run on every language by accident: it is money.
        ai_languages = tuple(wanted or ("pt", "es"))
        print(f"  → IA de copy: ATIVA (chargeable) em {ai_languages} "
              f"— cache em data/ai_cache")
    else:
        print("  → IA de copy: desligada (--ai-copy liga)")

    quality_gate = None
    if getattr(args, "quality_gate", False):
        from ...market.quality import parse_diagnoses, queue_gate

        try:
            raw = client.products_needing_optimization(page_size=100)
            diagnoses = parse_diagnoses(raw)
            quality_gate = queue_gate(diagnoses)
            blocking = sum(1 for d in diagnoses if d.needs_work)
            print(f"  → portão de qualidade: {len(diagnoses)} na fila, "
                  f"{blocking} bloqueiam publicação")
        except Exception as exc:
            print(f"  ⚠ portão de qualidade indisponível "
                  f"({str(exc)[:80]}) — seguindo sem ele")
            quality_gate = None
    else:
        print("  → portão de qualidade: desligado (--quality-gate)")

    factory = ListingFactory(
        client,
        llm_config,
        data_dir=project_root() / "data",
        freight_template_id=_int_env("MAPE_AE_FREIGHT_TEMPLATE_ID") or None,
        category_id=_int_env("MAPE_AE_CATEGORY_ID") or None,
        quality_gate=quality_gate,
        ai_copy=ai_writer,
        ai_languages=ai_languages,
    )

    # Determine product IDs
    product_ids = []
    if args.sku:
        product_ids = [args.sku.replace("AE-", "")]
    elif args.keyword:
        from ...translator.aliexpress import AliexpressTranslator
        translator = AliexpressTranslator(client)
        products = translator.search_by_keyword(args.keyword, page_size=args.limit or 5)
        product_ids = [p.product_id for p in products]
    else:
        # Use catalog
        from ...supplier.csv_supplier import CsvSupplier
        supplier = CsvSupplier(project_root() / "data" / "aliexpress_catalog.csv")
        for sku in supplier.all_skus()[:args.limit or 5]:
            product_ids.append(sku.replace("AE-", ""))

    if not product_ids:
        print("No products to process.")
        return 1

    print(f"\n=== LISTING FACTORY: {len(product_ids)} produtos ===\n")

    # Process each product
    results = factory.process_batch(product_ids)

    # Report
    saved_dir = project_root() / "data" / "listings"
    saved_dir.mkdir(parents=True, exist_ok=True)

    for result in results:
        if result.status == "success":
            path = saved_dir / f"listing_{result.product_id}.json"
            path.write_text(
                json_mod.dumps(result.listing_payload, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            gate = result.quality_verdict
            icon = "✓" if gate in ("", "publish") else "⊘"
            print(f"  {icon} {result.product_id} | {result.title[:40]}"
                  + (f"  [{gate}]" if gate else ""))
            print(f"    Languages: {len(result.languages_generated)}")
            print(f"    Saved: {path}")
            for note in (getattr(result, "ai_notes", None) or []):
                print(f"    IA: {note}")
            if gate == "blocked":
                print(f"    ⊘ NÃO PUBLICADO: {result.quality_reason}")
                print("      O payload foi salvo para inspeção/correção.")
                continue
            if getattr(args, "publish", False):
                category = int(
                    (result.listing_payload or {}).get(
                        "aliexpress_category_id"
                    ) or 0
                )
                if getattr(args, "skip_qualifications", False):
                    blockers = []
                else:
                    try:
                        blockers = _qualification_blockers(client, category)
                    except Exception as exc:
                        print(
                            f"    ! qualification check failed "
                            f"({str(exc)[:60]}) — posting anyway"
                        )
                        blockers = []
                if blockers:
                    print(f"    ✗ category {category} demands "
                          f"{len(blockers)} qualification(s) — not posting:")
                    for module in blockers:
                        print(
                            f"        - {module.get('key', '?')} "
                            f"({module.get('type', '?')}) "
                            f"{module.get('label', '')}"
                        )
                    print("        provide them or pass "
                          "--skip-qualifications")
                    continue
                try:
                    answer = client.post_product(result.listing_payload)
                    answer_result = answer.get("result") or {}
                    published_id = answer_result.get("product_id", "?")
                    print(f"    Published: product_id {published_id}")
                    if str(published_id) not in ("", "?"):
                        _confirm_status(client, published_id, "after post")
                    if getattr(args, "online", False) and str(published_id) not in ("", "?"):
                        online = client.online_products([published_id])
                        online_result = online.get("result") or {}
                        print(f"    Online: success="
                              f"{online_result.get('success', '?')}")
                        _confirm_status(client, published_id, "after online")
                except Exception as exc:
                    print(f"    ✗ solution.product.post failed: {str(exc)[:100]}")
        else:
            print(f"  ✗ {result.product_id} | ERROR: {result.error_message[:60]}")

    success = sum(1 for r in results if r.status == "success")
    print(f"\n  {success}/{len(results)} listings generated")
    return 0 if success else 1


def cmd_listing_categories(args) -> int:
    """POP guide Step 1: the categories this seller may post under.

    Products only post under LEAF categories (is_leaf_category=true) —
    drill down with --parent until you find the right one, then put its
    id in MAPE_AE_CATEGORY_ID.
    """
    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    parent = getattr(args, "parent", 0) or 0
    try:
        children = client.query_seller_categories(parent)
    except Exception as exc:
        print(f"  ✗ seller.category.tree.query failed: {str(exc)[:120]}")
        return 1

    if not children:
        print(f"  No categories under {parent}")
        return 0

    for child in children:
        leaf = "leaf" if child.get("is_leaf_category") else "  "
        print(f"  [{leaf}] {child.get('children_category_id')} "
              f"{child.get('multi_language_names', '')}")
    print(f"\n  {len(children)} categories under {parent}")
    return 0


def cmd_listing_attributes(args) -> int:
    """POP guide Step 2: attributes of a leaf category (docId 678).

    required=true attributes MUST be filled before solution.product.post
    (error isv.707010019); the VALUES must come from this response
    (isv.7010025). Put the chosen entries in
    data/listing_attributes.json:
      [{"aliexpress_attribute_name_id": 14,
        "aliexpress_attribute_value_id": 593}]
    """
    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    category_id = getattr(args, "category", 0) or 0
    try:
        attributes = client.get_category_attributes(
            category_id, path=getattr(args, "path", "") or ""
        )
    except Exception as exc:
        print(f"  ✗ category attributes query failed: {str(exc)[:120]}")
        return 1

    if not attributes:
        print(f"  No attributes for category {category_id}")
        return 0

    for attribute in attributes:
        flags = []
        if attribute.get("required"):
            flags.append("required")
        if attribute.get("sku"):
            flags.append("sku")
        if attribute.get("key_attribute"):
            flags.append("key")
        marker = ",".join(flags) or "-"
        print(f"  {attribute.get('id')} {attribute.get('names', '')} [{marker}]")
        for value in (attribute.get("values") or [])[:8]:
            print(f"      = {value.get('id')} {value.get('names', '')}")
        total = len(attribute.get("values") or [])
        if total > 8:
            print(f"      ... +{total - 8} values")

    print(f"\n  {len(attributes)} attributes — required ones are mandatory")
    print("  → copy the chosen ids into data/listing_attributes.json")
    return 0


def cmd_listing_update(args) -> int:
    """POP guide Steps 7/8: batch price / inventory update.

    Sends the values of the saved listing
    (data/listings/listing_<product_id>.json); --price / --inventory
    carry the new numbers (docId 768 price, docId 769 stock — both
    max 20 products per call, the gateway chunks).
    """
    import json as json_mod

    from ...market.global_listing import (
        build_inventory_update_entry,
        build_price_update_entry,
    )

    product_id = (getattr(args, "product_id", "") or "").strip()
    price = getattr(args, "price", None)
    inventory = getattr(args, "inventory", None)
    if not product_id or (price is None and inventory is None):
        print("Usage: python -m mape listing-update --product-id 1000005237852 "
              "--price 19.99 [--inventory 999] [--sku-code MAPE-37852]")
        return 1

    path = project_root() / "data" / "listings" / f"listing_{product_id}.json"
    if not path.exists():
        print(f"  ✗ listing not found: {path}")
        return 1
    try:
        listing = json_mod.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        print(f"  ✗ invalid listing json: {exc}")
        return 1

    sku_code = getattr(args, "sku_code", "") or ""
    price_entry = (
        build_price_update_entry(
            product_id, listing, sku_code=sku_code, price=price
        )
        if price is not None
        else {}
    )
    inventory_entry = (
        build_inventory_update_entry(
            product_id, listing, sku_code=sku_code, inventory=inventory
        )
        if inventory is not None
        else {}
    )
    if not price_entry and not inventory_entry:
        print("  ✗ nothing to update (listing has no sku_code?)")
        return 1

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    ok = True

    def _report(label: str, call) -> bool:
        try:
            answer = call()
        except Exception as exc:
            print(f"  ✗ {label} update failed: {str(exc)[:120]}")
            return False
        success = bool(answer.get("update_success"))
        failed = answer.get("update_failed_list") or []
        print(f"  {label}: update_success={success} failed={len(failed)}")
        for failure in failed:
            print(f"    ✗ {failure.get('product_id')}: "
                  f"{failure.get('error_code')} {failure.get('error_message')}")
        if answer.get("update_error_message"):
            print(f"    {answer.get('update_error_code')}: "
                  f"{answer.get('update_error_message')}")
        return success

    if price_entry:
        ok = _report(
            "price", lambda: client.batch_update_prices([price_entry])
        ) and ok
    if inventory_entry:
        ok = _report(
            "inventory", lambda: client.batch_update_inventory([inventory_entry])
        ) and ok
    return 0 if ok else 1


def cmd_listing_edit(args) -> int:
    """POP guide Step 10: edit a product (docId 754).

    The file holds ONLY the fields to change (subject, description,
    multi_language lists, ...); product_id rides along because the doc
    marks it required. Everything you leave out keeps its value.
    """
    import json as json_mod

    product_id = (getattr(args, "product_id", "") or "").strip()
    file_path = getattr(args, "file", "") or ""
    if not product_id or not file_path:
        print("Usage: python -m mape listing-edit --product-id 1000005237852 "
              "--file changes.json")
        return 1

    path = project_root() / file_path
    if not path.exists():
        print(f"  ✗ file not found: {path}")
        return 1
    try:
        payload = json_mod.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        print(f"  ✗ invalid json: {exc}")
        return 1
    if not isinstance(payload, dict) or not payload:
        print("  ✗ the file must hold a non-empty JSON object")
        return 1
    payload["product_id"] = product_id

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1
    try:
        answer = client.edit_product(payload)
    except Exception as exc:
        print(f"  ✗ solution.product.edit failed: {str(exc)[:120]}")
        return 1
    edited = (answer.get("result") or {}).get("product_id", product_id)
    print(f"  ✓ edited product_id {edited}")
    return 0


def cmd_listing_delete(args) -> int:
    """POP guide Step 10: delete products (docId 770).

    Doc: deleted products CANNOT be recovered — the command refuses
    to run without --yes.
    """
    product_id = (getattr(args, "product_id", "") or "").strip()
    if not product_id:
        print("Usage: python -m mape listing-delete --product-id ID --yes")
        return 1
    if not getattr(args, "yes", False):
        print(f"  ✗ deleting product {product_id} is IRREVERSIBLE "
              "(doc: no way to retrieve it) — repeat with --yes")
        return 1

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1
    try:
        answer = client.delete_products([product_id])
    except Exception as exc:
        print(f"  ✗ batch.product.delete failed: {str(exc)[:120]}")
        return 1
    success = answer.get("success")
    print(f"  deleted {product_id}: success={success}")
    return 0 if success is True or str(success).lower() == "true" else 1


def cmd_listing_status(args) -> int:
    """Read the listing truth (docId 772 info.get / 773 list.get).

    With --product-id: one product (product_status_type, subject,
    gmt_create, ws_offline_date). Without it: the seller's own list
    for --status (onSelling | offline | auditing | editingRequired —
    required by the doc).
    """
    statuses = ("onSelling", "offline", "auditing", "editingRequired")
    product_id = (getattr(args, "product_id", "") or "").strip()
    status = getattr(args, "status", "") or "onSelling"
    if status not in statuses:
        print(f"  ✗ status must be one of {', '.join(statuses)}")
        return 1

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    if product_id:
        try:
            info = client.get_product_info(product_id)
        except Exception as exc:
            print(f"  ✗ solution.product.info.get failed: {str(exc)[:120]}")
            return 1
        if not info:
            print(f"  ✗ no result for product {product_id}")
            return 1
        print(f"  product {info.get('product_id', product_id)}")
        for key in ("product_status_type", "subject", "price",
                    "product_price", "gmt_create", "gmt_modify",
                    "ws_offline_date", "ws_display"):
            if info.get(key) not in (None, ""):
                print(f"    {key} = {info[key]}")
        return 0

    page = int(getattr(args, "page", 1) or 1)
    limit = int(getattr(args, "limit", 20) or 20)
    try:
        answer = client.list_products(
            status=status, page=page, page_size=limit
        )
    except ValueError as exc:
        print(f"  ✗ {exc}")
        return 1
    except Exception as exc:
        print(f"  ✗ solution.product.list.get failed: {str(exc)[:120]}")
        return 1
    result = answer.get("result") if isinstance(answer.get("result"), dict) else {}
    rows = result.get("aeop_a_e_product_display_d_t_o_list") or []
    if isinstance(rows, dict):
        rows = [rows]
    print(f"  {len(rows)} product(s) [{status}] page {result.get('current_page', page)}"
          f"/{result.get('total_page', '?')} of {result.get('product_count', len(rows))}")
    for row in rows:
        if not isinstance(row, dict):
            continue
        print(f"    {row.get('product_id', '?'):<18} "
              f"{row.get('product_min_price', '?'):>8}  {str(row.get('subject', ''))[:60]}")
    return 0


def cmd_listing_groups(args) -> int:
    """Product groups (productgroups.get) / setgroups (docId 689).

    Default: print the group tree. With --product-id AND --set: bind
    that product to up to 3 groups (comma separated).
    """
    product_id = (getattr(args, "product_id", "") or "").strip()
    group_ids = (getattr(args, "set", "") or "").strip()
    if bool(product_id) != bool(group_ids):
        print("Usage: python -m mape listing-groups | "
              "listing-groups --product-id ID --set 1,2")
        return 1

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    if product_id:
        ids = [g.strip() for g in group_ids.split(",") if g.strip()]
        try:
            answer = client.assign_product_groups(product_id, ids)
        except ValueError as exc:
            print(f"  ✗ {exc}")
            return 1
        except Exception as exc:
            print(f"  ✗ setgroups failed: {str(exc)[:120]}")
            return 1
        bound = answer.get("target_list")
        print(f"  ✓ product {product_id} bound to {bound if bound else group_ids}")
        return 0

    try:
        groups = client.get_product_groups()
    except Exception as exc:
        print(f"  ✗ productgroups.get failed: {str(exc)[:120]}")
        return 1
    print(f"  {len(groups)} group(s)")
    for group in groups:
        print(f"    {group.get('group_id', '?'):<8} {group.get('group_name', '')}")
        for child in group.get("child_group_list") or []:
            print(f"      {child.get('group_id', '?'):<6} {child.get('group_name', '')}")
    return 0


def cmd_listing_qualifications(args) -> int:
    """Qualifications the category demands (docId 1017).

    Key/type of each required document — the same data the doc sends
    back inside product info as item_qualifications (switch the
    endpoint with --item → docId 1747).
    """
    category_id = int(getattr(args, "category_id", 0) or 0)
    if not category_id:
        print("Usage: python -m mape listing-qualifications "
              "--category-id 201007448 [--product-id ID]")
        return 1
    product_id = (getattr(args, "product_id", "") or "").strip()
    local = (getattr(args, "local", "") or "").strip()
    item = bool(getattr(args, "item", False))

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1
    call = (
        client.list_item_qualifications if item
        else client.list_category_qualifications
    )
    try:
        answer = call(category_id, product_id=product_id, local=local)
    except ValueError as exc:
        print(f"  ✗ {exc}")
        return 1
    except Exception as exc:
        print(f"  ✗ qualifications list failed: {str(exc)[:120]}")
        return 1
    support = answer.get("support")
    endpoint = "itemQualification" if item else "qualifications"
    print(f"  category {category_id} [{endpoint}]: support={support}")
    modules = answer.get("qualification_module_list") or []
    if isinstance(modules, dict):
        modules = [modules]
    for module in modules:
        if not isinstance(module, dict):
            continue
        flag = "required" if module.get("required") else "optional"
        print(f"    [{flag}] {module.get('key', '?')} ({module.get('type', '?')})"
              f" {module.get('label', '')}")
        if module.get("tips"):
            print(f"        {module['tips']}")
    if not modules:
        print("    (no qualification modules)")
    return 0




def flow_orders_find(engine, external_id: str):
    """One honest read of the order row — shared by the poll's glues."""
    from ...persistence.repositories import SqliteOrderRepository

    return SqliteOrderRepository(engine).find_by_external_id(external_id)


def _reconcile_real_amount(
    engine, external_id: str, ae_order_id: str, amount_raw,
) -> None:
    """True-up the books with the REAL order.get amount (once).

    Two idempotency walls, both in the LEDGER (the truth the books
    themselves keep): an existing "acquisition adjustment" entry means
    the amount is already trued-up; an existing "dropship fulfillment"
    entry means the catalog-COGS assumption is already undone.
    """
    import json as _json

    from ...core.accounting import (
        posting_acquisition_adjustment, posting_fulfillment_reversal,
    )
    from ...core.contracts import StoredPosting
    from ...core.costs import AcquisitionCost
    from ...core.money import parse_money_cents, to_cents
    from ...persistence.repositories import (
        SqliteOrderRepository, SqlitePostingRepository,
        SqliteProductRepository,
    )

    orders = SqliteOrderRepository(engine)
    postings = SqlitePostingRepository(engine)
    products = SqliteProductRepository(engine)
    order = orders.find_by_external_id(external_id)
    if order is None or order.supplier_order_id != ae_order_id:
        return  # not ours / not this placement — never touch books blind

    existing = {p.description for p in postings.list_all()}

    # 1) the REAL amount (USD, the doc's pay_currency law)
    if isinstance(amount_raw, dict):
        value = str(amount_raw.get("amount") or "")
        currency = str(amount_raw.get("currency_code") or "").upper()
    else:
        value, currency = "", ""
    usd_cents = parse_money_cents(value) if value and currency == "USD" else 0
    if usd_cents:
        from ...market.fx import FxService

        rate = FxService().rate("USD", order.destination_currency or "BRL")
        composed = AcquisitionCost(
            product_supplier_cents=usd_cents,
            supplier_currency="USD",
            freight_cents=order.freight_cents,
            transfer_fee_cents=order.transfer_fee_cents,
            import_charges_cents=order.import_charges_cents,
            fx_rate=rate.rate,
            market_currency=order.destination_currency or "BRL",
        )
        new_product = composed.product_in_market_cents()
        delta = new_product - order.supplier_cost_cents
        adj_desc = f"acquisition adjustment {external_id}"
        if abs(delta) >= 1 and adj_desc not in existing:
            posting = posting_acquisition_adjustment(external_id, delta)
            postings.save(StoredPosting(
                description=posting.description,
                lines_json=_json.dumps([
                    {"account": l.account.value, "amount": l.amount_cents,
                     "debit": l.is_debit} for l in posting.lines
                ]),
            ))
            orders.update_fulfillment(
                external_id,
                supplier_cost_cents=new_product,
                landed_cost_cents=composed.landed_cents(),
                fx_rate=str(rate.rate),
            )
            print(f"  reconciled: US$ {value} × {rate.rate} → "
                  f"delta R$ {delta/100:.2f} lançado")

    # 2) the catalog-COGS assumption dies when the sale dropships
    rev_desc = f"dropship fulfillment {external_id}"
    if rev_desc not in existing:
        product = products.find_by_sku(order.sku)
        if product is not None and product.unit_cost_cents > 0:
            posting = posting_fulfillment_reversal(
                external_id, product.unit_cost_cents * order.quantity,
            )
            postings.save(StoredPosting(
                description=posting.description,
                lines_json=_json.dumps([
                    {"account": l.account.value, "amount": l.amount_cents,
                     "debit": l.is_debit} for l in posting.lines
                ]),
            ))
            print("  COGS catálogo revertido (venda dropship sem estoque)")


def cmd_dropship_status(args) -> int:
    """Poll the DS order truth (doc flow: ~10s after ds.order.create).

    Two calls, per the dropshipper order docs:
      aliexpress.trade.ds.order.get    → order_status / logistics_status /
                                         amounts / logistics_info_list
      aliexpress.ds.order.tracking.get → the tracking nodes (events)

    --wait N: AE needs a few seconds to index a brand-new order —
    poll every 5s until N seconds pass (the doc says ~10s).
    """
    import time as _time

    ae_order_id = getattr(args, "ae_order_id", "") or ""
    if not ae_order_id:
        print("Usage: python -m mape dropship-status --ae-order-id 500123456789")
        return 1

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    wait = int(getattr(args, "wait", 0) or 0)
    deadline = _time.monotonic() + max(wait, 0)
    raw: dict = {}
    while True:
        try:
            raw = client.get_order(ae_order_id)
        except Exception as exc:
            print(f"  ! trade.ds.order.get failed: {exc}")
            return 1
        result = raw.get("result") if isinstance(raw.get("result"), dict) else {}
        if result.get("order_status") or _time.monotonic() >= deadline:
            break
        _time.sleep(5)

    if not result:
        print(f"  ? order {ae_order_id}: no result (not indexed yet?)")
        return 1

    amount_raw = result.get("order_amount") or {}
    amount = amount_raw
    if isinstance(amount, dict):
        amount = f"{amount.get('amount', '?')} {amount.get('currency_code', '')}"
    store = result.get("store_info") or {}

    print(f"\n=== AE ORDER {ae_order_id} ===")
    print(f"  created:    {result.get('gmt_create', '?')}")
    print(f"  status:     {result.get('order_status', '?')}")
    print(f"  logistics:  {result.get('logistics_status', '?')}")
    print(f"  amount:     {amount or '?'}")
    if store:
        print(f"  store:      {store.get('store_name', '?')}")
    for leg in result.get("logistics_info_list") or []:
        print(f"  tracking:   {leg.get('logistics_no', '?')} "
              f"({leg.get('logistics_service', '?')})")

    # The tracking events (doc: ds.order.tracking.get)
    try:
        tracking = client.get_order_tracking(ae_order_id)
    except Exception as exc:
        print(f"  ! tracking unavailable yet: {exc}")
        return 0

    # PERSIST: when --external-id names OUR order, the mail's truth
    # lands on the row (OrderFlow.sync_tracking — the same anchor the
    # flow uses; a poll never loses itself again).
    external_id = getattr(args, "external_id", "") or ""
    if external_id:
        from ...persistence import create_engine_from_config
        from ...runtime.order_flow import OrderFlow

        engine = create_engine_from_config()
        from ...persistence.repositories import SqliteOrderRepository

        flow = OrderFlow(
            SqliteOrderRepository(engine, tenant_id="default"),
            afterpay=None,
            tracking_get=lambda ae: tracking,
        )
        verdict = flow.sync_tracking(external_id)
        if verdict is not None:
            print(f"  persisted:  {verdict.detail}")

        # THE ML GLUE: when the sale came from ML (ME2), the tracking
        # climbs back to the buyer's order — the sale's cycle closes
        # (dropship placed it; ML's tracking tells the buyer).
        try:
            order_row = flow_orders_find(engine, external_id)
            if (order_row is not None
                    and (order_row.channel or "") == "mercadolivre"
                    and order_row.tracking_number):
                from .ml_sales import _ml_client, push_ml_tracking

                ml_client, _ = _ml_client()
                msg = push_ml_tracking(
                    ml_client, external_id,
                    order_row.tracking_number,
                    order_row.tracking_carrier or "",
                )
                print(f"  ML: {msg}")
        except Exception as exc:  # noqa: BLE001 — nunca mata o poll
            print(f"  ! ML tracking: {str(exc)[:90]}")

        # THE BOOKS TRUE-UP: order.get's amount is the REAL charge —
        # the placement-time composition was the best live estimate.
        # Reconcile once (the ledger's own descriptions are the wall:
        # an "acquisition adjustment" entry = already trued-up), and
        # cancel the catalog COGS assumption (the dropship sale never
        # had stock — the real acquisition is the only honest COGS).
        try:
            _reconcile_real_amount(engine, external_id, ae_order_id,
                                   amount_raw)
        except Exception as exc:  # books' problem ≠ the poll's
            print(f"  ! reconciliação: {exc}")

        engine.dispose()

    tresult = tracking.get("result") if isinstance(tracking.get("result"), dict) else {}
    lines = ((tresult.get("data") or {}).get("tracking_detail_line_list")) or []
    if not lines:
        print("  events:     (none yet)")
        return 0
    print("  events:")
    for line in lines:
        print(f"    {line.get('carrier_name') or line.get('cp_name', '?')} "
              f"· mail {line.get('mail_no', '?')}")
        for node in (line.get("detail_node_list") or [])[:5]:
            stamp = node.get("time_stamp", "")
            try:
                stamp = _time.strftime(
                    "%Y-%m-%d %H:%M", _time.localtime(int(stamp) / 1000)
                )
            except (TypeError, ValueError, OSError):
                pass
            print(f"      {stamp}  {node.get('tracking_name', '')} "
                  f"— {node.get('tracking_detail_desc', '')}")
    return 0


def cmd_dropship_pay(args) -> int:
    """Pay a CREATED DS order — the money step, separate from creation.

    Doc flow: ds.order.create with try_to_pay=false leaves the order
    awaiting payment; aliexpress.ds.order.afterpay settles it. This
    command is the reachable seam for that step.

    IDEMPOTENT (the same doctrine as creation): the row is read FIRST
    — a PAID order answers "already paid" and the platform call never
    repeats; a failed pay marks PAYMENT_FAILED and a retry re-attempts
    the PAY only, never the creation (supplier_order_id is untouched).
    """
    external_id = getattr(args, "external_id", "") or ""
    if not external_id:
        print("Usage: python -m mape dropship-pay --external-id ORDER-123")
        return 1

    from ...persistence import create_engine_from_config
    from ...persistence.repositories import SqliteOrderRepository
    from ..order_flow import OrderFlow

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    engine = create_engine_from_config()
    try:
        flow = OrderFlow(
            SqliteOrderRepository(engine, tenant_id="default"),
            afterpay=client.order_afterpay,
            # Scenario C: re-pay only after the PLATFORM confirms it
            # is still unpaid (order_status < 6).
            order_get=client.get_order,
        )
        verdict = flow.pay(external_id)
    finally:
        engine.dispose()

    if verdict is None:
        print(f"  ✗ order {external_id} not found "
              f"(or no repository configured)")
        return 1
    icon = "✓" if verdict.ok else "•"
    print(f"  {icon} {external_id}: {verdict.state} — {verdict.detail}")
    return 0 if verdict.ok else 1


def cmd_ae_order_cancel(args) -> int:
    """Cancel a placed AE order: books unwind ALWAYS, the platform
    side with --system-profile (the REAL profile — Chrome CLOSED).

    The cancel landscape (measured live, 2026-10-10):
    - NO accessible cancel API exists for DS buyer orders (the corpus
      cancels are seller-side + NO_ACCESS)
    - a COPIED profile cannot cancel: the session is DEVICE-BOUND
      (anti-hijack) — sensitive pages force re-login on a new device
    - the REAL profile IS the valid device: --system-profile opens
      the user's own Chrome at the order page and clicks Cancel

    Order of truth: CONFIRM the platform cancel first (poll the
    order status), THEN unwind the books — the ledger follows
    reality, never the wish.
    """
    import json as _json
    import time as _time

    external_id = str(getattr(args, "order_id", "") or "").strip()
    if not external_id:
        print("Usage: python -m mape ae-order-cancel --order-id "
              "PDV-... [--system-profile]")
        return 1

    from ...persistence import create_engine_from_config, run_migrations
    from ...persistence.repositories import (
        SqliteOrderRepository, SqlitePostingRepository,
    )

    engine = create_engine_from_config(
        db_path=project_root() / "data" / "mape.db")
    run_migrations(engine)
    orders = SqliteOrderRepository(engine)
    postings = SqlitePostingRepository(engine)
    order = orders.find_by_external_id(external_id)
    if order is None:
        print(f"! ordem {external_id} não existe")
        return 1
    if not order.supplier_order_id:
        print(f"! ordem {external_id} não tem pedido AliExpress")
        return 1

    client = aliexpress_client(require_tokens=False)

    def platform_status() -> str:
        result = client.get_order(order.supplier_order_id).get("result") or {}
        return str(result.get("order_status") or "")

    # 1) the platform side — only with the REAL profile (device truth)
    status = platform_status()
    if "CANCEL" not in status.upper() and getattr(args, "system_profile", False):
        from ...runtime.commands.auth_browser import _system_chrome_dir
        from playwright.sync_api import sync_playwright

        url = ("https://www.aliexpress.com/p/order/index.html")
        with sync_playwright() as p:
            ctx = p.chromium.launch_persistent_context(
                str(_system_chrome_dir()), channel="chrome",
                headless=False,
                # 2.2GB of real profile + session restore: the default
                # 180s pipe handshake loses the race on cold start
                timeout=600_000,
                args=["--no-first-run", "--no-default-browser-check"])
            pg = ctx.pages[0] if ctx.pages else ctx.new_page()
            pg.goto(url, wait_until="domcontentloaded", timeout=60000)
            pg.wait_for_timeout(8000)
            print("Janela aberta na sua lista de pedidos.")
            print("Se o botão não for clicado sozinho, clique CANCELAR "
                  "no pedido", order.supplier_order_id)
            deadline = _time.time() + 300
            while "CANCEL" not in platform_status() and _time.time() < deadline:
                try:
                    pg.evaluate("""() => {
                        // cancelar (qualquer variante curta: "Cancel",
                        // "Cancel Order", "Cancelar", "Cancelar pedido")
                        // + o modal de confirmação (confirm/ok/enviar/sim)
                        const needles =
                            /^(cancel.{0,14}|confirm(ar)?|ok|submit|enviar|sim)$/i;
                        for (const el of document.querySelectorAll(
                                'button, a, div[role=button], span')) {
                            const t = (el.innerText || '').trim();
                            if (el.offsetWidth && t.length <= 25
                                    && needles.test(t)) {
                                el.click(); return true;
                            }
                        }
                        return false;
                    }""")
                except Exception:
                    pass
                _time.sleep(3)
            ctx.close()

    status = platform_status()
    closed = ("CANCEL" in status.upper()
              # an unpaid DS order that times out answers FINISH with
              # end_reason PAYMENT_TIMEOUT_BUYER — measured live
              # (2026-10-11): closed is closed
              or status == "FINISH")
    if not closed:
        print(f"! pedido {order.supplier_order_id} ainda {status!r} na "
              "plataforma — livros NÃO desfeitos (a realidade manda).")
        print("  sem --system-profile, o cancelamento é 1 clique no "
              "app AliExpress; ou rode com --system-profile e Chrome "
              "fechado.")
        return 1

    # 2) the books follow the confirmed reality (idempotent by
    #    ledger descriptions)
    from ...core.accounting import (
        posting_purchase_cancellation, posting_sale_refund,
    )
    from ...core.contracts import StoredPosting

    existing = {pp.description for pp in postings.list_all()}
    lines = lambda posting: _json.dumps([
        {"account": l.account.value, "amount": l.amount_cents,
         "debit": l.is_debit} for l in posting.lines
    ])

    pc = posting_purchase_cancellation(
        order.supplier_order_id, order.supplier_cost_cents or 0,
    )
    if pc.description not in existing and (order.supplier_cost_cents or 0):
        postings.save(StoredPosting(
            description=pc.description, lines_json=lines(pc)))
        print(f"  + {pc.description} (COGS {order.supplier_cost_cents} revertido)")

    sr = posting_sale_refund(external_id, order.unit_price_cents * order.quantity)
    if sr.description not in existing and order.unit_price_cents:
        postings.save(StoredPosting(
            description=sr.description, lines_json=lines(sr)))
        print(f"  + {sr.description} (reembolso "
              f"{order.unit_price_cents * order.quantity}¢)")

    orders.update_fulfillment(
        external_id, fulfillment_state="cancelled", payment_state="")
    print(f"✓ {external_id}: cancelado na plataforma ({status}), "
          "livros desfeitos, ordem marcada cancelled")
    return 0
