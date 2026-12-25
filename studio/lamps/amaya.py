"""Amaya: two drops in a still lagoon, their ripples meeting in plaster, light leaking from under every swell."""
import math

import bpy
import numpy as np
from mathutils import Vector

from lib.geometry import grid
from lib.materials import glow, textured

WALL = "#b09a7e"
HEIGHT = 0.60
WALL_GLOW = 0  # its own light already grazes the wall
DUSK, HALO = 0.2, 0.0
CENTER = (0.0, 0.88, 0.80)
VIEWS = {
    "main": {"center": CENTER, "elevation": 0},
    "detail": {"center": (0.0, 0.85, 0.79), "fill": 1.8, "azimuth": -32, "elevation": 8, "fstop": 5.6},
}

PLASTER_WALL = HEIGHT * 1.5
DROPS = [(0.055, 0.093, 0.014), (-0.060, -0.118, 0.0)]  # x, z, head start of the older ripple
BLEND = 0.036  # how early the two ripples start to feel each other
ISLES, SHORES = [0.034, 0.071], [0.110, 0.147, 0.186]
LIPS = ISLES + SHORES
TUCK, THICK, STEP = 0.016, 0.0052, 0.0115
TURN = np.linspace(0, math.tau, 721)


def travel(x, z):
    """How far the water has rippled at a point: circles near each drop, one shared outline further out."""
    near = sum(np.exp(-(np.hypot(x - dx, z - dz) - lead) / BLEND) for dx, dz, lead in DROPS)
    return -BLEND * np.log(near)


def shoreline(center, distance):
    """Reach of the contour travel == distance in every direction from a centre inside it."""
    # Isles stop searching before the ray climbs out of one drop and into the other.
    margin = 0.03 if distance <= ISLES[-1] else 0.2
    low, high = np.zeros_like(TURN), np.full_like(TURN, distance + margin)
    for _ in range(40):
        middle = (low + high) / 2
        inside = travel(center[0] + middle * np.cos(TURN), center[1] + middle * np.sin(TURN)) < distance
        low, high = np.where(inside, middle, low), np.where(inside, high, middle)
    return low


def trough(index):
    return 0.012 + STEP * (len(LIPS) - 1 - index)


def swell(index, x, z):
    """Distance from the wall: up out of the neighbour's shadow, over a crest, curling down at the lip.

    The innermost plate is the drop itself, a low bead.
    """
    start = LIPS[index - 1] - TUCK if index else 0
    along = np.clip((travel(x, z) - start) / (LIPS[index] - start), 0, 1)
    if index:
        rise = 0.5 - 0.5 * np.cos(math.pi * np.minimum(along / 0.72, 1)) - 0.30 * (np.maximum(along - 0.72, 0) / 0.28) ** 2
    else:
        rise = 1.05 * np.cos(0.38 * math.pi * along)
    return trough(index) + (0.0125 + 0.003 * np.sin(9 * x - 7 * z + index)) * rise


def to_wall(x, z, out):
    return np.stack([CENTER[0] + x, np.broadcast_to(PLASTER_WALL - out, x.shape), CENTER[2] + z], axis=1)


def plate(index, center):
    """One cast shell: its face, a rolled lip and the back."""
    reach = shoreline(center, LIPS[index])
    face = []
    for share in np.linspace(0, 1, 110) ** 0.8:
        x, z = center[0] + share * reach * np.cos(TURN), center[1] + share * reach * np.sin(TURN)
        face.append((x, z, swell(index, x, z)))
    x, z, edge = face[-1]
    roll = [(x + THICK / 2 * math.sin(a) * np.cos(TURN), z + THICK / 2 * math.sin(a) * np.sin(TURN),
             edge - THICK / 2 + THICK / 2 * math.cos(a)) for a in np.linspace(0, math.pi, 12)[1:]]
    back = [(x, z, out - THICK) for x, z, out in reversed(face)]
    return [to_wall(*row) for row in face + roll + back]


def tape(index, center):
    """LED tape tucked behind the lip, washing the next swell down."""
    reach = [shoreline(center, LIPS[index] - inset) for inset in (0.017, 0.012)]
    return [to_wall(center[0] + r * np.cos(TURN), center[1] + r * np.sin(TURN), trough(index) + 0.0030) for r in reach]


def rake_window():
    """Bring the window round to graze the wall, so the relief reads by daylight."""
    window = bpy.data.objects["window"]
    window.location = (-1.40, 0.56, 1.60)
    window.rotation_euler = (Vector(CENTER) - window.location).to_track_quat("-Z", "Y").to_euler()
    window.data.size = 0.45
    window.data["day_power"] *= 0.6
    bpy.data.lights["bounce"]["day_power"] *= 0.5


def build():
    rake_window()
    plaster = textured("plaster", "clay_plaster", scale=(2, 2, 2), tint="#dccfb6", repaint=True, coords="Object",
                       bump=0.35, roughness=0.88)
    light = glow("tape", 3300, 10)
    middle = tuple(np.mean([drop[:2] for drop in DROPS], axis=0))
    for index in range(len(LIPS)):
        for center in [drop[:2] for drop in DROPS] if index < len(ISLES) else [middle]:
            grid("plate", plate(index, center), plaster)
            grid("tape", tape(index, center), light)
