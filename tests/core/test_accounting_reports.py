"""Tests for accounting period reports and the trial balance.

Covers:
1. Posting date filtering (inclusive range)
2. Undated postings count in every period
3. DRE restricted to a period
4. Trial balance: every account, debit/credit totals
5. Zero-sum invariant (double entry)
6. Multi-period books: same ledger, different DREs
"""

from mape.core.accounting import (
    Account,
    Posting,
    income_statement_for_period,
    is_balanced,
    posting_sale,
    postings_in_period,
    trial_balance,
    trial_balance_is_zero,
)
from mape.core.formula import SaleSnapshot, compute_margin


def make_sale_posting(price=2000, cost=1200, date=""):
    """A typical sale posting with an optional date."""
    breakdown = compute_margin(SaleSnapshot(
        sku="MUG-01", channel="mkt",
        unit_price_cents=price, unit_cost_cents=cost,
    ))
    posting = posting_sale(breakdown, "MUG-01")
    if not date:
        return posting
    # Rebuild with the date attached
    return Posting(
        description=posting.description,
        lines=posting.lines,
        posted_at=date,
    )


class TestPeriodFilter:
    def test_inclusive_range(self):
        postings = [
            make_sale_posting(date="2026-01-15"),
            make_sale_posting(date="2026-02-15"),
            make_sale_posting(date="2026-03-15"),
        ]
        in_feb = postings_in_period(postings, "2026-02-01", "2026-02-28")
        assert len(in_feb) == 1

    def test_boundary_dates_included(self):
        postings = [
            make_sale_posting(date="2026-02-01"),
            make_sale_posting(date="2026-02-28"),
        ]
        in_feb = postings_in_period(postings, "2026-02-01", "2026-02-28")
        assert len(in_feb) == 2

    def test_undated_postings_always_count(self):
        postings = [make_sale_posting(), make_sale_posting(date="2026-05-05")]
        # Query any period; the undated one is always included
        result = postings_in_period(postings, "1999-01-01", "1999-12-31")
        assert len(result) == 1

    def test_empty_period(self):
        postings = [make_sale_posting(date="2026-01-15")]
        assert postings_in_period(postings, "2027-01-01", "2027-12-31") == []


class TestPeriodDRE:
    def test_dre_january_excludes_february(self):
        jan = make_sale_posting(price=10000, cost=5000, date="2026-01-15")
        feb = make_sale_posting(price=20000, cost=8000, date="2026-02-15")
        postings = [jan, feb]

        dre_jan = income_statement_for_period(postings, "2026-01-01", "2026-01-31")
        dre_feb = income_statement_for_period(postings, "2026-02-01", "2026-02-28")
        dre_year = income_statement_for_period(postings, "2026-01-01", "2026-12-31")

        assert dre_jan.revenue_cents == 10000
        assert dre_feb.revenue_cents == 20000
        assert dre_year.revenue_cents == 30000

    def test_dre_costs_split_by_period(self):
        jan = make_sale_posting(price=10000, cost=5000, date="2026-01-15")
        feb = make_sale_posting(price=20000, cost=8000, date="2026-02-15")
        postings = [jan, feb]

        dre_jan = income_statement_for_period(postings, "2026-01-01", "2026-01-31")
        assert dre_jan.cost_of_goods_cents == 5000
        assert dre_jan.gross_profit_cents == 5000

    def test_empty_period_zero_dre(self):
        dre = income_statement_for_period([], "2026-01-01", "2026-01-31")
        assert dre.revenue_cents == 0
        assert dre.net_profit_cents == 0


class TestTrialBalance:
    def test_lists_every_account(self):
        postings = [make_sale_posting()]
        balances = trial_balance(postings)
        accounts = {tb.account for tb in balances}
        # The sale posting touches receivable, revenue, COGS, inventory
        assert Account.RECEIVABLE in accounts
        assert Account.REVENUE in accounts
        assert Account.COST_OF_GOODS in accounts
        assert Account.INVENTORY in accounts

    def test_debits_equal_credits_globally(self):
        postings = [make_sale_posting(), make_sale_posting(price=9999, cost=1234)]
        assert trial_balance_is_zero(postings)

    def test_balance_signs(self):
        postings = [make_sale_posting()]
        balances = {tb.account: tb for tb in trial_balance(postings)}
        # RECEIVABLE was debited (sale to collect) → positive balance
        assert balances[Account.RECEIVABLE].balance_cents > 0
        # REVENUE is credit nature → negative balance
        assert balances[Account.REVENUE].balance_cents < 0

    def test_empty_books(self):
        assert trial_balance([]) == []
        assert trial_balance_is_zero([])

    def test_trial_balance_is_also_balanced(self):
        postings = [make_sale_posting()]
        # Both invariants must hold simultaneously
        assert is_balanced(postings)
        assert trial_balance_is_zero(postings)


