"""Quality queue — what the platform says is wrong with our listings.

The counterpart to `mape promo`: this one does not spend money, it
reports. Its value is turning `optimization_suggestion` — text the
marketplace writes about YOUR product — into a worklist instead of
something buried in a seller-center page.

The publish gate itself lives in `market.quality`; this command shows
the queue and what the gate would decide, so the decision is inspectable
before a pipeline depends on it.
"""

from __future__ import annotations

from ...market.quality import (
    BLOCKING_STATUSES, STATUS_LABELS, parse_diagnoses,
    parse_problem_types, publish_gate,
)


def cmd_quality(args) -> int:
    """List the products the platform flagged, with their suggestions."""
    from ..env import aliexpress_client

    status = int(getattr(args, "status", 0) or 0)
    page_size = int(getattr(args, "limit", 20) or 20)
    show_types = bool(getattr(args, "types", False))

    client = aliexpress_client(require_tokens=True)
    if client is None:
        return 1

    if show_types:
        types = parse_problem_types(client.quality_problem_types())
        print("\n  Tipos de problema que a plataforma verifica:")
        for t in types:
            print(f"    {t.summary}")
        if not types:
            print("    (nenhum tipo devolvido)")
        print()
        return 0

    try:
        raw = client.products_needing_optimization(
            operate_status=status, page_size=page_size,
        )
    except Exception as exc:
        print(f"  ✗ diagnóstico indisponível: {str(exc)[:200]}")
        print("    Sem isso o portão publica em modo 'sem diagnóstico' — "
              "o post da plataforma valida por conta própria.")
        return 1

    diagnoses = parse_diagnoses(raw)
    total = raw.get("total_count") if isinstance(raw, dict) else None
    print(f"\n  Fila de otimização (operate_status={status} "
          f"= {STATUS_LABELS.get(status, status)}): "
          f"{len(diagnoses)} nesta página"
          + (f" de {total} no total" if total not in (None, "") else ""))
    if not diagnoses:
        print("  ✓ nada na fila — a plataforma não aponta problemas aqui.")
        return 0

    blocking = 0
    print()
    for d in diagnoses:
        verdict = publish_gate(d)
        if d.operate_status in BLOCKING_STATUSES:
            blocking += 1
        print(f"    {d.summary}")
        if verdict.suggestion:
            print(f"        portão: {verdict.reason}")
        if d.problem_description:
            print(f"        problema: {d.problem_description}")

    print(f"\n  {blocking} de {len(diagnoses)} BLOQUEIAM a publicação "
          f"(o resto foi decidido pelo seller e o portão respeita).")
    return 0