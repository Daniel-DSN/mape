"""Contract lint — our API calls checked against the official corpus.

`docs/aliexpress/raw/` holds 557 official contracts. This module reads
the `_post("path", {...})` calls in the gateway and checks each one
against the contract it claims to follow:

- the path exists at all (a typo here is a 404 at runtime);
- every param we send is a param the doc declares;
- every param the doc marks REQUIRED is present.

This is what can be proven WITHOUT credentials. The access matrix
(`probe-api`) answers "may this app key call it"; this answers "does
the call we wrote match the contract we read". Both are needed, and
only this one runs offline.

The parameter check is deliberately one-directional. A param we send
that the doc does not declare is a defect we can prove. A param the
doc declares that we do not send is usually correct (optional), so it
is reported as information, never as an error.
"""

from __future__ import annotations

import ast
import json
import pathlib
from dataclasses import dataclass, field

#: Paths that the corpus stores under a mangled filename (`/` → `_`).
#: Everything else is `<path>.json`.


def _candidate_names(path: str) -> tuple[str, ...]:
    return (path.replace("/", "_") + ".json",
            path.lstrip("/").replace("/", "_") + ".json")


def _rows(value) -> list:
    if isinstance(value, list):
        return value
    if isinstance(value, dict):
        return value.get("data") or []
    return []


def _top_level(items) -> dict[str, dict]:
    """Only the TOP-level parameters.

    The doc nests DTO fields under `children` (`promotion_query_dto` →
    `promotion_type`…). Those are NOT body params: the whole DTO travels
    as ONE JSON string in one body field. Comparing a body param against
    a nested field name produces confident nonsense — the first version
    of this linter reported fourteen false positives for exactly that.
    """
    found: dict[str, dict] = {}
    for node in _rows(items):
        if isinstance(node, dict) and node.get("name"):
            found[str(node["name"])] = node
    return found


def _nested(node: dict) -> dict[str, dict]:
    """The DIRECT fields inside one DTO parameter.

    Not recursive: `product_objects` is a child of the DTO, while
    `buy_max_num` is a child of `product_objects` and therefore TWO
    levels down. Collecting grandchildren made the linter demand
    grandchild keys at the DTO's top level, which the contract never
    asks for.
    """
    found: dict[str, dict] = {}
    for child in node.get("children") or []:
        if isinstance(child, dict) and child.get("name"):
            found[str(child["name"])] = child
    return found


def load_contract(corpus: pathlib.Path, api_path: str) -> dict | None:
    """The official contract for one API path, or None if absent."""
    for name in _candidate_names(api_path):
        file = corpus / name
        if not file.exists():
            continue
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        apis = data.get("apiList") or []
        if apis:
            return apis[0]
        return data
    return None


def _params(items) -> dict[str, dict]:
    """Flatten the doc's nested parameter tree by name (used for DTOs)."""
    found: dict[str, dict] = {}

    def walk(nodes) -> None:
        for node in nodes or []:
            if not isinstance(node, dict):
                continue
            name = node.get("name")
            if name:
                found[str(name)] = node
            walk(node.get("children"))

    walk(items)
    return found


@dataclass
class Finding:
    api_path: str
    level: str          # ERROR | WARN | INFO
    kind: str
    detail: str

    @property
    def summary(self) -> str:
        icon = {"ERROR": "✗", "WARN": "⚠", "INFO": "·"}.get(self.level, "?")
        return f"{icon} [{self.kind}] {self.api_path}: {self.detail}"


@dataclass
class CallSite:
    """One `_post(path, params)` in the source."""

    api_path: str
    param_names: set[str] = field(default_factory=set)
    literal_params: set[str] = field(default_factory=set)
    """Params whose value is a CONSTANT in the source — those are the
    ones we can check by name with certainty. A param built at runtime
    (a variable) still counts as sent; we just cannot prove its value."""

    json_keys: dict[str, set[str]] = field(default_factory=dict)
    """body field → keys of the JSON literal we build for it, when the
    dict is visible in the source."""


