"""Seller-side order risk — the states that quietly move money.

`aliexpress.trade.redefining.findorderbaseinfo` answers a question no
DS endpoint does: what is the ORDER doing on the platform's books?
`fund_status` says whether the money arrived; `issue_status` says
whether a DISPUTE is open; `frozen_status` says whether the funds are
held.

Those three are not status decorations. A dispute in
`IN_ISSUE` means the platform may take the money back — so the margin
this system recorded (`realized_margin_cents`) is no longer the
number the seller keeps. Today that fact lives nowhere in Mape: the
order row carries landed cost and margin, not the risk state, so a
dispute appears as nothing at all until it becomes a refund.

This module models that state and nothing else. It does NOT decide
what to do about a dispute — that is a human/operations call — but it
makes the state impossible to miss, and it distinguishes "the platform
says the money is safe" from "we could not ask".
"""

from __future__ import annotations

from dataclasses import dataclass, field

# ── fund_status (doc: 资金状态) ─────────────────────────────────────────
FUND_NOT_PAY = "NOT_PAY"
FUND_PAY_SUCCESS = "PAY_SUCCESS"
FUND_WAIT_SELLER_CHECK = "WAIT_SELLER_CHECK"

# ── issue_status (doc: 纠纷状态) ────────────────────────────────────────
ISSUE_NONE = "NO_ISSUE"
ISSUE_OPEN = "IN_ISSUE"
ISSUE_CLOSED = "END_ISSUE"

# ── frozen_status (doc: 冻结状态) ───────────────────────────────────────
FROZEN_NONE = "NO_FROZEN"
FROZEN_ACTIVE = "IN_FROZEN"

# ── loan_status (doc: 订单放款状态) ─────────────────────────────────────
LOAN_WAIT = "wait_loan"
LOAN_OK = "loan_ok"

FUND_LABELS = {
    FUND_NOT_PAY: "não pago",
    FUND_PAY_SUCCESS: "pago",
    FUND_WAIT_SELLER_CHECK: "aguardando conferência do vendedor",
}
ISSUE_LABELS = {
    ISSUE_NONE: "sem disputa",
    ISSUE_OPEN: "DISPUTA ABERTA",
    ISSUE_CLOSED: "disputa encerrada",
}
FROZEN_LABELS = {
    FROZEN_NONE: "sem retenção",
    FROZEN_ACTIVE: "RETIDO",
}


@dataclass(frozen=True)
class OrderRisk:
    """The platform's books for one seller-side order."""

    order_id: str
    order_status: str = ""
    fund_status: str = ""
    issue_status: str = ""
    frozen_status: str = ""
    loan_status: str = ""
    logistics_status: str = ""
    known: bool = True
    """False when the query could not be answered — the absence of a
    dispute is not the presence of safety."""

    @property
    def money_received(self) -> bool:
        return self.fund_status == FUND_PAY_SUCCESS

    @property
    def disputed(self) -> bool:
        """A dispute the platform has not closed. The money can still
        come back, so the recorded margin is not yet the seller's."""
        return self.issue_status == ISSUE_OPEN

    @property
    def frozen(self) -> bool:
        """Held by the platform (loan not released)."""
        return self.frozen_status == FROZEN_ACTIVE or self.loan_status == LOAN_WAIT

    @property
    def at_risk(self) -> bool:
        """Anything that can move money out of the recorded margin."""
        return self.disputed or self.frozen

    @property
    def summary(self) -> str:
        bits = [f"{self.order_id}"]
        if self.fund_status:
            bits.append(FUND_LABELS.get(
                self.fund_status, self.fund_status))
        if self.issue_status:
            bits.append(ISSUE_LABELS.get(
                self.issue_status, self.issue_status))
        if self.frozen_status:
            bits.append(FROZEN_LABELS.get(
                self.frozen_status, self.frozen_status))
        if self.order_status:
            bits.append(self.order_status)
        if not self.known:
            bits.append("(estado desconhecido)")
        return " | ".join(bits)


