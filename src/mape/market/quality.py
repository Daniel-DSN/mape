"""Product quality — the platform's own verdict on OUR listings.

`aliexpress.product.diagnosis.*` answers a question no other endpoint
does: not "is this product buyable" but "does AliExpress consider THIS
listing good", with an `optimization_suggestion` attached. That is the
one input whose author is the marketplace itself, and the only one that
predicts conversion rather than describing the item.

Why it gates publication. `solution.product.post` will happily accept a
listing the platform has already flagged as needing optimization. The
post succeeds, the product goes live, and it converts poorly for months
— and the pipeline reported success. A gate turns that into a named,
actionable stop instead of a quiet loss.

The statuses are the doc's own (`operate_status`):
    -1 optimized | 0 pending optimization | 1 being checked
     2 delisted | 3 ignored by the seller | 4 deleted

Status 3 is the subtle one: the seller ALREADY looked at it and chose to
ignore. A gate that blocks on it would overrule a human decision the
platform already recorded — so it does not block. The rule here is
"refuse on what nobody has looked at", not "refuse on anything flagged".
"""

from __future__ import annotations

from dataclasses import dataclass, field

#: operate_status values, per the doc (pageQueryProblem output).
OPTIMIZED = -1
PENDING_OPTIMIZATION = 0
BEING_CHECKED = 1
DELISTED = 2
IGNORED_BY_SELLER = 3
DELETED = 4

STATUS_LABELS: dict[int, str] = {
    OPTIMIZED: "otimizado",
    PENDING_OPTIMIZATION: "pendente de otimização",
    BEING_CHECKED: "em verificação",
    DELISTED: "baixado",
    IGNORED_BY_SELLER: "ignorado pelo seller",
    DELETED: "deletado",
}

#: Statuses in which the product cannot be published as-is. 3 is absent
#: ON PURPOSE: ignoring a suggestion is a recorded human decision.
BLOCKING_STATUSES = frozenset({PENDING_OPTIMIZATION, BEING_CHECKED, DELISTED})


@dataclass(frozen=True)
class ProblemType:
    """One kind of problem the platform checks for."""

    problem_type: str
    problem_description: str = ""

    @property
    def summary(self) -> str:
        return f"{self.problem_type}: {self.problem_description}".strip(": ")


@dataclass(frozen=True)
class ProductDiagnosis:
    """The platform's verdict on one of OUR products."""

    product_id: str
    title: str = ""
    operate_status: int = OPTIMIZED
    """-1 optimized, 0 pending, 1 checking, 2 delisted, 3 ignored,
    4 deleted (doc values)."""

    optimization_suggestion: str = ""
    """What AliExpress says would raise this product's performance —
    the actionable part, and the reason this endpoint is worth having."""

    product_impact: str = ""
    problem_description: str = ""
    main_picture: str = ""

    @property
    def status_label(self) -> str:
        return STATUS_LABELS.get(self.operate_status, f"desconhecido({self.operate_status})")

    @property
    def needs_work(self) -> bool:
        """True when nobody has looked at it yet."""
        return self.operate_status in BLOCKING_STATUSES

    @property
    def summary(self) -> str:
        icon = "✓" if not self.needs_work else "⚠"
        text = f"{icon} {self.product_id} [{self.status_label}] {self.title[:40]}"
        if self.optimization_suggestion:
            text += f" → {self.optimization_suggestion[:90]}"
        return text


@dataclass(frozen=True)
class QualityVerdict:
    """Should this listing be published?

    `known` separates "the platform says go" from "we could not ask".
    An unknown verdict does NOT block — a broken quality check must not
    halt a working pipeline, and `solution.product.post` performs its
    own validation anyway. But it is reported, never silently swallowed:
    `reason` says the answer came from absence, not from a check.
    """

    publish: bool
    known: bool = True
    reason: str = ""
    status_label: str = ""
    suggestion: str = ""

    @property
    def summary(self) -> str:
        icon = "✓" if self.publish else "✗"
        tag = "" if self.known else " (sem diagnóstico)"
        return f"{icon} publicar={self.publish}{tag} — {self.reason}"


def _rows(raw, key: str) -> list[dict]:
    """The rows under `key`, wherever the platform chose to put them.

    Three shapes ship: the list at the root, the list under `result`,
    and — for a single item — the row itself with no wrapper. All three
    are read, because guessing wrong here would silently produce an
    empty queue and an always-publish gate.
    """
    if not isinstance(raw, dict):
        return []
    if "product_id" in raw and key not in raw:
        return [raw]                      # the lone row
    data = raw.get("result")
    if isinstance(data, dict):
        rows = data.get(key)
    elif isinstance(data, list):
        rows = data
    else:
        rows = raw.get(key)
    if isinstance(rows, dict):
        rows = [rows]
    return [r for r in (rows or []) if isinstance(r, dict)]


