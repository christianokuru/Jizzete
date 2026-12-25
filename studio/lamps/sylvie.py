"""Sylvie: a raked, fluted column of light growing out of a printed base that stands on five leaning roots."""
import math

import numpy as np
from scipy.interpolate import CubicSpline

from lib.geometry import grid, lathe, sdf_mesh, smooth_subtract, tube
from lib.materials import glow, layered, plain, shade, textured
from lib.stage import lamp_light

WALL = "#56584a"
HEIGHT = 0.55
DUSK, HALO = 0.18, 1.4
VIEWS = {
    "main": {"fill": 0.70},
    "detail": {"fill": 2.0, "center": (0, -0.05, 0.175), "elevation": 10, "fstop": 5.6},
}

LEGS, FLUTES = 5, 30
RAKE, ARCH = math.radians(150), 0.134

# The waist of a carved veranda post: radius by height.
PROFILE = CubicSpline([0, 0.05, 0.12, 0.22, 0.36, 0.48, 0.55], [0.103, 0.080, 0.062, 0.0535, 0.0575, 0.069, 0.080])


def rake(z):
    """Lean of every line on the lamp, gathering pace towards the top."""
    return RAKE * (z / HEIGHT) ** 1.25


def base(x, y, z):
    """Cylinder wall cut by five pointed arches below and a leaning calyx above."""
    radius, turn = np.hypot(x, y), np.arctan2(y, x) - rake(np.clip(z, 0, HEIGHT))
    wrapped = (turn * LEGS + math.pi) % math.tau - math.pi
    shell = (np.abs(radius - PROFILE(np.clip(z, 0, HEIGHT)) - 0.0015) - 0.0042) * 0.9
    crown = 0.184 + 0.032 * np.cos(wrapped)
    shell = smooth_subtract(shell, (crown - z) * 0.75, 0.005)

    half = 0.047 * (1 - np.clip(z / ARCH, 0, 1) ** 2.2) ** 0.8
    beside = np.abs(wrapped) / LEGS * radius - half
    window = np.where(z > ARCH, np.hypot(np.maximum(beside, 0), z - ARCH), beside * 0.8)
    shell = smooth_subtract(shell, window, 0.007)
    return smooth_subtract(shell, z - 0.001, 0.003)


def column(steps=300):
    """Pleated skin whose crests lean with the legs and open into five soft waves at the rim."""
    turn = np.linspace(0, math.tau, FLUTES * 22 + 1)
    lean = turn - rake(HEIGHT)
    rows = []
    for climb in np.linspace(0, 1, steps + 1):
        z = 0.146 + (HEIGHT - 0.155) * climb + 0.009 * climb**4 * np.cos(LEGS * lean)
        ridge = 1 - np.sqrt(np.sin((turn - rake(z)) * FLUTES / 2) ** 2 + 0.012)
        radius = PROFILE(z) - 0.0085 + 0.0075 * ridge * (1 - 0.7 * climb**7)
        rows.append(np.stack([radius * np.cos(turn), radius * np.sin(turn), z], axis=1))
    return np.swapaxes(rows, 0, 1)


def build():
    stone = textured("printed", "clay_plaster", scale=(3, 3, 3), tint="#d8c9b0", repaint=True, coords="Object",
                     bump=0.3, roughness=0.8)
    sdf_mesh("base", base, ((-0.114, -0.114, -0.002), (0.114, 0.114, 0.222)), 0.0013, layered(stone))
    grid("column", column(), shade("skin", "#fbf3e0", translucency=0.6, roughness=0.5), close_u=True, thickness=0.0012)
    tube("bulb", [(0, 0, 0.18), (0, 0, 0.26), (0, 0, 0.38)], 0.011, glow("filament", 3300, 19))
    lathe("tray", [(0, 0.147), (0.049, 0.147), (0.049, 0.150), (0, 0.150)], material=plain("tray", "#cdbd9f", 0.6),
          spline=False)
    lamp_light("downlight", (0, 0, 0.130), 0.8).visible_camera = False
    tube("cable", [(0, 0, 0.145), (0.0, 0.01, 0.05), (0.03, 0.06, 0.004), (0.12, 0.13, 0.003), (0.3, 0.16, 0.003),
                   (0.6, 0.3, 0.003)], 0.0026, plain("cable", "#15120f", 0.6))
