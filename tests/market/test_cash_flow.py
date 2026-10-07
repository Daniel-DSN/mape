"""Cash flow tests — every cent accounted for, every fee itemized."""

from decimal import Decimal as D

from mape.market.cash_flow import (
    Channel,
    FEES,
    calculate_cash_flow,
    calculate_monthly_cash_flow,
)


class TestPerSaleCalculation:
    """One sale: every fee visible, nothing hidden."""

    def test_mercado_livre_full_breakdown(self):
        """Vende R$ 50 no ML, custo fornecedor R$ 12."""
        r = calculate_cash_flow(
            sale_price_cents=5000,
            supplier_cost_cents=1200,
            channel=Channel.MERCADO_LIVRE,
        )
        # Revenue side
        assert r.sale_price_cents == 5000
        assert r.marketplace_commission_cents == 700  # 14% of 5000
        assert r.payment_processing_cents == 0  # ML includes processing
        # Cost side
        assert r.supplier_cost_cents == 1200
        assert r.supplier_payment_fee_cents == 30  # 2.5% of 1200
        # Margins
        assert r.gross_margin_cents == 3800  # 5000 - 1200
        assert r.net_margin_cents == 5000 - 700 - 0 - 1200 - 30  # 3070
        assert r.net_margin_percent == D("61.40")
        # Timing
        assert r.pay_supplier_day == 0
        assert r.receive_payment_day_min == 14
        assert r.receive_payment_day_max == 21
        assert r.capital_gap_days == 21
        assert r.working_capital_cents == 1230  # 1200 + 30
        # Provisions
        assert r.return_provision_cents == 250  # 5% of 5000
        assert r.withdrawal_fee_cents == 0  # ML free withdrawal in BR
        # Final pocket
        assert r.final_pocket_cents == 3070 - 0 - 250  # 2820

    def test_aliexpress_pop_full_breakdown(self):
        """Vende R$ 50 no AliExpress POP, custo R$ 12."""
        r = calculate_cash_flow(
            sale_price_cents=5000,
            supplier_cost_cents=1200,
            channel=Channel.ALIEXPRESS_POP,
        )
        assert r.marketplace_commission_cents == 400  # 8% of 5000
        assert r.net_margin_cents == 5000 - 400 - 0 - 1200 - 30  # 3370
        # POP has withdrawal fee
        assert r.withdrawal_fee_cents > 0
        # Escrow longer on AliExpress
        assert r.receive_payment_day_max == 45
        assert r.capital_gap_days == 45

    def test_own_store_no_commission(self):
        """Sua loja: sem comissão de marketplace, mas paga processamento."""
        r = calculate_cash_flow(
            sale_price_cents=5000,
            supplier_cost_cents=1200,
            channel=Channel.OWN_STORE,
        )
        assert r.marketplace_commission_cents == 0
        assert r.payment_processing_cents == 199  # 3.99% of 5000 = 199.5 → 199
        # Own store: fast payment
        assert r.receive_payment_day_max == 3
        assert r.capital_gap_days == 3

    def test_cheap_product_margin_floor(self):
        """Produto barato: as taxas comem mais proporcionalmente."""
        r = calculate_cash_flow(
            sale_price_cents=1500,   # R$ 15
            supplier_cost_cents=400,  # R$ 4
            channel=Channel.MERCADO_LIVRE,
        )
        # Commission is 14% of 1500 = 210
        assert r.marketplace_commission_cents == 210
        # Net margin: 1500 - 210 - 0 - 400 - 10 = 880
        assert r.net_margin_cents == 880

    def test_negative_margin_when_price_too_low(self):
        """Preço abaixo do custo = prejuízo (o sistema mostra honestamente)."""
        r = calculate_cash_flow(
            sale_price_cents=1000,   # vende a R$ 10
            supplier_cost_cents=1200,  # custa R$ 12
            channel=Channel.MERCADO_LIVRE,
        )
        assert r.net_margin_cents < 0
        assert r.final_pocket_cents < 0

    def test_freight_joins_the_landed_cost(self):
        """The REAL quoted freight (ds.freight.query) lands in the cost:
        the product cost stays identifiable, the fee applies to the
        landed total, and the margins drop by freight + its fee delta."""
        base = calculate_cash_flow(5000, 1200, Channel.MERCADO_LIVRE)
        with_freight = calculate_cash_flow(
            5000, 1200, Channel.MERCADO_LIVRE, freight_cents=300,
        )
        assert with_freight.supplier_cost_cents == 1200   # product only
        assert with_freight.freight_cents == 300          # the real quote
        assert with_freight.landed_cost_cents == 1500     # product + freight
        # 2.5% now applies to the LANDED cost: 37 (not 30)
        assert with_freight.supplier_payment_fee_cents == 37
        assert with_freight.gross_margin_cents == base.gross_margin_cents - 300
        # net: −300 freight and −7 extra fee
        assert with_freight.net_margin_cents == base.net_margin_cents - 307
        # working capital fronts the landed cost + its fee
        assert with_freight.working_capital_cents == 1537

    def test_zero_freight_never_changes_the_old_numbers(self):
        """Backward compatibility: freight omitted (or zero) keeps the
        exact pre-freight result."""
        base = calculate_cash_flow(5000, 1200, Channel.MERCADO_LIVRE)
        explicit = calculate_cash_flow(
            5000, 1200, Channel.MERCADO_LIVRE, freight_cents=0,
        )
        assert base.landed_cost_cents == 1200
        assert base.freight_cents == 0
        assert explicit.net_margin_cents == base.net_margin_cents
        assert explicit.final_pocket_cents == base.final_pocket_cents


