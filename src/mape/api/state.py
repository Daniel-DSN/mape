"""The API application state — everything built once, per process.

One AppState serves ALL tenants: the isolation happens in the
tenant-scoped repositories (repos_for) and in the session cookie.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from sqlalchemy.engine import Engine

from ..cache.product_cache import HotProductCache, SingleFlight
from ..core.stock import StockManager, StockPolicy
from ..persistence import (
    SqliteOrderRepository, SqlitePdvSessionRepository,
    SqlitePostingRepository, SqliteProductRepository,
    PushStore, UserApiStore,
    create_engine_from_config, run_migrations,
)
from ..runtime.pdv import PdvCart, PaymentFees
from ..security.audit import AuditLog
from ..security.auth import SessionManager, UserManager
from ..security.google_auth import GoogleTokenVerifier
from ..supplier.local_stock import LocalStockLedger, LocalStockSupplier
from ..supplier.router import SupplierRouter

COOKIE_NAME = "mape_session"
"""The session cookie — HttpOnly, Secure, SameSite=Lax."""

DEFAULT_TENANT = "default"
"""Local/single-tenant mode. SaaS mode: tenant from the license."""


@dataclass
class TenantRepos:
    """The tenant-scoped repositories — one bundle per request."""

    tenant_id: str
    products: SqliteProductRepository
    orders: SqliteOrderRepository
    postings: SqlitePostingRepository
    pdv_sessions: SqlitePdvSessionRepository


class AppState:
    """Everything the API needs, wired once at startup."""

    def __init__(
        self,
        data_dir: Path,
        verifier: GoogleTokenVerifier | None = None,
        cookie_secure: bool = False,
        ae_webhook=None,
    ) -> None:
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)

        # The AE Message Push verifier (AliexpressWebhookVerifier or
        # None when MAPE_AE_APP_KEY/SECRET is not configured → the
        # endpoint answers 503 rather than trusting unsigned pushes)
        self.ae_webhook = ae_webhook

        # Database + identity
        self.engine: Engine = create_engine_from_config(
            db_path=self.data_dir / "mape.db"
        )
        run_migrations(self.engine)
        self.users = UserManager(self.engine)
        self.sessions = SessionManager(self.engine)
        self.user_apis = UserApiStore(self.engine, self.data_dir)
        # The AE Message Push outbox — idempotency anchor for pushes
        self.push = PushStore(self.engine)
        self.verifier = verifier
        self.cookie_secure = cookie_secure

        # The books of who did what
        self.audit = AuditLog(self.data_dir / "audit.jsonl")

        # Suppliers: CSV catalog + local stock overlay (per-tenant in SaaS)
        self.stock_ledger = LocalStockLedger(self.data_dir / "local_stock.json")
        self.supplier_csv = self.data_dir / "supplier.csv"
        self.has_supplier = self.supplier_csv.exists()
        self._router: SupplierRouter | None = None
        self._router_mtime: float | None = None

        # Live FX (AwesomeAPI → ECB, 1h cache) — the arbitrage and
        # multi-market flows convert with REAL rates, never constants.
        from ..market.fx import FxService

        self.fx = FxService()

        # PDV: server-side carts, one per session token
        self.carts: dict[str, PdvCart] = {}

        # 100k-scale shielding: hot cache for the busiest reads +
        # singleflight so N cold-key fetches become ONE DB query.
        self.hot = HotProductCache(capacity=10_000, ttl_seconds=5.0)
        self.flight = SingleFlight()
        # Telemetry imprint: when the suffix "cache" makes hits climb
        self._cs_cache_paths = ("v1.products.list_all", "v1.reports.dre")
    
        self.fees = PaymentFees()
        self.receipts_dir = self.data_dir / "receipts"

    @property
    def supplier_router(self) -> SupplierRouter | None:
        """The catalog router — AUTO-REFRESHED when the CSV changes.

        The operator may drop a new supplier.csv at any moment; every
        request must see the costs of TODAY (the recheck doctrine),
        never a cached catalog from process start.
        """
        if not self.supplier_csv.exists():
            return None
        mtime = self.supplier_csv.stat().st_mtime
        if self._router is None or mtime != self._router_mtime:
            from ..supplier.multi_csv import build_router

            router = build_router(self.data_dir)
            # The local catalog answers with the drawer's truth
            local = router._catalogs.get("csv")  # noqa: SLF001
            if local is not None:
                router._catalogs["csv"] = LocalStockSupplier(  # noqa: SLF001
                    local, self.stock_ledger
                )
            self._router = router
            self._router_mtime = mtime
        self.has_supplier = True
        return self._router

    # ------------------------------------------------------------------
    # Tenant-scoped bundles
    # ------------------------------------------------------------------

    def repos_for(self, tenant_id: str) -> TenantRepos:
        """The repositories bound to one tenant — the isolation wall."""
        return TenantRepos(
            tenant_id=tenant_id,
            products=SqliteProductRepository(self.engine, tenant_id=tenant_id),
            orders=SqliteOrderRepository(self.engine, tenant_id=tenant_id),
            postings=SqlitePostingRepository(self.engine, tenant_id=tenant_id),
            pdv_sessions=SqlitePdvSessionRepository(
                self.engine, tenant_id=tenant_id
            ),
        )

    def cart_for(self, token_hash: str, tenant_id: str) -> PdvCart:
        """The operator's server-side cart, created on first use."""
        cart = self.carts.get(token_hash)
        if cart is None or not cart.items:
            repos = self.repos_for(tenant_id)
            router = self.supplier_router
            if router is None:
                # Serverless: /tmp starts empty every cold start — the
                # CSV catalog never rides the deployment. The staged
                # PRODUCTS carry the honest costs in the database: the
                # counter sells what the catalog staged, tenant-walled.
                from ..supplier.db_product_supplier import DbProductSupplier
                from ..supplier.router import SupplierRouter

                router = SupplierRouter({
                    "db": DbProductSupplier(repos.products),
                })
            cart = PdvCart(
                router,
                order_store=repos.orders,
                posting_store=repos.postings,
                product_store=repos.products,
                fees=self.fees,
            )
            self.carts[token_hash] = cart
        return cart

    def drop_cart(self, token_hash: str) -> None:
        self.carts.pop(token_hash, None)

    def record_sale_movements(self, tenant_id: str, result) -> None:
        """The drawer bookkeeping — tenant-scoped."""
        from ..runtime.pdv import PaymentMethod

        repos = self.repos_for(tenant_id)
        deposited = result.net_revenue_cents - result.payment_fee_cents
        if result.method == PaymentMethod.DINHEIRO:
            kind, amount = "sale_cash", result.net_revenue_cents
        elif result.method == PaymentMethod.PIX:
            kind, amount = "sale_pix", deposited
        else:
            kind, amount = "sale_card", deposited
        try:
            repos.pdv_sessions.add_movement(
                kind=kind, cents=amount,
                sale_id=result.sale_id, method=result.method.value,
                note=result.items[0][0] if result.items else "",
            )
        except ValueError:
            pass  # no open session — the sale is still valid, drawer optional

    def save_receipt(self, result) -> Path:
        self.receipts_dir.mkdir(parents=True, exist_ok=True)
        path = self.receipts_dir / f"{result.sale_id}.txt"
        path.write_text(result.receipt_text, encoding="utf-8")
        return path

    def stock_alerts(self) -> list:
        """Local stock levels + rupture alerts (the counter's view)."""
        levels = self.stock_ledger.list_all()
        if not levels:
            return []
        policies = {
            sku: StockPolicy(sku=sku, minimum=3, reorder_point=5)
            for sku in levels
        }
        return StockManager.batch_check(levels, policies)
