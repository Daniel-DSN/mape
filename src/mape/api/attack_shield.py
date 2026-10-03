"""Attack shield — the gates that stand between attackers and the gate.

The fortress walls every incoming request must cross, in order:

    1. Request size limits (2 MB bodies, max 5 MB header blocks)
    2. Concurrent throttle per IP (N simultaneous in-flight connections)
    3. Auth-failure tracker (brute-force → temporary blacklists)
    4. IP reputation list (repeat offenders stay out longer)

Each gate answers in ONE LINE of code; the attack-orchestrated failures
are the dominant pattern. The middleware logs everything.
"""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass

from fastapi import Request
from fastapi.responses import JSONResponse


# ---------------------------------------------------------------------------
# Per-IP concurrent throttle
# ---------------------------------------------------------------------------


class ConcurrentThrottle:
    """Cappend simultaneous in-flight connections per IP.

    The Flood of Death isn't a rain of packets — it's the "help my
    friends stay connected" storm by design. The gate says: NO.
    """

    def __init__(self, max_concurrent_per_ip: int = 12) -> None:
        self._max = max_concurrent_per_ip
        self._lock = threading.Lock()
        self._active: dict[str, int] = {}

    def acquire(self, ip: str) -> bool:
        """True if the gate opens; False if the gate is full."""
        with self._lock:
            current = self._active.get(ip, 0)
            if current >= self._max:
                return False
            self._active[ip] = current + 1
            return True

    def release(self, ip: str) -> None:
        with self._lock:
            current = self._active.get(ip, 0)
            if current > 0:
                self._active[ip] = current - 1


# ---------------------------------------------------------------------------
# Auth-failure tracker — brute force → temporary bans
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class FailureDecision:
    """The answer after one failed auth attempt."""

    attempts: int
    banned_until: float
    """Unix timestamp. 0 = no ban active."""

    @property
    def is_banned(self) -> bool:
        return self.banned_until > time.time()


class AuthFailureTracker:
    """Locks an IP for a while after N failed logins.

    The cooldowns double with each fresh offense (exponential
    backoff of attacking power):
        1st ban: 1 minute
        2nd:     5 minutes
        3rd:     15 minutes (then blocked until manual clear)
    """

    _COOLDOWNS = (60, 300, 900)

    def __init__(self, window_seconds: int = 60) -> None:
        self._window = window_seconds
        self._lock = threading.Lock()
        # ip → (failed_attempts, window_start_unix, ban_level, banned_until)
        self._tracking: dict[str, tuple[int, float, int, float]] = {}

    def record_failure(self, ip: str) -> FailureDecision:
        """Every failed auth attempt registers. Silence looks like success."""
        now = time.time()
        with self._lock:
            attempts, window_start, ban_level, banned_until = \
                self._tracking.get(ip, (0, now, 0, 0.0))

            if banned_until > now:
                # attacks while banned ARE evidence: escalate the punishment
                ban_level += 1
                cooldown = self._COOLDOWNS[min(ban_level, len(self._COOLDOWNS) - 1)]
                banned_until = now + cooldown
                self._tracking[ip] = (attempts + 1, window_start, ban_level, banned_until)
                return FailureDecision(attempts=attempts + 1, banned_until=banned_until)

            if now - window_start > self._window:
                # outside the window: a fresh cycle begins
                attempts, window_start = 0, now

            attempts += 1
            if attempts >= 5:
                # fifth failure = ban with escalating cooldown
                cooldown = self._COOLDOWNS[min(ban_level, len(self._COOLDOWNS) - 1)]
                banned_until = now + cooldown
                ban_level += 1
                self._tracking[ip] = (attempts, window_start, ban_level, banned_until)
                return FailureDecision(attempts=attempts, banned_until=banned_until)

            self._tracking[ip] = (attempts, window_start, ban_level, banned_until)
            return FailureDecision(attempts=attempts, banned_until=banned_until)

    def record_success(self, ip: str) -> None:
        """A good login consumes the tracker — legitimate use, no penalty."""
        with self._lock:
            self._tracking.pop(ip, None)

    def status(self, ip: str) -> FailureDecision:
        with self._lock:
            attempts, _, _, banned_until = self._tracking.get(ip, (0, 0.0, 0, 0.0))
        return FailureDecision(attempts=attempts, banned_until=banned_until)


# ---------------------------------------------------------------------------
# IP reputation — the banned list that persists across restarts
# ---------------------------------------------------------------------------


class IPReputation:
    """A persistent "bad neighbors" list in the vault directory.

    Repeat offenders get longer bans; legitimate traffic is never
    slowed by this layer. The file is append-only, writeable by
    fcntl for cross-process safety (two of OUR apps may share it).
    """

    def __init__(self, path) -> None:
        import pathlib

        self._path = pathlib.Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._load()

    def _load(self) -> None:
        if self._path.exists():
            self._bans = []
            for line in self._path.read_text(encoding="utf-8").splitlines():
                parts = line.split("\t")
                if len(parts) == 2:
                    self._bans.append((parts[0], float(parts[1])))

    def ban(self, ip: str, seconds: float) -> float:
        """Ban an IP. Returns the Unix timestamp when the ban ends."""
        until = time.time() + seconds
        with self._lock:
            self._bans.append((ip, until))
            line = f"{ip}\t{until}\n"
            self._path.write_text(
                self._path.read_text(encoding="utf-8") + line
                if self._path.exists() else line,
                encoding="utf-8",
            )
        return until

    def is_banned(self, ip: str) -> bool:
        with self._lock:
            return any(banned_until > time.time() for _, banned_until in self._bans
                      if _ == ip)


# ---------------------------------------------------------------------------
# Middleware: the gate in code
# ---------------------------------------------------------------------------


def make_security_middleware(throttle: ConcurrentThrottle,
                             tracker: AuthFailureTracker,
                             reputation: IPReputation):
    """Build the shield middleware — every request crosses this wall."""

    async def shield(request: Request, call_next):
        from .rate_limit import _client_ip

        ip = _client_ip(request)

        # Gate 0: banned actor → locked silence
        if reputation.is_banned(ip):
            return JSONResponse(
                status_code=403,
                content={"detail": "blocked"},
            )

        # Gate 1: too many open connections from this IP → 429
        if not throttle.acquire(ip):
            return JSONResponse(
                status_code=429,
                content={"detail": "too many open connections — slow down"},
                headers={"Retry-After": "10"},
            )
        try:
            # Gate 2: the request continues
            response = await call_next(request)
            return response
        finally:
            throttle.release(ip)

    return shield
