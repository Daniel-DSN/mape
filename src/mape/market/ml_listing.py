"""ML listing — the honest publisher (formula-priced, ME2 dropship).

The listing price is never copied from a competitor (ML's search API is
closed to apps — measured live 2026-10-10: 403 even anonymous). It is
SOLVED from the formula (core.formula.minimum_viable_price): the real
landed cost + the ML fee + the margin floors the project's laws demand.
No invented price survives a listing; the checkpoint re-judges every
sale with the REAL order anyway.

The ML fee: the estimator APIs are gone (measured: 404), so the fee
travels in CONFIG (MAPE_ML_FEE_TABLE, "price-cap:fee-cents" pairs) —
the first sale's DRE reveals the truth and the config adjusts without
code. The margin floor is the safety net while the table is learned.

Return-risk: ML punishes cancellations/returns; a new PF account dies
by them. The honest heuristic — no sizes to guess (clothing/shoes),
no fragile electronics, no regulated lines — scores every candidate
BEFORE it costs quota.
"""

from __future__ import annotations

import re
from decimal import Decimal as D



#: Default MLB Clássica/gold_special fixed fee by price band.
#: HONEST DEFAULT (verify at the first sale — the DRE tells the truth):
#: MAPE_ML_FEE_TABLE="2990:990,4990:1250,7990:1650,12990:2300,100000:2900"
_DEFAULT_FEE_TABLE = (
    (2990, 990),      # até R$ 29,99
    (4990, 1250),     # até R$ 49,99
    (7990, 1650),     # até R$ 79,99 (below this the buyer pays shipping)
    (12990, 2300),    # até R$ 129,99
    (100000, 2900),   # acima — faixa larga até a realidade da 1ª venda
)

#: Low-return heuristic — categories a NEW PF account survives.
#: Prohibited families: sizes (clothing/shoes), fragile electronics,
#: regulated (health/battery-heavy), jewelry (fraud magnet).
_LOW_RETURN_HINTS = (
    "caneca", "mug", "copo", "garrafa", "termica", "tupper",
    "organizador", "suporte", "cabo organizador", "ferramenta",
    "lanterna", "pet", "cachorro", "gato", "cozinha", "utensilio",
    "squeezes", "garagem", "casa", "jardim", "decoracao", "adesivo",
)
_HIGH_RETURN_HINTS = (
    "roupa", "camiseta", "calcado", "tenis", "sapato", "oculos",
    "aneis", "brinco", "colar", "joyas", "smartphone", "fone",
    "smartwatch", "tablet", "suplemento", "medicamento", "perfume",
    "maquiagem", "lingerie", "baby look", "jaqueta tamanho",
    # roupas em geral (medido no lote 2026-10-10: seda/cachecol/xale
    # escaparam do gate e são devolução garantida por tamanho/toque)
    "cachecol", "xale", "lenco", "sedo", "seda", "blusa", "vestido",
    "saia", "calca", "meia", "biquini", "roupao", "pijama",
)

_TITLE_NOISE = re.compile(r"[^\w\sÀ-ÿ,()%+.-]")
_MULTI_SPACE = re.compile(r"\s+")


def ml_fee_cents(price_cents: int, fee_table: str = "") -> int:
    """The ML sale fee for a price — config first, honest default then.

    ``fee_table`` format: "2990:990,7990:1650" (price-cap:fee-cents),
    ascending; the first cap >= price wins.
    """
    pairs: list[tuple[int, int]] = []
    if fee_table:
        for chunk in fee_table.split(","):
            if ":" in chunk:
                cap, fee = chunk.split(":", 1)
                try:
                    # the table travels in CENTS already ("5000:1000" =
                    # cap R$50, fee R$10) — never to_cents them
                    pairs.append((int(cap.strip()), int(fee.strip())))
                except ValueError:
                    continue  # bad config never crashes the pricing
    table = pairs or list(_DEFAULT_FEE_TABLE)
    for cap, fee in sorted(table):
        if price_cents <= cap:
            return fee
    return table and sorted(table)[-1][1] or 0


def return_risk_score(title: str) -> int:
    """0 (safe) to 100 (stay away) — the new-account survival heuristic.

    The no-quota-waste rule: every listing is quota; a size guess
    (clothes) or a fragile gadget returns and burns reputation that a
    zero-reputation seller does not have to burn.
    """
    t = (title or "").lower()
    if any(hint in t for hint in _HIGH_RETURN_HINTS):
        return 100
    if any(hint in t for hint in _LOW_RETURN_HINTS):
        return 0
    return 50  # unknown families: neutral, human decides at review


def ml_title(ae_title: str, max_len: int = 60) -> str:
    """An ML-compliant title: cleaned, no noise, ≤60 chars.

    AE titles arrive LONG and keyword-stuffed; ML caps at 60 and
    buyers read the first 40. Keep the essence, cut the stuffing.
    """
    t = _TITLE_NOISE.sub(" ", ae_title or "")
    t = _MULTI_SPACE.sub(" ", t).strip()
    words: list[str] = []
    for word in t.split():
        candidate = " ".join(words + [word])
        if len(candidate) > max_len and words:
            break
        words.append(word)
    title = " ".join(words).strip()[:max_len]
    return title or "Produto"