def parse_problem_types(raw: dict) -> list[ProblemType]:
    """diagnosis.queryProblem → the catalogue of problem kinds."""
    return [
        ProblemType(
            problem_type=str(row.get("problem_type") or ""),
            problem_description=str(row.get("problem_description") or ""),
        )
        for row in _rows(raw, "product_problem_type_list")
        if row.get("problem_type")
    ]


def parse_diagnoses(raw: dict) -> list[ProductDiagnosis]:
    """diagnosis.pageQueryProblem → one verdict per flagged product."""
    diagnoses: list[ProductDiagnosis] = []
    for row in _rows(raw, "problematic_product_list"):
        pid = row.get("product_id")
        if pid in (None, ""):
            continue
        problem = row.get("product_problem")
        if not isinstance(problem, dict):
            problem = {}
        try:
            status = int(row.get("operate_status", OPTIMIZED))
        except (TypeError, ValueError):
            status = OPTIMIZED
        diagnoses.append(ProductDiagnosis(
            product_id=str(pid),
            title=str(row.get("product_title") or ""),
            operate_status=status,
            optimization_suggestion=str(
                row.get("optimization_suggestion") or ""
            ),
            product_impact=str(row.get("product_impact") or ""),
            problem_description=str(problem.get("problem_description") or ""),
            main_picture=str(row.get("main_picture") or ""),
        ))
    return diagnoses


def publish_gate(diagnosis: ProductDiagnosis | None) -> QualityVerdict:
    """The gate itself.

    No diagnosis at all → publish, reported as unknown. A diagnosis that
    says nobody has looked at it → refuse, naming the status and the
    suggestion. Status 3 (ignored by the seller) → publish: the platform
    already recorded a human decision to accept it.
    """
    if diagnosis is None:
        return QualityVerdict(
            publish=True, known=False,
            reason=(
                "sem diagnóstico (a API de qualidade não respondeu ou não "
                "foi consultado) — o post valida por conta própria"
            ),
        )
    if diagnosis.needs_work:
        suggestion = diagnosis.optimization_suggestion
        return QualityVerdict(
            publish=False, known=True,
            reason=f"plataforma diz '{diagnosis.status_label}'"
                   + (f": {suggestion}" if suggestion else ""),
            status_label=diagnosis.status_label,
            suggestion=suggestion,
        )
    if diagnosis.operate_status == IGNORED_BY_SELLER:
        return QualityVerdict(
            publish=True, known=True,
            reason=(
                f"'{diagnosis.status_label}' — o seller já decidiu aceitar; "
                f"o portão não vira a decisão humana"
            ),
            status_label=diagnosis.status_label,
            suggestion=diagnosis.optimization_suggestion,
        )
    if diagnosis.operate_status == OPTIMIZED:
        return QualityVerdict(
            publish=True, known=True,
            reason="plataforma considera o produto otimizado",
            status_label=diagnosis.status_label,
            suggestion=diagnosis.optimization_suggestion,
        )
    # Optimized (-1) and anything unrecognized: do not invent a refusal.
    return QualityVerdict(
        publish=True, known=True,
        reason=f"status '{diagnosis.status_label}' não impede publicação",
        status_label=diagnosis.status_label,
        suggestion=diagnosis.optimization_suggestion,
    )


def gate_many(diagnoses) -> dict[str, QualityVerdict]:
    """One verdict per product — the shape a publisher wants to consult."""
    return {d.product_id: publish_gate(d) for d in diagnoses}


def queue_gate(diagnoses):
    """A `product_id → verdict` gate built from ONE fetched queue.

    `pageQueryProblem` answers with a list, not a per-product lookup, so
    the sane shape for a publisher is: fetch the flagged queue once,
    index it, then ask about products in memory. Fetching a queue per
    product would be N× the calls for the same answer — and a slow
    publisher is a publisher people bypass.

    A product absent from the queue has no verdict recorded. Absence
    means the platform did not flag it, which is NOT the same as
    having been checked — so it comes back as the unknown verdict, which
    publishes but says why.
    """
    index: dict[str, ProductDiagnosis] = {
        str(d.product_id): d for d in diagnoses
    }

    def gate(product_id) -> QualityVerdict:
        found = index.get(str(product_id))
        if found is None:
            return QualityVerdict(
                publish=True, known=False,
                reason=(
                    "fora da fila de otimização — a plataforma não "
                    "apontou problema (ausência de diagnóstico, não "
                    "aprovação)"
                ),
            )
        return publish_gate(found)

    gate.index = index          # type: ignore[attr-defined]
    return gate