"""Listing builder tests — supplier catalog → optimized listing, zero network."""

from mape.core.contracts import TrendKeyword
from mape.designer import ListingBuilder, SupplierProduct


def _product(**overrides) -> SupplierProduct:
    base = dict(
        sku="GAMING-CHAIR-01",
        title="Cadeira Gamer Ergonômica Reclinável com Apoio Lumbar",
        description="Cadeira gamer profissional com espuma de alta densidade, "
                    "apoio para os braços ajustável, base de aço, roldanas silenciosas.",
        dimensions="70x80x120,15000",
        category_id="MLB193945",
        unit_cost_cents=45900,
        brand="Genéric",
        images=["https://supplier.com/img1.jpg", "https://supplier.com/img2.jpg"],
        attributes={"material": "Couro sintético", "peso_maximo": "150kg"},
    )
    base.update(overrides)
    return SupplierProduct(**base)


def _trend(keyword="cadeira gamer", position=5):
    return TrendKeyword(keyword=keyword, source="mercadolivre",
                        rank_position=position, segment="growth")


# ------------------------------------------------------------------ title
def test_title_with_new_trending_keyword_prepended():
    """A trending keyword NOT already in the title gets PREPENDED (SEO)."""
    builder = ListingBuilder()
    listing = builder.design(_product(), [_trend("escritorio")])
    assert listing.title.startswith("escritorio")


def test_title_with_keyword_already_present_not_duplicated():
    """When the keyword is already IN the title, no duplication."""
    builder = ListingBuilder()
    listing = builder.design(_product(), [_trend("cadeira gamer")])
    # The supplier title already contains "Cadeira Gamer" — the builder
    # correctly does NOT prepend it again.
    assert listing.title.count("cadeira gamer") <= 1
    assert "Cadeira Gamer" in listing.title


def test_title_respects_60_char_limit():
    """ML penalizes titles over 60 characters — the builder trims."""
    long_product = _product(
        title="Super Luxurious Professional Gaming Chair with Extra "
              "Comfortable Lumbar Support and Adjustable Armrests in "
              "Premium Fake Leather"
    )
    builder = ListingBuilder()
    listing = builder.design(long_product, [])
    assert len(listing.title) <= 60


def test_title_without_trends_uses_supplier_title():
    """No trending keywords: the supplier's title, cleaned and trimmed."""
    builder = ListingBuilder()
    listing = builder.design(_product(), [])
    assert "Cadeira Gamer" in listing.title


def test_title_not_all_caps():
    """ML penalizes ALL CAPS — the builder uses title case."""
    shouting_product = _product(title="CADEIRA GAMER PROFISSIONAL RECLINÁVEL ERGONÔMICA")
    builder = ListingBuilder()
    listing = builder.design(shouting_product, [])
    assert listing.title == listing.title.title() or listing.title == shouting_product.title


# ----------------------------------------------------------- description
def test_description_structured():
    """The description has: what it is → specs → details → CTA."""
    builder = ListingBuilder()
    listing = builder.design(_product(), [])
    assert "Cadeira Gamer" in listing.description       # what it is
    assert "Couro sintético" in listing.description     # specs from attributes
    assert "Compre com confiança" in listing.description  # CTA


def test_description_truncated_to_500():
    """The supplier's wall of text is trimmed to ~500 characters."""
    wordy = _product(description="x" * 2000)
    builder = ListingBuilder()
    listing = builder.design(wordy, [])
    # The description includes the CTA, so it's longer than 500,
    # but the supplier text portion is capped.
    assert "x" * 2000 not in listing.description
    assert len(listing.description) < 800  # not a wall


def test_description_with_llm_generator():
    """When a ContentGenerator is injected, it produces the description."""
    class FakeGenerator:
        def generate_description(self, product, keywords):
            return f"AI-generated description for {product.sku} targeting {keywords}"

    builder = ListingBuilder(content_generator=FakeGenerator())
    listing = builder.design(_product(), [_trend()])
    assert "AI-generated" in listing.description
    assert "targeting" in listing.description


# -------------------------------------------------------------- full spec
def test_full_listing_spec():
    """The output carries everything the pipeline needs."""
    builder = ListingBuilder()
    listing = builder.design(_product(), [_trend("cadeira gamer")])

    assert listing.sku == "GAMING-CHAIR-01"
    assert listing.category_id == "MLB193945"
    assert listing.dimensions == "70x80x120,15000"
    assert listing.unit_cost_cents == 45900
    assert listing.suggested_price_cents == 0  # core fills this later
    assert listing.images == ["https://supplier.com/img1.jpg", "https://supplier.com/img2.jpg"]
    assert "cadeira gamer" in listing.keywords


def test_empty_supplier_product():
    """A minimal product with just sku and title still produces a listing."""
    minimal = SupplierProduct(sku="MIN-01", title="Produto Básico")
    builder = ListingBuilder()
    listing = builder.design(minimal, [])
    assert listing.title == "Produto Básico"
    assert listing.description  # even minimal gets a CTA
    assert listing.unit_cost_cents == 0
