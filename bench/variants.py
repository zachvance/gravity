"""How the force maths was chosen: four ways to write the same sum, timed.

    python bench/variants.py
"""

import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from gravity import Settings, generate  # noqa: E402


def einsum(pos, mass, G, e2):
    d = pos[None] - pos[:, None]; r2 = np.einsum("ijk,ijk->ij", d, d) + e2
    inv = r2 ** -1.5; np.fill_diagonal(inv, 0); return G * np.einsum("ij,ijk->ik", inv * mass[None], d)
def split(pos, mass, G, e2):
    x, y = pos[:, 0], pos[:, 1]
    dx = x[None, :] - x[:, None]; dy = y[None, :] - y[:, None]
    r2 = dx * dx; r2 += dy * dy; r2 += e2
    inv = r2 ** -1.5; np.fill_diagonal(inv, 0); inv *= mass[None, :]
    return G * np.column_stack([(inv * dx).sum(1), (inv * dy).sum(1)])
def split2(pos, mass, G, e2):
    x, y = pos[:, 0], pos[:, 1]
    dx = np.subtract.outer(x, x); dy = np.subtract.outer(y, y)  # x_i - x_j
    r2 = dx * dx; r2 += dy * dy; r2 += e2
    inv = np.sqrt(r2); inv *= r2; np.reciprocal(inv, out=inv); np.fill_diagonal(inv, 0)
    w = inv * mass[None, :]
    # a_i = -G sum_j w_ij (x_i - x_j) = -G (x_i * sum_j w_ij - (w @ x)_i)
    s = w.sum(1)
    return -G * np.column_stack([x * s - w @ x, y * s - w @ y])
for n in (20, 200, 1000, 2000):
    sim = generate(Settings(bodies=n, seed=1)); a = einsum(sim.pos, sim.mass, 1e-6, 1e-4)
    for f in (einsum, split, split2):
        b = f(sim.pos, sim.mass, 1e-6, 1e-4); assert np.allclose(a, b, rtol=1e-9, atol=1e-18), f
        k = max(3, 20000 // n); t = time.perf_counter()
        for _ in range(k): f(sim.pos, sim.mass, 1e-6, 1e-4)
        print(n, f.__name__, f"{(time.perf_counter()-t)/k*1e6:9.1f} us")
print("---")
def split3(pos, mass, G, e2):
    x, y = pos[:, 0], pos[:, 1]
    dx = x[None, :] - x[:, None]; dy = y[None, :] - y[:, None]
    r2 = dx * dx; r2 += dy * dy; r2 += e2
    inv = np.sqrt(r2); inv *= r2; np.divide(mass[None, :], inv, out=inv); np.fill_diagonal(inv, 0)
    dx *= inv; dy *= inv
    return G * np.column_stack([dx.sum(1), dy.sum(1)])
for n in (20, 200, 1000, 2000):
    sim = generate(Settings(bodies=n, seed=1)); a = einsum(sim.pos, sim.mass, 1e-6, 1e-4)
    for f in (split, split3):
        b = f(sim.pos, sim.mass, 1e-6, 1e-4); assert np.allclose(a, b, rtol=1e-9, atol=1e-18), f
        best = 1e9
        for rep in range(3):
            k = max(3, 20000 // n); t = time.perf_counter()
            for _ in range(k): f(sim.pos, sim.mass, 1e-6, 1e-4)
            best = min(best, (time.perf_counter()-t)/k*1e6)
        print(n, f.__name__, f"{best:9.1f} us")
