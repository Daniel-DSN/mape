"""Benchmark tests — the law against the competition.

Tabela: caneca custo R$ 12,00; envio internacional R$ 19,90 absoluto
(o AliExpress entrega); frete a cargo do comprador aqui.
"""

from decimal import Decimal as D

from mape.market.benchmark import CompetitiveVerdict, benchmark_product


# O cenário base: produto custa 1200, comissão 14%, frete 1990
# mínimo viável calculado pela fórmula ≈ 4493 (como em todos os testes)

def make(cust=1200, min_price=4493, market=None, rate=D("0.14"), ship=1990):
    return benchmark_product(
        sku="MUG-01", supplier="csv", cost_cents=cust,
        minimum_viable_price_cents=min_price,
        market_price_cents=market,
        channel_commission_rate=rate, shipping_net_cents=ship,
    )


class TestUnknownMarket:
    def test_no_market_price_measured(self):
        r = make()
        assert r.verdict == CompetitiveVerdict.UNKNOWN_MARKET
        assert r.headroom_cents is None
        assert r.margin_at_market_cents is None
        # The flagship price falls back to the floor (never below)
        assert r.flagship_price_cents == 4493


class TestAcidFloor:
    def test_market_below_minimum_cannot_compete(self):
        # Mercado vendendo caneca a R$ 35 → abaixo do nosso mínimo de R$ 44,93
        r = make(market=3500)
        assert r.verdict == CompetitiveVerdict.CANNOT_COMPETE
        assert r.headroom_cents == -993
        # E mesmo com isso, a margem sempre você pode olhar
        assert r.margin_at_market_cents < 0

    def test_exact_floor_is_tight(self):
        # Um centavo obedece, rumo ao piso.
        r = make(market=4493)
        assert r.verdict == CompetitiveVerdict.TIGHT_FLOOR
        assert r.headroom_cents == 0


class TestWinnerMargin:
    def test_market_above_floor_can_win(self):
        # Mercado a R$ 55,00: sobra headroom de R$ 10,07
        r = make(market=5500)
        assert r.verdict == CompetitiveVerdict.CAN_WIN
        assert r.headroom_cents == 1007
        # A margem no preço de mercado: 5500 - 1200 - (5500×14%) - 1990
        #                                 = 5500 - 1200 - 770 - 1990 = 1540
        assert r.margin_at_market_cents == 1540
        assert r.margin_at_market_percent > D("0")
        # Listamos pelo preço do mercado
        assert r.flagship_price_cents == 5500

    def test_huge_headroom_is_healthy(self):
        # O mercado cobra caro — a gente cobra o mercado, lucra
        r = make(market=15000)
        assert r.verdict == CompetitiveVerdict.CAN_WIN
        assert r.headroom_cents == 10507
        assert r.margin_at_market_cents == 15000 - 1200 - 2100 - 1990

    def test_hotelcode_invariant(self):
        # A lei resiste a mudanças de 1 centavo ao redor do piso.
        r = make(market=4000)  # ABAIXO do mínimo: perde
        assert r.verdict == CompetitiveVerdict.CANNOT_COMPETE
        r2 = make(market=4493)  # exato o piso: apertado
        assert r2.verdict == CompetitiveVerdict.TIGHT_FLOOR
        r3 = make(market=4494)  # 1 centavo acima: continua apertado (floor±)
        assert r3.verdict == CompetitiveVerdict.TIGHT_FLOOR
        r4 = make(market=4600)  # com folga real: ganha
        assert r4.verdict == CompetitiveVerdict.CAN_WIN


class TestBatch:
    def test_batch_sorted(self):
        from mape.market.benchmark import MarketBenchmark

        results = MarketBenchmark.batch({
            "AE-1": ("aliexpress", 400, 2000, 2200),  # perde (mercado < mínimo)
            "AE-2": ("csv", 1200, 4493, 5500),    # ganha, headroom 1007
            "AE-3": ("csv", 300, 2500, 7000),     # ganha, headroom 4500
        })
        assert len(results) == 3
        winners = MarketBenchmark.winners(results)
        # Deep room first: AE-3 (4500) antes de AE-2 (1007)
        assert winners[0].sku == "AE-3"
        assert winners[1].sku == "AE-2"
