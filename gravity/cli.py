"""Command line: `python -m gravity --help`."""

from __future__ import annotations

import argparse
import dataclasses
from pathlib import Path

from .config import Settings

STILL = {".png", ".jpg", ".jpeg", ".svg", ".pdf"}
MOVIE = {".mp4", ".gif", ".mov", ".webm"}


def parser() -> argparse.ArgumentParser:
    d = Settings()
    p = argparse.ArgumentParser(
        prog="gravity",
        description="A simple gravity simulation. Watch it live, or save a picture or a video.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("-o", "--out", type=Path,
                   help="save instead of showing a window: .png for a still, .mp4 or .gif for an animation")
    p.add_argument("--still", action="store_true", help="show a still of every path instead of an animation")

    w = p.add_argument_group("world")
    w.add_argument("-n", "--bodies", type=int, default=d.bodies)
    w.add_argument("-s", "--seed", type=int, default=d.seed, help="same seed, same universe")
    w.add_argument("--G", type=float, default=d.G, help="gravitational constant")
    w.add_argument("--dt", type=float, default=d.dt, help="time per frame")
    w.add_argument("--softening", type=float, default=d.softening)
    w.add_argument("--swarm-mass", type=float, default=d.swarm_mass, help="total mass of the small bodies")
    w.add_argument("--no-sun", dest="sun", action="store_false")
    w.add_argument("--sun-mass", type=float, default=d.sun_mass)
    w.add_argument("--start", choices=["orbit", "drift"], default=d.start,
                   help="'drift' is the original: everything pushed the same way")
    w.add_argument("--spin", type=float, default=d.spin, help="orbital speed multiplier for --start orbit")

    r = p.add_argument_group("run")
    r.add_argument("--steps", type=int, default=d.steps, help="steps for a still")
    r.add_argument("--substeps", type=int, default=d.substeps, help="physics steps per dt (more = more accurate)")
    r.add_argument("--frames", type=int, default=d.frames, help="frames when saving an animation")
    r.add_argument("--fps", type=int, default=d.fps)

    look = p.add_argument_group("look")
    look.add_argument("--zoom", type=float, default=d.zoom, help="half-width of the view")
    look.add_argument("--no-follow", dest="follow", action="store_false", help="don't keep the sun centred")
    look.add_argument("--trails", type=int, default=d.trails, help="trail length in frames (animation)")
    look.add_argument("--hide-bodies", dest="show_bodies", action="store_false")
    look.add_argument("--labels", action="store_true", help="label each body with its mass")
    look.add_argument("--cmap", default=d.cmap, help="trail colours: flare or any Matplotlib colormap")
    look.add_argument("--background", default=d.background)
    look.add_argument("--body-colour", default=d.body_colour)
    look.add_argument("--size", type=float, default=d.size, help="marker size per unit mass")
    look.add_argument("--dpi", type=int, default=d.dpi)
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    fields = {f.name for f in dataclasses.fields(Settings)}
    settings = Settings(**{k: v for k, v in vars(args).items() if k in fields})

    still = args.still
    if args.out is not None:
        suffix = args.out.suffix.lower()
        if suffix in STILL:
            still = True
        elif suffix in MOVIE:
            still = False
        else:
            raise SystemExit(f"don't know how to save {suffix!r}: use .png, .mp4 or .gif")
        import matplotlib

        matplotlib.use("Agg")  # no window needed when saving

    from .render import animate, still as draw_still
    from .sim import generate

    sim = generate(settings)
    if still:
        draw_still(sim, settings, args.out)
    else:
        animate(sim, settings, args.out)
    if args.out is not None:
        print(f"saved {args.out}")
    return 0
