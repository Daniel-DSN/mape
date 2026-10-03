"""Response cache — never ask the same question twice.

GET requests that return the same data (commission quotes for the
same product+price, shipping costs for the same dimensions, trends)
are cached with a TTL. The first call hits the API; subsequent calls
within the TTL window return the cached response instantly.

Only GET requests are cached (POST has side effects; caching those
would be a bug). The cache key is built from path + sorted params.
"""

from __future__ import annotations

import threading
import time
from typing import Any


class ResponseCache:
    """TTL-based cache for GET responses.

    The gateway consults this before making a network call. If a
    fresh cached response exists, the network is never touched.

    TTL default: 300 seconds (5 minutes). Commission tables and
    shipping costs don't change more often than that.
    """

    def __init__(self, ttl_seconds: int = 300) -> None:
        self.ttl = ttl_seconds
        self._lock = threading.Lock()
        self._store: dict[str, tuple[float, Any]] = {}

    def _key(self, path: str, params: dict | None) -> str:
        """Build a stable cache key from path + sorted params."""
        if not params:
            return path
        sorted_params = "&".join(
            f"{k}={v}" for k, v in sorted(params.items())
        )
        return f"{path}?{sorted_params}"

    def get(self, path: str, params: dict | None = None) -> Any | None:
        """Return the cached response, or None if stale/missing."""
        key = self._key(path, params)
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            timestamp, value = entry
            if time.monotonic() - timestamp > self.ttl:
                del self._store[key]
                return None
            return value

    def put(self, path: str, params: dict | None, value: Any) -> None:
        """Cache a GET response."""
        key = self._key(path, params)
        with self._lock:
            self._store[key] = (time.monotonic(), value)

    def clear(self) -> None:
        """Flush the cache (fresh data for a new session)."""
        with self._lock:
            self._store.clear()

    def stats(self) -> dict:
        """How many entries, how many were avoided."""
        with self._lock:
            return {"entries": len(self._store), "ttl_seconds": self.ttl}
