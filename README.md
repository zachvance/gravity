<img src="images/banner.png" alt="Banner" width="1000"/>

# Gravity

[![tests](https://github.com/zachvance/gravity/actions/workflows/ci.yml/badge.svg)](https://github.com/zachvance/gravity/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

A simple gravity simulation using Python, NumPy and Matplotlib.

<img src="images/demo.gif" alt="Bodies orbiting a sun, with fading trails" width="360"/>

## Usage

```bash
pip install -e .          # or: pip install -r requirements.txt

gravity                   # watch it live (same as: python -m gravity, or python main.py)
gravity --trails 40       # with fading trails
gravity -s 7 -o orbit.png # a still of every path, seeded so you get the same one again
gravity -o orbit.mp4      # a video (needs ffmpeg); .gif works too
gravity --help            # everything else
```

A few to try:

| | |
|---|---|
| `--start drift -n 20` | the original 2022 setup: everything pushed the same way |
| `--spin 0.6` | too slow to orbit, so the swarm falls in and sloshes about |
| `--no-sun -n 300` | no sun, just the swarm pulling itself together |
| `--cmap magma` | any Matplotlib colormap for the trails (`flare` is the original look) |
| `--labels` | each body labelled with its mass |

Every setting has a default in [`gravity/config.py`](gravity/config.py) and a flag on the command line.

## What changed in 2.0

- **Fast.** The bodies live in NumPy arrays and every pair is worked out at once, instead of a Python loop with an `arctan2` per pair.
- **Stable.** A leapfrog integrator in four sub-steps per frame, with softened close passes instead of the old hard cut-off. Energy stays within about 0.001% where the original drifted by up to 38%, so orbits don't slowly unwind.
- **Seeded.** `--seed` gives the same universe every time.
- **Orbits from the start.** Bodies begin on roughly circular orbits around the sun (`--start orbit`), and the whole system starts with no net momentum so it stays on screen. The original push is still there as `--start drift`.
- **Any number of bodies.** The swarm's total mass is shared out between however many bodies you ask for, so the sun stays in charge at 20 or 2,000.
- **Saves video**: `.mp4` and `.gif`, as well as stills.
- **Fewer dependencies.** Seaborn and pandas are gone; the `flare` palette is now built in.
- Tests (orbits close, energy and momentum hold, same seed gives the same result) and CI.

### Benchmarks

Steps per second on an old Lenovo laptop (`python bench/bench.py`):

| bodies | original | 2.0 | speed-up |
|---:|---:|---:|---:|
| 20 | 675 | 29,918 | 44x |
| 100 | 32 | 5,072 | 158x |
| 500 | 1.2 | 178 | 145x |
| 2,000 | too slow | 13 | |

`bench/variants.py` times the four ways of writing the force sum that were tried; the one kept was 2 to 4x faster than the first vectorised version.

## Background

This project came about as more of a 'happy accident' - a byproduct of my attempting to generate a procedural image of a nebula.

I started off by generating randomized, still images of starfields using PIL. They looked fine for what I had set out to accomplish, but I still felt that the random placement of stars could use some more organic clustering. I figured I had two options; either place the stars randomly but give a higher weight to an area that already has a star in proximity, or place the stars randomly and then move them by applying some kind of directional force.

Placing them by weighted areas would probably have worked and been easier to implement, but I thought that I could learn more from a gravity simulation, and have more fun playing with the variables.

The first version used the force of gravity, however, at first I could only get the objects to attract and 'stick' to eachother. After some searching I learned that I also needed to apply a base velocity to each object to stop them from colliding and allow them to fall into orbit.

[This video](https://www.youtube.com/watch?v=WTLPmUHTPqo) on YouTube helped me understand the mechanics and allowed me to fix my code via it's velocities, force x, and force y.

## Todo

- ~~Probably add an argparse menu~~
- ~~Add an option for saving the animation output as MP4 or GIF~~
- ~~Add greater control over colour options~~
- ~~Docstrings & typehints~~
- Collisions that merge bodies
- A Barnes-Hut tree for tens of thousands of bodies

## Images

2.0: orbit start, drift start, and a slow-spin collapse (`--spin 0.6 --cmap magma`)

<img src="images/orbit.png" alt="Orbit start" width="266"/><img src="images/drift.png" alt="Drift start" width="266"/><img src="images/collapse.png" alt="Slow-spin collapse" width="266"/>

The originals, from 2022

<img src="images/sample1.png" alt="Sample 1" width="400"/><img src="images/sample2.png" alt="Sample 2" width="400"/>
<img src="images/sample3.png" alt="Sample 3" width="400"/><img src="images/sample4.png" alt="Sample 4" width="400"/>
<img src="images/sample5.png" alt="Sample 5" width="400"/><img src="images/sample6.png" alt="Sample 6" width="400"/>
