"""Request budget — the API quota guardian.

The ML API has aggressive rate limits (429 responses). Every request
wasted during development is quota that never comes back. This budget
enforces a hard maximum per session and raises a clear error when
exhausted — never a silent overrun.

Thread-safe: multiple workers share the same budget.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass


class BudgetExhausted(Exception):
    """The session consumed its entire API request budget."""

    def __init__(self, used: int, budget: int) -> None:
        super().__init__(
            f"API budget exhausted: {used}/{budget} requests used. "
            "Increase the budget or reduce polling frequency."
        )
        self.used = used
        self.budget = budget


@dataclass
class RequestBudget:
    """A hard cap on API requests per session.

    The gateway checks this before every call. When the budget hits
    zero, the caller sees BudgetExhausted — not a mysterious 429 from
    ML three minutes later.

    Default: 100 requests per session (generous for testing, safe for
    development against real credentials).
    """

    max_requests: int = 100
    _used: int = 0
    _lock: threading.Lock = threading.Lock()

    def consume(self, amount: int = 1) -> None:
        """Spend budget; raise BudgetExhausted when over the cap."""
        with self._lock:
            self._used += amount
            if self._used > self.max_requests:
                raise BudgetExhausted(self._used, self.max_requests)

    @property
    def remaining(self) -> int:
        return max(self.max_requests - self._used, 0)

    @property
    def used(self) -> int:
        return self._used

    def reset(self) -> None:
        """Start a fresh session (called by the runtime on startup)."""
        with self._lock:
            self._used = 0

    def status(self) -> dict:
        """Human-safe display of how much quota is left."""
        return {
            "used": self._used,
            "budget": self.max_requests,
            "remaining": self.remaining,
        }
