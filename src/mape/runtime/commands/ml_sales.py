"""ML sales commands — the honest publisher (formula-priced, ME2).

publish-ml: one AE-backed catalog product → one real ML listing.
scan-ml: the pools walked, ranked (ShipFromBR first, low-return
families only) into a publishable shortlist.
"""

from __future__ import annotations

import json
from pathlib import Path

from ...market.context import market_of
from ...market.ml_listing import (
    build_ml_item, fill_required_attributes, minimum_ml_price_cents,
    ml_description, ml_fee_cents, ml_title, return_risk_score,
)
from ...core.money import from_cents, parse_money_cents, to_cents
from .sourcing import aliexpress_client, project_root


def _ml_client():
    from ...gateway import GatewayClient, OAuthCredentials, OAuthFlow
    from ..env import load_env, wire_vault

    env = load_env()
    vault = wire_vault()
    flow = OAuthFlow(OAuthCredentials(
        client_id=env.get("MAPE_ML_CLIENT_ID", ""),
        client_secret=env.get("MAPE_ML_CLIENT_SECRET", ""),
        redirect_uri=env.get("MAPE_ML_REDIRECT_URI", ""),
    ), vault)
    return GatewayClient(vault, flow.refresh), env


def _landed_cents(client, ae_product_id: str, env: dict) -> tuple[int, dict]:
    """The honest landed: USD truth × live FX (+ configured fees)."""
    raw = client.get_product(
        ae_product_id, ship_to_country="BR",
        target_currency="USD", target_language="pt_BR",
    )
    result = raw.get("result") or {}
    skus = result.get("ae_item_sku_info_dtos") or []
    in_stock = [s for s in skus if int(s.get("sku_available_stock") or 0) > 0]
    chosen = min(in_stock or skus,
                 key=lambda s: to_cents(str(s.get("offer_sale_price") or "0")))
    usd = to_cents(str(chosen.get("offer_sale_price") or "0"))
    stock = int(chosen.get("sku_available_stock") or 0)
    images = []
    mm = result.get("ae_multimedia_info_dto") or {}
    urls = str(mm.get("image_urls") or "")
    if urls:
        images = [u for u in urls.split(";") if u.strip()]
    base = result.get("ae_item_base_info_dto") or {}
    title = str(base.get("subject") or "")

    from ...market.fx import FxService
    from ...core.costs import AcquisitionCost

    quote = FxService().rate("USD", "BRL")
    cost = AcquisitionCost(
        product_supplier_cents=usd, supplier_currency="USD",
        fx_rate=quote.rate,
        transfer_fee_cents=int(env.get("MAPE_TRANSFER_FEE_CENTS", "0") or 0),
        market_currency="BRL",
    )
    return cost.landed_cents(), {
        "title": title, "stock": stock, "images": images, "usd_cents": usd,
        "sku_id": str(chosen.get("sku_id") or ""), "fx": str(quote.rate),
    }


_ATTR_CACHE: dict[str, list[dict]] = {}


def _category_attributes(ml, category_id: str) -> list[dict]:
    """The category's catalog_required attributes — cached per run."""
    if category_id in _ATTR_CACHE:
        return _ATTR_CACHE[category_id]
    try:
        attrs = ml.get(f"/categories/{category_id}/attributes")
        if isinstance(attrs, dict):
            attrs = attrs.get("attributes") or []
        _ATTR_CACHE[category_id] = list(attrs or [])
    except Exception:  # noqa: BLE001 — sem specs, o trio genérico cobre
        _ATTR_CACHE[category_id] = []
    return _ATTR_CACHE[category_id]


def _record_listing(sku: str, item: dict) -> None:
    """The listing registry — data/listings/ml_items.json (audit map)."""
    path = project_root() / "data" / "listings" / "ml_items.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    registry = {}
    if path.exists():
        try:
            registry = json.loads(path.read_text())
        except ValueError:
            registry = {}
    registry[sku] = item
    path.write_text(json.dumps(registry, indent=1, ensure_ascii=False))


