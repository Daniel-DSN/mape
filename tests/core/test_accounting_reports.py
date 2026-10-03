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
