"""The SKU contract — the variant the customer chose is the variant
that ships, through every layer that touches it.

Old behavior (the bug): "first SKU with stock > 0" — arbitrary,
silent substitution. New contract:
- pinned sku_id → THAT variant's price/attr/stock, or None if the
  platform no longer has it (the caller reports; we never invent)
- no pin → the cheapest (the display default for single-variant)
"""

from mape.translator.aliexpress import AliexpressTranslator


def _client():
    return AliexpressTranslator(None)


def _detail(*skus):
    return {"result": {
        "ae_item_sku_info_dtos": list(skus),
        "ae_item_base_info_dto": {"subject": "Caneca", "product_id": "1001"},
        "logistics_info_dto": {"delivery_time": 5},
        "package_info_dto": {},
    }}


def _sku(sku_id, price, stock, attr="14:1052"):
    return {
        "sku_id": sku_id, "sku_attr": attr,
        "offer_sale_price": price,
        "sku_available_stock": stock,
        "currency_code": "BRL",
        "product_id": "1001",
    }


MULTI = _detail(
    _sku("111", "25.00", 10, attr="14:100#193#888"),
    _sku("222", "18.00", 0, attr="14:100#193#889"),   # cheap but DEAD
    _sku("333", "40.00", 5, attr="14:100#193#890"),
)


# ── the chosen variant ────────────────────────────────────────────────

def test_pinned_sku_returns_that_variant_only():
    product = _client()._parse_product_detail(MULTI, sku_id="333")
    assert product.sku_id == "333"
    assert product.sku_attr == "14:100#193#890"
    assert product.cost_cents == 4000    # THE variant's price


def test_pinned_out_of_stock_variant_is_reported_not_swapped():
    """The customer picked 222 (out of stock): the answer carries
    stock 0 — the flow fails EXPLICITLY. The old code shipped 111
    silently (the wrong mug to a paying customer)."""
    product = _client()._parse_product_detail(MULTI, sku_id="222")
    assert product.sku_id == "222"
    assert product.min_sku_stock == 0    # the honest stock
    assert product.cost_cents == 1800


def test_pinned_sku_that_vanished_returns_none():
    """A variant that no longer exists on the platform → None: the
    caller reports it; inventing a fallback ships the wrong product."""
    assert _client()._parse_product_detail(MULTI, sku_id="999") is None


def test_unpinned_returns_the_cheapest_display_default():
    product = _client()._parse_product_detail(MULTI)
    assert product.sku_id == "222"      # cheapest, regardless of stock
    assert product.sku_count == 3        # the variant census rides


def test_single_variant_product_has_no_ambiguity():
    single = _detail(_sku("7", "9.90", 100))
    product = _client()._parse_product_detail(single, sku_id="7")
    assert product.sku_id == "7"
    assert product.sku_count == 1


# ── get_product_details — the public seam carries the pin ─────────────

def test_get_product_details_passes_the_pin():
    class _PinnedClient:
        def __init__(self):
            self.calls = []

        def get_product(self, product_id):
            self.calls.append(product_id)
            return MULTI

    client = _PinnedClient()
    product = _client().__class__(client).get_product_details(
        "1001", sku_id="333",
    )
    assert product.sku_id == "333"
    assert client.calls == ["1001"]
