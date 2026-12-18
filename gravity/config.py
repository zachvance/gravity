"""Every setting in one place. Each one is also a command-line flag (see cli.py)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Settings:
    # World
    bodies: int = 200  # Number of small bodies (the sun is extra)
    seed: int | None = None  # Same seed, same universe. None picks one at random
    G: float = 1e-6  # Gravitational constant
    dt: float = 0.5  # Time per frame (and per still step), as in the original
    softening: float = 0.02  # Smooths close passes instead of the old hard cut-off
    swarm_mass: float = 10.0  # Total mass of the small bodies, shared out at random. The original 20 bodies averaged ~10
    sun: bool = True  # Add a heavy body in the middle
    sun_mass: float = 25.0
    start: str = "orbit"  # "orbit": circular-ish orbits around the sun; "drift": the original uniform push
    drift: tuple[float, float] = (1e-7, 0.01)  # Starting velocity used by start="drift"
    spin: float = 1.0  # Multiplier on orbital speed for start="orbit" (<1 falls in, >1 flies out)

    # Run
    steps: int = 10_000  # Steps for a still image
    substeps: int = 4  # Each dt is split into this many physics steps. 4 keeps energy error ~0.001%; 1 is the old feel

    # Look
    zoom: float = 0.5  # Half-width of the view
    follow: bool = True  # Keep the last body (the sun, if there is one) centred
    show_bodies: bool = True
    trails: int = 0  # Trail length in frames for animations; 0 = off. Stills always draw full paths
    labels: bool = False
    background: str = "black"
    body_colour: str = "white"
    label_colour: str = "white"
    cmap: str = "flare"  # Any Matplotlib colormap, or "flare" (the original look). Colours trails by brightness
    size: float = 10.0  # Body marker size per unit mass

    # Output
    fps: int = 60
    frames: int = 600  # Frames to write when saving an animation
    dpi: int = 150
