"""Brand tests — the store identity propagates everywhere."""

from mape.designer.brand import Brand


class TestBrandDefaults:
    def test_name(self):
        b = Brand()
        assert b.name == "D'déias Store"

    def test_legal_name(self):
        assert Brand().legal_name == "D'déias"

    def test_tagline(self):
        b = Brand()
        assert "id" in b.tagline.lower()

    def test_receipt_footer(self):
        b = Brand()
        assert b.name in b.receipt_footer

    def test_pop_store_name(self):
        assert Brand().pop_store_name == "D'déias Store"

    def test_ml_nickname_uppercase(self):
        assert Brand().ml_nickname == "D'DÉIAS STORE"

    def test_domain_suggestion(self):
        domain = Brand().domain_suggestion
        assert "'" not in domain
        assert "é" not in domain
        assert domain.endswith(".com")


class TestLocalizedFooter:
    def test_portuguese(self):
        b = Brand()
        footer = b.localized_footer("pt")
        assert b.name in footer

    def test_english(self):
        b = Brand()
        footer = b.localized_footer("en")
        assert b.name in footer
        assert "ideas" in footer.lower()

    def test_german(self):
        footer = Brand().localized_footer("de")
        assert "D'déias" in footer

    def test_unknown_language_defaults_to_english(self):
        footer = Brand().localized_footer("xx")
        assert Brand().slogan_en in footer


class TestBrandIsFrozen:
    def test_cannot_mutate(self):
        import pytest
        b = Brand()
        with pytest.raises(Exception):
            b.name = "Other Store"
