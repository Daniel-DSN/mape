"""Push outbox — the AE Message Push idempotency anchor.

Doc (Message Push): duplicates HAPPEN (at-least-once delivery) and
the endpoint must ACK in <500ms — so the endpoint only RECORDS the
message here (fast) and processing happens after the ACK, with the
``message_hash`` as the exactly-once wall:

- ``record()`` → True when the message is NEW, False when it is a
  duplicate (the hash already landed) — the caller ACKs without
  reprocessing.
- ``mark_processed()`` / ``mark_failed()`` — the processing verdict
- ``list_pending()`` — what a drain (arrival-triggered or the CLI's
  reconciliation) still owes.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.engine import Engine


@dataclass(frozen=True)
class PushMessage:
    """One recorded push — the payload is parsed JSON."""

    message_hash: str
    tenant_id: str
    user_id: int
    app_key: str
    message_type: int
    trade_order_id: str
    payload: dict


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


class PushStore:
    """Persistence for the push outbox (SQLAlchemy Core)."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def record(
        self,
        *,
        message_hash: str,
        tenant_id: str,
        user_id: int,
        app_key: str,
        message_type: int,
        trade_order_id: str,
        payload: dict,
    ) -> bool:
        """Insert the message; True when NEW, False when duplicate.

        ON CONFLICT DO NOTHING speaks both dialects (SQLite 3.24+ and
        PostgreSQL) — a duplicate keeps the ORIGINAL row untouched
        (``processed_at`` survives: a re-delivered message that was
        already processed is not owed again).
        """
        with self._engine.begin() as conn:
            result = conn.execute(
                text("""
                    INSERT INTO push_messages
                        (message_hash, tenant_id, user_id, app_key,
                         message_type, trade_order_id, payload, received_at)
                    VALUES
                        (:h, :t, :u, :k, :m, :o, :p, :now)
                    ON CONFLICT(message_hash) DO NOTHING
                """),
                {
                    "h": message_hash,
                    "t": tenant_id or "default",
                    "u": user_id,
                    "k": app_key,
                    "m": int(message_type or 0),
                    "o": trade_order_id or "",
                    "p": json.dumps(payload, sort_keys=True),
                    "now": _now(),
                },
            )
            return bool(result.rowcount)

    def mark_processed(self, message_hash: str, error: str = "") -> None:
        """The processing verdict — error empty means success."""
        with self._engine.begin() as conn:
            conn.execute(
                text(
                    "UPDATE push_messages SET processed_at = :now, "
                    "process_error = :e WHERE message_hash = :h"
                ),
                {"now": _now(), "e": (error or "")[:500], "h": message_hash},
            )

    def list_pending(self, limit: int = 50) -> list[PushMessage]:
        """Oldest-first rows still owing processing (drain batches)."""
        with self._engine.connect() as conn:
            rows = conn.execute(
                text(
                    "SELECT * FROM push_messages WHERE processed_at IS NULL "
                    "ORDER BY id ASC LIMIT :limit"
                ),
                {"limit": limit},
            ).mappings().all()
        out = []
        for row in rows:
            try:
                payload = json.loads(row["payload"])
            except ValueError:
                payload = {}
            out.append(PushMessage(
                message_hash=row["message_hash"],
                tenant_id=row["tenant_id"],
                user_id=row["user_id"],
                app_key=row["app_key"],
                message_type=row["message_type"],
                trade_order_id=row["trade_order_id"],
                payload=payload,
            ))
        return out

    def stats(self) -> dict:
        """Outbox health — the reconciliation command prints this."""
        with self._engine.connect() as conn:
            row = conn.execute(text(
                "SELECT COUNT(*) AS total, "
                "SUM(CASE WHEN processed_at IS NULL THEN 1 ELSE 0 END) "
                "AS pending FROM push_messages"
            )).mappings().first()
        return {
            "total": row["total"] or 0,
            "pending": row["pending"] or 0,
        }
