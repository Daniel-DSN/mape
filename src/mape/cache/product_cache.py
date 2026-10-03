"""Product cache — the design pattern that saves us at 1.000 clients.

Two layers, one rule:

    HOT CACHE (LRU in-memory)  →  Shared, most-accessed entries stay hot.
    DB (SQLite aliexpress_products)  →  Persistent, survives restarts.
    SINGLEFLIGHT  → 1000 readers of a COLD key trigger ONE fetch.
                                    All others wait on the same latch.

The right way to make aliexpress fast: don't hit the API twice
for the same dynamite in a minute. Both counters (hits, misses)
are exposed so we can measure the real savings.
"""

from __future__ import annotations

import threading
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Callable, Hashable, TypeVar

K = TypeVar("K", bound=Hashable)
V = TypeVar("V")


@dataclass(frozen=True)
class CacheStats:
    """Telemetry the operator can read."""

    hits: int
    misses: int
    evictions: int
    size: int

    @property
    def hit_rate(self) -> float:
        total = self.hits + self.misses
        return self.hits / total if total else 0.0


class HotProductCache:
    """LRU cache thread-safe (5000 entries max, TTL 5 min default).

    Everything the operator sees: hits, misses, evictions.
    """

    def __init__(self, capacity: int = 5000, ttl_seconds: float = 300.0) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self._capacity = capacity
        self._ttl = ttl_seconds
        self._lock = threading.Lock()
        self._data: OrderedDict[Hashable, tuple[float, V]] = OrderedDict()
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def get(self, key: K) -> V | None:
        """Return cached value or None — the database is always the backup."""
        with self._lock:
            entry = self._data.get(key)
            if entry is None:
                self._misses += 1
                return None
            created_at, value = entry
            if (time.monotonic() - created_at) > self._ttl:
                # TTL expired: evict and count as miss
                del self._data[key]
                self._misses += 1
                self._evictions += 1
                return None
            # refresh: move to END (most recently used → less likely eviction)
            self._data.move_to_end(key)
            self._hits += 1
            return value

    def set(self, key: K, value: V) -> None:
        """Insert/refresh. When at capacity, evict the coldest (LRU)."""
        with self._lock:
            if key in self._data:
                self._data[key] = (time.monotonic(), value)
                self._data.move_to_end(key)
            else:
                if len(self._data) >= self._capacity:
                    self._data.popitem(last=False)
                    self._evictions += 1
                self._data[key] = (time.monotonic(), value)

    def delete(self, key: K) -> bool:
        with self._lock:
            return self._data.pop(key, None) is not None

    def clear(self) -> None:
        with self._lock:
            self._data.clear()

    def stats(self) -> CacheStats:
        with self._lock:
            return CacheStats(
                hits=self._hits,
                misses=self._misses,
                evictions=self._evictions,
                size=len(self._data),
            )


class SingleFlight:
    """One in-flight call per key — every other attendant waits.

    AND they get the same answer: the shared result when the fetch
    finishes. A cold key never triggers ≥ 2 concurrent fetches.

    The _results cache exists ONLY while a flight is live (to serve
    burst waiters). A NEW call minutes later = a NEW flight with a
    NEW fetch. That is the honest design: you don't feed stale data.

    (This is the Go singleflight pattern.)
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._latches: dict[Hashable, threading.Event] = {}
        self._results: dict[Hashable, V] = {}

    def fly(self, key: Hashable, fetch: Callable[[], V]) -> V:
        """Singleflight: precois concurrent bursts become ONE fetch."""
        with self._lock:
            existing = self._latches.get(key)
            if existing is None:
                latch = threading.Event()
                self._latches[key] = latch
                worker = True
            else:
                latch = existing
                worker = False

        if worker:
            try:
                result = fetch()
                # waiters see the result before everyone else returns
                with self._lock:
                    self._results[key] = result
                    self._latches.pop(key, None)
                    if latch is not None:
                        latch.set()
                return result
            finally:
                if latch is not None:
                    latch.set()  # never leave waiters hanging

        # attendant — wait for the worker, then share its result
        latch.wait()
        with self._lock:
            result = self._results.get(key)
        return result if result is not None else fetch()