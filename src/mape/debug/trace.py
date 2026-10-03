"""Debug — step-by-step observation of everything.

The tracer records each operation with a timestamp, category and
detail — a breadcrumb trail the operator can replay to understand
exactly what happened and when.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable


@dataclass(frozen=True)
class TraceStep:
    """One breadcrumb: what happened, when, with what detail."""

    timestamp: str
    category: str
    operation: str
    detail: dict


class Tracer:
    """Collects trace steps and formats them for inspection.

    The runtime wraps every significant operation in a trace step:
    OAuth exchanges, API calls, checkpoint verdicts, quarantine
    decisions. The operator can then replay the trail.
    """

    def __init__(self, clock: Callable[[], datetime] | None = None) -> None:
        self._steps: list[TraceStep] = []
        self._clock = clock or (lambda: datetime.now(timezone.utc))

    def step(self, category: str, operation: str, **detail: Any) -> TraceStep:
        """Record one step and return it."""
        trace = TraceStep(
            timestamp=self._clock().isoformat(),
            category=category,
            operation=operation,
            detail=detail,
        )
        self._steps.append(trace)
        return trace

    def tail(self, limit: int = 50) -> list[TraceStep]:
        """The most recent steps."""
        return self._steps[-limit:]

    def by_category(self, category: str) -> list[TraceStep]:
        """All steps in one category."""
        return [s for s in self._steps if s.category == category]

    def format_step(self, step: TraceStep) -> str:
        """One-line human display for the terminal."""
        base = f"[{step.timestamp[:19]}] {step.category}/{step.operation}"
        if step.detail:
            extras = " ".join(f"{k}={v}" for k, v in step.detail.items())
            return f"{base} {extras}"
        return base
