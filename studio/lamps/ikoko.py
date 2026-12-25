"""Ikoko: a coil-built terracotta loop, broad as a pot at the base, that folds over its own light."""
import math

import numpy as np
from scipy.interpolate import CubicSpline

from lib.geometry import grid, tube
from lib.materials import glow, plain, shade, textured

WALL = "#8a7663"
HEIGHT = 0.41
DUSK, HALO = 0.26, 1.3
VIEWS = {"detail": {"fill": 1.15, "center": (0.0, -0.03, 0.155), "azimuth": 14, "elevation": 16, "fstop": 6.3}}

DEPTH, SKIN = 0.023, 0.005
COILS = 28

# Loop stations from the base, up the open side and back: x, y, z, band width, lean in degrees, cupping.
# A positive lean turns the coiled outside to the camera, a negative one the lit inside.
STATIONS = np.array([
    (0.000, 0.000, 0.009, 0.210, -5, 0.022),
    (0.098, -0.008, 0.034, 0.196, -18, 0.012),
    (0.149, 0.000, 0.138, 0.152, -26, 0.006),
    (0.112, 0.014, 0.240, 0.106, -4, 0.004),
    (0.036, 0.004, 0.322, 0.122, 38, 0.002),
    (-0.062, -0.018, 0.322, 0.165, 56, 0.008),
    (-0.122, -0.012, 0.216, 0.180, 40, 0.014),
    (-0.106, 0.000, 0.060, 0.200, 10, 0.020),
])


def loop():
    """Smooth closed spline through the stations, parameterised 0..1 by chord length."""
    closed = np.vstack([STATIONS, STATIONS[:1]])
    chords = np.linalg.norm(np.diff(closed[:, :3], axis=0), axis=1)
    knots = np.concatenate([[0], np.cumsum(chords)]) / chords.sum()
    return CubicSpline(knots, closed, bc_type="periodic")


LOOP = loop()


def unit(vector):
    return vector / np.linalg.norm(vector)


def place(t, across, out):
    """Points on the band: `across` its width (-1..1 at the edges), `out` metres from the centre line."""
    x, y, z, width, lean, cup = LOOP(t % 1)
    along = unit(LOOP(t % 1, 1)[:3])
    side = unit(np.array([0, 1, 0]) - along[1] * along)
    outward = np.cross(side, along)
    turn = math.radians(lean)
    side, outward = side * math.cos(turn) + outward * math.sin(turn), outward * math.cos(turn) - side * math.sin(turn)
    across, out = np.asarray(across), np.asarray(out)
    points = np.array([x, y, z]) + np.outer(across * width / 2, side) + np.outer(out - cup * across**2, outward)
    # Sit flat on the table, easing into the curve.
    points[:, 2] = 0.5 * (points[:, 2] + np.sqrt(points[:, 2] ** 2 + 1e-5))
    return points


def channel(width, samples=520):
    """U-shaped clay section as (across, out) pairs: ridged outer face, rolled rims, hollow for the light."""
    half, back, lip = width / 2, DEPTH / 2, SKIN / 2
    corner = 0.010
    face = [(a, back) for a in np.linspace(half - corner, corner - half, samples)]
    left = [(corner - half - corner * math.sin(q), back - corner + corner * math.cos(q))
            for q in np.linspace(0, math.pi / 2, 16)[1:]]
    left += [(lip - half - lip * math.cos(q), lip - back - lip * math.sin(q)) for q in np.linspace(0, math.pi, 16)]
    left += [(a, back - SKIN) for a in np.linspace(SKIN - half, 0, 24)]
    right = [(-a, b) for a, b in reversed(left)]
    points = np.array(face + left + right + face[:1])
    # A fixed number of coils, so they swell and thin with the band instead of running off its edge.
    ridge = np.abs(np.cos(points[:samples, 0] / (half - corner) * math.pi * COILS / 2)) ** 0.7
    points[:samples, 1] += 0.0019 * (ridge - 1)
    points[-1] = points[0]
    points[:, 0] /= half
    return points


def clay(steps=400):
    return [place(t, *channel(LOOP(t % 1)[3]).T) for t in np.linspace(0, 1, steps + 1)]


def liner(steps=400):
    """Pale skin set just inside the rims."""
    across = np.linspace(-1, 1, 41)
    return [place(t, across * (1 - 2 * SKIN / LOOP(t % 1)[3]), 0.004 - DEPTH / 2) for t in np.linspace(0, 1, steps + 1)]


def ember():
    """Flat light source in the cavity under the base, thinning to nothing up both sides."""
    across = np.linspace(-0.5, 0.5, 13)
    return [place(0.90 + 0.42 * u, across * math.sin(u * math.pi) ** 0.6, DEPTH / 2 - SKIN - 0.002)
            for u in np.linspace(0.001, 0.999, 120)]


def build():
    terracotta = textured("terracotta", "clay_plaster", scale=(3, 3, 3), tint="#763625", repaint=True,
                          coords="Object", bump=0.5, roughness=0.78)
    grid("body", clay(), terracotta, close_u=True)
    grid("liner", liner(), shade("liner", "#f8f0d8", translucency=0.6, roughness=0.7), close_u=True)
    grid("ember", ember(), glow("ember", 3300, 3.4))
    tube("cable", [(-0.08, 0.07, 0.010), (0.10, 0.13, 0.004), (0.30, 0.12, 0.004), (0.46, 0.20, 0.004), (0.7, 0.22, 0.004)],
         0.003, plain("cable", "#1a1513", 0.6))
