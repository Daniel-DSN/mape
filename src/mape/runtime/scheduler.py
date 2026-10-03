"""Scheduler — the "verify again" doctrine, automated.

The user's original doctrine: "passou 10 min, verificou". This scheduler
runs PERIODIC_RECHECK for every active product at a configurable
interval. Each recheck:
1. Rebuilds the snapshot with FRESH supplier costs
2. Runs the checkpoint (all 9 laws)
3. Applies the verdict: PROCEED (still healthy) or QUARANTINE (costs changed)

The scheduler is the component that makes Mape AUTONOMOUS: without it,
a human must manually trigger rechecks. With it, the system watches
itself.
"""

from __future__ import annotations

import time
from typing import Callable

from ..core.contracts import StoredProduct
from ..debug.trace import Tracer


class Scheduler:
    """Triggers PERIODIC_RECHECK for all active products at an interval.

    Usage:
        scheduler = Scheduler(orchestrator, product_repo, interval_seconds=600)
        scheduler.run_once()      # one pass now
        scheduler.run_forever()   # loop forever (Ctrl+C to stop)
    """

    # The stages that need periodic rechecking (active in the pipeline).
    ACTIVE_STAGES = {"sourced", "priced", "listed", "sold", "verified", "dispatched"}

    def __init__(
        self,
        product_store=None,
        recheck_fn: Callable[[StoredProduct], str] | None = None,
        tracer: Tracer | None = None,
        interval_seconds: int = 600,
    ) -> None:
        self._products = product_store
        self._recheck = recheck_fn
        self._tracer = tracer or Tracer()
        self.interval = interval_seconds

    def run_once(self) -> dict:
        """One pass: recheck every active product.

        Returns a summary: how many were checked, how many passed,
        how many were quarantined, how many had no change.
        """
        if self._products is None or self._recheck is None:
            return {"checked": 0, "proceed": 0, "recheck": 0, "quarantine": 0, "unchanged": 0}

        active = [
            p for p in self._products.list_all()
            if p.stage in self.ACTIVE_STAGES
        ]

        results = {"checked": len(active), "proceed": 0, "recheck": 0, "quarantine": 0, "unchanged": 0}

        for product in active:
            verdict = self._recheck(product)
            if verdict == "proceed":
                results["proceed"] += 1
            elif verdict == "quarantine":
                results["quarantine"] += 1
            elif verdict == "recheck":
                results["recheck"] += 1
            else:
                results["unchanged"] += 1

            self._tracer.step(
                "recheck", product.sku,
                verdict=verdict, stage=product.stage,
            )

        return results

    def run_forever(self, max_cycles: int | None = None) -> None:
        """Loop: run_once every interval. Ctrl+C to stop.

        Args:
            max_cycles: stop after N cycles (None = run forever).
                        Useful for tests and bounded sessions.
        """
        cycles = 0
        try:
            while max_cycles is None or cycles < max_cycles:
                results = self.run_once()
                self._tracer.step(
                    "scheduler", "cycle_complete",
                    **{k: v for k, v in results.items() if k != "checked"},
                )
                cycles += 1
                if max_cycles is None or cycles < max_cycles:
                    time.sleep(self.interval)
        except KeyboardInterrupt:
            self._tracer.step("scheduler", "stopped", reason="keyboard")
            print("\nScheduler stopped.")
