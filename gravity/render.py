"""Drawing: a still picture of every path, or a live / saved animation."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation, PillowWriter
from matplotlib.collections import LineCollection
from matplotlib.colors import Colormap, LinearSegmentedColormap

from .config import Settings
from .sim import Simulation

# The original look used seaborn's reversed "flare" palette. This is a close match,
# so seaborn is no longer needed: deep purple for dim bodies, warm peach for bright ones.
FLARE = LinearSegmentedColormap.from_list(
    "flare",
    ["#4b1650", "#8c1d5a", "#c23b52", "#e2694a", "#eb9a6b", "#f0c39a"],
)


def colormap(name: str) -> Colormap:
    if name == "flare":
        return FLARE
    if name == "flare_r":
        return FLARE.reversed()
    return plt.get_cmap(name)


def _figure(settings: Settings):
    fig = plt.figure(figsize=(8, 8), facecolor=settings.background)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_facecolor(settings.background)
    ax.set_aspect("equal")
    ax.set_axis_off()
    return fig, ax


def _limits(ax, settings: Settings) -> None:
    if settings.follow:
        ax.set_xlim(-settings.zoom, settings.zoom)
        ax.set_ylim(-settings.zoom, settings.zoom)
    else:
        ax.set_xlim(0.5 - settings.zoom, 0.5 + settings.zoom)
        ax.set_ylim(0.5 - settings.zoom, 0.5 + settings.zoom)


def _origin(sim: Simulation, settings: Settings) -> np.ndarray:
    """With follow on, everything is drawn relative to the last body, so the axes never move."""
    return sim.pos[-1] if settings.follow else np.zeros(2)


def marker_sizes(sim: Simulation, settings: Settings) -> np.ndarray:
    """Marker area by mass, scaled so an average small body looks the same at any body count."""
    mean = sim.mass[:-1].mean() if settings.sun and sim.n > 1 else sim.mass.mean()
    sizes = sim.mass / mean * 0.5 * settings.size
    if settings.sun:
        sizes[-1] = min(sizes[-1], 25 * settings.size)
    return sizes


def _segments(paths: np.ndarray) -> np.ndarray:
    """(frames, bodies, 2) positions -> (bodies * (frames-1), 2, 2) line segments."""
    a = paths[:-1].transpose(1, 0, 2)
    b = paths[1:].transpose(1, 0, 2)
    return np.stack([a, b], axis=2).reshape(-1, 2, 2)


def still(sim: Simulation, settings: Settings, out: Path | None = None, samples: int = 2000) -> None:
    """Run `settings.steps` steps, then draw every body's full path."""
    every = max(1, settings.steps // samples)
    paths = [sim.pos.copy()]
    origins = [_origin(sim, settings).copy()]
    done = 0
    while done < settings.steps:
        k = min(every, settings.steps - done)
        sim.step(settings.dt / settings.substeps, k * settings.substeps)
        done += k
        paths.append(sim.pos.copy())
        origins.append(_origin(sim, settings).copy())

    # Paths are drawn relative to where the followed body ends up, like the original.
    end = origins[-1]
    track = np.asarray(paths) - end

    fig, ax = _figure(settings)
    _limits(ax, settings)
    cmap = colormap(settings.cmap)
    colours = cmap(np.repeat(sim.brightness, len(paths) - 1))
    ax.add_collection(LineCollection(_segments(track), colors=colours, linewidths=0.6, alpha=0.85))
    if settings.show_bodies:
        p = sim.pos - end
        ax.scatter(p[:, 0], p[:, 1], s=marker_sizes(sim, settings), c=settings.body_colour,
                   alpha=sim.brightness, linewidths=0)
    if settings.labels:
        for (x, y), m in zip(sim.pos - end, sim.mass):
            ax.annotate(f"{m:.4f}", (x, y), color=settings.label_colour, fontsize=7)

    if out:
        fig.savefig(out, dpi=settings.dpi, facecolor=settings.background)
        plt.close(fig)
    else:
        plt.show()


def animate(sim: Simulation, settings: Settings, out: Path | None = None) -> None:
    """Animate live in a window, or write `settings.frames` frames to an .mp4 or .gif."""
    fig, ax = _figure(settings)
    _limits(ax, settings)
    cmap = colormap(settings.cmap)

    trail_len = settings.trails
    history = np.repeat(sim.pos[np.newaxis], max(trail_len, 1), axis=0)  # ring buffer, absolute positions
    trail = LineCollection([], linewidths=0.6)
    if trail_len > 1:
        # Older segments fade out; colour comes from each body's brightness.
        rgba = cmap(sim.brightness)
        fade = np.linspace(0.05, 0.8, trail_len - 1)
        cols = np.repeat(rgba[np.newaxis], trail_len - 1, axis=0)
        cols[..., 3] = fade[:, np.newaxis]
        trail.set_color(cols.transpose(1, 0, 2).reshape(-1, 4))
        ax.add_collection(trail)

    start = sim.pos - _origin(sim, settings)
    bodies = ax.scatter(start[:, 0], start[:, 1], s=marker_sizes(sim, settings), c=settings.body_colour,
                        alpha=sim.brightness, linewidths=0, animated=True)
    if not settings.show_bodies:
        bodies.set_visible(False)
    labels = []
    if settings.labels:
        labels = [ax.text(0, 0, f"{m:.4f}", color=settings.label_colour, fontsize=7, animated=True)
                  for m in sim.mass]
    trail.set_animated(True)
    head = [0]

    def frame(_):
        sim.step(settings.dt / settings.substeps, settings.substeps)
        origin = _origin(sim, settings)
        bodies.set_offsets(sim.pos - origin)
        artists = [bodies]
        if trail_len > 1:
            head[0] = (head[0] + 1) % trail_len
            history[head[0]] = sim.pos
            ordered = np.roll(history, -head[0] - 1, axis=0) - origin  # oldest first
            trail.set_segments(_segments(ordered))
            artists.append(trail)
        for text, (x, y) in zip(labels, sim.pos - origin):
            text.set_position((x, y))
        return artists + labels

    if out:
        out = Path(out)
        if out.suffix.lower() == ".gif":
            writer = PillowWriter(fps=settings.fps)
        else:
            writer = FFMpegWriter(fps=settings.fps, codec="h264", extra_args=["-pix_fmt", "yuv420p"])
        anim = FuncAnimation(fig, frame, frames=settings.frames, blit=True)
        anim.save(out, writer=writer, dpi=settings.dpi,
                  savefig_kwargs={"facecolor": settings.background})
        plt.close(fig)
    else:
        anim = FuncAnimation(fig, frame, interval=1000 / settings.fps, blit=True, cache_frame_data=False)
        plt.show()
