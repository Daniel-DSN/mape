"""AI listing copy — a chargeable API used carefully.

Three properties earn the tests here:

- the AI envelope is NOT the GOP one (no `code`; it has `resCode`/
  `success`), and the two failure kinds need opposite handling — 501 is
  worth retrying, 700/801/1000/1001/1002 are permanent and retrying
  them spends quota to be refused again;
- `chargeable: true` means the module refuses to CALL when the inputs
  are missing, and a repeat of the same input costs nothing (cache);
- the publisher never loses a language and never crashes because the
  copy writer refused.
"""

import json

import pytest

from mape.designer.ai_copy import (
    AI_LANGUAGES, RESCODE_MEANING, RES_OK, RES_RATE_LIMIT,
    RES_RISK_FILTER, AiCallError, AiCopyWriter, _read_envelope,
    _res_code, _variants_of, _is_success,
)


class FakeClient:
    """Answers per path; counts calls, because charging is the point."""

    def __init__(self, answers=None, error=None):
        self.answers = answers or {}
        self.error = error
        self.calls: list[tuple[str, dict]] = []

    def _post(self, path, payload):
        self.calls.append((path, payload))
        if self.error is not None:
            raise self.error
        return self.answers.get(path, {"resCode": RES_OK, "data": {}})


def _writer(client, tmp_path=None, **kw):
    return AiCopyWriter(
        client, cache_dir=(tmp_path / "cache") if tmp_path else None,
        sleep=lambda _s: None, **kw,
    )


# ── envelope reading ───────────────────────────────────────────────────

def test_the_ai_envelope_is_not_the_gop_one():
    """A success carries no `code`; it carries resCode 200. Reading it
    with GOP rules would call every answer a failure."""
    raw = {"resCode": 200, "data": {"title": "Caneca"}, "success": True}
    assert _is_success(raw) is True
    assert _res_code(raw) == 200
    assert _read_envelope("/ai/product/title/generation", raw) is None


@pytest.mark.parametrize("code", [700, 801, 1000, 1001, 1002])
def test_permanent_refusals_are_not_retried(code):
    client = FakeClient({AiCopyWriter.TITLE_PATH: {"resCode": code, "resMessage": "no"}})
    writer = _writer(client, max_attempts=3)
    with pytest.raises(AiCallError) as raised:
        writer.titles(product_name="Caneca", category=["kitchen"], language="en")
    assert raised.value.res_code == code
    assert raised.value.retryable is False
    # exactly ONE call: retrying a permanent refusal only spends quota
    assert len(client.calls) == 1


def test_rate_limit_is_retried_then_succeeds():
    class Flaky(FakeClient):
        def _post(self, path, payload):
            self.calls.append((path, payload))
            if len(self.calls) < 3:
                return {"resCode": RES_RATE_LIMIT, "resMessage": "slow down"}
            return {"resCode": RES_OK, "data": {"title": "Canecaboa"}}

    client = Flaky()
    writer = _writer(client, max_attempts=3)
    result = writer.titles(
        product_name="Caneca", category=["kitchen"], language="en")
    assert result.best == "Canecaboa"      # one retry, then success
    assert len(client.calls) == 3


def test_rate_limit_exhausted_raises_with_its_code():
    client = FakeClient({AiCopyWriter.TITLE_PATH: {"resCode": RES_RATE_LIMIT}})
    writer = _writer(client, max_attempts=2)
    with pytest.raises(AiCallError) as raised:
        writer.titles(product_name="X", category=["c"], language="en")
    assert raised.value.res_code == RES_RATE_LIMIT
    assert raised.value.retryable is True
    assert len(client.calls) == 2


def test_every_documented_code_has_a_meaning():
    """An error the operator cannot act on is an error nobody fixes."""
    for code in (700, 801, 501, 701, 703, 704, 1000, 1001, 1002):
        assert code in RESCODE_MEANING


