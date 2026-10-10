"""Accounting — double-entry bookkeeping: the books always balance.

Every economic event in Mape becomes a Posting: a set of debit and
credit lines on named accounts that MUST sum to zero. If they do not,
the Posting refuses to exist (raises on construction).

This is the module that turns computed margins into RECORDED truth:
the checkpoint judges, the accounting remembers.

Why double-entry
---------------
It is mathematically impossible to lie: every gain has a source, every
loss has a destination. A single-entry ledger can be wrong without
anyone noticing; a double-entry ledger breaks loudly.

Standard postings for the product lifecycle:
  sale        → revenue + COGS + channel expenses (all balanced)
  settlement  → cash in, receivable cleared
  return      → the reversal + the return losses
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from enum import Enum
from typing import Iterator


class Account(str, Enum):
    """The chart of accounts — what exists in this business."""

    CASH = "cash"
    """Money in hand (bank balance)."""

    RECEIVABLE = "receivable"
    """Money the channel owes you (settlement pending)."""

    INVENTORY = "inventory"
    """Goods at cost value."""

    REVENUE = "revenue"
    """Sales — credit nature."""

    COST_OF_GOODS = "cost_of_goods"
    """What the goods cost you — debit nature."""

    COMMISSION_EXPENSE = "commission_expense"
    """The channel's cut — debit nature."""

    PAYMENT_FEE_EXPENSE = "payment_fee_expense"
    """The acquirer's cut (maquininha): debit/credit installments — debit nature."""

    SHIPPING_EXPENSE = "shipping_expense"
    """Delivery costs absorbed by the seller — debit nature."""

    TAX_EXPENSE = "tax_expense"
    """The state's share — debit nature."""

    RETURN_LOSS = "return_loss"
    """Damage from returns (non-resellable goods, lost fees) — debit."""

    FX_FEE_EXPENSE = "fx_fee_expense"
    """The bank/card conversion spread on supplier payments — debit."""

    TRANSFER_FEE_EXPENSE = "transfer_fee_expense"
    """The FIXED cost of MOVING money to the supplier (wire/
    Payoneer/boleto) — debit."""

    IMPORT_TAX_EXPENSE = "import_tax_expense"
    """Import duties/taxes paid at destination (AE's
    estimated_import_charges) — debit."""


_DEBIT_NATURE = {
    Account.CASH: True,
    Account.RECEIVABLE: True,
    Account.INVENTORY: True,
    Account.COST_OF_GOODS: True,
    Account.COMMISSION_EXPENSE: True,
    Account.SHIPPING_EXPENSE: True,
    Account.TAX_EXPENSE: True,
    Account.RETURN_LOSS: True,
    Account.FX_FEE_EXPENSE: True,
    Account.TRANSFER_FEE_EXPENSE: True,
    Account.IMPORT_TAX_EXPENSE: True,
    Account.REVENUE: False,
}


@dataclass(frozen=True)
class PostingLine:
    """One leg of a posting: which account moves, how much, which way."""

    account: Account
    amount_cents: int
    is_debit: bool

    def __post_init__(self) -> None:
        if self.amount_cents < 0:
            raise ValueError(
                f"posting line amount must be >= 0, got {self.amount_cents}"
            )


@dataclass(frozen=True)
class Posting:
    """A double-entry posting — the atomic unit of the books.

    The balance rule is enforced at construction: if debits do not
    equal credits, the Posting raises and refuses to exist.
    """

    description: str
    lines: tuple[PostingLine, ...]
    posted_at: str = ""
    """ISO date (YYYY-MM-DD); empty = undated (counts in any period)."""

    def __post_init__(self) -> None:
        if not self.lines:
            raise ValueError(f"posting '{self.description}' has no lines")
        debit_total = sum(
            line.amount_cents for line in self.lines if line.is_debit
        )
        credit_total = sum(
            line.amount_cents for line in self.lines if not line.is_debit
        )
        if debit_total != credit_total:
            raise ValueError(
                f"unbalanced posting '{self.description}': "
                f"debits {debit_total} != credits {credit_total}"
            )

    @classmethod
    def build(
        cls,
        description: str,
        debits: list[tuple[Account, int]],
        credits: list[tuple[Account, int]],
    ) -> "Posting":
        """Convenience constructor from (account, amount) pairs.

        Zero-amount lines are skipped: they carry no economic meaning.
        """
        lines: list[PostingLine] = []
        for account, amount in debits:
            if amount > 0:
                lines.append(PostingLine(account, amount, True))
        for account, amount in credits:
            if amount > 0:
                lines.append(PostingLine(account, amount, False))
        return cls(description, tuple(lines))

    def lines_for(self, account: Account) -> Iterator[PostingLine]:
        for line in self.lines:
            if line.account == account:
                yield line


