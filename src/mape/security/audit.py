"""Audit — the trail of every sensitive operation.

Records WHAT happened, WHEN, and the outcome. Never stores secrets
(tokens, keys) — only the operation and its result.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


class AuditLog:
    """Append-only audit trail (JSON lines, one event per line)."""

    def __init__(self, path: Path) -> None:
        self._path = Path(path)

    def record(
        self,
        operation: str,
        detail: dict | None = None,
        user: str = "",
        tenant: str = "",
    ) -> None:
        """Record one operation with AUTHORSHIP (who, in which tenant).

        Never raises — audit must not break the app. Never stores
        secrets — only the operation, its author, and the result.
        """
        event = {
            "operation": operation,
            "detail": detail or {},
            "user": user,
            "tenant": tenant,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            with open(self._path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(event, ensure_ascii=False) + "\n")
        except OSError:
            pass  # audit is best-effort; the operation proceeds

    def tail(self, limit: int = 20) -> list[dict]:
        """Read the most recent events."""
        if not self._path.exists():
            return []
        lines = self._path.read_text(encoding="utf-8").strip().splitlines()
        events = []
        for line in lines[-limit:]:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return events