def test_a_gop_error_inside_an_ai_answer_is_not_mistaken_for_success():
    """What the live probe returns when the transport is wrong:
    {type: ISV, code: MissingParameter}."""
    raw = {"type": "ISV", "code": "MissingParameter", "message": "app_key"}
    assert _is_success(raw) is True      # no resCode → not read as failed
    error = _read_envelope("/ai/product/title/generation", raw)
    assert error is not None
    assert "MissingParameter" in str(error)


def test_a_raised_gop_error_becomes_an_ai_error_not_a_crash():
    from mape.gateway.aliexpress import AliexpressApiError

    client = FakeClient(error=AliexpressApiError(
        "NoPermission", code="403", category="ISV", request_id="req-7"))
    writer = _writer(client)
    with pytest.raises(AiCallError) as raised:
        writer.titles(product_name="X", category=["c"], language="en")
    assert raised.value.request_id == "req-7"


# ── never dialling to be told the input is wrong ───────────────────────

def test_missing_product_name_never_reaches_the_platform():
    client = FakeClient()
    writer = _writer(client)
    with pytest.raises(ValueError):
        writer.titles(product_name="", category=["c"], language="en")
    assert client.calls == []


def test_missing_category_never_reaches_the_platform():
    """The doc REQUIRES productCategory, and the generated copy is only
    as good as the category it is told. Without it, generation is
    generic — so the module refuses locally and says why."""
    client = FakeClient()
    writer = _writer(client)
    with pytest.raises(ValueError) as raised:
        writer.titles(product_name="Caneca", category=[], language="en")
    assert "categoria" in str(raised.value).lower()
    assert client.calls == []


def test_an_undocumented_language_never_reaches_the_platform():
    client = FakeClient()
    writer = _writer(client)
    with pytest.raises(ValueError):
        writer.titles(product_name="X", category=["c"], language="de")
    assert client.calls == []
    assert set(AI_LANGUAGES) >= {"en", "pt", "es", "fr", "ko", "zh"}


def test_description_requires_its_own_two_fields():
    client = FakeClient()
    writer = _writer(client)
    with pytest.raises(ValueError):
        writer.description(title="", category=["c"], language="en")
    with pytest.raises(ValueError):
        writer.description(title="T", category=[], language="en")
    assert client.calls == []


def test_the_image_endpoint_refuses_without_an_image():
    """The doc: imageUrl and imageBase64 cannot both be empty."""
    client = FakeClient()
    writer = _writer(client)
    with pytest.raises(ValueError) as raised:
        writer.features_from_image()
    assert "imageUrl" in str(raised.value)
    assert client.calls == []


# ── charge discipline ──────────────────────────────────────────────────

def test_the_same_input_is_never_paid_for_twice(tmp_path):
    """chargeable: true. Re-running a listing must not re-buy text."""
    client = FakeClient({AiCopyWriter.TITLE_PATH: {"resCode": RES_OK,
                                      "data": {"title": "Caneca Termica"}}})
    writer = _writer(client, tmp_path)
    args = dict(product_name="Caneca", category=["kitchen"], language="pt")
    first = writer.titles(**args)
    second = writer.titles(**args)
    assert first.cached is False
    assert second.cached is True
    assert second.best == first.best
    assert len(client.calls) == 1        # paid once


def test_a_different_input_is_a_different_charge(tmp_path):
    client = FakeClient({AiCopyWriter.TITLE_PATH: {"resCode": RES_OK, "data": {"title": "X"}}})
    writer = _writer(client, tmp_path)
    writer.titles(product_name="Caneca", category=["kitchen"], language="pt")
    writer.titles(product_name="Caneca", category=["kitchen"], language="es")
    assert len(client.calls) == 2


