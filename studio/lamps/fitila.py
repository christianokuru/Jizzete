"""Fitila: a bentwood arm bowing three stacked domes over a pinched brass dish that holds a glowing pearl."""
import math

import numpy as np
from scipy.interpolate import CubicSpline

from lib.geometry import grid, lathe, sphere, tube
from lib.materials import brass, glow, plain, shade, textured
from lib.stage import lamp_light

WALL = "#5a4a44"
HEIGHT = 0.42
DUSK, HALO = 0.2, 1.5
VIEWS = {
    "main": {"center": (-0.005, 0, 0.205), "elevation": 2.5},
    "detail": {"fill": 1.6, "center": (-0.030, 0, 0.110), "azimuth": -14, "elevation": 15, "fstop": 5.6},
}

AXIS = -0.040
PEARL = (AXIS + 0.004, -0.004, 0.105)
ARM = [(0.026, 0.018), (0.088, 0.031), (0.143, 0.090), (0.170, 0.185), (0.160, 0.290), (0.108, 0.374), (0.046, 0.4085),
       (0.012, 0.4090)]
# The domes slide back one after another towards the arm: x, radius, rise, height of the rim.
DOMES = {"brim": (AXIS, 0.150, 0.050, 0.298), "crown": (-0.012, 0.100, 0.034, 0.348), "cap": (0.014, 0.058, 0.023, 0.385)}


def arc(center, radius, start, end, steps=10):
    return [(center[0] + radius * math.cos(math.radians(a)), center[1] + radius * math.sin(math.radians(a)))
            for a in np.linspace(start, end, steps)]


def disc(name, radius, low, high, edge, material):
    """Turned disc with softened edges."""
    rim = arc((radius - edge, low + edge), edge, -90, 0) + arc((radius - edge, high - edge), edge, 0, 90)
    profile = [(0, low), *rim, (0, high)]
    return lathe(name, profile, material=material, spline=False)


def dome(name, x, radius, rise, rim, material, wall=0.0055):
    """Turned shell with a rolled rim, open underneath."""
    angles = np.linspace(0, math.pi / 2, 40)
    outer = [(radius * math.sin(a), rim + rise * math.cos(a) ** 1.25) for a in angles]
    inner = [((radius - wall) * math.sin(a), rim + (rise - wall) * math.cos(a) ** 1.25) for a in reversed(angles)]
    roll = arc((radius - wall / 2, rim), wall / 2, 0, -180, 9)
    lathe(name, outer + roll[1:-1] + inner, material=material, spline=False).location.x = x


def hidden_ring(name, x, radius, height, material):
    """LED ring under an upper dome, washing the one below."""
    lathe(name, [(radius - 0.006, height), (radius, height)], material=material, spline=False).location.x = x


def arm(material, steps=260, sides=40):
    """Oval bent-wood rod, thick at the foot and fine at the tip, grain running along it."""
    knots = np.linspace(0, 1, len(ARM))
    path = CubicSpline(knots, ARM)
    ring = np.linspace(0, math.tau, sides + 1)
    rows = []
    for t in np.linspace(0, 1, steps + 1):
        (x, z), (dx, dz) = path(t), path(t, 1) / np.linalg.norm(path(t, 1))
        slim, broad = 0.0088 - 0.0035 * t, 0.0135 - 0.006 * t
        rows.append(np.stack([x - dz * slim * np.cos(ring), broad * np.sin(ring), z + dx * slim * np.cos(ring)], axis=1))
    return grid("arm", rows, material)


def dish(material, rings=110, sides=320):
    """Oil-lamp dish, beaten by hand and pinched into a spout at the front left."""
    spread, turn = np.meshgrid(np.linspace(0, 1, rings + 1), np.linspace(0, math.tau, sides + 1))
    away = np.abs((turn - math.radians(214) + math.pi) % math.tau - math.pi)
    lift = spread**3
    spout, pinch = np.exp(-((away / 0.24) ** 2)), np.exp(-(((away - 0.62) / 0.30) ** 2))
    radius = 0.074 * spread * (1 + lift * (0.30 * spout - 0.10 * pinch))
    height = 0.066 + 0.031 * spread**2.2 - 0.005 * lift * np.exp(-((away / 0.3) ** 2))
    x, y = radius * np.cos(turn), radius * np.sin(turn)
    blows = np.random.default_rng(4).uniform(-0.09, 0.09, (330, 2))
    nearest = np.min([np.hypot(x - bx, y - by) for bx, by in blows], axis=0)
    height -= 0.00035 * np.cos(np.clip(nearest / 0.0085, 0, 1) * math.pi) * (1 - spread**6)
    return grid("dish", np.stack([x + AXIS, y, height], axis=2), material, close_u=True, thickness=0.0022, bevel=0.0008)


def build():
    ash = {"tint": "#e2c49c", "tint_mix": 0.6, "roughness": 0.5, "coat": 0.1, "bump": 0.4}
    turned = textured("turned", "ash_veneer", scale=(2, 0.7, 1), **ash)
    rod = textured("rod", "ash_veneer", scale=(1.2, 0.12, 1), **ash)
    metal = brass()
    disc("base", 0.0875, 0, 0.0285, 0.004, turned).location.x = 0.012
    lathe("neck", [(0.034, 0.028), (0.020, 0.036), (0.015, 0.048), (0.020, 0.059), (0.036, 0.067), (0, 0.067)],
          material=turned).location.x = AXIS
    arm(rod)
    dish(metal)
    sphere("pearl", PEARL, 0.0225, shade("pearl", "#fdf5e2", translucency=0.5, roughness=0.18, veins=0.12))
    sphere("wick", (PEARL[0], PEARL[1], PEARL[2] - 0.008), 0.008, glow("wick", 3300, 36))
    lamp_light("throw", (PEARL[0], PEARL[1], PEARL[2] + 0.03), 1.6).visible_camera = False
    for name, (x, radius, rise, rim) in DOMES.items():
        dome(name, x, radius, rise, rim, turned)
    wash = glow("wash", 3300, 16)
    for name in ("crown", "cap"):
        x, radius, _, rim = DOMES[name]
        hidden_ring(f"{name}-led", x, radius - 0.034, rim + 0.009, wash)
    disc("rivet", 0.0055, 0.408, 0.4155, 0.002, metal).location.x = DOMES["cap"][0]
    tube("cable", [(0.05, 0.075, 0.010), (0.12, 0.12, 0.004), (0.26, 0.13, 0.003), (0.6, 0.24, 0.003)], 0.0026,
         plain("cable", "#14100e", 0.6))
