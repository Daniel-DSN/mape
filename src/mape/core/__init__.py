"""Mape core — the pure heart: formula + laws + verdict + pipeline.

Public API. Everything here is I/O-free and fully testable without
infrastructure: the same inputs always produce the same outputs.
"""

from .checkpoint import Checkpoint, Verdict, evaluate_checkpoint
from .contracts import (
    OrderEvent,
    ShipmentEvent,
    CommissionQuotePort,
    ShippingQuotePort,
    SupplierCatalogPort,
)
from .formula import (
    MarginBreakdown,
    PricingInputs,
    PricingScenario,
    ReturnImpact,
    ReturnInputs,
    SaleSnapshot,
    allocate_pack_shipping,
    compare_pricing_strategies,
    compute_margin,
    compute_return,
    minimum_viable_price,
)
from .laws import ALL_LAWS, MarginFloors, VerdictAction, Violation
from .money import format_brl, from_cents, to_cents
from .accounting import (
    Account,
    IncomeStatement,
    Posting,
    account_balance,
    income_statement,
    is_balanced,
    posting_return,
    posting_sale,
    posting_settlement,
)
from .pipeline import (
    Event,
    ProductState,
    Stage,
    TRANSITIONS,
    destination_of,
    transition_valid,
    valid_events_from,
)

__all__ = [
    # formula
    "SaleSnapshot", "MarginBreakdown", "compute_margin",
    "PricingInputs", "minimum_viable_price",
    "ReturnInputs", "ReturnImpact", "compute_return",
    "allocate_pack_shipping",
    "PricingScenario", "compare_pricing_strategies",
    # laws
    "ALL_LAWS", "MarginFloors", "VerdictAction", "Violation",
    # checkpoint
    "Checkpoint", "Verdict", "evaluate_checkpoint",
    # pipeline
    "Stage", "Event", "ProductState", "TRANSITIONS",
    "transition_valid", "destination_of", "valid_events_from",
    # contracts
    "OrderEvent", "ShipmentEvent",
    "CommissionQuotePort", "ShippingQuotePort", "SupplierCatalogPort",
    # accounting
    "Account", "Posting", "IncomeStatement",
    "posting_sale", "posting_settlement", "posting_return",
    "account_balance", "income_statement", "is_balanced",
    # money
    "to_cents", "from_cents", "format_brl",
]
