"""RBAC — the permission matrix: who can do what.

Roles (per tenant):
- ADMIN:     the subscriber — full back office
- OPERADOR:  the counter staff — PDV and stock views
- CONTADOR:  the accountant — books, read-only

The matrix is FROZEN data — changing a permission is a code change,
reviewed by tests, never a runtime configuration drift.

The complete guard composes three walls:
    pode(user, ação) = licença do produto ✓ E papel ✓ E tenant ✓
The license gate lives in licensing.py; the tenant wall lives in the
tenant-scoped repositories; this module owns the ROLE wall.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .auth import Role, User


class Action(str, Enum):
    """Every sensitive operation the system can perform."""

    # Identity
    MANAGE_USERS = "manage_users"
    """Create, change roles, deactivate users."""

    # Back office — catalog and sourcing
    VIEW_TRENDS = "view_trends"
    VIEW_OPPORTUNITIES = "view_opportunities"
    SOURCE_PRODUCTS = "source_products"
    VIEW_PRODUCTS = "view_products"
    RELEASE_QUARANTINE = "release_quarantine"
    """Human release of a quarantined product — an ADMIN judgment."""

    # Orders and returns
    VIEW_ORDERS = "view_orders"
    PROCESS_RETURN = "process_return"

    # PDV — the counter
    PDV_SELL = "pdv_sell"
    """Add to cart, discount, pay — the whole counter sale."""
    PDV_CASH_SESSION = "pdv_cash_session"
    """Abertura, sangria, reforço, fechamento — the drawer."""
    VIEW_STOCK = "view_stock"
    SET_STOCK = "set_stock"
    """Record local stock in hand."""

    # Books
    VIEW_REPORTS = "view_reports"
    """DRE, trial balance, control panel."""

    # System
    RUN_SCHEDULER = "run_scheduler"
    VIEW_AUDIT = "view_audit"


# The frozen matrix: role → allowed actions
_ROLE_MATRIX: dict[Role, frozenset[Action]] = {
    Role.ADMIN: frozenset(Action),  # the owner: everything
    Role.OPERADOR: frozenset({
        Action.PDV_SELL,
        Action.PDV_CASH_SESSION,
        Action.VIEW_STOCK,
        Action.SET_STOCK,
        Action.VIEW_PRODUCTS,
    }),
    Role.CONTADOR: frozenset({
        Action.VIEW_REPORTS,
        Action.VIEW_ORDERS,
        Action.VIEW_PRODUCTS,
    }),
}


@dataclass(frozen=True)
class Decision:
    """One authorization check — allowed or the exact reason."""

    allowed: bool
    action: str
    role: str = ""
    reason: str = ""

    @classmethod
    def granted(cls, action: Action) -> "Decision":
        return Decision(allowed=True, action=action.value)

    @classmethod
    def denied(cls, action: Action, reason: str, role: str = "") -> "Decision":
        return Decision(
            allowed=False, action=action.value, role=role, reason=reason
        )


def allowed_actions(role: str) -> frozenset[Action]:
    """The actions one role may perform (for the panel to hide buttons).

    Unknown roles get NOTHING — deny by default, always.
    """
    try:
        key = Role(role)
    except ValueError:
        return frozenset()
    return _ROLE_MATRIX.get(key, frozenset())


def can(user: User, action: Action) -> bool:
    """Pure check: active user with a role that allows the action."""
    if not user.active:
        return False
    return action in allowed_actions(user.role)


def authorize(user: User, action: Action) -> Decision:
    """The full ROLE wall — returns a Decision with the exact reason."""
    if not user.active:
        return Decision.denied(action, "user is deactivated", user.role)
    if action not in allowed_actions(user.role):
        return Decision.denied(action, "role does not allow this action", user.role)
    return Decision.granted(action)


class ForbiddenError(Exception):
    """403: the session is valid but the role does not allow this."""

    def __init__(self, decision: Decision) -> None:
        self.decision = decision
        super().__init__(
            f"role '{decision.role}' cannot perform '{decision.action}': "
            f"{decision.reason}"
        )


def require(user: User, action: Action) -> None:
    """Raise ForbiddenError unless the role allows the action.

    The API layer calls this BEFORE touching any repository; the
    tenant wall is enforced by the tenant-scoped repositories.
    """
    decision = authorize(user, action)
    if not decision.allowed:
        raise ForbiddenError(decision)