def cmd_publish_ml(args) -> int:
    """Publish ONE catalog product to Mercado Livre — for real.

    The price is SOLVED (landed × live FX + ML fee + margin floor);
    the category comes from ML's domain discovery; ME2 = self-managed
    shipping (the dropship home). Every economic line prints before
    the publish — the operator SEES the margin they are betting on.
    """
    sku = (getattr(args, "sku", "") or "").strip()
    if not sku or not sku.upper().startswith("AE-"):
        print("Usage: python -m mape publish-ml --sku AE-<produto>")
        return 1

    ae = aliexpress_client(require_tokens=True)
    if ae is None:
        return 1
    ae_id = sku[3:]
    ml, env = _ml_client()

    landed, info = _landed_cents(ae, ae_id, env)
    if not info["usd_cents"]:
        print(f"! {sku}: sem preço/estoque no fornecedor")
        return 1
    stock = min(int(info["stock"] or 0), 20)  # nunca anunciar o mar
    if stock < 1:
        print(f"! {sku}: estoque zerado no fornecedor")
        return 1

    title = ml_title(info["title"])
    risk = return_risk_score(title)
    if risk >= 100:
        print(f"! {sku}: família de alta devolução ({title!r}) — recusado "
              "pelo critério de sobrevivência da conta PF")
        return 1

    # comportas de sobrevivência da conta (lote 2026-10-10 provou a
    # necessidade: industrial de R$56k e seda de R$1,9k passaram —
    # tickets altos em conta PF dia-1 são ímã de fraude/retenção)
    max_landed = int(env.get("MAPE_ML_MAX_LANDED_CENTS", "30000") or 30000)
    if landed > max_landed:
        print(f"! {sku}: landed R$ {from_cents(landed)} acima do teto "
              f"R$ {from_cents(max_landed)} — pulado")
        return 1

    price = minimum_ml_price_cents(landed)
    fee = ml_fee_cents(price)
    margin = price - landed - fee
    print(f"  produto : {title}")
    print(f"  landed  : R$ {from_cents(landed)} (US$ "
          f"{from_cents(info['usd_cents'])} × {info['fx']})")
    print(f"  taxa ML : R$ {from_cents(fee)} | preço: R$ {from_cents(price)}")
    print(f"  margem  : R$ {from_cents(margin)} "
          f"({margin / price * 100:.0f}%)")

    # categoria por domain discovery (a busca é fechada; discovery não)
    dom = ml.get("/sites/MLB/domain_discovery/search",
                 params={"q": title[:60]})
    category_id = (dom[0] or {}).get("category_id") if dom else None
    if not category_id:
        print("! categoria não descoberta — abortado antes de publicar")
        return 1
    print(f"  categoria: {category_id} ({(dom[0] or {}).get('category_name')})")

    # os catalog_required da categoria — respondidos com verdade ou
    # o produto é pulado (nunca inventar spec: devolução = morte PF)
    cat_attrs = _category_attributes(ml, category_id)
    base_attrs, unanswered = fill_required_attributes(
        cat_attrs, info["title"], sku,
    )
    if unanswered:
        print(f"! {sku}: atributo obrigatório sem resposta honesta → "
              f"{unanswered[0][:70]}")
        if not getattr(args, "force", False):
            return 1
        print("  (--force: publicando mesmo assim)")

    payload = build_ml_item(
        title=title, category_id=category_id, price_cents=price,
        quantity=stock, image_urls=info["images"] or [],
        description=ml_description({"title": info["title"]}),
        model=sku,  # the AE id IS the unique model identity
    )
    # os catalog_required da categoria substituem o trio genérico
    # (a resposta por categoria é mais específica que a default)
    if base_attrs:
        payload["attributes"] = base_attrs
    if getattr(args, "dry_run", False):
        print("\n  (dry-run: payload pronto, NÃO publicado)")
        print(json.dumps(payload, ensure_ascii=False)[:400])
        return 0

    item = ml.post("/items", json_body=payload)
    ml_id = item.get("id")
    permalink = item.get("permalink")
    print(f"\n  ✓ PUBLICADO: {ml_id}")
    print(f"    {permalink}")
    sub = item.get("sub_status") or []
    if item.get("status") == "paused" and "picture_download_pending" in sub:
        print("    (pausado: ML baixando as imagens — ativa sozinha "
              "em minutos)")

    _record_listing(sku, {
        "ml_id": ml_id, "permalink": permalink, "title": title,
        "category_id": category_id, "price_cents": price,
        "landed_cents": landed, "fee_cents": fee,
        "margin_cents": margin, "stock": stock,
        "published_at": item.get("date_created", ""),
    })

    # the product's stage advances: listed (the pipeline map)
    from ...persistence import (
        SqliteProductRepository, create_engine_from_config, run_migrations,
    )
    engine = create_engine_from_config(
        db_path=project_root() / "data" / "mape.db")
    run_migrations(engine)
    repo = SqliteProductRepository(engine)
    product = repo.find_by_sku(sku)
    if product is not None:
        import dataclasses

        repo.save(dataclasses.replace(
            product, stage="listed", suggested_price_cents=price,
        ))
    return 0


