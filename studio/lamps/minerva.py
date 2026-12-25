"""Minerva: a sleeping owl in speckled stoneware, wings drawn around an ember in its belly."""
import math

import numpy as np

from lib.geometry import lathe, sdf_mesh, smooth_subtract, smooth_union, sphere, tube
from lib.materials import glow, plain, shade, textured
from lib.sdf import ellipsoid, limb, tapered_path, turned
from lib.stage import lamp_light

WALL = "#46535c"
HEIGHT = 0.29
WALL_GLOW = 0.25
DUSK, HALO = 0.22, 1.7
VIEWS = {
    "main": {"fill": 0.65},
    "detail": {"fill": 1.08, "center": (0.0, -0.07, 0.150), "azimuth": -22, "elevation": 8, "fstop": 5.6},
}

HEAD = (0.0, -0.004, 0.212)
EMBER = (0.0, -0.026, 0.066)


def bump(distance, width):
    return np.exp(-((distance / width) ** 2))


def torso(x, y, z):
    belly = ellipsoid(x, y, z, (0, 0, 0.092), (0.100, 0.088, 0.102))
    return smooth_union(belly, ellipsoid(x, y, z, HEAD, (0.079, 0.070, 0.058)), 0.045)


def wing(x, y, z, side):
    """Long teardrop hugging the flank, its tip sweeping down and back."""
    a, b = turned(side * x, z, 9, (0.085, 0.12))
    return ellipsoid(a, y, b, (0.078, 0.006, 0.112), (0.030, 0.070, 0.088))


def face(x, y, z, field):
    """Brows running up into the ear tufts, dished eye discs, a small beak and two closed lids."""
    side = np.abs(x)
    ear = limb(side, y, z, (0.044, 0.0, 0.246), (0.066, 0.004, 0.282), 0.024, 0.006)
    brow = limb(side, y, z, (0.006, -0.071, 0.212), (0.056, -0.034, 0.262), 0.007, 0.011)
    field = smooth_union(smooth_union(field, ear, 0.028), brow, 0.016)
    field = smooth_subtract(field, ellipsoid(side, y, z, (0.033, -0.082, 0.207), (0.028, 0.020, 0.027)), 0.012)
    beak = limb(x, y, z, (0, -0.068, 0.212), (0, -0.078, 0.190), 0.009, 0.003)
    field = smooth_union(field, beak, 0.006)
    front = np.clip(-y * 60, 0, 1)
    around = np.clip(np.arctan2(z - 0.214, side - 0.034), math.radians(-152), math.radians(-24))
    around = np.where(z > 0.214, np.where(side > 0.034, math.radians(-24), math.radians(-152)), around)
    lid = np.hypot(side - 0.034 - 0.017 * np.cos(around), z - 0.214 - 0.017 * np.sin(around))
    return field + 0.0028 * bump(lid, 0.0019) * front


def parting(x, z):
    """Teardrop where the folded wings part like a cloak; negative inside."""
    drop = [(0.003, 0, 0.143, 0.0060), (0.001, 0, 0.131, 0.0140), (0, 0, 0.108, 0.034), (0, 0, 0.077, 0.049),
            (0, 0, 0.073, 0.050)]
    return tapered_path(x, np.zeros_like(x), z, drop, 24)


def cloak(outline, y, z):
    """Swelling of the wings towards their front edges, combed with long feathers that follow the parting."""
    front = np.clip(-y * 30, 0, 1)
    swell = 0.0065 * np.exp(-np.clip(outline, 0, None) / 0.030)
    feathers = 0.0013 * bump(np.sin((outline - 0.012) * math.pi / 0.0135), 0.30)
    band = np.clip((outline - 0.016) / 0.01, 0, 1) * np.clip((0.075 - outline) / 0.02, 0, 1)
    spread = band * np.clip((0.150 - z) / 0.06, 0, 1)
    return feathers * spread - swell * front


def seam(x, y, z):
    """Fold line where the wings meet, running from the parting up under the chin."""
    fold = [(0.003, 0, 0.144, 0), (0.0045, 0, 0.156, 0), (0.0120, 0, 0.168, 0)]
    line = tapered_path(x, np.zeros_like(x), z, fold, 10)
    return 0.0022 * bump(line, 0.0024) * np.clip(-y * 30, 0, 1) * np.clip((0.170 - z) / 0.014, 0, 1)


def owl(x, y, z):
    head_turn = np.clip((z - 0.15) / 0.05, 0, 1)
    head_turn = head_turn**2 * (3 - 2 * head_turn)
    tx, tz = turned(x, z, 7, (0, 0.17))
    x_head, z_head = x + (tx - x) * head_turn, z + (tz - z) * head_turn
    body = torso(x_head, y, z_head)
    shell = face(x_head, y, z_head, body)
    for side in (-1, 1):
        shell = smooth_union(shell, wing(x, y, z, side), 0.014)
    outline = parting(x, z)
    shell += cloak(outline, y, z) + seam(x, y, z)
    hollow = smooth_subtract(body + 0.011, 0.168 - z, 0.02)
    mouth = np.maximum(outline, y + 0.03)
    shell = smooth_subtract(shell, smooth_union(hollow, mouth, 0.006), 0.007)
    return smooth_subtract(shell, z - 0.002, 0.008)


def build():
    stoneware = textured("stoneware", "granular_concrete", scale=(5, 5, 5), tint="#d9cdb9", repaint=True, coords="Object",
                         bump=0.15, roughness=0.42, coat=0.35)
    sdf_mesh("owl", owl, ((-0.13, -0.11, -0.004), (0.13, 0.11, 0.305)), 0.0014, stoneware)
    sphere("ember", EMBER, 0.043, shade("ember", "#f8f0cc", translucency=0.36, roughness=0.18, veins=0.2))
    sphere("core", (EMBER[0], EMBER[1] - 0.004, EMBER[2] - 0.026), 0.010, glow("core", 3300, 95))
    spill = lamp_light("table bounce", (0, -0.75, 0.10), 3.2, size=0.12)
    spill.visible_camera = spill.visible_glossy = False
    lathe("holder", [(0, 0.012), (0.018, 0.012), (0.018, 0.028), (0, 0.028)], material=plain("holder", "#cfc2ab", 0.5),
          spline=False)
    tube("cable", [(0.0, 0.07, 0.006), (0.09, 0.12, 0.004), (0.24, 0.13, 0.003), (0.42, 0.20, 0.003)],
         0.0025, plain("cable", "#1a1513", 0.6))
