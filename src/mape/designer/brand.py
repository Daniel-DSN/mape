"""Brand configuration — the store's identity.

The user's brand: D'déias
Recommended store name: D'déias Store

This module centralizes ALL brand-related strings so the brand can be
changed in ONE place and propagate everywhere:
- PDV receipts (cupom)
- POP listing payloads (store name on AliExpress)
- ML seller profile
- Email/webhook templates
- Report headers
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Brand:
    """The store's identity — one place, propagates everywhere."""

    name: str = "D'déias Store"
    """Display name on marketplaces and receipts."""

    legal_name: str = "D'déias"
    """The core brand (for logo, domain, social media)."""

    tagline: str = "De id'deias pra sua casa"
    """Marketing tagline (Brazilian Portuguese)."""

    slogan_en: str = "From our ideas to your home"
    """English slogan for international listings."""

    support_email: str = ""
    support_whatsapp: str = ""

    @property
    def receipt_footer(self) -> str:
        """What appears at the bottom of every cupom."""
        return f"{self.name} | {self.tagline}"

    @property
    def pop_store_name(self) -> str:
        """Store name as it appears on AliExpress POP."""
        return self.name

    @property
    def ml_nickname(self) -> str:
        """Seller nickname on Mercado Livre."""
        return self.name.upper()

    @property
    def domain_suggestion(self) -> str:
        """Suggested domain (no accents, lowercase)."""
        clean = self.legal_name.lower()
        clean = clean.replace("'", "").replace("é", "e").replace("á", "a")
        return f"{clean}.com"

    def localized_footer(self, language: str) -> str:
        """Receipt footer in the customer's language."""
        footers = {
            "pt": f"{self.name} | {self.tagline}",
            "en": f"{self.name} | {self.slogan_en}",
            "de": f"{self.name} | Von unseren Ideen zu Ihnen",
            "es": f"{self.name} | De nuestras ideas a tu casa",
            "fr": f"{self.name} | De nos idees a votre maison",
            "it": f"{self.name} | Dalle nostre idee a casa tua",
            "ja": f"{self.name} | アイデアからあなたの家へ",
            "ko": f"{self.name} | 아이디어에서 당신의 집으로",
        }
        return footers.get(language, footers["en"])
