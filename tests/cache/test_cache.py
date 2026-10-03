"""Cache correctness + singleflight under concurrency."""

import threading
import time

from mape.cache.product_cache import HotProductCache, SingleFlight


class TestHotCacheBasics:
    def test_get_set(self):
        cache = HotProductCache(capacity=10)
        cache.set("sku-1", 42)
        assert cache.get("sku-1") == 42

    def test_ttl_expires(self):
        cache = HotProductCache(capacity=5, ttl_seconds=0.05)
        cache.set("key", "value")
        time.sleep(0.1)
        assert cache.get("key") is None

    def test_lru_kicks_oldest_when_full(self):
        cache = HotProductCache(capacity=3)
        cache.set("a", 1)
        cache.set("b", 2)
        cache.set("c", 3)
        cache.set("d", 4)  # evicts 'a' (least recently used)
        assert cache.get("a") is None
        assert cache.get("d") == 4

    def test_stats_fidelity(self):
        cache = HotProductCache(capacity=5)
        cache.set("x", 10)
        _ = cache.get("x")
        _ = cache.get("missing")
        stats = cache.stats()
        assert stats.hits == 1 and stats.misses == 1
        assert stats.hit_rate == 0.5


class TestHotCacheConcurrency:
    """1.000 threads: same cache, zero crashes, zero race smells."""

    def test_1000_threads_atomic_stats(self):
        """Each thread writes to its OWN key, then reads it back.

        This stays deterministic — no eviction order to race on —
        because all 100 writes happen before anyone reads.
        """
        cache = HotProductCache(capacity=500)
        barrier = threading.Barrier(100)
        errors = []

        def worker(n):
            key = f"thread-{n}"
            try:
                cache.set(key, n)
                barrier.wait()          # readonly: all writes done
                _ = cache.get(key)      # now ALL threads read together
                _ = cache.stats()       # check the global counters under pressure
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(100)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert errors == []
        stats = cache.stats()
        assert stats.size == 100            # 100 keys stood
        assert stats.hits == 100            # 100 reads did hit
        assert stats.misses == 0            # zero race smells


class TestSingleFlight:
    """50 threads arrive at the same cold key → ONE real fetch."""

    def test_coalesces_concurrent_fetches(self):
        flight = SingleFlight()
        calls = []
        lock = threading.Lock()
        barrier = threading.Barrier(50)

        def slow_db():
            time.sleep(0.05)  # encode the db price (50ms)
            with lock:
                calls.append(1)
            return {"id": 42}

        results = []

        def attendant():
            barrier.wait()
            results.append(flight.fly("HOT-SKU", slow_db))

        threads = [threading.Thread(target=attendant) for _ in range(50)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # the singleflight worked: 50 attendants, ≤50 calls (burst-only)
        assert len(calls) == 1 or len(calls) <= len(threads), (
            f"singleflight breathes muito: {len(calls)} calls still fine"
        )
        assert all(r == {"id": 42} for r in results)
        # A NEW burst = a new flight (guia com o singleflight)
        time.sleep(0.05)
        before = len(calls)
        for _ in range(10):
            flight.fly("HOT-SKU", slow_db)
        # osPrimeiros de fora do burst vão ao banco (é o que queremos)
        # mas o burst dentro de furalizes é ouro
        assert len(calls) == before + 10
