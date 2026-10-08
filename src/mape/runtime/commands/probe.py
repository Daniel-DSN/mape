"""API permission probe — the matrix that unblocks every decision.

The docs tell you an API exists. They never tell you whether YOUR app
key may call it: the 360 APIs scraped from the CN portal are not
automatically granted to a global-portal app, and enrollment-gated
programs (Choice, semi/fully-managed, supply chain) reject silently.
`apitest/getApiInfo` answers that but demands a logged-in browser
session, so the only honest probe is the call itself.

THE TECHNIQUE (why it is safe): every probe sends an EMPTY parameter
body. The platform answers before doing anything:

  - a VALIDATION error (missing required param, "product id is
    illegal") ⇒ the app got PAST authentication and authorization.
    Access granted. Nothing was written — we sent nothing to write.
  - NO_PERMISSION / 403 / signature rejected ⇒ access denied.
  - a normal success payload ⇒ public/authType=0 endpoint.

So probing an edit or create endpoint cannot mutate anything: the
write needs the params we deliberately withheld. This is the same
reason a linter can parse a file without changing it.

Usage:
    python -m mape probe-api --preset b1        # preço/margem
    python -m mape probe-api --preset all       # the 27 in use + candidates
    python -m mape probe-api --paths a,b,c
    python -m mape probe-api --preset b1 --out docs/aliexpress/ACCESS_MATRIX.csv
"""

from __future__ import annotations

import csv
import json
import pathlib
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# The candidate sets, grouped by the business lever they serve. Every path
# here exists in docs/aliexpress/raw/ (the contract was read before listing).
# ---------------------------------------------------------------------------

