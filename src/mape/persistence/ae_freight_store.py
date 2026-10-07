"""AeFreightStore — the delivery-quote cache behind the catalog badges.

The supplier dimension (local vs international origin) comes from
ds.freight.query's delivery_options[].ship_from_country — but one
quote per card is the EXPENSIVE call in a browse grid. This cache
answers the second view instantly: every quote lives 1 hour
(freight tables move slower than that), keyed
(product_id, ship_to_country, sku_id) because the same product can
quote differently per market and per variant.

Wall-clock TTL (time.time()): the per-boot monotonic clock resets
under serverless — a cache whose clock forgets itself expires
wrong on every instance.
"""

from __future__ import annotations

import json
import time

from sqlalchemy import text
from sqlalchemy.engine import Engine

TTL_HOUR = 3600


class AeFreightStore:
    """Per-market, per-SKU delivery quotes (cache, never the books)."""

    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def get_fresh(
        self, product_id: str, ship_to: str = "BR", sku_id: str = "",
    ) -> list[dict] | None:
        """The cached options when fresh; None → dial the API."""
        with self._engine.connect() as conn:
            row = conn.execute(text("""
                SELECT options_json FROM aliexpress_freight_cache
                WHERE product_id = :pid AND ship_to_country = :mkt
                  AND sku_id = :sku AND fresh_until > :now
            """), {
                "pid": str(product_id),
                "mkt": (ship_to or "BR").upper()[:2],
                "sku": str(sku_id or ""),
                "now": time.time(),
            }).mappings().first()
        if row is None:
            return None
        return json.loads(row["options_json"] or "[]")

    def put(
        self,
        product_id: str,
        options: list[dict],
        ship_to: str = "BR",
        sku_id: str = "",
    ) -> None:
        """Cache one product's delivery options for 1 hour."""
        now = time.time()
        with self._engine.begin() as conn:
            conn.execute(text("""
                INSERT INTO aliexpress_freight_cache (
                    product_id, ship_to_country, sku_id, options_json,
                    fetched_at, fresh_until
                ) VALUES (
                    :pid, :mkt, :sku, :opts, :now, :until
                )
                ON CONFLICT(product_id, ship_to_country, sku_id)
                DO UPDATE SET
                    options_json = excluded.options_json,
                    fetched_at = excluded.fetched_at,
                    fresh_until = excluded.fresh_until
            """), {
                "pid": str(product_id),
                "mkt": (ship_to or "BR").upper()[:2],
                "sku": str(sku_id or ""),
                "opts": json.dumps(list(options or [])),
                "now": now,
                "until": now + TTL_HOUR,
            })
