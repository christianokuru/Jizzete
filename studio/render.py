"""Render a lamp: python render.py <slug> [--views main detail] [--draft]

Each lamps/<slug>.py exposes WALL, HEIGHT, build() and optionally VIEWS (extra camera set-ups),
DUSK (room level when lit) and HALO (warm pool on the wall).
main renders twice, off in daylight and lit at dusk, from one camera so the site can crossfade them.
"""
import argparse
import importlib
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from lib import output, stage  # noqa: E402

MAIN = {"fill": 0.68, "azimuth": 0, "elevation": 6}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("slug")
    parser.add_argument("--views", nargs="*")
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()

    lamp = importlib.import_module(f"lamps.{args.slug}")
    quality = {"size": (480, 600), "samples": 32} if args.draft else {}
    out = ROOT / ".out" / ("draft" if args.draft else "final")

    stage.reset()
    stage.cove(lamp.WALL, lamp.HEIGHT)
    stage.daylight(lamp.HEIGHT)
    stage.halo(lamp.HEIGHT, getattr(lamp, "HALO", 1.0))
    lamp.build()

    for name, view in {"main": MAIN, **getattr(lamp, "VIEWS", {})}.items():
        if args.views and name not in args.views:
            continue
        stage.frame(lamp.HEIGHT, **{**MAIN, **view})
        for state in ("off", "on") if name == "main" else ("on",):
            started = time.time()
            stage.switch(state == "on", getattr(lamp, "DUSK", stage.DUSK))
            path = out / f"{args.slug}-{name}-{state}.png"
            output.render(path, **quality)
            print(f"{path} {time.time() - started:.0f}s", flush=True)


main()