def test_several_variants_cost_one_call():
    """generateCounts is 1–6: asking for six must not mean six calls."""
    client = FakeClient({AiCopyWriter.TITLE_PATH: {"resCode": RES_OK,
                                      "data": {"titles": list("abcdef")}}})
    writer = _writer(client)
    result = writer.titles(product_name="X", category=["c"], language="en",
                           count=6)
    assert len(result.variants) == 6
    assert len(client.calls) == 1


def test_count_is_clamped_to_the_documented_range():
    client = FakeClient()
    writer = _writer(client)
    writer.titles(product_name="X", category=["c"], language="en", count=99)
    assert client.calls[0][1]["generateCounts"] == "6"
    writer.titles(product_name="X", category=["c"], language="en", count=0)
    assert client.calls[1][1]["generateCounts"] == "1"


def test_a_damaged_cache_is_a_miss_not_a_failure(tmp_path):
    client = FakeClient({AiCopyWriter.TITLE_PATH: {"resCode": RES_OK, "data": {"title": "X"}}})
    writer = _writer(client, tmp_path)
    writer.titles(product_name="X", category=["c"], language="en")
    cache_file = next((tmp_path / "cache").glob("*.json"))
    cache_file.write_text("{broken", encoding="utf-8")
    result = writer.titles(product_name="X", category=["c"], language="en")
    assert result.best == "X"          # re-paid, correctly
    assert result.cached is False


def test_an_unwritable_cache_is_a_slowdown_not_a_failure():
    client = FakeClient({AiCopyWriter.TITLE_PATH: {"resCode": RES_OK, "data": {"title": "X"}}})
    writer = AiCopyWriter(client, cache_dir="/proc/nope/cache",
                          sleep=lambda _s: None)
    result = writer.titles(product_name="X", category=["c"], language="en")
    assert result.best == "X"


# ── reading generated text ─────────────────────────────────────────────

@pytest.mark.parametrize("raw,expected", [
    ({"data": {"title": "Caneca 500ml"}}, ["Caneca 500ml"]),
    ({"data": {"titles": ["A", "B", "A"]}}, ["A", "B"]),
    ({"data": "texto simples"}, ["texto simples"]),
    ({"data": {"result": [{"content": "X"}]}}, ["X"]),
    ({"data": {}}, []),
    ({}, []),
])
def test_generated_text_is_read_from_whatever_shape_arrives(raw, expected):
    """The doc types `data` as an object and publishes no inner schema,
    so the reader is shape-agnostic — guessing one would return nothing
    the day the platform picks another."""
    assert _variants_of(raw) == expected


# ── the publisher never loses a language ───────────────────────────────

def test_the_writer_never_raises_and_never_removes_a_language():
    from mape.designer.listing_factory import ListingFactory

    def exploding(*a, **kw):
        raise RuntimeError("boom")

    factory = ListingFactory(client=object(), ai_copy=exploding,
                             ai_languages=("pt",), category_id=100500)
    translations = {"pt": ("título pt", "desc pt")}
    notes = factory._apply_ai_copy("T", "D", translations)
    # the language survives, with the translation untouched
    assert "pt" in translations
    assert translations["pt"] == ("título pt", "desc pt")
    assert notes and "pt" in notes[0]


def test_no_ai_configured_means_no_calls_and_no_notes():
    from mape.designer.listing_factory import ListingFactory

    factory = ListingFactory(client=object())
    assert factory._apply_ai_copy("T", "D", {"pt": ("a", "b")}) == []


def test_without_a_category_the_ai_is_not_called_at_all():
    """The doc REQUIRES the category. Calling anyway would spend quota
    on a guaranteed refusal."""
    from mape.designer.listing_factory import ListingFactory

    class Exploding:
        def titles(self, **kw):
            raise AssertionError("a IA não deveria ter sido chamada")

    factory = ListingFactory(client=object(), ai_copy=Exploding(),
                             ai_languages=("pt",))
    notes = factory._apply_ai_copy("T", "D", {"pt": ("a", "b")})
    assert "categoria" in notes[0].lower()