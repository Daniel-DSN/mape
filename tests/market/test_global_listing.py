"""POP payload builder — solution.product.post field contract (doc)."""

from mape.market.global_listing import (
    build_global_listing,
    generate_country_pricing_summary,
)


def _payload(**overrides) -> dict:
    kwargs = dict(
        product_title="Thermal Bottle 500ml",
        product_description="<p>Keep drinks hot</p>",
        product_id="1005005169097710",
        images=["https://g02.a.alicdn.com/kf/1.jpg"],
        category_id=200105144,
        freight_template_id=703476858,
        country_pricing={"BR": 4990, "US": 1299},
        sku_code="MAPE-097710",
        weight="0.45",
        package_length=20,
        package_width=12,
        package_height=8,
        languages=[("pt", "Garrafa Térmica", "Frete grátis")],
    )
    kwargs.update(overrides)
    return build_global_listing(**kwargs).to_post_dict()


def test_required_post_fields():
    payload = _payload()
    assert payload["weight"] == "0.45"
    assert payload["package_length"] == 20
    assert payload["package_width"] == 12
    assert payload["package_height"] == 8
    assert payload["inventory_deduction_strategy"] == "place_order_withhold"
    assert payload["freight_template_id"] == 703476858
    assert payload["language"] == "en"
    assert payload["main_image_urls_list"]


def test_category_and_unit_present_when_configured():
    payload = _payload(product_unit=100000015)
    assert payload["aliexpress_category_id"] == 200105144
    assert payload["product_unit"] == 100000015


def test_category_omitted_when_unset():
    payload = _payload(category_id=0)
    assert "aliexpress_category_id" not in payload


def test_country_prices_key_on_sku_code():
    entry = (
        _payload()["multi_country_price_configuration"]["country_price_list"][0]
        ["sku_price_by_country_list"][0]
    )
    assert entry["sku_code"] == "MAPE-097710"
    assert "sku_id" not in entry
    assert _payload()["sku_info_list"][0]["sku_code"] == "MAPE-097710"


def test_multi_language_lists_built():
    payload = _payload()
    assert payload["multi_language_subject_list"][0]["subject"] == "Garrafa Térmica"
    assert payload["multi_language_description_list"][0]["web_detail"] == "Frete grátis"


def test_pricing_summary_shows_sku_code():
    payload = build_global_listing(
        product_title="Bottle",
        product_description="d",
        product_id="1005005169097710",
        images=["https://img/1.jpg"],
        category_id=1,
        freight_template_id=2,
        country_pricing={"BR": 4990},
        sku_code="MAPE-097710",
        weight="0.45",
        package_length=20,
        package_width=12,
        package_height=8,
    )
    summary = generate_country_pricing_summary(payload, {"BR": "Brasil"})
    assert "MAPE-097710" in summary
    assert "Brasil" in summary


# ---------------------------------------------------------------------------
# Steps 7/8 — the update entries built from a saved listing payload
# ---------------------------------------------------------------------------

LISTING = {
    "sku_info_list": [
        {"sku_code": "MAPE-37852", "price": "20.00", "inventory": 999},
        {"sku_code": "MAPE-OTHER", "price": "25.00", "inventory": 5},
    ],
    "multi_country_price_configuration": {
        "price_type": "absolute",
        "country_price_list": [
            {"ship_to_country": "BR",
             "sku_price_by_country_list": [
                 {"sku_code": "MAPE-37852", "price": "20.00"},
                 {"sku_code": "MAPE-OTHER", "price": "25.00"}]},
            {"ship_to_country": "US",
             "sku_price_by_country_list": [
                 {"sku_code": "MAPE-37852", "price": "22.00"}]},
        ],
    },
}


def test_price_entry_without_override_keeps_values():
    from mape.market.global_listing import build_price_update_entry

    entry = build_price_update_entry("1000005237852", LISTING)
    assert entry["product_id"] == "1000005237852"
    assert entry["multiple_sku_update_list"] == [
        {"sku_code": "MAPE-37852", "price": "20.00"},
        {"sku_code": "MAPE-OTHER", "price": "25.00"},
    ]
    countries = entry["multi_country_price_configuration"]["country_price_list"]
    assert countries[0]["sku_price_by_country_list"][0]["price"] == "20.00"


def test_price_entry_scales_country_prices():
    """Country price >= 70% of base (doc) — they move WITH the base."""
    from mape.market.global_listing import build_price_update_entry

    entry = build_price_update_entry(
        "1000005237852", LISTING, sku_code="MAPE-37852", price=30.0
    )
    assert entry["multiple_sku_update_list"] == [
        {"sku_code": "MAPE-37852", "price": "30.00"},
    ]
    countries = entry["multi_country_price_configuration"]["country_price_list"]
    br = countries[0]["sku_price_by_country_list"]
    assert br == [{"sku_code": "MAPE-37852", "price": "30.00"}]  # 20 → x1.5
    assert countries[1]["sku_price_by_country_list"][0]["price"] == "33.00"


def test_price_entry_empty_without_skus():
    from mape.market.global_listing import build_price_update_entry

    assert build_price_update_entry("1", {"sku_info_list": []}, price=10) == {}
    assert build_price_update_entry("1", LISTING, sku_code="nope", price=10) == {}
    assert build_price_update_entry("1", {"sku_info_list": [
        {"price": "1.00"}]}, price=10) == {}


def test_inventory_entry_uses_listing_stock():
    from mape.market.global_listing import build_inventory_update_entry

    entry = build_inventory_update_entry("1000005237852", LISTING)
    assert entry["product_id"] == "1000005237852"
    assert entry["multiple_sku_update_list"] == [
        {"sku_code": "MAPE-37852", "inventory": 999},
        {"sku_code": "MAPE-OTHER", "inventory": 5},
    ]


def test_inventory_entry_with_override_and_sku_filter():
    from mape.market.global_listing import build_inventory_update_entry

    entry = build_inventory_update_entry(
        "1000005237852", LISTING, sku_code="MAPE-OTHER", inventory=42
    )
    assert entry["multiple_sku_update_list"] == [
        {"sku_code": "MAPE-OTHER", "inventory": 42},
    ]


def test_inventory_entry_empty_without_skus():
    from mape.market.global_listing import build_inventory_update_entry

    assert build_inventory_update_entry("1", {}) == {}