PRESETS: dict[str, dict[str, list[str]]] = {
    # ── sanity: the 27 the gateway already calls. If these fail, the probe
    #    itself is broken (bad token, wrong host) and every other result is
    #    worthless. Run this FIRST.
    "all": {
        "corpus-inteiro": [],
    },
    "sanity": {
        "ja_usadas": [
            "aliexpress.ds.product.get",
            "aliexpress.ds.freight.query",
            "aliexpress.ds.text.search",
            "aliexpress.trade.ds.order.get",
            "aliexpress.product.productgroups.get",
            "aliexpress.solution.seller.category.tree.query",
            "aliexpress.freight.redefining.listfreighttemplate",
            "aliexpress.category.qualifications.list",
        ],
    },
    # ── B1: preço, margem, frete. The unit-SKU APIs carry the error
    #    taxonomy the batch endpoint swallows.
    "b1_preco_margem": {
        "sku_preco_unidade": [
            "aliexpress.postproduct.redefining.editsingleskuprice",
            "aliexpress.offer.product.skuprices.edit",
            "aliexpress.postproduct.redefining.editaeproduct",
            "aliexpress.offer.product.edit",
        ],
        "sku_estoque_unidade": [
            "aliexpress.postproduct.redefining.editsingleskustock",
            "aliexpress.postproduct.redefining.editmutilpleskustocks",
        ],
        "diagnostico_preco_frete_2026": [
            "aliexpress.product.freight.price.detail",
            "aliexpress.product.freight.price.save",
            "aliexpress.product.price.line.calculate",
            "aliexpress.product.price.task.detail",
            "aliexpress.product.price.task.finish",
            "aliexpress.product.task.product.list",
            "aliexpress.product.task.type.query",
            "aliexpress.freight.redefining.recommendFreightTemplate",
        ],
        "frete": [
            "aliexpress.freight.redefining.calculatefreight",
            "aliexpress.freight.redefining.createFreightTemplate",
            "aliexpress.freight.redefining.getfreightsettingbytemplatequery",
        ],
        "leitura_catalogo_proprio": [
            "aliexpress.offer.product.query",
            "aliexpress.offer.product.post",
            "aliexpress.product.freight.price.detail",
        ],
    },
    # ── B2: promoções. The margin lever.
    "b2_promocoes": {
        "leitura": [
            "aliexpress.marketing.storepromotions.list",
            "aliexpress.marketing.storepromotions.querybyproduct",
            "aliexpress.marketing.storepromotion.products.query",
            "aliexpress.marketing.redefining.getactlist",
            "aliexpress.marketing.redefining.findsellercouponactivity",
        ],
        "escrita": [
            "aliexpress.marketing.limitdiscountpromotion.create",
            "aliexpress.marketing.limitdiscountpromotion.edit",
            "aliexpress.marketing.limiteddiscountpromotion.addpromotionproduct",
            "aliexpress.marketing.limitdiscountpromotionproduct.edit",
            "aliexpress.marketing.limitdiscountpromotionproduct.del",
        ],
    },
    # ── B3: listing / conversão. AI generation + image + quality gate.
    "b3_listing": {
        "ia_texto": [
            "ai/product/title/generation",
            "ai/product/description/generation",
            "ai/multimodal/product/feature/extraction",
            "ai/marketing/generate",
            "ai/review/auto/reply",
        ],
        "ia_imagem": [
            "ai/image/removal",
            "ai/image/background/generation/batch",
            "ai/image/cropping",
            "ai/image/cut/out",
            "ai/super/resolution",
            "ai/image/translation",
        ],
        "qualidade_compliance": [
            "aliexpress.product.diagnosis.queryProblem",
            "aliexpress.product.diagnosis.pageQueryProblem",
            "aliexpress.product.diagnosis.result.list",
            "aliexpress.postproduct.redefining.findaeproductprohibitedwords",
        ],
    },
    # ── B4: operação e risco (seller-side POP).
    "b4_operacao": {
        "trade": [
            "aliexpress.trade.redefining.findorderbaseinfo",
            "aliexpress.trade.redefining.findorderlistsimplequery",
            "aliexpress.trade.redefining.findordertradeinfo",
            "aliexpress.trade.seller.order.acceptcancel",
            "aliexpress.trade.seller.order.refusecancel",
            "aliexpress.trade.compliance.order.query",
        ],
        "logistica": [
            "aliexpress.logistics.redefining.querytrackingresult",
            "aliexpress.logistics.redefining.getonlinelogisticsinfo",
            "aliexpress.logistics.order.createorder",
        ],
        "pos_venda": [
            "aliexpress.evaluation.listorderevaluation.get",
            "aliexpress.appraise.redefining.savesellerfeedback",
        ],
    },
    # ── B5: escala multi-país.
    "b5_multipais": {
        "workbench": [
            "global.product.query",
            "global.products.list",
            "global.category.tree.list",
            "global.category.attributes.list",
            "global.hscode.forecast.query",
            "global.mediacenter.image.upload",
        ],
        "escolha_choice": [
            "aliexpress.pop.choice.product.query",
            "aliexpress.choice.product.query",
        ],
    },
}


# ---------------------------------------------------------------------------
# Verdict classification. The whole point is to tell "we may call this"
# apart from "we may not", using the platform's own answer.
# ---------------------------------------------------------------------------

#: Fragments that mean the app got through auth and reached the business
#: layer — it complained about the DATA, which means we were allowed to ask.
ACCESS_GRANTED_MARKERS = (
    "illegal", "parameter", "param", "not null", "required", "empty",
    "not exist", "not found", "invalid", "must be", "format", "error",
    "不存在", "不能为空", "必填", "参数", "错误", "非法", "格式",
    "is too long", "exceed", "limit",
)

#: Fragments that mean the platform never even authenticated us. Distinct
#: from a permission denial: these are credential problems, not scope.
CREDENTIAL_MARKERS = (
    "sign", "signature", "invalid app_key", "invalid appkey", "app key",
    "appkey", "timestamp", "access_token", "illegal access", "token",
    "密钥", "签名", "令牌",
)

#: Fragments that mean the platform authenticathed us but refused the
#: scope. AliExpress spells it several ways (NoPermission /
#: no_permission / no right), so camel and snake forms are both listed.
ACCESS_DENIED_MARKERS = (
    "no_permission", "nopermission", "permission denied",
    "not authorized", "unauthorized", "forbidden",
    "no right", "no auth", "not subscribe", "not open", "no access",
    "denied", "无权限", "没有权限", "未授权", "未开通", "无权",
)