def collect_calls(source: pathlib.Path) -> list[CallSite]:
    """Every `_post("path", ...)` call in the file.

    Parsed with `ast`, not grep: a commented-out `_post("...")` must not
    be reported as a live call, and grep cannot tell the difference.
    """
    tree = ast.parse(source.read_text(encoding="utf-8"))
    json_keys = _collect_json_keys(tree)
    # Named dict literals resolve against the ENCLOSING function. A
    # global lookup silently pairs `params` from one method with a
    # `_post` in another, manufacturing params that were never sent —
    # the first version invented a `code` body for nine unrelated
    # calls. Walking the tree once (and resolving per call) also avoids
    # reporting every method twice, which the per-function walk did.
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node
    calls: list[CallSite] = []
    if True:
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            if not isinstance(f, ast.Attribute) or f.attr != "_post":
                continue
            # The path rides the first positional arg OR the `method=`
            # keyword (the auth/DS family calls `self._post(method=...)`).
            # Reading only the positional made that whole family
            # invisible to the lint — the blind spot this closes.
            first = node.args[0] if node.args else None
            if first is None:
                for kw in node.keywords:
                    if kw.arg == "method":
                        first = kw.value
                        break
            if not (isinstance(first, ast.Constant)
                    and isinstance(first.value, str)):
                continue      # a computed path cannot be checked
            site = CallSite(api_path=first.value, json_keys=json_keys)
            scope = _enclosing(node, parents)
            named = _named_dict_literals(scope)
            body = node.args[1] if len(node.args) > 1 else None
            if body is None:
                for kw in node.keywords:
                    if kw.arg == "api_params":
                        body = kw.value
                        break
            if isinstance(body, ast.Name):
                literal = named.get(body.id)
                if literal is not None:
                    # Conditional adds are attributed by the dict NAME
                    # they target, so an inner `query["x"] = …` can never
                    # leak into the outer `params` the call sends.
                    added = _subscript_keys(scope, body.id)
                    body = _merged(literal, added)
            if isinstance(body, ast.Dict):
                for key, value in zip(body.keys, body.values):
                    if isinstance(key, ast.Constant) and isinstance(
                            key.value, str):
                        site.param_names.add(key.value)
                        if isinstance(value, ast.Constant):
                            site.literal_params.add(key.value)
            calls.append(site)
    return calls


def _merged(literal: ast.Dict, added: set[str]) -> ast.Dict:
    """The literal plus every key added by subscript assignment.

    A new key needs a matching placeholder value node — the consumer
    zips keys with values, and a short values list silently drops the
    added keys again (the bug this replaces manufactured a missing
    parameter that the caller actually sent).
    """
    if not added:
        return literal
    keys = list(literal.keys)
    values = list(literal.values)
    present = {
        k.value for k in keys
        if isinstance(k, ast.Constant) and isinstance(k.value, str)
    }
    for name in sorted(added):
        if name in present:
            continue
        keys.append(ast.Constant(value=name))
        values.append(ast.Constant(value=None))
    return ast.Dict(keys=keys, values=values)


def _enclosing(node: ast.AST, parents: dict) -> ast.AST:
    """The function (or module) a node belongs to."""
    current = parents.get(node)
    while current is not None and not isinstance(
            current, (ast.FunctionDef, ast.AsyncFunctionDef)):
        current = parents.get(current)
    return current if current is not None else node


def _named_dict_literals(scope: ast.AST) -> dict[str, ast.Dict]:
    """`name = {...}` literals inside one scope."""
    found: dict[str, ast.Dict] = {}
    for node in ast.walk(scope):
        # `params = {...}` and `params: dict = {...}` are DIFFERENT ast
        # nodes. Reading only Assign silently skipped every annotated
        # dict in the gateway — which is the form this codebase writes —
        # and made six calls look like they sent nothing.
        if isinstance(node, ast.AnnAssign) and isinstance(
                node.value, ast.Dict) and isinstance(node.target, ast.Name):
            found[node.target.id] = node.value
        elif isinstance(node, ast.Assign) and isinstance(
                node.value, ast.Dict):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    found[target.id] = node.value
    return found


def _subscript_keys(scope: ast.AST, target_name: str) -> set[str]:
    """Keys added to ONE dict by `name["key"] = ...` after the literal.

    The gateway's dominant shape is a literal plus conditional adds
    (`if price is not None: params["price"] = ...`). Reading only the
    literal makes every one of those look like a missing REQUIRED
    parameter — fourteen phantom bugs the first time this ran.

    Scoped to the TARGET name: a method often builds two dicts (an
    inner `query` and the outer `params`), and merging every subscript
    in the function into whichever dict the call sends added
    `order_status` — a key of `query` — to the top level of `params`,
    which is exactly the false positive a linter cannot afford.
    """
    keys: set[str] = set()
    for node in ast.walk(scope):
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if (isinstance(target, ast.Subscript)
                    and isinstance(target.value, ast.Name)
                    and target.value.id == target_name
                    and isinstance(target.slice, ast.Constant)
                    and isinstance(target.slice.value, str)):
                keys.add(target.slice.value)
    return keys


