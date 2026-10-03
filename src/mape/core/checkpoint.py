"""The checkpoint — where every step of the product's life is judged.

A checkpoint is the core's single point of judgment: it recomputes the
formula from scratch, runs every law, and returns one verdict with the
complete economic evidence attached.

This is the facade of the core (formula + laws + verdict in one call):
callers hand a snapshot in, receive a decision out. Pure function —
no I/O, no state, fully testable without any infrastructure.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .formula import MarginBreakdown, SaleSnapshot, compute_margin
from .laws import ALL_LAWS, Violation


class Verdict(str, Enum):
    """The decision of one checkpoint.

    Ordered by severity: DISCARD < PROCEED < RECHECK < QUARANTINE.
    The most severe violation wins.
    """

    PROCEED = "proceed"
    RECHECK = "recheck"
    QUARANTINE = "quarantine"
    DISCARD = "discard"


_SEVERITY = {
    Verdict.PROCEED: 0,
    Verdict.DISCARD: 1,
    Verdict.RECHECK: 2,
    Verdict.QUARANTINE: 3,
}


@dataclass(frozen=True)
class Checkpoint:
    """The verdict of one step judgment — full evidence, always recomputed.

    Immutable: a checkpoint is a historical fact once issued. The audit
    trail is built from these.
    """

    verdict: Verdict
    breakdown: MarginBreakdown
    violations: tuple[Violation, ...]

    @property
    def approved(self) -> bool:
        """True when the step may advance."""
        return self.verdict == Verdict.PROCEED

    def summary(self) -> str:
        """One-line human summary for logs and the audit trail."""
        base = f"{self.verdict.value} | margin {self.breakdown.real_margin_cents} cents"
        if self.violations:
            laws = ", ".join(v.law for v in self.violations)
            base = f"{base} | laws: {laws}"
        return base


def evaluate_checkpoint(snapshot: SaleSnapshot) -> Checkpoint:
    """Judge one step of a product's life.

    Runs the formula, then every law. The most severe violation decides
    the verdict:

    - no violations                -> PROCEED
    - any QUARANTINE violation     -> QUARANTINE (margin, fraud, bad data)
    - any RECHECK violation       -> RECHECK (change, mismatch, shortage)
    - only DISCARD violations     -> DISCARD (duplicates)

    A duplicate order is checked FIRST (cheapest guard) but severity
    still rules: a duplicate that also violates the margin floor reports
    both — the verdict is QUARANTINE, the evidence is complete.
    """
    breakdown = compute_margin(snapshot)

    violations: list[Violation] = []
    for law in ALL_LAWS:
        violation = law.check(snapshot, breakdown)
        if violation is not None:
            violations.append(violation)

    if not violations:
        return Checkpoint(Verdict.PROCEED, breakdown, ())

    verdict = max(
        (Verdict(v.action) for v in violations),
        key=lambda v: _SEVERITY[v],
    )
    return Checkpoint(verdict, breakdown, tuple(violations))