@dataclass(frozen=True)
class RiskVerdict:
    """What the risk state means for the margin we recorded."""

    margin_holds: bool
    reason: str
    kind: str = "CLEAR"      # CLEAR | DISPUTE | FROZEN | UNKNOWN | UNPAID
    at_risk_cents: int = 0
    """The margin that may not materialize, when we know it."""

    @property
    def summary(self) -> str:
        icon = "✓" if self.margin_holds else "⚠"
        return f"{icon} margem firme={self.margin_holds} — {self.reason}"


def parse_order_risk(raw: dict, order_id: str = "") -> OrderRisk:
    """Read the doc's `result` envelope into an OrderRisk.

    Tolerant by necessity: the endpoint answers `result.order` for one
    id and `result.order_list[]` for a query, and a build that returns
    neither must produce an UNKNOWN state rather than an optimistic
    one.
    """
    data = raw if isinstance(raw, dict) else {}
    result = data.get("result")
    if not isinstance(result, dict):
        result = {}
    row = result.get("order")
    if not isinstance(row, dict):
        rows = result.get("order_list")
        if isinstance(rows, list) and rows:
            row = rows[0] if isinstance(rows[0], dict) else {}
        elif isinstance(rows, dict):
            row = rows
        else:
            row = {}

    if not row:
        return OrderRisk(
            order_id=str(order_id), known=False,
        )

    def g(key: str) -> str:
        value = row.get(key)
        return "" if value in (None, "") else str(value)

    return OrderRisk(
        order_id=g("order_id") or str(order_id),
        order_status=g("order_status"),
        fund_status=g("fund_status"),
        issue_status=g("issue_status"),
        frozen_status=g("frozen_status"),
        loan_status=g("loan_status"),
        logistics_status=g("logistics_status"),
        known=True,
    )


def assess(risk: OrderRisk, realized_margin_cents: int = 0) -> RiskVerdict:
    """Does the recorded margin still hold?

    The question is deliberately narrow: NOT "should we act" (that is
    operations' call) but "is the number we stored the number the
    seller keeps". A dispute means it is not — and saying so, loudly,
    is worth more than a silent correct margin.
    """
    if not risk.known:
        return RiskVerdict(
            margin_holds=False, kind="UNKNOWN",
            reason=(
                "estado do pedido desconhecido — a margem registrada "
                "NÃO está confirmada pela plataforma"
            ),
            at_risk_cents=realized_margin_cents,
        )
    if risk.disputed:
        return RiskVerdict(
            margin_holds=False, kind="DISPUTE",
            reason=(
                "disputa ABERTA — a plataforma pode reter o valor; "
                "a margem registrada não é garantida"
            ),
            at_risk_cents=realized_margin_cents,
        )
    if risk.frozen:
        return RiskVerdict(
            margin_holds=False, kind="FROZEN",
            reason=(
                "valor retido /loan não liberado — a margem existe em "
                "livro mas não está no bolso"
            ),
            at_risk_cents=realized_margin_cents,
        )
    if not risk.money_received:
        return RiskVerdict(
            margin_holds=False, kind="UNPAID",
            reason=(
                f"pagamento não confirmado ({FUND_LABELS.get(risk.fund_status, risk.fund_status) or 'fund_status vazio'})"
                " — margem teórica"
            ),
            at_risk_cents=realized_margin_cents,
        )
    return RiskVerdict(
        margin_holds=True, kind="CLEAR",
        reason="pagamento confirmado, sem disputa e sem retenção",
    )


@dataclass
class OrderRiskRow:
    """The two facts worth persisting alongside the order.

    Deliberately narrow: persisting the whole seller-side order would
    duplicate the platform and rot. What Mape cannot recompute later is
    "was this order in dispute, and is the money actually there".
    """

    order_id: str
    issue_status: str = ""
    frozen_status: str = ""
    fund_status: str = ""
    known: bool = True
    notes: str = ""