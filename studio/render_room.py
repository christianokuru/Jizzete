"""Room scenes: python render_room.py <slug> [--hero] [--draft]

Writes <slug>-room-on, or with --hero the 2:1 home page pair <slug>-hero-wide-off/on with quiet wall on the left.
"""
import argparse
import importlib
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from lib import output, room, stage  # noqa: E402

KIND = {"luna": "floor", "marisol": "pendant", "amaya": "wall"}
HERO = {"target": (-0.33, 0, 0.9), "distance": 1.55, "azimuth": 0, "elevation": 4}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("slug")
    parser.add_argument("--hero", action="store_true")
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()

    kind = KIND.get(args.slug, "table")
    stage.reset()
    room.furnish(kind, importlib.import_module(f"lamps.{args.slug}"))
    view = {**HERO} if args.hero else {**room.SETTINGS[kind]}
    view.pop("lamp", None)
    stage.camera(view.pop("target"), view.pop("distance"), lens=60, **view)

    size = (1920, 960) if args.hero else (1080, 1350)
    quality = {"size": tuple(side * 4 // 9 for side in size), "samples": 32} if args.draft else {"size": size}
    out = ROOT / ".out" / ("draft" if args.draft else "final")
    for state in ("off", "on") if args.hero else ("on",):
        started = time.time()
        stage.switch(state == "on", 0.2)
        path = out / f"{args.slug}-{'hero-wide' if args.hero else 'room'}-{state}.png"
        output.render(path, **quality)
        print(f"{path} {time.time() - started:.0f}s", flush=True)


main()
