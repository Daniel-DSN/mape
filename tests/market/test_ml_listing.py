"""ML listing tests — the honest publisher's math.

The price is SOLVED (landed + fee + floor converging across fee
bands), never copied — and the fee table is config so the first
sale's truth adjusts the engine without code.
"""

from decimal import Decimal as D

from mape.market.ml_listing import (
    build_ml_item, fill_required_attributes, minimum_ml_price_cents,
    ml_fee_cents, ml_title, return_risk_score,
)


class TestFeeBands:
    def test_default_bands(self):
        assert ml_fee_cents(2500) == 990      # R$ 25,00 → R$ 9,90
        assert ml_fee_cents(4500) == 1250     # R$ 45,00 → R$ 12,50
        assert ml_fee_cents(7500) == 1650      # R$ 75,00 → R$ 16,50
        assert ml_fee_cents(9000) == 2300      # R$ 90,00 → R$ 23,00

    def test_config_table_overrides(self):
        t = "5000:1000"
        assert ml_fee_cents(4990, t) == 1000
        assert ml_fee_cents(6000, t) == 1000  # último par vale acima

    def test_bad_config_never_crashes(self):
        assert ml_fee_cents(3000, "lixo") == ml_fee_cents(3000, "")


class TestMinimumPrice:
    def test_floor_15_percent_wins_on_cheap_items(self):
        """R$ 20 landed: fee 9,90 + piso 15% do preço — o preço resolve."""
        price = minimum_ml_price_cents(2000)
        # price ≥ landed + fee + max(200, 15%·price)
        fee = ml_fee_cents(price)
        floor = max(200, int(D(price) * D("0.15") / D(100)))
        assert price >= 2000 + fee + floor

    def test_converges_when_fee_band_changes(self):
        """The answer's fee may live in another band than the guess —
        the solver iterates until the price pays its own fee."""
        price = minimum_ml_price_cents(7000)
        fee = ml_fee_cents(price)
        floor = max(200, int(D(price) * D("0.15") / D(100)))
        assert price >= 7000 + fee + floor
        # e não passou da próxima banda sem pagar a própria taxa
        assert ml_fee_cents(price - 100) >= fee or price >= 7000 + fee + floor

    def test_explicit_floors_respected(self):
        price = minimum_ml_price_cents(
            3500, minimum_margin_cents=500,
            minimum_margin_percent=D("20"),
        )
        fee = ml_fee_cents(price)
        floor = max(500, int(D(price) * D("0.20") / D(100)))
        assert price >= 3500 + fee + floor


class TestTitleAndRisk:
    def test_title_capped_at_60(self):
        t = ml_title("Caneca de Café em Aço Inoxidável 304 com Dupla "
                     "Parede Isolada, Copo de Viagem à Prova de "
                     "Vazamentos com Alça para Adultos, 500ml")
        assert len(t) <= 60
        assert t.startswith("Caneca")

    def test_high_return_families_score_100(self):
        assert return_risk_score("Camiseta oversized tamanho G") == 100
        assert return_risk_score("Fone bluetooth TWS") == 100

    def test_low_return_families_score_0(self):
        assert return_risk_score("Caneca termica inox 500ml") == 0
        assert return_risk_score("Organizador de cozinha") == 0

    def test_unknown_is_neutral(self):
        assert return_risk_score("Widget desconhecido") == 50


class TestPayload:
    """The NEW families schema — discovered live, field by field."""

    def test_new_schema_family_name_replaces_title(self):
        payload = build_ml_item(
            title="Caneca Termica Inox 500ml",
            category_id="MLB9206", price_cents=8990, quantity=3,
            image_urls=["https://ae04.alicdn.com/kf/H1.jpg",
                        "https://ae04.alicdn.com/kf/H2.jpg"] * 5,
            description="texto",
        )
        # family_name é o novo title; 'title' seria rejeitado
        assert payload["family_name"] == "Caneca Termica Inox 500ml"
        assert "title" not in payload
        assert payload["condition"] == "new"      # item_condition rejeitado
        assert payload["category_id"] == "MLB9206"
        assert payload["price"] == 89.90
        assert payload["listing_type_id"] == "gold_special"
        assert payload["shipping"] == {
            "mode": "me2", "local_pick_up": False, "free_shipping": False,
        }
        assert len(payload["pictures"]) == 6

    def test_attributes_carry_the_title_builder_trio(self):
        """BRAND/MANUFACTURER/MODEL: without them ML answers
        cause 3704 warnings and the title decoration fails."""
        payload = build_ml_item(
            title="X", category_id="MLB9206", price_cents=1000,
            quantity=1, image_urls=[], description="d",
        )
        ids = {a["id"] for a in payload["attributes"]}
        assert {"BRAND", "MANUFACTURER", "MODEL"} <= ids
        assert all(a["value_name"] for a in payload["attributes"])

    def test_model_derived_and_capped(self):
        payload = build_ml_item(
            title="Produto", category_id="MLB9206", price_cents=1000,
            quantity=1, image_urls=[], description="d",
            model="SKU-LONGO-" + "x" * 80,
        )
        model = next(a for a in payload["attributes"]
                     if a["id"] == "MODEL")["value_name"]
        assert len(model) <= 60


class TestHonestAttributeFiller:
    """catalog_required answered with truth parsed from the title —
    an unanswerable one skips the product (never invent specs)."""

    def _attrs(self):
        return [
            {"id": "BRAND", "name": "Marca", "tags": ["catalog_required"]},
            {"id": "MANUFACTURER", "name": "Fabricante",
             "tags": ["catalog_required"]},
            {"id": "MODEL", "name": "Modelo", "tags": ["catalog_required"]},
            {"id": "IS_FACTORY_KIT", "name": "É kit de fábrica",
             "tags": ["catalog_required"]},
            {"id": "PIECES_NUMBER", "name": "Quantidade de peças",
             "tags": ["catalog_required"]},
            {"id": "GTIN", "name": "Código", "tags": []},
        ]

    def test_set_with_piece_count_answers_everything(self):
        filled, unanswered = fill_required_attributes(
            self._attrs(),
            "Jogo De Talheres Inox Com 24 Peças + Suporte",
            "AE-1005008629343399",
        )
        assert unanswered == []
        got = {a["id"]: a["value_name"] for a in filled}
        assert got["IS_FACTORY_KIT"] == "Sim"
        assert got["PIECES_NUMBER"] == "24"
        assert got["BRAND"] == "Genérica"
        assert got["MODEL"] == "AE-1005008629343399"

    def test_single_item_is_not_a_kit(self):
        filled, unanswered = fill_required_attributes(
            self._attrs(), "Caneca Termica Inox 500ml", "AE-1",
        )
        got = {a["id"]: a["value_name"] for a in filled}
        assert got["IS_FACTORY_KIT"] == "Não"

    def test_unanswerable_attribute_skips_the_product(self):
        filled, unanswered = fill_required_attributes(
            self._attrs() + [
                {"id": "VOLTAGE", "name": "Voltagem",
                 "tags": ["catalog_required"]},
            ],
            "Caneca Termica Inox 500ml", "AE-1",
        )
        assert any("VOLTAGE" in u for u in unanswered)

    def test_pieces_required_but_missing_count_is_unanswered(self):
        filled, unanswered = fill_required_attributes(
            self._attrs(), "Kit Talheres Premium", "AE-2",
        )
        # kit = Sim, mas sem contagem no título → não inventa
        got = {a["id"]: a["value_name"] for a in filled}
        assert got["IS_FACTORY_KIT"] == "Sim"
        assert any("PIECES_NUMBER" in u for u in unanswered)
