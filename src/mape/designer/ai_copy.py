"""AI listing copy — the platform's own generator, in our listing.

`/ai/product/title/generation` and `/ai/product/description/generation`
are the only APIs in the corpus that produce *conversion-oriented* text
with the marketplace's own e-commerce model behind them. The doc's pitch
for the description endpoint is literal: "提升商品转化率".

Transport (verified, not assumed): a live probe of
`{BASE}/rest/ai/product/title/generation` answers 200 with the standard
GOP envelope (`MissingParameter: app_key`), so the existing signed
`_post` works unchanged — no second client.

Two facts about this API that shape the whole module:

1. `chargeable: true`. Every call spends quota. So the module does NOT
   call on a guess: it refuses without the inputs the endpoint requires,
   caches by a hash of the inputs so a re-run is free, and generates
   several variants in ONE call (`generateCounts` 1–6) instead of
   looping.

2. The response envelope is NOT the GOP one. A success has no `code`
   field at all; it carries `resCode`/`success`/`data`. `resCode` 200 is
   success, and the failures split into two kinds that must not be
   treated alike: 501 (rate limit) is worth retrying, while 700/801/
   1000/1001/1002 (invalid input, model failed, sensitive data, content
   control, risk filter) are permanent — retrying them burns quota to
   get the same refusal.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from decimal import Decimal

#: The doc's targetLanguage values (REQ).
AI_LANGUAGES = ("en", "es", "fr", "pt", "ko", "zh")

#: resCode meanings, per the doc's error tables.
RES_OK = 200
RES_INVALID_INPUT = 700
RES_MODEL_FAILED = 801
RES_RATE_LIMIT = 501
RES_IMAGE_URL = 701
RES_IMAGE_SIZE = 703
RES_IMAGE_FORM = 704
RES_SENSITIVE = 1000
RES_CONTENT_CONTROL = 1001
RES_RISK_FILTER = 1002

#: Only these are worth a second attempt. Everything else is a
#: permanent refusal: retrying spends chargeable quota to be refused
#: again with the same answer.
RETRYABLE_RESCODES = frozenset({RES_RATE_LIMIT})

RESCODE_MEANING = {
    RES_INVALID_INPUT: "entrada inválida (falta campo obrigatório?)",
    RES_MODEL_FAILED: "o modelo falhou",
    RES_RATE_LIMIT: "limite de requisições",
    RES_IMAGE_URL: "url de imagem inválida",
    RES_IMAGE_SIZE: "imagem acima do limite",
    RES_IMAGE_FORM: "formato de imagem inválido",
    RES_SENSITIVE: "conteúdo sensível — a fonte foi bloqueada",
    RES_CONTENT_CONTROL: "controle de conteúdo — tente de novo",
    RES_RISK_FILTER: "filtro de risco — o texto não passou",
}


class AiCallError(RuntimeError):
    """A refused AI call, with the doc's own code.

    Carries `retryable` because the two failure kinds need opposite
    handling, and `res_code` because 'try a different title' is an
    actionable instruction the operator should see, not a generic 500.
    """

    def __init__(self, message: str, *, res_code: int | None = None,
                 retryable: bool = False, request_id: str = "") -> None:
        super().__init__(message)
        self.res_code = res_code
        self.retryable = retryable
        self.request_id = request_id


@dataclass(frozen=True)
class AiVariant:
    """One generated option."""

    text: str
    score: Decimal | None = None
    """The endpoint's own rating, when it returns one. Kept verbatim:
    it is the model telling us which option it prefers."""


@dataclass(frozen=True)
class AiCopyResult:
    """Generated copy, with enough provenance to audit a charge."""

    language: str
    variants: list[str] = field(default_factory=list)
    request_id: str = ""
    res_code: int | None = None
    cached: bool = False
    """True when the answer came from the cache — a chargeable call was
    NOT made, and the audit trail must say so."""

    data: dict = field(default_factory=dict)
    """The raw `data` payload, kept because the doc types it as an
    object with no published inner schema — reshaping it into a guess
    would lose fields the next answer depends on."""

    @property
    def best(self) -> str:
        return self.variants[0] if self.variants else ""


def _signature(payload: dict) -> str:
    """A stable key for the cache: identical inputs must cost nothing
    twice. The endpoint is chargeable, so re-running a listing must not
    re-buy the same text."""
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:32]


class AiCopyWriter:
    """Titles and descriptions, generated once per unique input."""

    #: The endpoints, as their doc paths.
    TITLE_PATH = "/ai/product/title/generation"
    DESCRIPTION_PATH = "/ai/product/description/generation"
    FEATURE_PATH = "/ai/multimodal/product/feature/extraction"

    def __init__(self, client, cache_dir=None, *, max_attempts: int = 3,
                 sleep=None) -> None:
        """Args:
        client: AliexpressClient (the signed GOP client already works)
        cache_dir: where generated copy is remembered. Without it, every
            run re-pays for text it already had.
        max_attempts: attempts for RETRYABLE failures only.
        sleep: injected so tests do not actually wait.
        """
        self._client = client
        self._cache_dir = cache_dir
        self._max_attempts = max(1, int(max_attempts))
        self._sleep = sleep or time.sleep

    # ── transport ──────────────────────────────────────────────────

    def _call(self, path: str, payload: dict) -> AiCopyResult:
        """One signed call, reading the AI envelope (not the GOP one)."""
        last: AiCallError | None = None
        for attempt in range(self._max_attempts):
            try:
                raw = self._client._post(path, payload)
            except Exception as exc:
                # A raised error is the GOP envelope's way of refusing.
                # 501 has never been seen there in our tests, so treat a
                # raised error as permanent rather than inventing a
                # retry loop against a code we did not read.
                raise AiCallError(
                    f"{path}: {str(exc)[:160]}", request_id=_req_id(exc)
                ) from exc

            outcome = _read_envelope(path, raw)
            if outcome is not None:
                raise outcome            # refused; not retried here
            if not _is_success(raw):
                code = _res_code(raw)
                message = str(raw.get("resMessage") or raw.get("message") or "")
                error = AiCallError(
                    f"{path}: resCode={code} "
                    f"{RESCODE_MEANING.get(code, 'sem descrição')} {message}".strip(),
                    res_code=code,
                    retryable=code in RETRYABLE_RESCODES,
                    request_id=str(raw.get("requestId") or ""),
                )
                if error.retryable and attempt < self._max_attempts - 1:
                    last = error
                    self._sleep(1.0 + attempt)   # doc: back off on 501
                    continue
                raise error

            return AiCopyResult(
                language=str(payload.get("targetLanguage") or ""),
                variants=_variants_of(raw),
                request_id=str(raw.get("requestId") or ""),
                res_code=_res_code(raw),
                data=_data_of(raw),
            )
        raise last or AiCallError(f"{path}: esgotou as tentativas")

    # ── cache ──────────────────────────────────────────────────────

    def _cached(self, path: str, payload: dict) -> dict | None:
        if not self._cache_dir:
            return None
        import pathlib

        path_obj = pathlib.Path(self._cache_dir) / f"{_signature(payload)}.json"
        try:
            if path_obj.exists():
                return json.loads(path_obj.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None      # a damaged cache is a miss, not an error
        return None

    def _store(self, path: str, payload: dict, result: AiCopyResult) -> None:
        if not self._cache_dir:
            return
        import pathlib

        directory = pathlib.Path(self._cache_dir)
        try:
            directory.mkdir(parents=True, exist_ok=True)
            (directory / f"{_signature(payload)}.json").write_text(
                json.dumps(
                    {"path": path, "variants": result.variants,
                     "request_id": result.request_id,
                     "language": result.language},
                    ensure_ascii=False, indent=1,
                ),
                encoding="utf-8",
            )
        except OSError:
            pass          # a cache that cannot be written is a slowdown,
                          # never a reason to fail a listing

    # ── public API ─────────────────────────────────────────────────

    def titles(self, *, product_name: str, category: list[str] | str,
               language: str = "en", description: str = "",
               count: int = 3, keywords: list[str] | None = None,
               item_spec: str = "") -> AiCopyResult:
        """Up to 6 title variants (doc: generateCounts 1–6).

        The inputs are validated BEFORE the call: a chargeable endpoint
        should never be dialled to be told the request is invalid.
        """
        product_name = (product_name or "").strip()
        if not product_name:
            raise ValueError("product_name is required (doc: REQ)")
        categories = _as_list(category)
        if not categories:
            raise ValueError(
                "category is required (doc: productCategory is REQ) — "
                "sem categoria a geração sai genérica"
            )
        if language not in AI_LANGUAGES:
            raise ValueError(
                f"targetLanguage {language!r} fora da doc: {AI_LANGUAGES}"
            )
        count = max(1, min(int(count), 6))     # doc bounds: 1–6

        payload: dict = {
            "targetLanguage": language,
            "productName": product_name,
            "productCategory": json.dumps(categories, ensure_ascii=False),
            "generateCounts": str(count),
        }
        if description:
            payload["productDescription"] = description
        if keywords:
            payload["productKeyword"] = json.dumps(
                list(keywords), ensure_ascii=False)
        if item_spec:
            payload["itemSpec"] = item_spec

        hit = self._cached(self.TITLE_PATH, payload)
        if hit is not None:
            return AiCopyResult(
                language=language, variants=list(hit.get("variants") or []),
                request_id=str(hit.get("request_id") or ""),
                cached=True,
            )
        result = self._call(self.TITLE_PATH, payload)
        self._store(self.TITLE_PATH, payload, result)
        return result

    def description(self, *, title: str, category: list[str] | str,
                    language: str = "en", keywords: list[str] | None = None,
                    item_specs: str = "", original: str = "") -> AiCopyResult:
        """A conversion-oriented description (doc: productTitle and
        productCategory are REQ)."""
        title = (title or "").strip()
        if not title:
            raise ValueError("productTitle is required (doc: REQ)")
        categories = _as_list(category)
        if not categories:
            raise ValueError("productCategory is required (doc: REQ)")
        if language not in AI_LANGUAGES:
            raise ValueError(
                f"targetLanguage {language!r} fora da doc: {AI_LANGUAGES}"
            )

        payload: dict = {
            "targetLanguage": language,
            "productTitle": title,
            "productCategory": json.dumps(categories, ensure_ascii=False),
        }
        if keywords:
            payload["productKeyWords"] = json.dumps(
                list(keywords), ensure_ascii=False)
        if item_specs:
            payload["itemSpecs"] = item_specs
        if original:
            payload["productDescription"] = original

        hit = self._cached(self.DESCRIPTION_PATH, payload)
        if hit is not None:
            return AiCopyResult(
                language=language, variants=list(hit.get("variants") or []),
                request_id=str(hit.get("request_id") or ""), cached=True,
            )
        result = self._call(self.DESCRIPTION_PATH, payload)
        self._store(self.DESCRIPTION_PATH, payload, result)
        return result

    def features_from_image(self, *, image_url: str = "",
                            image_base64: str = "",
                            title: str = "") -> dict:
        """Infer category + attributes from a photo (multimodal).

        The doc warns: title is currently zh/en only, imageUrl and
        imageBase64 cannot both be empty (base64 wins when both are
        given). What it attacks is `aeop_ae_product_propertys` — the
        required category attributes that
        `solution.product.post` rejects when wrong
        (isv.07004007).
        """
        if not image_url and not image_base64:
            raise ValueError(
                "imageUrl ou imageBase64 é obrigatório (doc: não podem "
                "ser ambos vazios)"
            )
        request_params: dict = {"platform": "AliExpress"}
        if image_base64:
            request_params["imageBase64"] = image_base64
        else:
            request_params["imageUrl"] = image_url
        if title:
            request_params["productTitle"] = title

        payload = {
            "requestParams": json.dumps(request_params, ensure_ascii=False)
        }
        result = self._call(self.FEATURE_PATH, payload)
        return _features_from(result.variants, result.data)


# ── envelope reading ───────────────────────────────────────────────────

def _req_id(exc) -> str:
    return str(getattr(exc, "request_id", "") or "")


def _res_code(raw) -> int | None:
    for key in ("resCode", "res_code", "code"):
        value = raw.get(key)
        if value in (None, ""):
            continue
        try:
            return int(value)
        except (TypeError, ValueError):
            return None
    return None


def _is_success(raw: dict) -> bool:
    """The AI envelope has no GOP `code`; it has `resCode`/`success`."""
    code = _res_code(raw)
    if code is not None:
        return code == RES_OK
    success = raw.get("success")
    return True if success is None else bool(success)


def _read_envelope(path: str, raw: dict) -> AiCallError | None:
    """A GOP-style error arriving inside an AI answer."""
    if not isinstance(raw, dict):
        return AiCallError(f"{path}: resposta não-JSON")
    error = raw.get("error_response")
    if isinstance(error, dict) or (raw.get("type") and raw.get("code")):
        info = error if isinstance(error, dict) else raw
        code = info.get("code")
        message = str(info.get("message") or info.get("msg") or "")
        if code and str(code) not in ("0", ""):
            return AiCallError(
                f"{path}: {code} {message}".strip(),
                request_id=str(raw.get("request_id") or ""),
            )
    return None


def _data_of(raw) -> dict | str:
    """The `data` payload, whatever shape it arrived in.

    The doc types it as an object, but a build answering with a plain
    string is still an answer — dropping it would look like a refusal.
    """
    if not isinstance(raw, dict):
        return {}
    data = raw.get("data")
    if isinstance(data, (dict, str)):
        return data
    if isinstance(data, list):
        return {"items": data}
    return {}


def _variants_of(raw: dict) -> list[str]:
    """Pull the generated strings out of whatever shape arrived.

    The doc types `data` as an object and shows no inner schema, so the
    reader is recursive and shape-agnostic: a list of strings, a list of
    objects with a text-ish key, or a string are all accepted. Guessing
    one shape would return nothing the day the platform picks another.
    """
    data = _data_of(raw)
    if isinstance(data, str):
        stripped = data.strip()
        return [stripped] if stripped else []
    found: list[str] = []
    text_keys = (
        "title", "titles", "content", "text", "result", "results",
        "output", "outputs", "titleList", "description",
    )

    def walk(node) -> None:
        if isinstance(node, str):
            if node.strip():
                found.append(node.strip())
        elif isinstance(node, list):
            for item in node:
                walk(item)
        elif isinstance(node, dict):
            for key in text_keys:
                if key in node:
                    walk(node[key])
                    return

    walk(data)
    # de-duplicate, keep order
    seen: set[str] = set()
    unique = [t for t in found if not (t in seen or seen.add(t))]
    return unique


def _features_from(variants: list[str], data) -> dict:
    """Whatever the multimodal endpoint returned, keyed for our use.

    The category/attribute inference is only useful if the attributes can
    be matched against what the category attribute API accepts, so the
    raw answer is passed through untouched rather than reshaped into a
    guess.
    """
    result = {"raw": data, "texts": variants}
    if isinstance(data, dict):
        for key in ("category", "category_name", "categoryId", "category_id"):
            if key in data:
                result["category"] = data[key]
                break
        for key in ("attributes", "properties", "attribute_list"):
            if isinstance(data.get(key), (list, dict)):
                result["attributes"] = data[key]
                break
    return result


def _as_list(value) -> list[str]:
    if value in (None, ""):
        return []
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value if str(v).strip()]
    return [str(value)]