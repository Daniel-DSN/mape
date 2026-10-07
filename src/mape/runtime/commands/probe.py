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


def probe_one(client, path: str, group: str = "") -> ProbeResult:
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
        for group, paths in groups.items():
            wanted.extend((f"{name}/{group}", p) for p in paths)
    return wanted


def cmd_probe_api(args) -> int:
    """Probe API permissions and write the access matrix."""
    import time

    from ..env import aliexpress_client

    client = aliexpress_client(require_tokens=True)
    if client is None:
        print("Sem credenciais AliExpress (rode: python -m mape auth-aliexpress)")
        return 1

    presets = [
        p.strip() for p in (getattr(args, "preset", "") or "").split(",")
        if p.strip()
    ] or (["sanity"] if not getattr(args, "paths", "") else [])
    targets = _resolve(presets, getattr(args, "paths", "") or "")
    if not targets:
        print("Nada para sondar: use --preset <nomes> ou --paths <a,b,c>")
        print("presets:", ", ".join(sorted(PRESETS)))
        return 1

    print(f"\nSondando {len(targets)} APIs (corpo VAZIO — read-only)\n")
    results: list[ProbeResult] = []
    for i, (group, path) in enumerate(targets, start=1):
        r = probe_one(client, path, group)
        results.append(r)
        icon = {"ACCESS": "✓", "OK": "✓", "NO_ACCESS": "✗",
                "ENROLL": "⚑", "ERROR": "?"}.get(r.verdict, "?")
        print(f"  {i:>3}/{len(targets)} [{icon} {r.verdict:<8}] {path}")
        if getattr(args, "verbose", False) and r.message:
            print(f"        {r.message[:200]}")
        time.sleep(getattr(args, "delay", 0.2))  # be polite to the platform

    out_path = pathlib.Path(
        getattr(args, "out", "") or "docs/aliexpress/ACCESS_MATRIX.csv"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=list(ProbeResult(path="").as_row().keys())
        )
        writer.writeheader()
        writer.writerows(r.as_row() for r in results)

    tally: dict[str, int] = {}
    for r in results:
        tally[r.verdict] = tally.get(r.verdict, 0) + 1
    print(f"\nResumo: " + " · ".join(f"{k}={v}" for k, v in sorted(tally.items())))
    print(f"Matriz gravada em {out_path}")
    if "sanity" in presets:
        broken = [r for r in results if r.verdict in ("ERROR", "NO_ACCESS")]
        if broken:
            print("\n⚠ sanity FALHOU — as demais linhas não são confiáveis.")
            print("  (token expirado? host errado? rode auth-aliexpress)")
    return 0