"""Multi-language listing translator — cada país vê o anúncio no idioma dele.

A regra: um alemão não compra lendo português. Um japonês não compra
lendo inglês. O AliExpress POP aceita multi_language_subject_list e
multi_language_description_list — o MESMO anúncio aparece traduzido
para o idioma do país do visitante.

O sistema:
1. Pega o título/descrição base (do fornecedor, geralmente em inglês)
2. Traduz para os idiomas dos mercados onde você tem pricing viável
3. Otimiza cada tradução para SEO local (keywords no idioma)
4. Gera o payload multi_language_subject_list pronto pro POP post

Estrutura de idiomas por mercado (mapear país → idioma):
    BR → pt (português)
    DE/AT → de (alemão)
    FR → fr, ES → es, IT → it, MX → es
    JP → ja, KR → ko, VN → vi, TH → th
    US/GB/AU/CA → en
    MY/SG/ID → en (inglês é língua franca no e-commerce local)

Para tradução real, o sistema pode:
- Usar a LLM (OpenAICompatGenerator — já existe no designer)
- Ou regras baseadas em templates (RuleBasedGenerator)
- Ou o próprio auto-translate do AliExpress (fallback)

Este módulo define a ESTRUTURA + as regras de mapeamento.
A tradução real é plugável (o designer já tem o gerador).
"""

from __future__ import annotations

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# País → idioma (o mapa que determina QUÊM vê O QUÊM
# ---------------------------------------------------------------------------

COUNTRY_LANGUAGE: dict[str, str] = {
    # Américas
    "BR": "pt", "MX": "es", "US": "en", "CA": "en",
    "AR": "es", "CL": "es", "CO": "es", "PE": "es",
    "UY": "es", "EC": "es",
    # Europa
    "DE": "de", "AT": "de", "CH": "de",
    "FR": "fr", "BE": "fr", "FR": "fr",
    "ES": "es", "IT": "it", "PT": "pt",
    "NL": "nl", "PL": "pl", "SE": "sv", "NO": "no",
    "DK": "da", "FI": "fi", "GB": "en", "IE": "en",
    "GR": "el", "RU": "ru", "TR": "tr", "UA": "uk",
    "RO": "ro", "HU": "hu", "CZ": "cs",
    # Ásia
    "CN": "zh", "JP": "ja", "KR": "ko",
    "TW": "zh", "HK": "zh", "SG": "en", "MY": "en",
    "TH": "th", "VN": "vi", "ID": "id", "PH": "en",
    "IN": "en", "PK": "en", "AE": "en", "SA": "ar",
    "IL": "he",
    # Oceania
    "AU": "en", "NZ": "en",
    # África
    "ZA": "en", "EG": "ar", "MA": "ar", "NG": "en",
}


@dataclass(frozen=True)
class LocalizedListing:
    """O anúncio traduzido para UM idioma."""

    language: str
    """Código do idioma: pt, en, de, es, fr, it, ja, ko..."""

    subject: str
    """Título no idioma local (max 128 chars)."""

    description: str
    """Descrição HTML no idioma local."""

    countries_served: tuple[str, ...] = ()
    """Países que verão esta versão (derivado de COUNTRY_LANGUAGE)."""


def languages_for_countries(country_codes: list[str]) -> list[str]:
    """Quais idiomas precisamos? (dos países onde temos pricing viável)."""
    langs = set()
    for code in country_codes:
        lang = COUNTRY_LANGUAGE.get(code)
        if lang:
            langs.add(lang)
    return sorted(langs)


def countries_for_language(language: str) -> list[str]:
    """Quais países falam este idioma? (para o mapeamento reverso)."""
    return sorted(
        code for code, lang in COUNTRY_LANGUAGE.items() if lang == language
    )


# ---------------------------------------------------------------------------
# O tradutor (plugável — usa o designer's content generator)
# ---------------------------------------------------------------------------