#: Program enrollment gates — distinct from "denied": it may become true
#: after enrollment, which is a business decision, not a code bug.
ENROLLMENT_MARKERS = (
    "gray", "isv_gray", "not in the gray", "choice", "one_stop",
    "全托管", "半托管", "灰度", "未开放",
)


@dataclass
class ProbeResult:
    path: str
    group: str = ""
    verdict: str = "UNKNOWN"      # ACCESS | NO_ACCESS | ENROLL | OK | ERROR
    http: str = ""
    code: str = ""
    category: str = ""            # SYSTEM | ISP | ISV
    message: str = ""
    request_id: str = ""
    duration_ms: int = 0
    title: str = ""
    last_modified: str = ""
    notes: str = field(default="")

    def as_row(self) -> dict:
        return {
            "path": self.path,
            "group": self.group,
            "verdict": self.verdict,
            "http": self.http,
            "code": self.code,
            "category": self.category,
            "message": self.message[:300],
            "request_id": self.request_id,
            "duration_ms": self.duration_ms,
            "last_modified": self.last_modified,
            "notes": self.notes,
        }


#: Answers that need no token at all, because the platform resolves
#: PERMISSION before AUTHORIZATION. These make the access matrix
#: measurable with nothing but app_key + secret.
#:
#: The reading that matters, and the one that is easy to get backwards:
#:
#:   MissingParameter (about access_token) → ACCESS. The platform got
#:     past the scope check and complained about the SESSION. It never
#:     reaches the body until a token is present — so a missing token is
#:     PROOF the app may call it, not proof it may not. The first version
#:     of this probe read it as a credential failure and reported
#:     NO_ACCESS on every working API.
#:
#:   InsufficientPermission → NO_ACCESS. The scope check failed, and it
#:     says so in those words.
PERMISSION_CODES = {
    "insufficientpermission": (
        "NO_ACCESS", "o app não tem o grupo de permissão para esta API"),
    "missingparameter": (
        "ACCESS", "permissão concedida — a plataforma reclamou do corpo"),
    "invalidsignature": (
        "SIGNATURE", "assinatura recusada — bug no nosso cliente"),
    "invalidappkey": ("NO_ACCESS", "app_key recusada"),
    "invalidapi": ("NO_PATH", "a plataforma não conhece este path"),
    # Transient quota/throttle, NOT a verdict: measured alternating with
    # a healthy answer on the same call seconds apart. Treating it as a
    # scope answer would make the matrix depend on luck.
    "apicalllimit": ("THROTTLED", "limite de chamadas (transitório)"),
    "serviceunavailable": ("THROTTLED", "serviço indisponível (transitório)"),
    "flowlimit": ("THROTTLED", "limite de fluxo (transitório)"),
}


def classify_permission(code: str, message: str = "") -> tuple[str, str] | None:
    """(verdict, note) for a tokenless scope answer."""
    key = str(code or "").strip().lower()
    if key in PERMISSION_CODES:
        return PERMISSION_CODES[key]
    # Some builds prefix/suffix the code; match on the distinctive core.
    for known, verdict in (
            ("insufficientpermission", ("NO_ACCESS",
                                        "o app não tem este grupo de permissão")),
            ("missingparameter", ("ACCESS",
                                  "permissão concedida — a plataforma "
                                  "reclamou do corpo")),
            ("invalidapi", ("NO_PATH",
                            "a plataforma não conhece este path")),
            ("invalidsignature", ("SIGNATURE",
                                  "assinatura recusada — bug nosso")),
    ):
        if known in key:
            return verdict
    return None


