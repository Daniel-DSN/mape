"""Seller-side freight — the platform's own shipping model, per SKU.

Until now the only shipping number on the Mercado Livre side was
`cash_flow.ML_PLANNING_SHIPPING_CENTS` — a NAMED estimate (R$ 19,90),
honest because it was labeled, and useless because it is the same for
a 200g mug and a 20kg machine.

The dropship side has never had this problem: `ds.freight.query` quotes
the real delivery option before the order. The seller side never got
the equivalent — until the 2026-03-06 batch
(`product.freight.price.*`, `product.price.*`), which is the freshest
thing in the whole corpus and does exactly that: diagnoses the freight
of each SKU, says how much the suggested change would improve it, and
writes it back.

The doctrine this module keeps is the one already used for the DS
freight: a real quote decides; a missing quote is reported, never
invented. `planning_shipping_cents` is the seam — it returns the real
number when one exists and the named estimate when it does not, and it
ALWAYS says which, so the estimate can never be mistaken for a quote.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal

from .cash_flow import ML_PLANNING_SHIPPING_CENTS


@dataclass(frozen=True)
class FreightSuggestion:
    """What the platform says about one SKU's shipping."""

    sku_id: str = ""
    suggestion: str = ""
    percent: Decimal | None = None
    """The improvement the platform claims, e.g. '12.5' for 12.5%. Kept
    as a number, not a claim we repeat as ours: it is THEIR estimate of
    OUR performance."""

    error_message: str = ""
    error_code: str = ""
    new_logistics_template: bool = False
    """The doc warns the old and new template shapes are completely
    different — so a suggestion for the wrong shape is not usable."""

    @property
    def usable(self) -> bool:
        """A suggestion is usable when there is one, it succeeded, and
        it targets the template shape this account actually uses."""
        return bool(self.suggestion) and not self.error_message

    @property
    def summary(self) -> str:
        if self.error_message:
            return f"✗ sku {self.sku_id or '?'}: {self.error_code} "\
                   f"{self.error_message}"
        if not self.suggestion:
            return f"· sku {self.sku_id or '?'}: sem sugestão"
        pct = f" (+{self.percent}%)" if self.percent is not None else ""
        return f"→ sku {self.sku_id or '?'}: {self.suggestion}{pct}"


@dataclass(frozen=True)
class FreightDiagnosis:
    """The diagnosis for one product (task list)."""

    item_id: str = ""
    task_id: str = ""
    product_price_diagnosis_task_id: str = ""
    md5hash: str = ""
    """The hash the detail call returned. The finish call requires it
    VERBATIM ("原封不动") — it proves the diagnosis still describes the
    state we diagnosed."""

    suggestions: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)
    percent: Decimal | None = None
    has_judgment: bool = True
    new_logistics_template: bool = False

    @property
    def adoptable(self) -> bool:
        """Adoption needs a task, a hash and a diagnosis to adopt."""
        return bool(self.task_id and self.md5hash and self.has_judgment)

    def adopt_blocker(self) -> str:
        """Why this diagnosis cannot be adopted — named, not a bool."""
        if not self.has_judgment:
            return "a plataforma não produziu diagnóstico (has_judgment false)"
        if not self.task_id:
            return "sem task_id — nada a adotar"
        if not self.md5hash:
            return ("sem md5hash — o finish exige o hash devolvido pelo "
                    "detail")
        return ""


def parse_diagnosis(raw: dict) -> FreightDiagnosis:
    """Read `result` (task detail) into a diagnosis."""
    data = raw if isinstance(raw, dict) else {}
    result = data.get("result")
    if not isinstance(result, dict):
        result = data

    def dec(value):
        if value in (None, ""):
            return None
        try:
            return Decimal(str(value))
        except Exception:
            return None

    def as_list(value) -> list[str]:
        if isinstance(value, list):
            return [str(v) for v in value if str(v).strip()]
        if value in (None, ""):
            return []
        return [str(value)]

    has_judgment = result.get("has_judgment")
    return FreightDiagnosis(
        item_id=str(result.get("item_id") or ""),
        task_id=str(result.get("task_id") or ""),
        product_price_diagnosis_task_id=str(
            result.get("price_task_id") or result.get("task_id") or ""),
        md5hash=str(result.get("md5hash") or ""),
        suggestions=as_list(result.get("suggestion_list")),
        problems=as_list(result.get("price_diagnosis_problem_desc")),
        percent=dec(result.get("percent")),
        # has_judgment absent means "there is a task" (the doc says
        # false 表示没有); absent must not read as "nothing to adopt".
        has_judgment=True if has_judgment is None
        else bool(has_judgment),
        new_logistics_template=bool(
            result.get("new_logistics_template")),
    )


def parse_suggestion(raw: dict, sku_id: str = "") -> FreightSuggestion:
    """Read `result` (freight.price.detail) for one SKU."""
    data = raw if isinstance(raw, dict) else {}
    result = data.get("result")
    if not isinstance(result, dict):
        result = data
    percent = result.get("percent")
    try:
        percent_value = (Decimal(str(percent))
                         if percent not in (None, "") else None)
    except Exception:
        percent_value = None
    suggestion = result.get("suggestion_list")
    if isinstance(suggestion, list):
        text = "; ".join(str(s) for s in suggestion if str(s).strip())
    else:
        text = str(suggestion or "")
    return FreightSuggestion(
        sku_id=sku_id,
        suggestion=text,
        percent=percent_value,
        error_message=str(result.get("error_message") or ""),
        error_code=str(result.get("error_code") or ""),
        new_logistics_template=bool(result.get("new_logistics_template")),
    )


@dataclass(frozen=True)
class ShippingBasis:
    """Which number is behind a shipping cost — and why.

    Exists so the estimate can never be laundered into a quote. Every
    consumer of `cents` can ask `is_quote`, and the log records which.
    """

    cents: int
    is_quote: bool
    source: str
    """'seller_freight' | 'ds_freight_query' | 'planning_estimate'"""

    @property
    def summary(self) -> str:
        kind = "COTA" if self.is_quote else "ESTIMATIVA"
        return f"{kind} {self.cents / 100:.2f} ({self.source})"


def planning_shipping_cents(
    quote_cents: int | None = None,
    source: str = "seller_freight",
) -> ShippingBasis:
    """The shipping number to use — and which kind it is.

    A real quote (seller-side per-SKU or the dropship quote) decides.
    With no quote, the NAMED estimate is used and marked as such, so the
    margin computed from it is visibly provisional. Inventing a freight
    figure to make a margin look better is the one behaviour this whole
    codebase refuses everywhere else; here it is refused too, only
    labelled instead of dropped — because a floor with no shipping at
    all would be worse than an honest rough one.
    """
    if quote_cents is not None and int(quote_cents) > 0:
        return ShippingBasis(int(quote_cents), True, source)
    return ShippingBasis(ML_PLANNING_SHIPPING_CENTS, False,
                         "planning_estimate")