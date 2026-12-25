"""Signed distance primitives for geometry.sdf_mesh. x, y, z are numpy grids, sizes are metres."""
import math

import numpy as np
from scipy.interpolate import CubicSpline


def ellipsoid(x, y, z, center, radii):
    px, py, pz = x - center[0], y - center[1], z - center[2]
    scaled = np.sqrt((px / radii[0]) ** 2 + (py / radii[1]) ** 2 + (pz / radii[2]) ** 2)
    slope = np.sqrt((px / radii[0] ** 2) ** 2 + (py / radii[1] ** 2) ** 2 + (pz / radii[2] ** 2) ** 2)
    return scaled * (scaled - 1) / np.maximum(slope, 1e-6)


def limb(x, y, z, start, end, start_radius, end_radius):
    """Capsule whose radius tapers from one end to the other."""
    a, axis = np.array(start, float), np.subtract(end, start).astype(float)
    px, py, pz = x - a[0], y - a[1], z - a[2]
    t = np.clip((px * axis[0] + py * axis[1] + pz * axis[2]) / axis.dot(axis), 0, 1)
    distance = np.sqrt((px - t * axis[0]) ** 2 + (py - t * axis[1]) ** 2 + (pz - t * axis[2]) ** 2)
    return distance - (start_radius + (end_radius - start_radius) * t)


def turned(a, b, degrees, pivot=(0, 0)):
    """Rotate two coordinate grids around a pivot, to tilt the primitive evaluated on them."""
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    pa, pb = a - pivot[0], b - pivot[1]
    return pivot[0] + pa * c + pb * s, pivot[1] - pa * s + pb * c


def tapered_path(x, y, z, stations, samples=16):
    """Smooth limb through (x, y, z, radius) stations, for arms, roots and branches."""
    path = CubicSpline(np.linspace(0, 1, len(stations)), stations)(np.linspace(0, 1, samples + 1))
    result = np.full(np.shape(x), np.inf)
    for a, b in zip(path[:-1], path[1:]):
        result = np.minimum(result, limb(x, y, z, a[:3], b[:3], a[3], b[3]))
    return result