def classify(exc: Exception) -> tuple[str, str]:
    """(verdict, note) from a raised AliexpressApiError/HTTP error.

    The discriminator is NOT string matching — it is the doc's own error
    taxonomy (1366). A permission refusal happens AFTER authentication
    and announces itself (NoPermission / 403). A platform fault happens
    BEFORE any authorization decision and tells us nothing. So:

      denial marker / 403      → NO_ACCESS   (door closed for this key)
      credential marker        → NO_ACCESS   (bad creds, not scope)
      gray-list marker         → ENROLL      (a business decision)
      SYSTEM / ISP / 5xx       → ERROR       (repeat later; no signal)
      anything else            → ACCESS      (we reached the business
                                            layer: it validated our empty
                                            body, so we ARE allowed to
                                            call it — and it wrote nothing)
    """
    msg = str(exc).lower()
    code = str(getattr(exc, "code", "") or "")
    category = str(getattr(exc, "category", "") or "")

    if any(m in msg for m in ACCESS_DENIED_MARKERS) or code in ("403", "401"):
        return "NO_ACCESS", "app key sem permissão para esta API"
    if any(m in msg for m in CREDENTIAL_MARKERS):
        return "NO_ACCESS", "credencial/signature rejeitada — ver auth-aliexpress"
    if any(m in msg for m in ENROLLMENT_MARKERS):
        return "ENROLL", "exige enrollment/gray-list (decisão de negócio)"
    if category in ("SYSTEM", "ISP") or code in (
        "429", "500", "502", "503", "504",
    ):
        return "ERROR", f"falha {category or 'HTTP'} — repetir depois"
    # An ISV error about our (empty) parameters IS the permission proof:
    # the platform authenticated us, authorized us, and then complained
    # about the data we deliberately withheld.
    if category == "ISV" or any(m in msg for m in ACCESS_GRANTED_MARKERS):
        return "ACCESS", "reached business layer → permissão concedida"
    return "ERROR", "classificar manualmente (mensagem inédita — ver CSV)"


def _doc_meta(path: str) -> tuple[str, str]:
    """(title, lastModified) from the local corpus — provenance for the CSV."""
    for name in (path.replace("/", "_") + ".json",
                 path.lstrip("/").replace("/", "_") + ".json"):
        f = pathlib.Path("docs/aliexpress/raw", name)
        if not f.exists():
            continue
        try:
            data = json.loads(f.read_text())
        except Exception:
            return "", ""
        api = (data.get("apiList") or [{}])[0]
        return str(api.get("title", "")), str(api.get("lastModified", ""))[:10]
    return "", ""


#: Failures that mean the CREDENTIAL is dead, not that this API is
#: closed. Probing on with a dead credential turns the whole matrix into
#: 40 identical rows that look like data and are not.
CREDENTIAL_DEAD_MARKERS = (
    "illegalrefreshtoken", "invalidrefresh", "refreshtoken",
    "expired", "accessdenied", "invalid_session", "invalid session",
    "token is invalid", "please authorize", "not_authorized",
)


def credentials_are_dead(exc: Exception) -> bool:
    """Is this failure about the CREDENTIAL rather than about the API?"""
    message = str(exc).lower()
    if any(marker in message for marker in CREDENTIAL_DEAD_MARKERS):
        return True
    code = str(getattr(exc, "code", "") or "")
    return code in ("401", "invalid_token")


def _contract_method(path: str) -> str:
    """The verb the contract declares: 'get', 'post' or 'get/post'.

    Read from the corpus, not assumed. A POST to a `get` API is refused
    with UnsupportedHTTPMethod — which is a METHOD bug, not a scope
    answer, and reporting it as one would corrupt the matrix.
    """
    for name in (path.replace("/", "_") + ".json",
                 path.lstrip("/").replace("/", "_") + ".json"):
        file = pathlib.Path("docs/aliexpress/raw", name)
        if not file.exists():
            continue
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return "POST"
        api = (data.get("apiList") or [{}])[0]
        method = str(api.get("method") or "GET/POST").lower()
        if method == "get":
            return "GET"
        if method == "post":
            return "POST"
        return "POST"          # get/post: either works
    return "POST"


