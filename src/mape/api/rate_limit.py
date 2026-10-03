"""Rate limiting — the first wall (middleware).

Token bucket per client IP, in memory, thread-safe:
- general requests: 120/minute
- auth endpoints (login): 10/minute — brute force on Google
  credentials is pointless, but we still refuse floods

429 Too Many Requests when the bucket is empty.
"""

from __future__ import annotations

import threading
import time

from fastapi import Request
from fastapi.responses import JSONResponse

AUTH_PATHS = ("/v1/auth/google",)
AUTH_RATE = 10
GENERAL_RATE = 120
WINDOW_SECONDS = 60.0


class _Bucket:
    __slots__ = ("tokens", "updated_at")

    def __init__(self, tokens: int) -> None:
        self.tokens = float(tokens)
        self.updated_at = time.time()


class RateLimiter:
    """Token bucket per key (client IP), one refill window."""

    def __init__(
        self,
        general_rate: int = GENERAL_RATE,
        auth_rate: int = AUTH_RATE,
        window: float = WINDOW_SECONDS,
    ) -> None:
        self._general_rate = general_rate
        self._auth_rate = auth_rate
        self._window = window
        self._buckets: dict[str, _Bucket] = {}
        self._lock = threading.Lock()

    def check(self, key: str, is_auth: bool) -> tuple[bool, int]:
        """(allowed, retry_after_seconds).

        The bucket key includes the class (auth vs general): a login
        flood must never drain the general budget, and vice versa.
        """
        rate = self._auth_rate if is_auth else self._general_rate
        bucket_key = f"{key}:auth" if is_auth else f"{key}:gen"
        now = time.time()
        with self._lock:
            bucket = self._buckets.get(bucket_key)
            if bucket is None:
                bucket = _Bucket(float(rate))
                self._buckets[bucket_key] = bucket
            # Refill proportional to the time passed
            elapsed = now - bucket.updated_at
            bucket.tokens = min(float(rate), bucket.tokens + elapsed * rate / self._window)
            bucket.updated_at = now
            if bucket.tokens < 1.0:
                retry = max(1, int(self._window * (1 - bucket.tokens) / rate))
                return False, retry
            bucket.tokens -= 1.0
            return True, 0

    def purge_old(self) -> None:
        """Housekeeping: drop buckets idle for many windows."""
        cutoff = time.time() - self._window * 10
        with self._lock:
            dead = [k for k, b in self._buckets.items() if b.updated_at < cutoff]
            for key in dead:
                del self._buckets[key]


def _client_ip(request: Request) -> str:
    """Behind a reverse proxy the real IP arrives in X-Forwarded-For."""
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


async def rate_limit_middleware(request: Request, call_next):
    limiter: RateLimiter = request.app.state.mape_rate_limiter
    # without a base_url scheme can be missing (raw ASGI runs) — don't crash
    path = request.url.path if hasattr(request.url, 'path') else request.scope.get('path', '')
    is_auth = path in AUTH_PATHS
    allowed, retry_after = limiter.check(_client_ip(request), is_auth)
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"detail": "too many requests — slow down"},
            headers={"Retry-After": str(retry_after)},
        )
    response = await call_next(request)
    # Security headers on every response (HSTS when behind TLS)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    if request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response