def cmd_scan_ml(args) -> int:
    """Walk the AE trend pools → the publishable shortlist.

    Priorities (the operator's law, 2026-10-10): scan ALL pools,
    national (ShipFromBR) first, low-return families only, maximum
    honest-margin products. The shortlist lands in
    data/listings/scan_ml.json ready for publish-ml.
    """
    ae = aliexpress_client(require_tokens=True)
    if ae is None:
        return 1

    pools = ae.get_feednames()
    if not pools:
        print("! sem pools de tendência")
        return 1

    def pool_priority(name: str) -> int:
        n = (name or "").lower()
        if "shipfrombr" in n or n.endswith("_br"):
            return 0       # national stock: fast, no import friction
        if "br" in n or "brazil" in n:
            return 1
        return 2

    ranked = sorted(
        pools, key=lambda p: (pool_priority(p.get("promo_name", "")),
                              -(p.get("product_num") or 0)),
    )
    print(f"{len(pools)} pools | prioridade nacional primeiro")

    per_pool = int(getattr(args, "per_pool", 5) or 5)
    cache = _ae_cache_titles()
    shortlist: list[dict] = []
    for pool in ranked:
        name = pool.get("promo_name", "")
        if len(shortlist) >= int(getattr(args, "limit", 40) or 40):
            break
        try:
            page = ae.get_feed_item_ids(name, page_size=per_pool)
        except Exception as exc:  # noqa: BLE001 — one bad pool ≠ the scan
            print(f"  ~ {name}: {str(exc)[:60]}")
            continue
        got = 0
        search_id = page["search_id"]
        ids = list(page["item_ids"])
        # the first call may answer empty (platform quirk — measured);
        # the search_id page carries the goods
        if not ids and search_id:
            try:
                page = ae.get_feed_item_ids(name, page_size=per_pool,
                                             search_id=search_id)
                ids = list(page["item_ids"])
            except Exception:
                pass
        for pid in ids:
            title = cache.get(str(pid), "")
            risk = return_risk_score(title)
            if risk >= 100:
                continue
            if any(c["product_id"] == str(pid) for c in shortlist):
                continue
            shortlist.append({
                "pool": name,
                "product_id": str(pid),
                "sku": f"AE-{pid}",
                "title_hint": title[:80],
                "return_risk": risk,
                "national": pool_priority(name) == 0,
            })
            got += 1
            if len(shortlist) >= int(getattr(args, "limit", 40) or 40):
                break
        print(f"  {'🇧🇷' if pool_priority(name) == 0 else '🌐'} "
              f"{name[:44]:44s} +{got}")

    path = project_root() / "data" / "listings" / "scan_ml.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(shortlist, indent=1, ensure_ascii=False))
    national = sum(1 for c in shortlist if c["national"])
    print(f"\n{len(shortlist)} candidatos → {path}")
    print(f"  nacionais: {national} | baixa devolução: "
          f"{sum(1 for c in shortlist if c['return_risk'] == 0)}")
    return 0


def _ae_cache_titles() -> dict[str, str]:
    """Pool titles from the local AE cache (no API cost per item)."""
    try:
        from ...persistence import create_engine_from_config
        from sqlalchemy import text as sql_text

        engine = create_engine_from_config(
            db_path=project_root() / "data" / "mape.db")
        with engine.connect() as conn:
            rows = conn.execute(sql_text(
                "SELECT product_id, title FROM aliexpress_products"
            )).fetchall()
        return {str(pid): (t or "") for pid, t in rows}
    except Exception:  # noqa: BLE001 — cache is an optimization, not a law
        return {}


def push_ml_tracking(ml, ml_order_id: str, tracking_number: str,
                     carrier: str = "") -> str:
    """ME2 tracking inform — the last glue of the sale's cycle.

    Probed shapes (documented for the first real sale — the honest
    retry is re-running dropship-status): ME2 self-managed orders
    take the tracking via the shipment endpoints; both known shapes
    are attempted, and every error surfaces whole.
    """
    if not ml_order_id or not tracking_number:
        return "nada a subir (sem tracking ainda)"
    body: dict = {"tracking_number": tracking_number}
    if carrier:
        body["carrier_name"] = carrier
    # forma 1: cria/atualiza o shipment direto na ordem
    try:
        ml.post(f"/orders/{ml_order_id}/shipments", json_body=body)
        return f"tracking {tracking_number} informado (POST /orders/shipments)"
    except Exception as first_error:  # noqa: BLE001 — tenta a forma 2
        try:
            ml.put(f"/orders/{ml_order_id}/shipments", json_body=body)
            return f"tracking {tracking_number} informado (PUT /orders/shipments)"
        except Exception:
            # forma 3: shipment da ordem → PUT /shipments/{id}
            try:
                shipment = ml.get(f"/orders/{ml_order_id}/shipments")
                shipment_id = (shipment or {}).get("id")
                if not shipment_id:
                    raise first_error
                ml.put(f"/shipments/{shipment_id}", json_body=body)
                return f"tracking {tracking_number} informado (/shipments/{shipment_id})"
            except Exception as exc:
                return f"tracking ML pendente: {str(exc)[:110]}"