def ml_description(ae_product: dict, delivery_days: tuple[int, int] = (7, 15)) -> str:
    """Plain-text description — ME2 with honest delivery expectations.

    The description sells AND warns: the delivery window is stated
    (dropship honesty), the material facts come from the AE product
    (title + SKU stock reality), no invented specs.
    """
    title = (ae_product.get("title") or "").strip()
    lines = [
        title,
        "",
        "Produto novo, enviado direto do fornecedor com embalagem "
        "reforcada.",
        "",
        "ATENCAO - PRAZO DE ENTREGA: envie de 7 a 15 dias uteis apos a "
        "confirmacao do pagamento. Se precisar de urgencia, me chame "
        "antes de comprar.",
        "",
        "Duvidas? Use a campo de perguntas. Respondemos rapido.",
        "",
        "Garantia: troca em ate 7 dias se o produto chegar com defeito "
        "(foto do problema e embalagem).",
    ]
    return "\n".join(lines)


def minimum_ml_price_cents(
    landed_cents: int,
    *,
    fee_table: str = "",
    minimum_margin_cents: int = 200,
    minimum_margin_percent: D = D("15"),
) -> int:
    """The cheapest price that survives ML — the formula, inverted.

    price ≥ landed + fee + floor, where floor = max(R$2, 15% of price).
    The fee is band-based on the price itself, so we solve iteratively
    (the fee of the answer may differ from the fee of the guess —
    converge, don't guess twice).
    """
    price = landed_cents + minimum_margin_cents
    for _ in range(8):  # bands are few; 8 rounds is provably enough
        fee = ml_fee_cents(price, fee_table)
        floor = max(
            minimum_margin_cents,
            int(D(price) * minimum_margin_percent / D(100)),
        )
        needed = landed_cents + fee + floor
        if needed <= price:
            break
        price = needed
    return price


def build_ml_item(
    *,
    title: str,
    category_id: str,
    price_cents: int,
    quantity: int,
    image_urls: list[str],
    description: str,
    model: str = "",
) -> dict:
    """The NEW POST /items payload — discovered live (2026-10-10).

    ML migrated the items API to the "families" experience (measured
    field by field — the old schema answers body.required_fields
    [family_name]):

    - ``family_name`` replaces ``title`` — ML composes the listing
      title from family + attributes;
    - ``condition`` stays (``item_condition`` is REJECTED);
    - ``attributes`` are mandatory food for the title builder:
      BRAND, MANUFACTURER (Fabricante) and MODEL (Modelo) warn when
      missing (cause_id 3704) — the always-required trio;
    - the listing may answer ``paused`` with sub_status
      ``picture_download_pending``: ML downloads the source pictures
      async and the item activates itself when done.

    ME2 = self-managed shipping — the dropship model's only home.
    """
    model_id = (model or "").strip() or f"MUG-{abs(hash(title)) % 99999:05d}"
    return {
        "family_name": title,
        "condition": "new",
        "category_id": category_id,
        "price": round(price_cents / 100, 2),
        "currency_id": "BRL",
        "available_quantity": max(1, int(quantity)),
        "listing_type_id": "gold_special",
        "pictures": [{"source": u} for u in image_urls[:6]],
        "attributes": [
            {"id": "BRAND", "value_name": "Genérica"},
            {"id": "MANUFACTURER", "value_name": "Genérica"},
            {"id": "MODEL", "value_name": model_id[:60]},
        ],
        "shipping": {
            "mode": "me2",
            "local_pick_up": False,
            "free_shipping": False,
        },
        "description": {"plain_text": description},
    }


# ---------------------------------------------------------------------------
# The honest attribute filler — catalog_required, field by field
# ---------------------------------------------------------------------------

import re as _re

#: title patterns that mean "this IS a set/kit"
_KIT_PATTERNS = _re.compile(
    r"(jogo|kit|conjunto|combo|pack|c/ \d+|com \d+ ?(pe|unid|pieces))",
    _re.IGNORECASE,
)
_PIECES = _re.compile(r"(\d+)\s*(pe[cç]as|pcs|pieces|unidades|unid)", _re.IGNORECASE)


def fill_required_attributes(
    category_attrs: list[dict], title: str, model: str,
) -> tuple[list[dict], list[str]]:
    """Answer the catalog_required attributes — honestly or not at all.

    Returns (filled, unanswered). A KNOWN question gets a truthful
    answer parsed from the product's own title; an UNANSWERABLE one
    leaves the product unpublished — inventing specs is a return
    ticket and ML punishes it with the account's life.
    """
    filled: list[dict] = []
    unanswered: list[str] = []
    seen = set()
    for attr in category_attrs:
        tags = str(attr.get("tags") or "")
        attr_id = attr.get("id") or ""
        name = attr.get("name") or attr_id
        if "catalog_required" not in tags:
            continue
        if attr_id in seen:
            continue
        seen.add(attr_id)
        if attr_id in ("BRAND", "MANUFACTURER"):
            filled.append({"id": attr_id, "value_name": "Genérica"})
        elif attr_id == "MODEL":
            filled.append({"id": attr_id, "value_name": model[:60]})
        elif attr_id in ("IS_FACTORY_KIT", "IS_KIT"):
            kit = bool(_KIT_PATTERNS.search(title or ""))
            filled.append({"id": attr_id, "value_name": "Sim" if kit else "Não"})
        elif attr_id == "PIECES_NUMBER":
            m = _PIECES.search(title or "")
            if m:
                filled.append({"id": attr_id, "value_name": m.group(1)})
            else:
                unanswered.append(f"{attr_id} ({name}: sem contagem no título)")
        else:
            unanswered.append(f"{attr_id} ({name})")
    return filled, unanswered