# ---------------------------------------------------------------------------
# Posting builders — one per lifecycle event, all balanced by construction
# ---------------------------------------------------------------------------


def posting_sale(breakdown, sku: str) -> Posting:
    """The sale posting: revenue recognized, goods out, fees recorded.

    Mirrors the real settlement flow (research: the channel holds the
    money and deducts fees before releasing the net):

      Debit RECEIVABLE (gross)     the channel owes you the full price
      Credit REVENUE (gross)       the sale is recognized

      Debit COST_OF_GOODS          the goods leave at cost
      Credit INVENTORY             inventory decreases

      Debit COMMISSION_EXPENSE     the channel's cut
      Credit RECEIVABLE            reduces what the channel pays you

      Debit SHIPPING_EXPENSE       the freight you absorb (if any)
      Credit RECEIVABLE            reduces what the channel pays you
    """
    channel_fees = breakdown.commission_cents + breakdown.flat_fee_cents
    shipping_absorbed = max(breakdown.net_shipping_cents, 0)
    return Posting.build(
        f"sale {sku}",
        debits=[
            (Account.RECEIVABLE, breakdown.gross_revenue_cents),
            (Account.COST_OF_GOODS, breakdown.cost_of_goods_cents),
            (Account.COMMISSION_EXPENSE, channel_fees),
            (Account.SHIPPING_EXPENSE, shipping_absorbed),
        ],
        credits=[
            (Account.REVENUE, breakdown.gross_revenue_cents),
            (Account.INVENTORY, breakdown.cost_of_goods_cents),
            (Account.RECEIVABLE, channel_fees),
            (Account.RECEIVABLE, shipping_absorbed),
        ],
    )


def posting_acquisition(
    product_cents: int,
    freight_cents: int,
    fx_fee_cents: int = 0,
    transfer_fee_cents: int = 0,
    import_tax_cents: int = 0,
    order_id: str = "",
) -> Posting:
    """The acquisition posting: the supplier chain gets PAID.

    The dropship order's real costs leave the account — every layer
    with its own address (the landed total is never a single blob):

      Debit  COST_OF_GOODS         the product (converted, books' ccy)
      Debit  SHIPPING_EXPENSE      the REAL quoted freight
      Debit  FX_FEE_EXPENSE        the conversion spread (câmbio)
      Debit  TRANSFER_FEE_EXPENSE  the bank/wire fixed fee
      Debit  IMPORT_TAX_EXPENSE    duties paid at destination
      Credit CASH                  the landed total

    Balance proof: debits = product + freight + fees = landed
                   credits = landed ✓
    """
    landed = (
        product_cents + freight_cents
        + fx_fee_cents + transfer_fee_cents + import_tax_cents
    )
    debits = [(Account.COST_OF_GOODS, product_cents)]
    if freight_cents:
        debits.append((Account.SHIPPING_EXPENSE, freight_cents))
    if fx_fee_cents:
        debits.append((Account.FX_FEE_EXPENSE, fx_fee_cents))
    if transfer_fee_cents:
        debits.append((Account.TRANSFER_FEE_EXPENSE, transfer_fee_cents))
    if import_tax_cents:
        debits.append((Account.IMPORT_TAX_EXPENSE, import_tax_cents))
    return Posting.build(
        f"acquisition {order_id}".strip(),
        debits=debits,
        credits=[(Account.CASH, landed)],
    )


