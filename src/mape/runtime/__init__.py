"""Runtime — the CLI dispatcher. The commands live in commands/.

Every command is a call matching ("name" → handler). The parser lives
here; the handlers themselves live in domain modules (auth, sourcing,
sales, admin).
"""

from __future__ import annotations

import argparse
from .commands import admin as _admin
from .commands import probe as _probe
from .commands import promo as _promo
from .commands import quality as _quality
from .commands import order_risk as _order_risk
from .commands import auth as _auth
from .commands import sales as _sales
from .commands import sourcing as _sourcing
from .commands import ml_sales as _ml_sales


def main(argv: list[str] | None = None) -> int:
    """The parser + dispatcher. Everything else lives in commands/."""
    parser = argparse.ArgumentParser(
        prog="mape",
        description="Mape — one formula, honest margins, checkpointed lifecycle",
    )
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("auth", help="Authorize with Mercado Livre")
    sub.add_parser("orders", help="Fetch orders, run checkpoints")
    sub.add_parser("status", help="Connection status")
    sub.add_parser("run", help="End-to-end: trend → source → price → order")

    pdv_parser = sub.add_parser(
        "pdv", help="Counter sale (PDV) — interactive or one-shot"
    )
    pdv_parser.add_argument("--sku", default=None,
                            help="SKU being sold (omit for interactive mode)")
    pdv_parser.add_argument("--price-cents", type=int, default=None,
                            help="Unit price in cents (default: suggested)")
    pdv_parser.add_argument("--qty", type=int, default=1, help="Quantity")
    pdv_parser.add_argument("--discount-percent", type=float, default=None,
                            help="Cart-level discount percentage (0-100)")
    pdv_parser.add_argument("--pay", default=None,
                            help="Payment method: dinheiro|pix|debito|credito|credito-parcelado")
    pdv_parser.add_argument("--installments", type=int, default=None,
                            help="Installments for credito-parcelado")
    pdv_parser.add_argument("--received-cents", type=int, default=None,
                            help="Cash received (cents) — computes the troco")
    source_parser = sub.add_parser("source-aliexpress", help="Search AliExpress for trending products")
    source_parser.add_argument("--keyword", default=None, help="Product keyword to search")
    source_parser.add_argument("--max-price", type=int, default=None, help="Max AliExpress cost (cents)")
    source_parser.add_argument("--app-key", default=None, help="AliExpress app key")
    source_parser.add_argument("--app-secret", default=None, help="AliExpress app secret")
    source_parser.add_argument("--auth-code", default=None, help="AliExpress auth code (first time)")

    dropship_parser = sub.add_parser("dropship", help="Fulfill: ML order → AliExpress dropship")
    dropship_parser.add_argument("--order-id", default=None, help="The ML order ID to fulfill")
    dropship_parser.add_argument("--customer-name", default=None)
    dropship_parser.add_argument("--customer-phone", default=None)
    dropship_parser.add_argument("--address", default=None)
    dropship_parser.add_argument("--city", default=None)
    dropship_parser.add_argument("--zip", default=None)
    dropship_parser.add_argument("--province", default=None,
                                 help="Full province/state name (AE requires it)")
    dropship_parser.add_argument("--country", default="BR",
                                 help="Destination country code (AE requires it)")
    dropship_parser.add_argument("--cpf", default=None,
                                 help="Buyer CPF (required for BR deliveries)")
    dropship_parser.add_argument("--birthday", default=None,
                                 help="Recipient birthday ddMMyyyy (doc: "
                                      "MANDATORY for BR destinations)")
    dropship_parser.add_argument("--try-to-pay", action="store_true",
                                 help="ds_extend_request.try_to_pay=true "
                                      "(requires a DS-authorized account)")
    dropship_parser.add_argument("--real", action="store_true",
                                 help="Place a REAL AliExpress DS order")

    status_parser = sub.add_parser(
        "dropship-status",
        help="Poll the AE DS order (status + tracking) after ordering",
    )
    status_parser.add_argument("--ae-order-id", default=None,
                               help="The AE order id (from ds.order.create)")
    status_parser.add_argument("--external-id", default=None,
                               help="OUR order id — persists the tracking "
                                    "on the row (the resume truth)")
    status_parser.add_argument("--wait", type=int, default=0,
                               help="Seconds to wait for AE to index the "
                                    "new order (polls every 5s; doc ~10s)")
    cancel_ae = sub.add_parser(
        "ae-order-cancel",
        help="Cancel a placed AE order: books unwind + (com "
        "--system-profile e Chrome fechado) o clique de cancelar",
    )
    cancel_ae.add_argument("--order-id", default=None,
                            help="NOSSA ordem (external_order_id)")
    cancel_ae.add_argument("--system-profile", action="store_true",
                            dest="system_profile",
                            help="Abre o Chrome REAL no pedido e clica "
                            "cancelar (Chrome precisa estar FECHADO)")
    publish_ml = sub.add_parser(
        "publish-ml", help="Publica um produto do catálogo no ML (preço "
        "resolvido pela fórmula, ME2, dropship)",
    )
    publish_ml.add_argument("--sku", default=None, help="SKU AE-<produto>")
    publish_ml.add_argument("--dry-run", action="store_true",
                            help="Monta o payload e NÃO publica")
    scan_ml = sub.add_parser(
        "scan-ml", help="Varre os pools de tendência AE → shortlist "
        "publicável (nacionais primeiro, baixa devolução)",
    )
    scan_ml.add_argument("--limit", type=int, default=40,
                         help="Máximo de candidatos (default 40)")
    scan_ml.add_argument("--per-pool", type=int, default=5,
                          help="Amostra por pool (default 5)")

    pay_parser = sub.add_parser(
        "dropship-pay",
        help="Pay a CREATED AE DS order (ds.order.afterpay) — the money "
             "step, idempotent (a paid order is never paid twice)",
    )
    pay_parser.add_argument("--external-id", required=True,
                            help="OUR order id (its row carries the AE "
                                 "order id persisted at creation)")

    schedule_parser = sub.add_parser(
        "schedule", help="Periodic recheck: verify every active product"
    )
    schedule_parser.add_argument(
        "--interval", type=int, default=600,
        help="Seconds between recheck cycles (default: 600)"
    )
    schedule_parser.add_argument(
        "--cycles", type=int, default=None,
        help="Stop after N cycles (default: run forever)"
    )

    sub.add_parser("report", help="Print the books: DRE and trial balance")

    benchmark_parser = sub.add_parser(
        "benchmark", help="Opportunity vs competition — price the market"
    )
    benchmark_parser.add_argument("--keyword", default=None, help="Niche to benchmark")
    benchmark_parser.add_argument("--all", action="store_true",
                                  help="Benchmark every catalog keyword")
    benchmark_parser.add_argument("--market-price", default=None,
                                  help="What the competitor charges: 55,00 ou 5500")

    opportunities_parser = sub.add_parser(
        "opportunities", help="Rank sourcing opportunities: trends × suppliers"
    )
    opportunities_parser.add_argument("--limit", type=int, default=10,
                                      help="Max opportunities to show")
    opportunities_parser.add_argument("--month", type=int, default=None,
                                      help="Seasonal month (default: current)")

    return_parser = sub.add_parser(
        "return", help="Process a return: record the damage (CDC)"
    )
    return_parser.add_argument("--order-id", default=None, help="The order being returned")
    return_parser.add_argument("--return-shipping-cents", type=int, default=0,
                                help="Cost of the return label in cents")
    return_parser.add_argument("--damaged", action="store_true",
                               help="Goods are NOT resellable (write-off)")
    return_parser.add_argument("--no-commission-refund", action="store_true",
                               help="The channel keeps the commission")

    sub.add_parser(
        "control", help="Control panel: the whole business at a glance"
    )

    panel_parser = sub.add_parser(
        "panel", help="Run the web panel API (FastAPI + uvicorn)"
    )
    panel_parser.add_argument("--host", default="127.0.0.1",
                              help="Bind address (default: localhost only)")
    panel_parser.add_argument("--port", type=int, default=8000)
    panel_parser.add_argument("--ssl-keyfile", default=None,
                              help="TLS private key — encryption in transit")
    panel_parser.add_argument("--ssl-certfile", default=None,
                              help="TLS certificate")
    panel_parser.add_argument("--cookie-secure", action="store_true",
                              help="Set the Secure flag on cookies (behind TLS)")

    sub.add_parser(
        "refresh-aliexpress",
        help="Renew the AliExpress access token now (reload on demand)",
    )
    push_drain = sub.add_parser(
        "push-drain",
        help="Reconcile pending AliExpress Message Push rows (outbox)",
    )
    push_drain.add_argument("--stats", action="store_true",
                            help="Outbox health only, nothing processed")
    push_drain.add_argument("--limit", type=int, default=50,
                            help="Max rows per drain (default 50)")
    auth_ae = sub.add_parser(
        "auth-aliexpress", help="Authorize with AliExpress (dropship supplier)"
    )
    auth_ae.add_argument(
        "--code", default="",
        help="OAuth code from the redirect URL (makes the step "
             "non-interactive — use it when the callback is the "
             "deployed panel rather than this terminal)",
    )
    auth_ae.add_argument(
        "--browser", action="store_true",
        help="Open Chrome with the saved AliExpress session and "
             "complete the OAuth consent click-through",
    )
    auth_ae.add_argument(
        "--setup", action="store_true",
        help="First run: open the profile so you can log in to "
             "AliExpress (Google or email) before authorizing",
    )
    auth_ae.add_argument(
        "--system-profile", action="store_true", dest="system_profile",
        help="Reuse the user's real Chrome profile (Google login "
             "injected) — Chrome must be closed first",
    )

    risk_parser = sub.add_parser(
        "order-risk",
        help="Confere o livro do vendedor (pagamento, disputa, retenção) "
             "e grava na linha do pedido",
    )
    risk_parser.add_argument("--external-id", required=True,
                             help="Nosso id de pedido")

    cancel_parser = sub.add_parser(
        "order-cancel",
        help="Aceitar ou recusar cancelamento do comprador (dry-run "
             "sem --apply)",
    )
    cancel_parser.add_argument("--order-id", required=True,
                               help="Order id da AliExpress")
    cancel_parser.add_argument("--action", required=True,
                               choices=["accept", "refuse"])
    cancel_parser.add_argument("--buyer", default="",
                               help="buyer_login_id (opcional)")
    cancel_parser.add_argument("--memo", default="",
                               help="Motivo da recusa (obrigatório em "
                                    "refuse — é o que o comprador vê)")
    cancel_parser.add_argument("--apply", action="store_true",
                               help="Executa de verdade")

    quality_parser = sub.add_parser(
        "quality",
        help="Fila de qualidade: o que a plataforma aponta nos SEUS "
             "listings + o que o portão de publicação decidiria",
    )
    quality_parser.add_argument("--status", type=int, default=0,
                                help="0 pendente (padrão), 1 em verificação")
    quality_parser.add_argument("--limit", type=int, default=20,
                                help="Produtos por página (padrão 20)")
    quality_parser.add_argument("--types", action="store_true",
                                help="Lista os tipos de problema que a "
                                     "plataforma verifica")

    promo_parser = sub.add_parser(
        "promo",
        help="Precifica uma promoção (gate de margem) e, com --apply, "
             "cria na plataforma. Sem --apply é dry-run.",
    )
    promo_parser.add_argument("--product-id", required=True,
                              help="POP product_id")
    promo_parser.add_argument("--list-price", required=True,
                              help="Preço de lista (ex.: 19.99)")
    promo_parser.add_argument("--supplier-cost", required=True,
                              help="Custo do produto (ex.: 7.50)")
    promo_parser.add_argument("--freight", default="0",
                              help="Frete real cotado (ex.: 3.00 = R$ 3,00). "
                                   "Sem ele a margem ignora o frete.")
    promo_parser.add_argument("--discount", default=None,
                              help="discount = o que o comprador PAGA "
                                   "(90 = 10%% off). Opcional: sem ele "
                                   "usa o máximo seguro.")
    promo_parser.add_argument("--days", type=int, default=3,
                              help="Duração da promoção (padrão 3)")
    promo_parser.add_argument("--name", default="",
                              help="Nome da promoção (padrão gerado)")
    promo_parser.add_argument("--terminal", default="ALL",
                              help="MOBILE ou ALL (a doc aceita só estes)")
    promo_parser.add_argument("--fans-discount", default=None,
                              help="store_club_discount_rate (desconto de "
                                   "fãs do store club)")
    promo_parser.add_argument("--apply", action="store_true",
                              help="Executa de verdade. Sem isto, só "
                                   "imprime o veredito.")

    probe_parser = sub.add_parser(
        "probe-api",
        help="Sonda quais APIs o app key pode chamar (corpo vazio, "
             "read-only) e grava ACCESS_MATRIX.csv",
    )
    probe_parser.add_argument(
        "--preset", default="",
        help="sanity | b1_preco_margem | b2_promocoes | b3_listing | "
             "b4_operacao | b5_multipais | all (corpus inteiro) "
             "(separados por vírgula)",
    )
    probe_parser.add_argument(
        "--paths", default="",
        help="Paths explícitos separados por vírgula (ignora --preset)",
    )
    probe_parser.add_argument(
        "--out", default="",
        help="CSV de saída (default docs/aliexpress/ACCESS_MATRIX.csv)",
    )
    probe_parser.add_argument(
        "--delay", type=float, default=0.2,
        help="Pausa entre sondas, em segundos (gentileza com a plataforma)",
    )
    probe_parser.add_argument(
        "--permission-only", action="store_true",
        help="Mede PERMISSÃO sem token: a plataforma responde o escopo "
             "antes da sessão, então isto dispensa o OAuth",
    )
    probe_parser.add_argument(
        "--refresh", action="store_true",
        help="Re-sonda tudo (ignora os vereditos já na matriz)",
    )
    probe_parser.add_argument(
        "--verbose", action="store_true", help="Mostra a mensagem de cada API",
    )
    catalog_ae_parser =     arbitrage_parser = sub.add_parser(
        "arbitrage", help="Geographic arbitrage: same product × two countries"
    )
    arbitrage_parser.add_argument("--keyword", default=None,
                                  help="Search keyword (leave empty to use catalog)")
    arbitrage_parser.add_argument("--buy", default="BR", help="Cheap country (BUY)")
    arbitrage_parser.add_argument("--sell", default="US", help="Expensive country (SELL)")
    arbitrage_parser.add_argument("--buy-currency", default="BRL")
    arbitrage_parser.add_argument("--sell-currency", default="USD")
    arbitrage_parser.add_argument("--fx", type=float, default=5.50,
                                  help="FX rate: sell→buy (USD→BRL)")
    arbitrage_parser.add_argument("--shipping", type=int, default=0,
                                  help="Intl shipping in cents")
    arbitrage_parser.add_argument("--limit", type=int, default=10)

    report_pdv_parser = sub.add_parser(
        "report-pdv", help="Daily PDV report with comparison"
    )
    report_pdv_parser.add_argument("--date", default=None, help="YYYY-MM-DD")
    report_pdv_parser.add_argument("--archive", action="store_true",
                                    help="Save to JSON archive")
    report_pdv_parser.add_argument("--export", action="store_true",
                                    help="Export as JSON")
    report_pdv_parser.add_argument("--compare", action="store_true",
                                    help="Compare with yesterday")

    listing_factory_parser = sub.add_parser(
        "listing-factory", help="Automated listing factory: products → global POP listings"
    )
    listing_factory_parser.add_argument("--sku", default=None, help="One product SKU")
    listing_factory_parser.add_argument("--keyword", default=None, help="Search keyword")
    listing_factory_parser.add_argument("--limit", type=int, default=5, help="Max products")
    listing_factory_parser.add_argument(
        "--ai-copy", action="store_true",
        help="Gera título/descrição por idioma com a IA da plataforma "
             "(CHARGEABLE — cada chamada gasta cota). Opt-in; "
             "resultado cacheado por hash das entradas.",
    )
    listing_factory_parser.add_argument(
        "--ai-languages", default="",
        help="Idiomas para a IA (ex.: pt,es). Vazio usa pt,es. "
             "Requer MAPE_AE_CATEGORY_ID: sem categoria a doc recusa.",
    )
    listing_factory_parser.add_argument(
        "--quality-gate", action="store_true",
        help="Consulta a fila de qualidade da plataforma e NÃO publica "
             "produto que ela marcou como pendente",
    )
    listing_factory_parser.add_argument(
        "--publish", action="store_true",
        help="POST each payload via aliexpress.solution.product.post",
    )
    listing_factory_parser.add_argument(
        "--online", action="store_true",
        help="POP Step 6: take the published products online",
    )
    listing_factory_parser.add_argument(
        "--skip-qualifications", action="store_true",
        help="Post even if the category demands qualification docs",
    )

    listing_cat_parser = sub.add_parser(
        "listing-categories",
        help="POP Step 1: categories this seller can post under",
    )
    listing_cat_parser.add_argument(
        "--parent", type=int, default=0,
        help="Parent category id (0 = level-1)",
    )

    listing_attr_parser = sub.add_parser(
        "listing-attributes",
        help="POP Step 2: attributes of a leaf category",
    )
    listing_attr_parser.add_argument(
        "--category", type=int, required=True, help="Leaf category id"
    )
    listing_attr_parser.add_argument(
        "--path", default="", help="Sub-attribute path (comma-separated ids)"
    )

    listing_update_parser = sub.add_parser(
        "listing-update",
        help="POP Steps 7/8: batch price/inventory update of a listing",
    )
    listing_update_parser.add_argument(
        "--product-id", required=True, help="POP product id"
    )
    listing_update_parser.add_argument(
        "--sku-code", default=None, help="Only this SKU (default: all)"
    )
    listing_update_parser.add_argument(
        "--price", type=float, default=None, help="New price for the selected SKU(s)"
    )
    listing_update_parser.add_argument(
        "--inventory", type=int, default=None, help="New stock"
    )

    listing_edit_parser = sub.add_parser(
        "listing-edit",
        help="POP Step 10: edit a product (only the fields you send)",
    )
    listing_edit_parser.add_argument(
        "--product-id", required=True, help="POP product id"
    )
    listing_edit_parser.add_argument(
        "--file", required=True,
        help="JSON file with the fields to change",
    )

    listing_delete_parser = sub.add_parser(
        "listing-delete",
        help="POP Step 10: delete a product FOREVER (no undo)",
    )
    listing_delete_parser.add_argument(
        "--product-id", required=True, help="POP product id"
    )
    listing_delete_parser.add_argument(
        "--yes", action="store_true",
        help="Confirm the irreversible deletion",
    )

    listing_status_parser = sub.add_parser(
        "listing-status",
        help="Read the listing truth (info.get / list.get)",
    )
    listing_status_parser.add_argument(
        "--product-id", default="", help="One product (default: list them)"
    )
    listing_status_parser.add_argument(
        "--status", default="onSelling",
        choices=["onSelling", "offline", "auditing", "editingRequired"],
        help="List mode status (required by the doc)",
    )
    listing_status_parser.add_argument(
        "--page", type=int, default=1, help="List page (default 1)"
    )
    listing_status_parser.add_argument(
        "--limit", type=int, default=20, help="Page size < 100 (default 20)"
    )

    listing_groups_parser = sub.add_parser(
        "listing-groups",
        help="List product groups, or bind a product (--set)",
    )
    listing_groups_parser.add_argument(
        "--product-id", default="", help="Product to bind (needs --set)"
    )
    listing_groups_parser.add_argument(
        "--set", default="", help="Group ids, comma separated (max 3)"
    )

    listing_quals_parser = sub.add_parser(
        "listing-qualifications",
        help="Qualifications required by a category (docId 1017)",
    )
    listing_quals_parser.add_argument(
        "--category-id", type=int, default=0, help="Leaf category id"
    )
    listing_quals_parser.add_argument(
        "--product-id", default="", help="Product id (fuller answer)"
    )
    listing_quals_parser.add_argument(
        "--local", default="", help="Locale tag, e.g. en_US"
    )
    listing_quals_parser.add_argument(
        "--item", action="store_true",
        help="Use itemQualification.list (docId 1747) instead of 1017",
    )

    report_arch_parser = sub.add_parser(
        "report-archive", help="List and view saved PDV reports"
    )
    report_arch_parser.add_argument("--show", default=None,
                                     help="Show a specific report (search by name)")

    db_migrate_parser = sub.add_parser(
        "db-migrate",
        help="SQLite → PostgreSQL (Supabase): copy every row, keep every id",
    )
    db_migrate_parser.add_argument(
        "--source", default=None, help="SQLite file (default: data/mape.db)"
    )
    db_migrate_parser.add_argument(
        "--target", default=None,
        help="Target DSN (default: MAPE_DATABASE_URL from env/.env)",
    )
    db_migrate_parser.add_argument(
        "--force", action="store_true",
        help="Wipe the target tables before copying",
    )
    db_migrate_parser.add_argument(
        "--dry-run", action="store_true",
        help="Show the plan, touch nothing",
    )

    catalog_ae_parser = sub.add_parser(
        "catalog-aliexpress",
        help="Build the catalog from AliExpress searches (champions-first)",
    )
    catalog_ae_parser.add_argument("--keyword", default=None,
                                   help="What to search on AliExpress")
    catalog_ae_parser.add_argument("--limit", type=int, default=20,
                                   help="Products per search (max 50)")
    catalog_ae_parser.add_argument("--replace", action="store_true",
                                    help="Replace the whole catalog instead of merging")
    catalog_ae_parser.add_argument("--sort", default="orders,desc",
                                   help="sortBy: orders,desc | min_price,asc | comments,desc")
    catalog_ae_parser.add_argument("--best-sellers", action="store_true",
                                    help="Alias for --sort orders,desc (campeões de vendas)")

    # handlers: the polite dicuntionary that makes human intent executable
    handlers = {
        "auth": _auth.cmd_auth,
        "orders": _sales.cmd_orders,
        "status": _admin.cmd_status,
        "run": _sourcing.cmd_run,
        "pdv": _sales.cmd_pdv,
        "source-aliexpress": _sourcing.cmd_source_aliexpress,
        "dropship": _sourcing.cmd_dropship,
        "dropship-status": _sourcing.cmd_dropship_status,
        "ae-order-cancel": _sourcing.cmd_ae_order_cancel,
        "publish-ml": _ml_sales.cmd_publish_ml,
        "scan-ml": _ml_sales.cmd_scan_ml,
        "dropship-pay": _sourcing.cmd_dropship_pay,
        "schedule": _admin.cmd_schedule,
        "report": _admin.cmd_report,
        "opportunities": _sourcing.cmd_opportunities,
        "benchmark": _sourcing.cmd_benchmark,
        "arbitrage": _sourcing.cmd_arbitrage,
        "return": _sales.cmd_return,
        "control": _admin.cmd_control,
        "report-pdv": _admin.cmd_report_pdv,
        "report-archive": _admin.cmd_report_archive,
        "db-migrate": _admin.cmd_db_migrate,
        "listing-factory": _sourcing.cmd_listing_factory,
        "listing-categories": _sourcing.cmd_listing_categories,
        "listing-attributes": _sourcing.cmd_listing_attributes,
        "listing-update": _sourcing.cmd_listing_update,
        "listing-edit": _sourcing.cmd_listing_edit,
        "listing-delete": _sourcing.cmd_listing_delete,
        "listing-status": _sourcing.cmd_listing_status,
        "listing-groups": _sourcing.cmd_listing_groups,
        "listing-qualifications": _sourcing.cmd_listing_qualifications,
        "panel": _admin.cmd_panel,
        "auth-aliexpress": _auth.cmd_auth_aliexpress,
        "refresh-aliexpress": _auth.cmd_refresh_aliexpress,
        "push-drain": _admin.cmd_push_drain,
        "catalog-aliexpress": _sourcing.cmd_catalog_aliexpress,
        "probe-api": _probe.cmd_probe_api,
        "promo": _promo.cmd_promo,
        "quality": _quality.cmd_quality,
        "order-risk": _order_risk.cmd_order_risk,
        "order-cancel": _order_risk.cmd_order_cancel,
    }
    args = parser.parse_args(argv)
    if args.command in handlers:
        return handlers[args.command](args)
    parser.print_help()
    return 0
