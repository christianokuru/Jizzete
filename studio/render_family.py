"""Every lamp in one room at true size: python render_family.py [--draft]

Writes family-wide-on.png and the tap areas for the site in app/assets/family.json, as percentages of the picture.
"""
import argparse
import importlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402

from lib import output, room, stage  # noqa: E402
from lib.furniture import place  # noqa: E402

TOP = room.SIDEBOARD_TOP
POSITIONS = {
    "eko": (-2.62, -0.6, 0.98),
    "gele": (-3.55, 0, TOP), "owiwi": (-3.08, 0, TOP), "fitila": (-2.6, 0, TOP),
    "ina": (-2.12, 0, TOP), "igbin": (-1.68, 0, TOP),
    "osupa": (-0.02, -0.1, 0),
    "okun": (1.42, -0.35, 0.98),
    "akewi": (2.18, 0, TOP), "opo": (2.68, 0, TOP), "haske": (3.14, 0, TOP), "ikoko": (3.7, 0, TOP),
}
WALL = "#6d5442"
SIZE = (2880, 900)
HEIGHT = 2.62
# Twelve lamps light one wall, so the camera closes down to keep their shades from burning out.
EXPOSURE = -0.95


def furnish():
    room.shell(WALL)
    place("modern_wooden_cabinet", (-2.6, 0, 0))
    place("modern_wooden_cabinet", (3.0, 0, 0))
    place("mid_century_lounge_chair", (1.38, -0.5, 0), math.radians(-28))
    place("potted_plant_02", (-1.02, -0.1, 0), 2.4, 0.95)


def build_lamps():
    """Build each lamp in place and return the objects that belong to it."""
    objects = {}
    # Eko re-aims the studio window, so it gets a stand-in that is thrown away afterwards.
    stand_ins = [stage.area(name, (0, 0, 3), (0, 0, 0), 1, 0, (1, 1, 1)) for name in ("window", "bounce")]
    for slug, position in POSITIONS.items():
        before = set(bpy.data.objects)
        lamp = importlib.import_module(f"lamps.{slug}")
        room.move_in(lamp.build, position, lamp.HEIGHT)
        objects[slug] = [obj for obj in set(bpy.data.objects) - before if obj.type in {"MESH", "CURVE"}]
        if slug == "eko":
            for light in stand_ins:
                bpy.data.lights.remove(light.data)
    return objects


def tap_area(objects, camera):
    scene, graph = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    points = [world_to_camera_view(scene, camera, obj.matrix_world @ vertex.co)
              for obj in objects if not obj.name.startswith(("cable", "cord"))
              for vertex in list(obj.evaluated_get(graph).to_mesh().vertices)[::7]]
    left, right = min(p.x for p in points), max(p.x for p in points)
    bottom, top = min(p.y for p in points), max(p.y for p in points)
    box = {"x": left, "y": 1 - top, "width": right - left, "height": top - bottom}
    return {key: round(value * 100, 2) for key, value in box.items()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--draft", action="store_true")
    draft = parser.parse_args().draft

    stage.reset()
    furnish()
    lamps = build_lamps()
    room.daylight()
    lens = 200
    camera = stage.camera((0.12, 0, HEIGHT / 2 - 0.06), HEIGHT * lens / 36, lens=lens, elevation=1.5)
    size = tuple(side // 2 for side in SIZE) if draft else SIZE
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = size
    bpy.context.view_layer.update()
    areas = {slug: tap_area(objects, camera) for slug, objects in lamps.items()}
    (ROOT.parent / "app/assets/family.json").write_text(json.dumps(areas, indent=2) + "\n")

    stage.switch(True, 0.3)
    output.render(ROOT / ".out" / ("draft" if draft else "final") / "family-wide-on.png", size=size, samples=40 if draft else 72, exposure=EXPOSURE)
    print("family done", flush=True)


main()
