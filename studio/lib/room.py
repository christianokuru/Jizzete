"""A corner of a real room, to show a lamp's size among furniture. The lamp is built at the origin, then moved in."""
import math

import bpy

from . import stage
from .furniture import place
from .geometry import surface
from .materials import textured

WALL_Y = 0.3
SIDEBOARD_TOP = 0.68
SPILL_Y = 0.12

# Per lamp type: where the lamp stands, then what the camera looks at, from how far and at what angle.
SETTINGS = {
    "table": {"lamp": (-0.12, 0.0, SIDEBOARD_TOP), "target": (-0.02, 0, 0.9), "distance": 2.3, "azimuth": -14, "elevation": 7},
    "floor": {"lamp": (0.42, -0.1, 0), "target": (-0.05, -0.2, 0.98), "distance": 5.6, "azimuth": -8, "elevation": 4},
    "pendant": {"lamp": (0, -0.75, 0.9), "target": (0, -0.5, 1.05), "distance": 5.2, "azimuth": -10, "elevation": 4},
    "wall": {"lamp": (0, -0.6, 0.55), "target": (0.05, 0, 1.12), "distance": 3.4, "azimuth": -16, "elevation": 4},
}


def shell(wall):
    """Plaster wall and a herringbone floor in front of it."""
    paint = textured("room-wall", "clay_plaster", scale=(0.4,) * 3, tint=wall, repaint=True,
                     coords="Object", bump=0.3, roughness=0.88)
    parquet = textured("parquet", "herringbone_parquet", scale=(0.55,) * 3, tint="#8a5a3c", tint_mix=0.85,
                       coords="Object", bump=0.4, roughness=0.42)
    surface("room-wall", lambda u, v: ((u - 0.5) * 14, WALL_Y, v * 5), 2, 2, paint)
    surface("floor", lambda u, v: ((u - 0.5) * 14, WALL_Y - v * 9, 0), 2, 2, parquet)


def sideboard():
    place("modern_wooden_cabinet", (0.28, 0, 0))
    place("ceramic_vase_04", (0.44, 0.04, SIDEBOARD_TOP), 0.6, 0.72)
    place("wooden_bowl_01", (0.82, -0.03, SIDEBOARD_TOP), 0.4, 0.8)
    place("potted_plant_02", (1.78, -0.1, 0), 0.8, 1.3)


def reading_corner():
    place("mid_century_lounge_chair", (-0.45, -0.75, 0), math.radians(24))
    place("potted_plant_02", (-1.2, -0.05, 0), 2.4, 1.2)


def coffee_corner():
    place("coffee_table_round_01", (0, -0.75, 0), 0, 0.85)
    place("wooden_bowl_01", (0.1, -0.7, 0.42), 1.0, 0.75)
    place("mid_century_lounge_chair", (-0.98, -0.45, 0), math.radians(48))
    place("potted_plant_02", (1.0, 0, 0), 1.2, 1.2)


FURNISH = {"table": sideboard, "floor": reading_corner, "pendant": coffee_corner, "wall": sideboard}


def daylight():
    stage.area("window", (-3.6, -2.2, 2.6), (0.2, 0, 0.8), 1.8, 210, (1.0, 0.93, 0.84))
    stage.area("bounce", (3.4, -3.6, 2.2), (0, 0, 0.8), 3.0, 40, (0.86, 0.91, 1.0))


def move_in(lamp, location):
    """Build the lamp, then shift everything it made to its place in the room.

    The spill light stands in for the light a real lamp throws on the wall and renders cleanly. It sits behind the
    lamp: in front, it bleaches the shade and hides the true colour of the finish. A lamp that shines only forward sets a lower WALL_GLOW.
    """
    before = set(bpy.data.objects)
    lamp.build()
    height = lamp.HEIGHT
    power = 4 * max(1, height * 1.5) * getattr(lamp, "WALL_GLOW", 1)
    spill = stage.lamp_light("spill", (0, SPILL_Y, height * 0.75), power, size=0.08)
    spill.visible_camera = False
    for obj in set(bpy.data.objects) - before:
        if obj.parent is None:
            obj.location = [a + b for a, b in zip(obj.location, location)]


def furnish(kind, lamp):
    shell(lamp.WALL)
    daylight()
    FURNISH[kind]()
    move_in(lamp, SETTINGS[kind]["lamp"])
