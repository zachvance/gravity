import numpy as np
import pytest

from gravity import Settings, Simulation, generate


def two_body(G=1.0, softening=0.0):
    """A light body on a circular orbit of radius 1 around a heavy one."""
    M, m = 1.0, 1e-6
    v = np.sqrt(G * M / 1.0)
    return Simulation(
        pos=[[0.0, 0.0], [1.0, 0.0]],
        vel=[[0.0, 0.0], [0.0, v]],
        mass=[M, m],
        G=G,
        softening=softening,
    )


def brute_force(sim):
    acc = np.zeros_like(sim.pos)
    for i in range(sim.n):
        for j in range(sim.n):
            if i != j:
                d = sim.pos[j] - sim.pos[i]
                acc[i] += sim.G * sim.mass[j] * d / (d @ d + sim.eps2) ** 1.5
    return acc


def test_accelerations_match_brute_force():
    sim = generate(Settings(bodies=30, seed=3))
    assert np.allclose(sim.accelerations(), brute_force(sim), rtol=1e-12, atol=0)


def test_same_seed_same_universe():
    a, b = generate(Settings(bodies=50, seed=42)), generate(Settings(bodies=50, seed=42))
    a.step(0.5, 100)
    b.step(0.5, 100)
    assert np.array_equal(a.pos, b.pos)


def test_different_seed_different_universe():
    assert not np.array_equal(generate(Settings(seed=1)).pos, generate(Settings(seed=2)).pos)


def test_circular_orbit_comes_back_round():
    sim = two_body()
    period = 2 * np.pi
    steps = 2000
    sim.step(period / steps, steps)
    assert np.allclose(sim.pos[1], [1.0, 0.0], atol=1e-4)


def test_energy_is_conserved():
    sim = generate(Settings(bodies=40, seed=5))
    e0 = sim.energy()
    sim.step(0.5 / 4, 2000 * 4)  # the default: dt 0.5 in 4 sub-steps
    assert abs(sim.energy() - e0) / abs(e0) < 1e-3


def test_momentum_is_conserved_and_starts_at_zero():
    sim = generate(Settings(bodies=40, seed=6))
    assert np.allclose(sim.momentum(), 0, atol=1e-15)
    sim.step(0.5, 500)
    assert np.allclose(sim.momentum(), 0, atol=1e-13)


def test_sun_is_last_and_in_the_middle():
    sim = generate(Settings(bodies=10, seed=0, sun_mass=25))
    assert sim.mass[-1] == 25
    assert np.allclose(sim.pos[-1], [0.5, 0.5])


def test_swarm_mass_is_shared_out():
    sim = generate(Settings(bodies=500, seed=0, swarm_mass=10))
    assert sim.mass[:-1].sum() == pytest.approx(10)


def test_no_sun():
    sim = generate(Settings(bodies=10, seed=0, sun=False))
    assert sim.n == 10


def test_drift_start_moves_everything_the_same_way_relative_to_the_sun():
    sim = generate(Settings(bodies=10, seed=0, start="drift"))
    rel = sim.vel[:-1] - sim.vel[-1]
    assert np.allclose(rel, [1e-7, 0.01])


def test_unknown_start_is_refused():
    with pytest.raises(ValueError):
        generate(Settings(start="sideways"))