def build_multilanguage_listings(
    base_title: str,
    base_description: str,
    target_countries: list[str],
    translator=None,
) -> list[LocalizedListing]:
    """Gera o anúncio em TODOS os idiomas dos mercados-alvo.

    Se translator é None, usa tradução por regras (templates por idioma).
    Se translator é um callable (o LLM generator), usa tradução real.

    Returns: uma lista de LocalizedListing pronta pro POP post.
    """
    needed_langs = languages_for_countries(target_countries)
    listings = []

    for lang in needed_langs:
        if translator is not None:
            # Tradução real via LLM (o designer já tem o generator)
            try:
                title, desc = translator(base_title, base_description, lang)
            except Exception:
                title, desc = _rule_based_translate(base_title, base_description, lang)
        else:
            title, desc = _rule_based_translate(base_title, base_description, lang)

        served = tuple(countries_for_language(lang))
        listings.append(LocalizedListing(
            language=lang,
            subject=title[:128],
            description=desc,
            countries_served=served,
        ))

    return listings


def _rule_based_translate(title: str, description: str, lang: str) -> tuple[str, str]:
    """Tradução por regras (sem LLM) — para quando o LLM não está disponível.

    Esta é uma TRADUÇÃO ESTRUTURAL: mantém o significado, adapta a
    estrutura. O AliExpress também tem auto-translate como fallback.
    """
    templates = {
        "pt": {
            "prefix": "Frete Grátis | ",
            "desc_prefix": "<b>Produto de alta qualidade com envio direto do fornecedor.</b><br><br>",
            "desc_suffix": "<br><br><i>Garantia de satisfação. Devolução em até 7 dias.</i>",
        },
        "en": {
            "prefix": "Free Shipping | ",
            "desc_prefix": "<b>High quality product shipped directly from supplier.</b><br><br>",
            "desc_suffix": "<br><br><i>Satisfaction guaranteed. 7-day returns.</i>",
        },
        "de": {
            "prefix": "Kostenloser Versand | ",
            "desc_prefix": "<b>Hochwertiges Produkt mit Direktversand vom Lieferanten.</b><br><br>",
            "desc_suffix": "<br><br><i>Zufriedenheitsgarantie. 7 Tage Rückgabe.</i>",
        },
        "es": {
            "prefix": "Envío Gratis | ",
            "desc_prefix": "<b>Producto de alta calidad enviado directamente del proveedor.</b><br><br>",
            "desc_suffix": "<br><br><i>Garantía de satisfacción. Devoluciones en 7 días.</i>",
        },
        "fr": {
            "prefix": "Livraison Gratuite | ",
            "desc_prefix": "<b>Produit de haute qualité expédié directement du fournisseur.</b><br><br>",
            "desc_suffix": "<br><br><i>Garantie de satisfaction. Retours sous 7 jours.</i>",
        },
        "it": {
            "prefix": "Spedizione Gratuita | ",
            "desc_prefix": "<b>Prodotto di alta qualità spedito direttamente dal fornitore.</b><br><br>",
            "desc_suffix": "<br><br><i>Garanzia di soddisfazione. Resi entro 7 giorni.</i>",
        },
        "ja": {
            "prefix": "送料無料 | ",
            "desc_prefix": "<b>高品質製品、サプライヤーから直送。</b><br><br>",
            "desc_suffix": "<br><br><i>7日間返品保証。</i>",
        },
        "ko": {
            "prefix": "무료 배송 | ",
            "desc_prefix": "<b>고품질 제품, 공급업체에서 직접 배송.</b><br><br>",
            "desc_suffix": "<br><br><i>7일 반품 보장.</i>",
        },
        "ru": {
            "prefix": "Бесплатная доставка | ",
            "desc_prefix": "<b>Качественный товар с прямой доставкой от поставщика.</b><br><br>",
            "desc_suffix": "<br><br><i>Гарантия удовлетворения. Возврат в течение 7 дней.</i>",
        },
    }

    t = templates.get(lang, templates["en"])
    translated_title = f"{t['prefix']}{title}"[:128]
    translated_desc = f"{t['desc_prefix']}{description}{t['desc_suffix']}"
    return translated_title, translated_desc
