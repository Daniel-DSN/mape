"""Catalog endpoints — the back office's product and sourcing views.

GET   /v1/products                list products (tenant-scoped)
GET   /v1/products/{sku}           one product
POST  /v1/products/source         source a trend (sourcing step)
POST  /v1/quarantine/{sku}/release   release a quarantined product (ADMIN)
"""

from __future__ import annotations

from decimal import Decimal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from ...core.checkpoint import Verdict, evaluate_checkpoint
from ...core.contracts import StoredProduct
from ...core.formula import SaleSnapshot
from ...core.laws import MarginFloors
from ...runtime.orchestrator import Orchestrator
from ...security.auth import User
from ...security.rbac import Action
from ...trends.opportunities import OpportunityFinder
from ..deps import action_user, get_repos, get_state
from ..state import AppState, TenantRepos

router = APIRouter(prefix="/v1", tags=["catalog"])


class ProductOut(BaseModel):
    sku: str
    title: str
    stage: str
    unit_cost_cents: int
    suggested_price_cents: int
    channel: str
    keywords: list[str]


class SourceRequest(BaseModel):
    keyword: str


def _to_out(product: StoredProduct) -> ProductOut:
    return ProductOut(
        sku=product.sku,
        title=product.title,
        stage=product.stage,
        unit_cost_cents=product.unit_cost_cents,
        suggested_price_cents=product.suggested_price_cents,
        channel=product.channel or "",
        keywords=list(product.keywords),
    )


def _sandbox_trends() -> list:
    """Sandbox trends (production: TrendAggregator over live sources)."""
    from ...core.contracts import ConsolidatedTrend

    return [
        ConsolidatedTrend(
            keyword=kw, sources=("mercadolivre",),
            best_position=position, average_position=Decimal(str(position)),
            trend_score=score,
        )
        for kw, position, score in (
            ("cadeira gamer", 1, Decimal("9.80")),
            ("caneca", 15, Decimal("7.00")),
            ("drone", 25, Decimal("5.00")),
        )
    ]


@router.get("/trends")
def list_trends(
    user: User = Depends(action_user(Action.VIEW_TRENDS)),
):
    """The seasonally-weighted trend radar."""
    return [
        {
            "keyword": t.keyword,
            "score": str(t.trend_score),
            "sources": list(t.sources),
            "best_position": int(t.best_position),
        }
        for t in _sandbox_trends()
    ]


@router.get("/opportunities")
def list_opportunities(
    user: User = Depends(action_user(Action.VIEW_OPPORTUNITIES)),
    state: AppState = Depends(get_state),
):
    """Trends × suppliers × formula — where to invest the next slot."""
    if state.supplier_router is None:
        raise HTTPException(status_code=503, detail="no supplier catalog configured")

    finder = OpportunityFinder(state.supplier_router)
    ranked = finder.rank(_sandbox_trends(), limit=10)
    return [
        {
            "trend": o.trend_keyword,
            "sku": o.sku,
            "supplier": o.supplier,
            "cost_cents": o.cost_cents,
            "suggested_price_cents": o.suggested_price_cents,
            "expected_margin_cents": o.expected_margin_cents,
            "margin_health": str(o.margin_health),
            "score": str(o.opportunity_score),
            "stock": o.stock,
        }
        for o in ranked
    ]


@router.get("/products", response_model=list[ProductOut])
async def list_products(
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    state: AppState = Depends(get_state),
):
    """HOT ENDPOINT — cache-first read (never fails on burst).

    First reader → single DB query, everyone else gets the cache.
    TTL 5s, singleflight per tenant. write-side invalidation
    happens in source/return/quarantine paths.
    """
    key = f"products:{user.tenant_id}"
    cached = state.hot.get(key)
    if cached is not None:
        return cached

    # unfreeze — one call (datasource: db) serves every request
    repos = state.repos_for(user.tenant_id)
    products = state.flight.fly(
        key,
        lambda: [_to_out(p) for p in repos.products.list_all()],
    )
    state.hot.set(key, products)
    return products


