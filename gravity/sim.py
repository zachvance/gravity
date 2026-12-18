"""The physics: vectorised N-body gravity with a leapfrog integrator.

All bodies live in NumPy arrays, so one step is a handful of array operations
instead of a Python loop over every pair. Leapfrog (kick-drift-kick) keeps
energy and orbits stable over long runs, where the original Euler update drifted.
"""

from __future__ import annotations

import numpy as np

from .config import Settings


class Simulation:
    """Positions, velocities and masses of every body, and the step that moves them."""

    def __init__(
        self,
        pos: np.ndarray,
        vel: np.ndarray,
        mass: np.ndarray,
        brightness: np.ndarray | None = None,
        G: float = 1e-6,
        softening: float = 0.01,
    ) -> None:
        self.pos = np.asarray(pos, dtype=np.float64).copy()
        self.vel = np.asarray(vel, dtype=np.float64).copy()
        self.mass = np.asarray(mass, dtype=np.float64).copy()
        n = len(self.mass)
        self.brightness = np.ones(n) if brightness is None else np.asarray(brightness, dtype=np.float64)
        self.G = G
        self.eps2 = softening**2
        self.time = 0.0
        self._acc = self.accelerations()

    @property
    def n(self) -> int:
        return len(self.mass)

    def accelerations(self) -> np.ndarray:
        """Acceleration on every body from every other body, in one go.

        a_i = G * sum_j m_j (r_j - r_i) / (|r_j - r_i|^2 + eps^2)^(3/2)
        """
        # x and y kept as separate N x N grids, and r^3 built from sqrt instead of r2 ** -1.5:
        # about 2-4x faster than one 3-D array with einsum (bench/variants.py).
        x, y = self.pos[:, 0], self.pos[:, 1]
        dx = x[np.newaxis, :] - x[:, np.newaxis]  # dx[i, j] = x_j - x_i
        dy = y[np.newaxis, :] - y[:, np.newaxis]
        r2 = dx * dx
        r2 += dy * dy
        r2 += self.eps2
        w = np.sqrt(r2)
        w *= r2
        with np.errstate(divide="ignore"):  # only the diagonal (a body and itself) when softening is 0
            np.divide(self.mass[np.newaxis, :], w, out=w)  # w[i, j] = m_j / r^3
        np.fill_diagonal(w, 0.0)
        dx *= w
        dy *= w
        return self.G * np.column_stack([dx.sum(axis=1), dy.sum(axis=1)])

    def step(self, dt: float, count: int = 1) -> None:
        """Advance `count` steps of size `dt` (kick-drift-kick leapfrog)."""
        half = 0.5 * dt
        for _ in range(count):
            self.vel += self._acc * half
            self.pos += self.vel * dt
            self._acc = self.accelerations()
            self.vel += self._acc * half
            self.time += dt

    def energy(self) -> float:
        """Total kinetic + potential energy (with the same softening). Handy for checking accuracy."""
        kinetic = 0.5 * np.sum(self.mass * np.einsum("ij,ij->i", self.vel, self.vel))
        d = self.pos[np.newaxis, :, :] - self.pos[:, np.newaxis, :]
        r = np.sqrt(np.einsum("ijk,ijk->ij", d, d) + self.eps2)
        iu = np.triu_indices(self.n, 1)
        potential = -self.G * np.sum(self.mass[iu[0]] * self.mass[iu[1]] / r[iu])
        return float(kinetic + potential)

    def momentum(self) -> np.ndarray:
        return (self.mass[:, np.newaxis] * self.vel).sum(axis=0)


def generate(settings: Settings) -> Simulation:
    """Scatter bodies in the unit square, optionally with a sun at the centre (always last)."""
    rng = np.random.default_rng(settings.seed)
    n = settings.bodies

    pos = rng.random((n, 2))
    mass = rng.random(n)
    mass *= settings.swarm_mass / mass.sum()  # more bodies means lighter bodies, so the sun stays in charge
    brightness = np.minimum(rng.random(n) * 1.6, 1.0)

    if settings.start == "drift":
        vel = np.tile(np.asarray(settings.drift, dtype=np.float64), (n, 1))
    elif settings.start == "orbit":
        centre = np.array([0.5, 0.5])
        offset = pos - centre
        r = np.linalg.norm(offset, axis=1)
        r = np.maximum(r, settings.softening)
        # Mass inside each body's radius: the sun plus the bodies closer in.
        order = np.argsort(r)
        inner = np.empty(n)
        inner[order] = np.cumsum(mass[order]) - mass[order]
        enclosed = inner + (settings.sun_mass if settings.sun else 0.0)
        speed = settings.spin * np.sqrt(settings.G * enclosed / np.sqrt(r**2 + settings.softening**2))
        tangent = np.column_stack([-offset[:, 1], offset[:, 0]]) / r[:, np.newaxis]
        vel = tangent * speed[:, np.newaxis]
    else:
        raise ValueError(f"unknown start {settings.start!r} (use 'orbit' or 'drift')")

    if settings.sun:
        pos = np.vstack([pos, [0.5, 0.5]])
        vel = np.vstack([vel, [0.0, 0.0]])
        mass = np.append(mass, settings.sun_mass)
        brightness = np.append(brightness, 1.0)

    # Start with no net momentum so the whole system doesn't wander off the screen.
    vel -= (mass[:, np.newaxis] * vel).sum(axis=0) / mass.sum()

    return Simulation(pos, vel, mass, brightness, G=settings.G, softening=settings.softening)