def posting_settlement(net_received_cents: int, sku: str) -> Posting:
    """The settlement posting: the channel releases the net.

    The net is what the channel ACTUALLY deposits in your account:
    gross revenue minus commission, flat fee and absorbed shipping.
    """
    return Posting.build(
        f"settlement {sku}",
        debits=[(Account.CASH, net_received_cents)],
        credits=[(Account.RECEIVABLE, net_received_cents)],
    )


def posting_counter_sale(
    net_revenue_cents: int,
    payment_fee_cents: int,
    total_cost_cents: int,
    sale_id: str,
) -> Posting:
    """The counter sale posting: one entry for the whole cart.

    The counter differs from the marketplace flow: there is no
    receivable (money changes hands immediately) and the acquirer's
    fee (maquininha) is a NEW expense the formula already knows:

      Debit  CASH                  what actually entered (net − fee)
      Debit  PAYMENT_FEE_EXPENSE   the acquirer's cut
      Credit REVENUE               revenue recognized at net (discount
                                   is never revenue — honesty first)

      Debit  COST_OF_GOODS         the goods leave at cost
      Credit INVENTORY             inventory decreases

    Balance proof: debits = (net − fee) + fee + cost = net + cost
                   credits = net + cost ✓
    """
    net = net_revenue_cents - payment_fee_cents
    return Posting.build(
        f"counter sale {sale_id}",
        debits=[
            (Account.CASH, net),
            (Account.PAYMENT_FEE_EXPENSE, payment_fee_cents),
            (Account.COST_OF_GOODS, total_cost_cents),
        ],
        credits=[
            (Account.REVENUE, net_revenue_cents),
            (Account.INVENTORY, total_cost_cents),
        ],
    )


def posting_return(impact, breakdown, sku: str) -> Posting:
    """The return posting: the sale reversed + the damage recorded.

    Mirrors what actually happens (research: the channel reverses the
    fees and refunds the buyer; the return shipping is a new cost):

      Debit REVENUE (gross)           the sale un-happens
      Credit RECEIVABLE (gross)       the buyer gets the refund

      Debit INVENTORY (cost)          goods come back (if resellable)
      Credit COST_OF_GOODS (cost)     the expense reverses

      Debit RECEIVABLE (fees)         fees are refunded to the seller
      Credit COMMISSION_EXPENSE       the expense reverses

      Debit RETURN_LOSS               the damage (shipping + write-offs)
      Credit CASH                     someone pays for the return
    """
    channel_fees = breakdown.commission_cents + breakdown.flat_fee_cents
    resellable_value = (
        breakdown.cost_of_goods_cents if impact.inventory_loss_cents == 0 else 0
    )
    fees_refunded = channel_fees if impact.commission_loss_cents == 0 else 0

    return Posting.build(
        f"return {sku}",
        debits=[
            (Account.REVENUE, breakdown.gross_revenue_cents),
            (Account.INVENTORY, resellable_value),
            (Account.RECEIVABLE, fees_refunded),
            (Account.RETURN_LOSS, impact.net_cost_cents),
        ],
        credits=[
            (Account.RECEIVABLE, breakdown.gross_revenue_cents),
            (Account.COST_OF_GOODS, resellable_value),
            (Account.COMMISSION_EXPENSE, fees_refunded),
            (Account.CASH, impact.net_cost_cents),
        ],
    )


# ---------------------------------------------------------------------------
# Reports — the books speak
# ---------------------------------------------------------------------------


def account_balance(postings: list[Posting], account: Account) -> int:
    """The balance of one account in cents (debit-positive)."""
    balance = 0
    for posting in postings:
        for line in posting.lines_for(account):
            balance += line.amount_cents if line.is_debit else -line.amount_cents
    return balance