class TestAcquisitionPosting:
    """The supplier chain gets PAID — every layer with its own account."""

    def test_every_layer_debits_and_cash_credits(self):
        from mape.core.accounting import (
            Account, posting_acquisition, income_statement, trial_balance,
        )

        posting = posting_acquisition(
            product_cents=4444, freight_cents=2000,
            fx_fee_cents=44, transfer_fee_cents=1500, import_tax_cents=700,
            order_id="DS-77",
        )
        # debits = 44.44 + 20.00 + 0.44 + 15.00 + 7.00 = 86.88 = landed
        dre = income_statement([posting])
        assert dre.cost_of_goods_cents == 4444
        assert dre.shipping_cents == 2000
        assert dre.fx_fee_cents == 44
        assert dre.transfer_fee_cents == 1500
        assert dre.import_tax_cents == 700
        assert dre.acquisition_fee_cents == 2244
        # the zero-sum invariant holds ACROSS accounts: Σ debits = Σ credits
        tbs = list(trial_balance([posting]))
        assert sum(t.debit_total_cents for t in tbs) == \
            sum(t.credit_total_cents for t in tbs)

    def test_zero_layers_leave_them_out(self):
        from mape.core.accounting import (
            Account, posting_acquisition, income_statement,
        )

        posting = posting_acquisition(
            product_cents=1000, freight_cents=0, order_id="DS-78",
        )
        dre = income_statement([posting])
        assert dre.fx_fee_cents == 0
        assert dre.acquisition_fee_cents == 0
        assert dre.net_profit_cents == -1000  # cost only, honest DRE


class TestReconciliationPostings:
    """The books true-up: real charge vs estimate; the dropship sale
    never had stock."""

    def test_paying_more_debits_cogs(self):
        from mape.core.accounting import (
            posting_acquisition_adjustment, Account,
        )

        posting = posting_acquisition_adjustment("DS-1", 578)
        debits = [(l.account, l.amount_cents) for l in posting.lines if l.is_debit]
        credits = [(l.account, l.amount_cents) for l in posting.lines if not l.is_debit]
        assert debits == [(Account.COST_OF_GOODS, 578)]
        assert credits == [(Account.CASH, 578)]
        assert posting.description == "acquisition adjustment DS-1"

    def test_paying_less_reverses(self):
        from mape.core.accounting import (
            posting_acquisition_adjustment, Account,
        )

        posting = posting_acquisition_adjustment("DS-2", -300)
        debits = [(l.account, l.amount_cents) for l in posting.lines if l.is_debit]
        credits = [(l.account, l.amount_cents) for l in posting.lines if not l.is_debit]
        assert debits == [(Account.CASH, 300)]
        assert credits == [(Account.COST_OF_GOODS, 300)]

    def test_fulfillment_reversal_undoes_the_inventory_assumption(self):
        from mape.core.accounting import (
            posting_fulfillment_reversal, Account, trial_balance,
        )

        posting = posting_fulfillment_reversal("DS-3", 3479)
        debits = [(l.account, l.amount_cents) for l in posting.lines if l.is_debit]
        credits = [(l.account, l.amount_cents) for l in posting.lines if not l.is_debit]
        assert debits == [(Account.INVENTORY, 3479)]
        assert credits == [(Account.COST_OF_GOODS, 3479)]
        tbs = list(trial_balance([posting]))
        assert sum(t.debit_total_cents for t in tbs) == \
            sum(t.credit_total_cents for t in tbs)


class TestCancellationPostings:
    """Compra e cancelamento automáticos — o unwind como partidas."""

    def test_purchase_cancellation_keeps_the_cash(self):
        from mape.core.accounting import (
            posting_purchase_cancellation, Account,
        )

        posting = posting_purchase_cancellation("8214860837765079", 3797)
        debits = [(l.account, l.amount_cents) for l in posting.lines if l.is_debit]
        credits = [(l.account, l.amount_cents) for l in posting.lines if not l.is_debit]
        # não paga: o dinheiro nunca saiu — volta pro caixa
        assert debits == [(Account.CASH, 3797)]
        assert credits == [(Account.COST_OF_GOODS, 3797)]

    def test_sale_refund_returns_the_buyers_money(self):
        from mape.core.accounting import (
            posting_sale_refund, Account, trial_balance,
        )

        posting = posting_sale_refund("PDV-1", 8990)
        debits = [(l.account, l.amount_cents) for l in posting.lines if l.is_debit]
        credits = [(l.account, l.amount_cents) for l in posting.lines if not l.is_debit]
        assert debits == [(Account.REVENUE, 8990)]
        assert credits == [(Account.CASH, 8990)]
        tbs = list(trial_balance([posting]))
        assert sum(t.debit_total_cents for t in tbs) == \
            sum(t.credit_total_cents for t in tbs)
