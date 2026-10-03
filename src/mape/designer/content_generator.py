"""Content generators — the Port implementations for the designer.

Two implementations:
1. RuleBasedGenerator: no AI, pure templates. Zero dependencies.
2. OpenAICompatGenerator: calls an OpenAI-compatible API (NVIDIA NIM,
   OpenAI, Ollama, etc.) for production-quality descriptions.

Both implement the ContentGenerator Protocol defined in the designer,
so the ListingBuilder can swap them without knowing which is active.
"""

from __future__ import annotations

from typing import Protocol

from .listing_builder import SupplierProduct


class ContentGenerator(Protocol):
    """The Port: generate a description from product data + keywords."""

    def generate_description(self, product: SupplierProduct, keywords: list[str]) -> str: ...


class RuleBasedGenerator:
    """Template-based descriptions. Zero AI, zero dependencies.

    Good enough for MVP listings. Honest, structured, scannable:
    opening sentence → specs → key benefits → call to action.
    """

    def generate_description(self, product: SupplierProduct, keywords: list[str]) -> str:
        sections = []

        # Opening: what the product IS.
        title = product.title.strip().rstrip(".")
        sections.append(f"{title}.")

        # Specs from supplier attributes.
        if product.attributes:
            specs = [
                f"• {key.replace('_', ' ').title()}: {value}"
                for key, value in product.attributes.items()
                if value and str(value).strip()
            ]
            if specs:
                sections.append("\n".join(specs))

        # Benefits (inferred from keywords: what people are searching for).
        if keywords:
            benefits = [f"Ideal para quem busca {kw}" for kw in keywords[:3]]
            sections.append("\n".join(f"✓ {b}" for b in benefits))

        # Supplier's own description (trimmed).
        if product.description and len(product.description) > 50:
            cleaned = product.description.strip()
            if len(cleaned) > 500:
                cleaned = cleaned[:500].rsplit(" ", 1)[0] + "…"
            sections.append(cleaned)

        # CTA.
        sections.append(
            "Produto novo, com nota fiscal e garantia. "
            "Enviamos com embalagem reforçada. Compre com confiança!"
        )

        return "\n\n".join(sections)


class OpenAICompatGenerator:
    """AI-powered descriptions via an OpenAI-compatible endpoint.

    Works with: NVIDIA NIM (https://integrate.api.nvidia.com/v1),
    OpenAI (https://api.openai.com/v1), Ollama (http://localhost:11434/v1).

    The system prompt is embedded: the generator knows HOW to write
    marketplace descriptions. The caller only provides product data.
    """

    SYSTEM_PROMPT = (
        "You write product descriptions for Brazilian marketplace listings "
        "(Mercado Livre). Respond ONLY with the description text — no title, "
        "no markdown, no bullet points. Maximum 3 sentences, objective, "
        "highlighting practical benefits. Write in Brazilian Portuguese."
    )

    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._model = model

    def generate_description(self, product: SupplierProduct, keywords: list[str]) -> str:
        """Call the LLM API to generate a description.

        NEVER crashes: any failure (network, auth, parsing) falls back
        to the rule-based generator. The listing always ships.
        """
        import httpx

        prompt = f"Product: {product.title}."
        if product.attributes:
            specs = "; ".join(f"{k}: {v}" for k, v in product.attributes.items() if v)
            if specs:
                prompt += f" Specs: {specs}."
        if keywords:
            prompt += f" Target keywords: {', '.join(keywords)}."

        try:
            with httpx.Client(timeout=120.0) as client:
                response = client.post(
                    f"{self._base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self._api_key}"},
                    json={
                        "model": self._model,
                        "messages": [
                            {"role": "system", "content": self.SYSTEM_PROMPT},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.3,
                    },
                )
                if response.status_code >= 400:
                    return RuleBasedGenerator().generate_description(product, keywords)
                return response.json()["choices"][0]["message"]["content"]
        except Exception:
            # Network down, auth failed, timeout, malformed response:
            # the listing must still ship — rule-based fallback.
            return RuleBasedGenerator().generate_description(product, keywords)