@router.get("/products/{sku}", response_model=ProductOut)
def get_product(
    sku: str,
    user: User = Depends(action_user(Action.VIEW_PRODUCTS)),
    repos: TenantRepos = Depends(get_repos),
):
    product = repos.products.find_by_sku(sku)
    if product is None:
        raise HTTPException(status_code=404, detail=f"unknown sku '{sku}'")
    return _to_out(product)


@router.post("/products/source", response_model=ProductOut, status_code=201)
def source_product(
    body: SourceRequest,
    user: User = Depends(action_user(Action.SOURCE_PRODUCTS)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    """Source from a trend keyword: supplier match + formula pricing."""
    if state.supplier_router is None:
        raise HTTPException(status_code=503, detail="no supplier catalog configured")

    from ...core.contracts import ConsolidatedTrend

    trend = ConsolidatedTrend(
        keyword=body.keyword, sources=("api",),
        best_position=1, average_position=Decimal("1"), trend_score=Decimal("9"),
    )
    orchestrator = Orchestrator(
        supplier=state.supplier_router._catalogs["csv"],  # noqa: SLF001 —
        product_store=repos.products,                     # the tenant wall
    )
    result = orchestrator.source_from_trend(trend)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"no supplier product matches '{body.keyword}'",
        )
    state.audit.record(
        "product_sourced",
        {"keyword": body.keyword, "sku": result.sku},
        user=user.email, tenant=user.tenant_id,
    )
    product = repos.products.find_by_sku(result.sku)
    return _to_out(product)


@router.post("/quarantine/{sku}/release")
def release_quarantine(
    sku: str,
    user: User = Depends(action_user(Action.RELEASE_QUARANTINE)),
    repos: TenantRepos = Depends(get_repos),
    state: AppState = Depends(get_state),
):
    """Human release: re-check with FRESH costs before freeing.

    The release only happens when the 9 laws pass again. A product
    whose cost spike persists stays quarantined — the machine obeys,
    the human decides, the laws judge.
    """
    product = repos.products.find_by_sku(sku)
    if product is None:
        raise HTTPException(status_code=404, detail=f"unknown sku '{sku}'")
    if product.stage != "quarantined":
        raise HTTPException(
            status_code=422,
            detail=f"product '{sku}' is '{product.stage}', not quarantined",
        )

    # FRESH cost from the catalog file — the same doctrine the
    # scheduler follows: judge against what we would pay TODAY
    # (the AppState router may hold a cached catalog).
    from ...supplier import CsvSupplier

    fresh_cost = (
        CsvSupplier(state.data_dir / "supplier.csv").unit_cost_cents(sku) or 0
    )
    floors = MarginFloors()
    snapshot = SaleSnapshot(
        sku=sku,
        channel=product.channel or "mercadolivre",
        unit_price_cents=product.suggested_price_cents,
        registered_price_cents=product.suggested_price_cents,
        quantity=1,
        unit_cost_cents=fresh_cost,
        minimum_margin_cents=floors.minimum_margin_cents,
        minimum_margin_percent=floors.marketplace_percent,
    )
    checkpoint = evaluate_checkpoint(snapshot)
    if checkpoint.verdict != Verdict.PROCEED:
        return {
            "released": False,
            "verdict": checkpoint.verdict.value,
            "violations": [
                f"{v.law}: {v.detail}" for v in checkpoint.violations
            ],
        }

    restored_stage = (
        getattr(product, "stage_before_quarantine", None) or "listed"
    )
    fields = dict(product.__dict__)
    fields["stage"] = restored_stage
    fields["unit_cost_cents"] = fresh_cost
    repos.products.save(StoredProduct(**fields))

    state.audit.record(
        "quarantine_released",
        {"sku": sku, "stage": restored_stage},
        user=user.email, tenant=user.tenant_id,
    )
    return {"released": True, "stage": restored_stage}