def check_call(
    call: CallSite,
    contract: dict | None,
    *,
    common_params: set[str] | None = None,
) -> list[Finding]:
    """One call against its contract."""
    findings: list[Finding] = []
    if contract is None:
        findings.append(Finding(
            call.api_path, "ERROR", "path-desconhecido",
            "este path não existe no corpus oficial — 404 em runtime",
        ))
        return findings

    declared = _top_level(contract.get("parameters"))
    allowed = set(declared) | set(common_params or set())

    # No flat params at all: the body is one JSON field (the
    # solution.product.* family), and names inside it are not
    # verifiable by name from the call site.
    if not declared:
        findings.append(Finding(
            call.api_path, "INFO", "corpo-json",
            "a doc tipa o corpo como objeto único; os nomes internos não "
            "são verificáveis a partir da chamada",
        ))
        return findings

    unknown = sorted(call.param_names - allowed)
    if unknown:
        findings.append(Finding(
            call.api_path, "ERROR", "param-inexistente",
            f"envia {unknown} que a doc NÃO declara (a doc aceita: "
            f"{sorted(allowed)})",
        ))

    required = {
        name for name, node in declared.items()
        if node.get("required") in (True, "true", "yes", "1")
    }
    missing = sorted(required - call.param_names)
    if missing:
        findings.append(Finding(
            call.api_path, "ERROR", "param-obrigatorio",
            f"a doc exige {missing} no TOPO e a chamada não envia",
        ))

    # For each DTO we send, check its own required children against the
    # JSON we build — this is where a real omission hides.
    for name in sorted(call.param_names & set(declared)):
        node = declared[name]
        inner = _nested(node)
        if not inner:
            continue
        inner_required = {
            field for field, spec in inner.items()
            if spec.get("required") in (True, "true", "yes", "1")
        }
        if not inner_required:
            continue
        provided = _json_keys(call, name)
        if provided is None:
            findings.append(Finding(
                call.api_path, "INFO", "dto-nao-verificavel",
                f"{name}: a doc exige {sorted(inner_required)} dentro do "
                f"JSON, que é montado em runtime — não verificável aqui",
            ))
            continue
        inner_missing = sorted(inner_required - provided)
        if inner_missing:
            findings.append(Finding(
                call.api_path, "ERROR", "dto-obrigatorio",
                f"{name}: a doc exige {inner_missing} dentro do JSON e não "
                f"são enviados",
            ))
    return findings


def _json_keys(call: CallSite, body_field: str) -> set[str] | None:
    """The keys of the JSON literal this call builds for `body_field`.

    Only for the shape we actually write: `_post(path, {field:
    json.dumps({...})})`. Returns None when the value is computed, which
    is information, never a silent pass.
    """
    return call.json_keys.get(body_field)


def _collect_json_keys(tree: ast.AST) -> dict[str, set[str]]:
    """Map body-field → keys, for literals we can see in the source."""
    result: dict[str, set[str]] = {}

    class Visitor(ast.NodeVisitor):
        def visit_Call(self, node: ast.Call) -> None:
            func = node.func
            if (isinstance(func, ast.Attribute) and func.attr == "_post"
                    and len(node.args) > 1
                    and isinstance(node.args[1], ast.Dict)):
                for key, value in zip(node.args[1].keys,
                                      node.args[1].values):
                    if not (isinstance(key, ast.Constant)
                            and isinstance(key.value, str)):
                        continue
                    keys = _dumps_keys(value)
                    if keys is not None:
                        result[key.value] = keys
            self.generic_visit(node)

    Visitor().visit(tree)
    return result


def _dumps_keys(node: ast.AST) -> set[str] | None:
    """Keys of `json.dumps({...})` — None when the dict is computed."""
    if not isinstance(node, ast.Call):
        return None
    inner = node.args[0] if node.args else None
    if not isinstance(inner, ast.Dict):
        return None
    keys = set()
    for key in inner.keys:
        if isinstance(key, ast.Constant) and isinstance(key.value, str):
            keys.add(key.value)
        else:
            return None       # spread or computed key: give up honestly
    return keys


#: Params the gateway adds to every signed call (GOP system params).
#: They ride the query string, not the body, but a method that sends
#: them explicitly should not be reported as inventing a param.
GOP_SYSTEM_PARAMS = {"app_key", "timestamp", "sign", "access_token",
                     "partner_id", "sign_method"}

#: System-level GOP endpoints (the OAuth token flow) — documented in
#: AUTHORIZATION.process.md / SIGNATURE_ALGORITHM.md, not part of the
#: aliexpress.* API corpus (their address is /rest{method}, a family
#: the corpus never captured).
SYSTEM_PATHS = {"/auth/token/create", "/auth/token/refresh"}


def lint_gateway(
    source: pathlib.Path, corpus: pathlib.Path
) -> list[Finding]:
    """Every finding in one gateway file."""
    findings: list[Finding] = []
    for call in collect_calls(source):
        if call.api_path in SYSTEM_PATHS:
            continue  # system-level: no aliexpress.* contract exists
        contract = load_contract(corpus, call.api_path)
        findings.extend(
            check_call(call, contract, common_params=GOP_SYSTEM_PARAMS)
        )
    return findings


def report(findings: list[Finding]) -> str:
    errors = [f for f in findings if f.level == "ERROR"]
    warns = [f for f in findings if f.level == "WARN"]
    infos = [f for f in findings if f.level == "INFO"]
    lines = [f.summary for f in errors + warns + infos]
    lines.append("")
    lines.append(
        f"{len(errors)} erro(s), {len(warns)} aviso(s), {len(infos)} info"
    )
    return "\n".join(lines)