"""Steps per second: the original pure-Python loop vs the vectorised leapfrog.

    python bench/bench.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gravity import Settings, generate  # noqa: E402

G, DT, THRESHOLD = 1e-6, 0.5, 0.03


def legacy_step(bodies: list[list[float]]) -> None:
    """The 2022 update, unchanged in spirit: a Python loop over every pair, np.arctan2 per pair."""
    for a in bodies:
        fx = fy = 0.0
        for b in bodies:
            if a is b:
                continue
            dx, dy = b[0] - a[0], b[1] - a[1]
            d = np.sqrt(dx**2 + dy**2)
            if d > THRESHOLD:
                f = G * a[4] * b[4] / d**2
                t = np.arctan2(dy, dx)
                fx += np.cos(t) * f
                fy += np.sin(t) * f
        a[2] += fx / a[4] * DT
        a[3] += fy / a[4] * DT
        a[0] += a[2] * DT
        a[1] += a[3] * DT


def rate(fn, budget: float = 2.0) -> float:
    fn()  # warm up
    n, start = 0, time.perf_counter()
    while time.perf_counter() - start < budget:
        fn()
        n += 1
    return n / (time.perf_counter() - start)


def main() -> None:
    print(f"{'bodies':>7} {'original':>12} {'new':>12} {'speed-up':>9}")
    for n in (20, 100, 500, 2000):
        sim = generate(Settings(bodies=n, seed=1))
        bodies = [[*p, *v, m] for p, v, m in zip(sim.pos, sim.vel, sim.mass)]
        old = rate(lambda: legacy_step(bodies)) if n <= 500 else float("nan")
        new = rate(lambda: sim.step(DT))
        ratio = f"{new / old:8.0f}x" if old == old else "        -"
        old_s = f"{old:10.1f}/s" if old == old else "  (too slow)"
        print(f"{n:>7} {old_s:>12} {new:>10.1f}/s {ratio}")


if __name__ == "__main__":
    main()