def is_balanced(postings: list[Posting]) -> bool:
    """Trial balance: the sum of ALL accounts must be zero.

    This is the double-entry proof: if the books are internally
    consistent, every debit has a matching credit somewhere.
    """
    return sum(
        account_balance(postings, account) for account in Account
    ) == 0


@dataclass(frozen=True)
class IncomeStatement:
    """The income statement (DRE) derived from the postings."""

    revenue_cents: int
    cost_of_goods_cents: int
    commission_cents: int
    shipping_cents: int
    payment_fee_cents: int = 0
    return_loss_cents: int = 0
    tax_cents: int = 0
    fx_fee_cents: int = 0
    """The conversion spread on supplier payments (câmbio)."""
    transfer_fee_cents: int = 0
    """The bank cost of MOVING money to the supplier."""
    import_tax_cents: int = 0
    """Import duties/taxes paid at destination."""

    @property
    def gross_profit_cents(self) -> int:
        return self.revenue_cents - self.cost_of_goods_cents

    @property
    def acquisition_fee_cents(self) -> int:
        """The world's cut on the acquisition chain: câmbio + tarifas
        bancárias + importação — one visible DRE line."""
        return (
            self.fx_fee_cents
            + self.transfer_fee_cents
            + self.import_tax_cents
        )

    @property
    def net_profit_cents(self) -> int:
        return (
            self.revenue_cents
            - self.cost_of_goods_cents
            - self.commission_cents
            - self.shipping_cents
            - self.payment_fee_cents
            - self.return_loss_cents
            - self.tax_cents
            - self.fx_fee_cents
            - self.transfer_fee_cents
            - self.import_tax_cents
        )

    @property
    def net_margin_percent(self) -> str:
        if self.revenue_cents <= 0:
            return "0.00"
        from decimal import Decimal

        pct = (
            Decimal(self.net_profit_cents)
            / Decimal(self.revenue_cents)
            * 100
        ).quantize(Decimal("0.01"))
        return str(pct)


def income_statement(postings: list[Posting]) -> IncomeStatement:
    """Derive the income statement from the ledger.

    Revenue and COGS are credit/debit natures respectively: revenue
    contributes with a NEGATIVE balance (credit nature), expenses with
    POSITIVE. The income statement flips them to human convention.
    """
    return IncomeStatement(
        revenue_cents=-account_balance(postings, Account.REVENUE),
        cost_of_goods_cents=account_balance(postings, Account.COST_OF_GOODS),
        commission_cents=account_balance(postings, Account.COMMISSION_EXPENSE),
        shipping_cents=account_balance(postings, Account.SHIPPING_EXPENSE),
        payment_fee_cents=account_balance(postings, Account.PAYMENT_FEE_EXPENSE),
        return_loss_cents=account_balance(postings, Account.RETURN_LOSS),
        tax_cents=account_balance(postings, Account.TAX_EXPENSE),
        fx_fee_cents=account_balance(postings, Account.FX_FEE_EXPENSE),
        transfer_fee_cents=account_balance(postings, Account.TRANSFER_FEE_EXPENSE),
        import_tax_cents=account_balance(postings, Account.IMPORT_TAX_EXPENSE),
    )


# ---------------------------------------------------------------------------
# Period reports: DRE by period and the trial balance
# ---------------------------------------------------------------------------


def postings_in_period(
    postings: list[Posting], start: str, end: str
) -> list[Posting]:
    """Filter postings to a date range (inclusive, ISO YYYY-MM-DD).

    Undated postings (posted_at == "") always count: the books were
    written without a date, so we cannot exclude them from history.
    """
    return [
        p for p in postings
        if not p.posted_at or start <= p.posted_at <= end
    ]


def income_statement_for_period(
    postings: list[Posting], start: str, end: str
) -> IncomeStatement:
    """The DRE restricted to one period (e.g., one month or quarter)."""
    return income_statement(postings_in_period(postings, start, end))


@dataclass(frozen=True)
class TrialBalance:
    """Every account with its debit/credit totals and final balance."""

    account: Account
    debit_total_cents: int
    credit_total_cents: int

    @property
    def balance_cents(self) -> int:
        """Positive = debit nature; negative = credit nature."""
        return self.debit_total_cents - self.credit_total_cents