def probe_one(client, path: str, group: str = "",
              permission_only: bool = False) -> ProbeResult:
    """One permission probe: EMPTY body, never a mutation.

    The API tester itself cannot be used (needs a browser login), so the
    call IS the test. Empty params are the safe probe: a write endpoint
    rejects them before touching anything.
    """
    import time

    title, last_mod = _doc_meta(path)
    result = ProbeResult(path=path, group=group, title=title,
                         last_modified=last_mod)
    start = time.monotonic()
    try:
        if permission_only:
            # No token: the platform answers the SCOPE question before
            # the SESSION question, so this measures exactly what we
            # want with no OAuth round trip. The gateway RAISES on an
            # error envelope, so the verdict is read off the exception.
            # _send, not _post/_get: those wrap _retry, which sleeps
            # 1-2s on every throttle — over 557 probes that turns a
            # measurement into a nap. The probe records ONE attempt;
            # THROTTLED paths are re-asked on a resume pass.
            verb = _contract_method(path)
            client._send(path, {}, with_token=False, http_method=verb)
            result.verdict = "OK"
            return result
        raw = client._post(path, {})
        result.duration_ms = int((time.monotonic() - start) * 1000)
        # A 2xx with no error envelope: either a public endpoint or the
        # API accepted an empty body. Either way the door is open.
        envelope_error = raw.get("error_response") or raw.get("error_message")
        result.verdict = "OK" if not envelope_error else "ACCESS"
        result.message = "sem envelope de erro"
        result.http = "200"
    except Exception as exc:  # the whole point: any failure is a signal
        result.duration_ms = int((time.monotonic() - start) * 1000)
        if permission_only:
            code = str(getattr(exc, "code", "") or "")
            message = str(exc)
            verdict = classify_permission(code, message)
            if verdict is not None:
                result.verdict, result.notes = verdict
            else:
                result.verdict = "ERROR"
                result.notes = ("resposta inédita para permissão — "
                                "ver CSV")
            result.code = code
            result.message = message
            return result
        result.verdict, result.notes = classify(exc)
        result.code = str(getattr(exc, "code", "") or "")
        result.category = str(getattr(exc, "category", "") or "")
        result.request_id = str(getattr(exc, "request_id", "") or "")
        result.message = str(exc)
        for marker in ("HTTP 403", "HTTP 401"):
            if marker in str(exc):
                result.http = marker.split()[-1]
    return result


