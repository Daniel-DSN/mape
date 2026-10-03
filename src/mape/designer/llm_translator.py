"""LLM-powered listing translator — NVIDIA NIM / Groq (both free).

The user's stack (from the video generator project):
- NVIDIA NIM: https://integrate.api.nvidia.com/v1 (free, near-unlimited)
- Groq: https://api.groq.com/openai/v1 (free, fastest)

Both are OpenAI-compatible — the OpenAICompatGenerator (designer/)
already works with them. This module:
1. Takes the supplier's title + description (English)
2. Calls the LLM to translate + optimize for EACH target language
3. Falls back to rule-based translation if LLM is unavailable
4. Returns the multi_language lists ready for the POP post
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Callable

import httpx


# ---------------------------------------------------------------------------
# The translator (pluggable: LLM or rules)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LLMConfig:
    """One OpenAI-compatible endpoint configuration."""

    base_url: str
    api_key: str
    model: str
    rpm_limit: int = 30
    """Requests per minute (NVIDIA: 40, Groq: 30)."""


# Known free providers (from the user's video generator project)
NVIDIA_NIM = LLMConfig(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key="",  # from .env
    model="meta/llama-3.1-8b-instruct",
    rpm_limit=40,
)

GROQ = LLMConfig(
    base_url="https://api.groq.com/openai/v1",
    api_key="",  # from .env
    model="llama-3.1-8b-instant",
    rpm_limit=30,
)


def translate_with_llm(
    title: str,
    description: str,
    target_language: str,
    config: LLMConfig,
) -> tuple[str, str]:
    """Translate + optimize a listing for one language via LLM.

    Returns: (translated_title, translated_description)
    NEVER crashes — any failure returns the original English.
    """
    language_names = {
        "pt": "Brazilian Portuguese (pt-BR)",
        "en": "English",
        "de": "German",
        "es": "Spanish",
        "fr": "French",
        "it": "Italian",
        "ja": "Japanese",
        "ko": "Korean",
        "ru": "Russian",
        "nl": "Dutch",
        "pl": "Polish",
        "sv": "Swedish",
        "th": "Thai",
        "vi": "Vietnamese",
        "ar": "Arabic",
        "zh": "Chinese (Simplified)",
    }
    lang_name = language_names.get(target_language, target_language)

    system_prompt = (
        f"You are a multilingual e-commerce listing translator. "
        f"Translate the product title and description to {lang_name}. "
        f"Optimize for local SEO (include relevant keywords in {lang_name}). "
        f"Title max 128 chars. Description max 500 chars. "
        f"Respond ONLY with a JSON object: "
        f'{{"title": "...", "description": "..."}}'
    )
    user_prompt = f"Title: {title}\nDescription: {description}"

    try:
        with httpx.Client(timeout=30.0) as client:
            response = client.post(
                f"{config.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {config.api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": config.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "max_tokens": 300,
                    "temperature": 0.3,
                },
            )
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]

            # Try to parse the JSON response
            # LLM sometimes wraps in markdown code blocks
            cleaned = content.strip()
            if cleaned.startswith("```"):
                cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()

            parsed = json.loads(cleaned)
            return (
                parsed.get("title", title)[:128],
                parsed.get("description", description)[:500],
            )
    except (httpx.HTTPError, KeyError, json.JSONDecodeError, IndexError):
        # ANY failure → return original (never crash the pipeline)
        return title, description


def translate_batch(
    title: str,
    description: str,
    languages: list[str],
    config: LLMConfig | None = None,
    fallback: Callable | None = None,
) -> dict[str, tuple[str, str]]:
    """Translate a listing to MULTIPLE languages.

    Tries LLM first; falls back to rule-based for any language
    where the LLM fails. The listing always ships in every language.
    """
    from ..market.multilanguage import _rule_based_translate

    results: dict[str, tuple[str, str]] = {}
    for lang in languages:
        if config is not None and config.api_key:
            translated = translate_with_llm(title, description, lang, config)
            # If LLM returned the original English unchanged, try rules
            if translated[0] == title and lang != "en":
                translated = _rule_based_translate(title, description, lang)
        else:
            translated = _rule_based_translate(title, description, lang)
        results[lang] = translated
    return results