class TestMonthlyCashFlow:
    """The business view: 100 sales/month."""

    def test_monthly_ml_100_sales(self):
        m = calculate_monthly_cash_flow(
            sale_price_cents=5000,
            supplier_cost_cents=1200,
            monthly_sales=100,
            channel=Channel.MERCADO_LIVRE,
        )
        assert m["total_revenue_cents"] == 500000
        assert m["total_net_cents"] == m["per_sale"].final_pocket_cents * 100
        # Working capital: ~17.5 days of supplier costs
        assert m["working_capital_needed_cents"] > 0
        assert m["avg_escrow_days"] == 17  # (14+21)/2

    def test_working_capital_scales_with_gap(self):
        """POP (60d gap) needs MORE capital than own store (3d gap)."""
        m_pop = calculate_monthly_cash_flow(
            5000, 1200, 100, Channel.ALIEXPRESS_POP,
        )
        m_store = calculate_monthly_cash_flow(
            5000, 1200, 100, Channel.OWN_STORE,
        )
        # POP needs more because escrow is longer
        assert m_pop["working_capital_needed_cents"] > m_store["working_capital_needed_cents"]

    def test_roi_calculated(self):
        m = calculate_monthly_cash_flow(
            5000, 1200, 100, Channel.MERCADO_LIVRE,
        )
        # ROI > 100% means you more than double your supplier investment
        assert float(m["roi_percent"]) > 100

    def test_monthly_freight_lands_in_cost_and_capital(self):
        """The monthly view fronts the LANDED cost: freight increases
        both the supplier cost total and the working capital."""
        base = calculate_monthly_cash_flow(
            5000, 1200, 100, Channel.MERCADO_LIVRE,
        )
        with_freight = calculate_monthly_cash_flow(
            5000, 1200, 100, Channel.MERCADO_LIVRE, freight_cents=300,
        )
        # (1200 + 300 + 2.5% of 1500) × 100 sales
        assert with_freight["total_supplier_cost_cents"] == 1537 * 100
        assert with_freight["total_supplier_cost_cents"] \
            > base["total_supplier_cost_cents"]
        assert with_freight["working_capital_needed_cents"] \
            > base["working_capital_needed_cents"]


class TestFeeTableIntegrity:
    def test_ml_commission_14_percent(self):
        assert FEES[Channel.MERCADO_LIVRE]["commission_percent"] == D("14")

    def test_pop_commission_8_percent(self):
        assert FEES[Channel.ALIEXPRESS_POP]["commission_percent"] == D("8")

    def test_own_store_no_commission(self):
        assert FEES[Channel.OWN_STORE]["commission_percent"] == D("0")

    def test_escrow_periods_different(self):
        assert FEES[Channel.OWN_STORE]["escrow_days_max"] < FEES[Channel.MERCADO_LIVRE]["escrow_days_max"]
        assert FEES[Channel.MERCADO_LIVRE]["escrow_days_max"] < FEES[Channel.ALIEXPRESS_POP]["escrow_days_max"]


class TestSummary:
    def test_summary_readable(self):
        r = calculate_cash_flow(5000, 1200, Channel.MERCADO_LIVRE)
        text = r.summary
        assert "Vende R$ 50.00" in text
        assert "Custa R$ 12.00" in text
        assert "Bolso" in text
