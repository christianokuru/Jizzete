"""Akewi: a poet in dark bronze, one knee drawn up, reading by the moon they wear for a head."""
import math

import numpy as np
from mathutils import Euler

from lib.geometry import grid, lathe, sdf_mesh, smooth_subtract, smooth_union, sphere, tube
from lib.materials import brass, glow, plain, shade, textured
from lib.sdf import tapered_path
from lib.stage import lamp_light

WALL = "#a08b73"
HEIGHT = 0.42
DUSK, HALO = 0.24, 1.4
VIEWS = {
    "main": {"center": (-0.018, 0, 0.21)},
    "detail": {"fill": 1.5, "center": (-0.050, -0.03, 0.285), "azimuth": -10, "elevation": 12, "fstop": 5.6},
}

FACING = math.radians(28)
MOON = (-0.020, 0.0, 0.362)
BOOK = (-0.098, 0.012, 0.212)

# Stations are x, y, z, radius. The poet faces -X; -Y is their left side, nearest the camera.
TORSO = [(0.052, 0, 0.044, 0.044), (0.075, 0, 0.115, 0.036), (0.060, 0, 0.196, 0.043), (0.034, 0, 0.250, 0.026),
         (0.008, 0, 0.284, 0.015), (-0.006, 0, 0.312, 0.012)]
SHOULDERS = [(0.044, -0.056, 0.226, 0.019), (0.050, 0, 0.234, 0.026), (0.044, 0.056, 0.226, 0.019)]
NEAR_LEG = [(0.050, -0.030, 0.044, 0.038), (-0.010, -0.044, 0.110, 0.030), (-0.060, -0.050, 0.150, 0.023),
            (-0.070, -0.048, 0.085, 0.019), (-0.076, -0.046, 0.024, 0.014)]
NEAR_FOOT = [(-0.070, -0.046, 0.013, 0.016), (-0.100, -0.048, 0.009, 0.013), (-0.132, -0.050, 0.005, 0.009)]
FAR_LEG = [(0.050, 0.030, 0.042, 0.038), (-0.020, 0.074, 0.042, 0.030), (-0.074, 0.080, 0.032, 0.024),
           (-0.046, 0.030, 0.022, 0.018), (-0.004, -0.020, 0.018, 0.014), (0.016, -0.048, 0.012, 0.009)]
NEAR_ARM = [(0.044, -0.058, 0.224, 0.019), (0.026, -0.086, 0.170, 0.0155), (-0.016, -0.086, 0.158, 0.013),
            (-0.066, -0.066, 0.181, 0.010), (-0.098, -0.056, 0.172, 0.0085), (-0.118, -0.050, 0.150, 0.0055)]
FAR_ARM = [(0.044, 0.058, 0.224, 0.019), (0.012, 0.084, 0.168, 0.0155), (-0.030, 0.076, 0.160, 0.013),
           (-0.064, 0.034, 0.172, 0.0098), (-0.0850, -0.004, 0.1945, 0.0078), (-0.112, -0.012, 0.2155, 0.0052)]
THUMB = [(-0.074, 0.008, 0.180, 0.0070), (-0.061, -0.004, 0.193, 0.0056), (-0.080, -0.010, 0.2135, 0.0044)]


def poet(x, y, z):
    x, y = x * math.cos(FACING) + y * math.sin(FACING), y * math.cos(FACING) - x * math.sin(FACING)
    field = smooth_union(tapered_path(x, y, z, TORSO, 60), tapered_path(x, y, z, SHOULDERS, 8), 0.034)
    for limb, blend in ((NEAR_LEG, 0.022), (FAR_LEG, 0.022), (NEAR_FOOT, 0.012), (NEAR_ARM, 0.010), (FAR_ARM, 0.010),
                        (THUMB, 0.005)):
        field = smooth_union(field, tapered_path(x, y, z, limb, 48), blend)
    return smooth_subtract(field, z - 0.0015, 0.006)


def turned(point):
    x, y, z = point
    return x * math.cos(FACING) - y * math.sin(FACING), x * math.sin(FACING) + y * math.cos(FACING), z


def leaves(width, height, lift):
    """Both pages of an open book, arching up from the gutter."""
    across = np.linspace(-1, 1, 81)
    arch = 0.008 * np.abs(across) ** 0.55 * (1 - 0.35 * np.abs(across)) + lift
    return [np.stack([np.full_like(across, h), across * width, arch], axis=1) for h in np.linspace(-height, height, 12)]


def book(cover):
    pages = grid("pages", leaves(0.047, 0.032, 0.003), plain("paper", "#f1e4cb", 0.8), thickness=0.006, bevel=0.0006)
    boards = grid("boards", leaves(0.050, 0.035, -0.0015), cover, thickness=0.0022, bevel=0.0008)
    for part in (pages, boards):
        part.location = turned(BOOK)
        part.rotation_euler = Euler((0, math.radians(38), FACING))


def build():
    bronze = textured("bronze", "clay_plaster", scale=(4, 4, 4), tint="#4a3022", repaint=True, coords="Object",
                      bump=0.25, roughness=0.42)
    bronze.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.75
    sdf_mesh("poet", poet, ((-0.17, -0.16, -0.002), (0.17, 0.16, 0.33)), 0.0016, bronze)
    book(plain("cloth", "#7a2f22", 0.7))
    collar = lathe("collar", [(0.0125, 0), (0.0155, 0.001), (0.0165, 0.004), (0.0155, 0.007), (0.012, 0.008)],
                   material=brass())
    collar.location, collar.rotation_euler = turned((-0.0035, 0, 0.302)), Euler((0, math.radians(-15), FACING))
    moon = turned(MOON)
    sphere("moon", moon, 0.057, shade("moon", "#fbf3e2", translucency=0.55, roughness=0.4, veins=0.12))
    sphere("core", (moon[0], moon[1], moon[2] - 0.022), 0.016, glow("core", 3300, 34))
    lamp_light("moonlight", moon, 0.25, size=0.05)
    tube("cable", [(0.09, 0.05, 0.012), (0.16, 0.10, 0.004), (0.28, 0.12, 0.003), (0.6, 0.26, 0.003)], 0.0025,
         plain("cable", "#15110e", 0.6))