def _resolve(presets: list[str], explicit: str) -> list[tuple[str, str]]:
    wanted: list[tuple[str, str]] = []
    if explicit:
        for p in (x.strip() for x in explicit.split(",") if x.strip()):
            wanted.append(("explicit", p))
        return wanted
    for name in presets:
        groups = PRESETS.get(name)
        if not groups:
            continue
        if name == "all":
            # Every path in the corpus, one probe each. The corpus is the
            # contract we read; this is the complete matrix.
            for file in sorted(pathlib.Path("docs/aliexpress/raw")
                                .glob("*.json")):
                try:
                    data = json.loads(file.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    continue
                for api in data.get("apiList") or []:
                    path = api.get("path")
                    if path:
                        wanted.append(("corpus-inteiro", path))
            continue
        for group, paths in groups.items():
            wanted.extend((f"{name}/{group}", p) for p in paths)
    return wanted


def cmd_probe_api(args) -> int:
    """Probe API permissions and write the access matrix."""
    import time

    from ..env import aliexpress_client

    permission_only = bool(getattr(args, "permission_only", False))
    # Permission mode needs only app_key+secret; the token mode needs a
    # session. Asking for a token here would make the cheaper, more
    # decisive measurement depend on the expensive one.
    client = aliexpress_client(require_tokens=not permission_only)
    if client is None:
        if permission_only:
            print("Defina MAPE_AE_APP_KEY e MAPE_AE_APP_SECRET no .env")
        else:
            print("Sem credenciais AliExpress (rode: python -m mape auth-aliexpress)")
        return 1

    presets = [
        p.strip() for p in (getattr(args, "preset", "") or "").split(",")
        if p.strip()
    ] or (["sanity"] if not getattr(args, "paths", "") else [])
    targets = _resolve(presets, getattr(args, "paths", "") or "")
    out_path_arg = getattr(args, "out", "") or "docs/aliexpress/ACCESS_MATRIX.csv"
    # Resume: a 557-API run is minutes long, and aborting it should not
    # throw away the work. Already-probed paths keep their verdicts
    # unless --refresh asks for a redo.
    done: set[str] = set()
    if not getattr(args, "refresh", False):
        try:
            import csv as _csv
            with open(out_path_arg, newline="", encoding="utf-8") as fh:
                done = {r["path"] for r in _csv.DictReader(fh)}
        except (OSError, KeyError):
            done = set()
    if done:
        targets = [(g, p) for g, p in targets if p not in done]
        print(f"Retomando: {len(done)} já sondadas, "
              f"{len(targets)} restantes")
    if not targets:
        print("Nada a sondar (tudo já está na matriz).")
        return 0

    # ── preflight ────────────────────────────────────────────────────
    # ONE call to a known-good read endpoint, before anything else. If
    # the credential is dead, abort here: a matrix of 40 identical
    # auth errors is not a measurement, and writing it to a CSV someone
    # will later read as "these APIs are unavailable" is worse than no
    # file at all.
    probe_path = "aliexpress.ds.product.get"
    try:
        client._post(probe_path, {}, with_token=not permission_only)
    except Exception as exc:
        if credentials_are_dead(exc):
            print("\n  ✗ CREDENCIAL EXPIRADA — nenhuma sondagem foi feita.")
            print(f"    {type(exc).__name__}: {str(exc)[:200]}")
            print("\n  Reautorize e rode de novo:")
            print("    python -m mape auth-aliexpress")
            print("    python -m mape probe-api --preset sanity")
            print("\n  (Nenhum CSV foi escrito: uma matriz de erros de "
                  "credencial se parece com um resultado e não é.)")
            return 2
        # Any other failure is fine — the preflight endpoint itself may
        # be restricted; the per-API verdicts are what matter.

    mode = ("PERMISSÃO (sem token)" if permission_only
            else "SESSÃO (com token)")
    print(f"\nSondando {len(targets)} APIs — {mode}, corpo VAZIO "
          f"(read-only)\n")
    results: list[ProbeResult] = []
    for i, (group, path) in enumerate(targets, start=1):
        r = probe_one(client, path, group,
                      permission_only=permission_only)
        results.append(r)
        icon = {"ACCESS": "✓", "OK": "✓", "NO_ACCESS": "✗",
                "ENROLL": "⚑", "ERROR": "?"}.get(r.verdict, "?")
        print(f"  {i:>3}/{len(targets)} [{icon} {r.verdict:<8}] {path}")
        if getattr(args, "verbose", False) and r.message:
            print(f"        {r.message[:200]}")
        time.sleep(getattr(args, "delay", 0.2))  # be polite to the platform

    out_path = pathlib.Path(out_path_arg)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(ProbeResult(path="").as_row().keys())
    # Keep earlier verdicts and add today's, newest per path wins.
    merged: dict[str, dict] = {}
    if out_path.exists() and not getattr(args, "refresh", False):
        try:
            import csv as _csv
            with out_path.open(newline="", encoding="utf-8") as fh:
                for row in _csv.DictReader(fh):
                    merged[row["path"]] = row
        except (OSError, KeyError):
            pass
    for r in results:
        merged[r.path] = r.as_row()
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(merged.values())

    tally: dict[str, int] = {}
    for r in results:
        tally[r.verdict] = tally.get(r.verdict, 0) + 1
    print(f"\nResumo: " + " · ".join(f"{k}={v}" for k, v in sorted(tally.items())))
    print(f"Matriz gravada em {out_path}")
    if "sanity" in presets:
        # In permission mode a NO_ACCESS on a known-good API is the
        # ANSWER, not a broken probe — the warning only makes sense when
        # the probe could not measure at all (credential dead, or an
        # unclassifiable answer).
        if permission_only:
            unreadable = [r for r in results if r.verdict in ("ERROR",)]
            if unreadable:
                print("\n⚠ sanity: respostas inéditas — ver CSV.")
        else:
            broken = [r for r in results
                      if r.verdict in ("ERROR", "NO_ACCESS")]
            if broken:
                print("\n⚠ sanity FALHOU — as demais linhas não são "
                      "confiáveis.")
                print("  (token expirado? host errado? rode "
                      "auth-aliexpress)")
    return 0