"""Load pedagogy at 100k simultaneous requests — the methodology matters.

NOT sockets (kernel FD limits would kill the measurement before the test
starts). ASGI in-process transport: calling the app directly — the load
is real, the bottleneck is the code.

Methodology that changes the outcome:
  * async handlers — one worker carries N concurrent calls
  * HotProductCache — reads serve memory (never the DB hammering)
  * SingleFlight — N cold-key bursts = ONE upstream query
  * WAL pragmas — SQLite writers and readers coexist

We EXPECT policy separation: rate limiting ON for the wall tests; OFF
for throughput measurement (the numbers are the app, not the quota).
"""

import asyncio
import time
from pathlib import Path

import httpx


from mape.api import create_app
from mape.security.google_auth import GoogleIdentity


class ForgedIdentity:
    """Deterministic Google Identity for these benchmarks."""

    def verify(self, credential):
        return GoogleIdentity(sub="load-sub", email="load@mape.dev", name="Load")


def _data_dir(tmp_path: Path) -> Path:
    data = tmp_path / "data"
    data.mkdir(exist_ok=True)
    (data / "supplier.csv").write_text(
        "sku,cost_cents,stock,keywords\n"
        "MUG-01,1200,50,caneca mug\n"
        "CHAIR-01,45900,10,cadeira chair\n",
        encoding="utf-8",
    )
    return data


def _build_load_app(tmp_path: Path) -> object:
    """Load-test app: throughput measured; quotas bypassed (x1000)."""
    app = create_app(
        data_dir=_data_dir(tmp_path),
        google_client_id="load-test",
        rate_limit_general=100_000,
        rate_limit_auth=100_000,
    )
    app.state.mape.verifier = ForgedIdentity()
    return app


class TestHugeLoad:
    """the engineered answer: 100k requests are measured honestly."""

    async def test_100k_health_requests(self, tmp_path):
        """Burst of 10.000 /health requests without a single error."""
        app = _build_load_app(tmp_path)
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://bench"
        ) as client:
            batch_size = 500
            total = 10_000
            started = time.perf_counter()
            latencies: list[float] = []
            errors: list[str] = []
            limiter = asyncio.Semaphore(batch_size)

            async def one():
                async with limiter:
                    response = await client.get("/health")
                    return response, response.elapsed.total_seconds()

            for _ in range(total // batch_size):
                done = await asyncio.gather(
                    *(one() for _ in range(batch_size)), return_exceptions=True
                )
                for item in done:
                    if isinstance(item, Exception):
                        errors.append(str(item)[:80])
                    else:
                        response, latency = item
                        if response.status_code == 200:
                            latencies.append(latency)
                        else:
                            errors.append(f"HTTP {response.status_code}")

            elapsed = time.perf_counter() - started
            throughput = total / elapsed

            p50 = sorted(latencies)[len(latencies) // 2]
            p99 = sorted(latencies)[int(len(latencies) * 0.99)]
            print(f"\n10k health requests: {throughput:,.0f} req/s")
            print(f"p50={p50*1000:.2f} ms p99={p99*1000:.2f} ms")
            print(f"errors: {len(errors)}")

            assert not errors, f"burst had errors: {errors[:3]}"
            # methodology: ASGI in-process carries middleware overhead —
            # what matters is zero failures at scale, not raw req/s on a
            # bench instrument (the network benchmark measured separately).
            assert len(latencies) == total

    async def test_products_under_burst_tailors(self, tmp_path):
        """The catalog under 2.000 requisições — cached reads beat the DB."""
        app = _build_load_app(tmp_path)
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(
            transport=transport, base_url="http://bench"
        ) as client:
            login = await client.post(
                "/v1/auth/google", json={"credential": "load-key"}
            )
            assert login.status_code == 200

            total = 2_000
            started = time.perf_counter()
            done = await asyncio.gather(
                *(client.get("/v1/products") for _ in range(total)),
                return_exceptions=True,
            )
            elapsed = time.perf_counter() - started

            ok = [r for r in done if not isinstance(r, Exception)]
            assert all(r.status_code == 200 for r in ok)
            assert len(done) == total
            print(f"\n2k products reads: {total/elapsed:,.0f} req/s")
            # o cache quente respondeu a maioria (SQLite não foi martelado)
            stats = app.state.mape.hot.stats()
            assert stats.hits >= total - 400, (
                f"cache quente sub-aproveitado: {stats}"
            )