def trial_balance(postings: list[Posting]) -> list[TrialBalance]:
    """Sum every account's debits and credits — the classic balancete.

    The sanity invariant: sum of all balances is zero (double entry).
    """
    debits: dict[Account, int] = defaultdict(int)
    credits: dict[Account, int] = defaultdict(int)

    for posting in postings:
        for line in posting.lines:
            if line.is_debit:
                debits[line.account] += line.amount_cents
            else:
                credits[line.account] += line.amount_cents

    all_accounts = sorted(set(debits) | set(credits), key=lambda a: a.value)
    return [
        TrialBalance(
            account=account,
            debit_total_cents=debits[account],
            credit_total_cents=credits[account],
        )
        for account in all_accounts
    ]


def trial_balance_is_zero(postings: list[Posting]) -> bool:
    """The books balance if the sum of all account balances is zero."""
    return sum(tb.balance_cents for tb in trial_balance(postings)) == 0


def posting_acquisition_adjustment(order_id: str, delta_cents: int) -> Posting:
    """The real charge ≠ the composed estimate — the books true-up.

    The order.get amount is the TRUTH after ds.order.create; the
    composition at placement was the best live estimate. delta > 0
    means the supplier charges MORE than the books recorded:

      Debit  COST_OF_GOODS  delta     (the acquisition cost rises)
      Credit CASH           delta     (the payment rises)

    A negative delta reverses both — same entry, opposite legs.
    """
    delta = abs(int(delta_cents))
    if int(delta_cents) >= 0:
        debits, credits = (
            [(Account.COST_OF_GOODS, delta)],
            [(Account.CASH, delta)],
        )
    else:
        debits, credits = (
            [(Account.CASH, delta)],
            [(Account.COST_OF_GOODS, delta)],
        )
    return Posting.build(
        f"acquisition adjustment {order_id}".strip(),
        debits=debits, credits=credits,
    )


def posting_fulfillment_reversal(
    order_id: str, catalog_cost_cents: int,
) -> Posting:
    """The dropship sale never touched inventory — undo the assumption.

    The sale-time posting recognized COGS at CATALOG cost crediting
    INVENTORY (the counter/marketplace flow assumes goods from
    stock). A dropship-fulfilled sale buys AFTER selling: no stock
    ever existed. This reversal cancels the assumption, leaving the
    REAL acquisition as the only COGS:

      Debit  INVENTORY        catalog cost  (the stock it never had)
      Credit COST_OF_GOODS   catalog cost   (the assumed COGS undone)

    With the acquisition posting standing, the net COGS = what the
    supplier actually charged — one mug, one cost.
    """
    return Posting.build(
        f"dropship fulfillment {order_id}".strip(),
        debits=[(Account.INVENTORY, catalog_cost_cents)],
        credits=[(Account.COST_OF_GOODS, catalog_cost_cents)],
    )


def posting_purchase_cancellation(order_id: str, acquisition_cents: int) -> Posting:
    """The purchase is undone — the books follow reality.

    An unpaid, cancelled supplier order never moved money: the
    acquisition entries (estimate + adjustment) reverse here in one
    place:

      Debit  CASH           acquisition total  (the money stays)
      Credit COST_OF_GOODS  acquisition total  (the cost never existed)
    """
    return Posting.build(
        f"order cancellation {order_id}".strip(),
        debits=[(Account.CASH, acquisition_cents)],
        credits=[(Account.COST_OF_GOODS, acquisition_cents)],
    )


def posting_sale_refund(order_id: str, revenue_cents: int) -> Posting:
    """The sale unwinds — the buyer's money goes back.

      Debit  REVENUE  revenue   (it is no longer revenue)
      Credit CASH     revenue   (the refund)
    """
    return Posting.build(
        f"sale cancellation {order_id}".strip(),
        debits=[(Account.REVENUE, revenue_cents)],
        credits=[(Account.CASH, revenue_cents)],
    )
