"""Ondine: a snail's coil of ribbed light, tipped to show its spiral, held in a dark four-footed cradle."""
import math

import numpy as np

from lib.geometry import sdf_mesh, smooth_subtract, smooth_union, surface
from lib.materials import glow, shade, textured

WALL = "#7d6f60"
HEIGHT = 0.40
VIEWS = {"detail": {"fill": 1.75, "center": (0.0, 0, 0.26), "azimuth": 14, "elevation": 20, "fstop": 5.6}}

TURNS, MOUTH = 2.15, math.radians(-42)
REACH, GROWTH = 0.205, 2.25
RIB_PITCH, RIB_DEPTH = 0.0062, 0.0010
CENTER = np.array([0.018, 0.06, 0.145])
CREST = 0.21
TILT, YAW = math.radians(44), math.radians(-16)
AXES = np.array([
    [math.cos(YAW), math.sin(YAW), 0],
    [-math.sin(YAW) * math.sin(TILT), math.cos(YAW) * math.sin(TILT), math.cos(TILT)],
    [math.sin(YAW) * math.cos(TILT), -math.cos(YAW) * math.cos(TILT), math.sin(TILT)],
])


def smoothstep(value):
    value = np.clip(value, 0, 1)
    return value * value * (3 - 2 * value)


def growth(u):
    """Wall height the shell would reach if it never opened: shallow heart, tall crest."""
    return 0.09 + 0.12 * smoothstep(u / 0.8)


def depth(u):
    """Actual wall height, dropping to a low lip at the mouth."""
    return growth(u) - 0.15 * smoothstep((u - 0.76) / 0.24)


def profile(climb):
    """Cup section, from the closed heart to the open rim."""
    return 0.34 + 0.66 * np.clip(climb, 0, None) ** 0.6


def spiral(u):
    return REACH * GROWTH ** ((u - 1) * TURNS)


def shell(u, v):
    angle = MOUTH + (1 - u) * TURNS * math.tau
    wall = depth(u)
    z = wall * v
    from_rim = (1 - v) * growth(u) * 1.25
    fade = smoothstep((from_rim - 0.004) / 0.005) * smoothstep((z - 0.011) / 0.012)
    rib = RIB_DEPTH * wall / growth(u) * fade * math.sin(math.tau * from_rim / RIB_PITCH)
    radius = spiral(u) * profile(z / CREST) + rib
    return CENTER + np.array([radius * math.cos(angle), radius * math.sin(angle), z]) @ AXES


def channel(u, v):
    """Floor between one whorl and the next, running on under the lip into the wood."""
    u *= 1.035
    inner = shell(u - 1 / TURNS, 0.05) if u * TURNS > 1 else CENTER + 0.004 * AXES[2]
    return shell(u, 0.05) * (1 - v) + inner * v


def light_strip(u, v):
    """LED ribbon coiled under the channel, stopping short of the mouth."""
    return channel(0.81 * u, 0.15 + 0.7 * v) - 0.009 * AXES[2]


def shell_body(x, y, z):
    """Distance to the outer whorl as a filled solid, so the cradle can be scooped to fit it."""
    a, b, c = (sum(p * w for p, w in zip((x - CENTER[0], y - CENTER[1], z - CENTER[2]), axis)) for axis in AXES)
    turn = np.mod(np.arctan2(b, a) - MOUTH, math.tau) / math.tau
    reach = spiral(1 - turn / TURNS)
    closing = smoothstep((turn - 0.94) / 0.06)
    reach = reach * (1 - closing) + REACH * closing
    pocket = 0.012 * smoothstep((turn - 0.04) / 0.12) * smoothstep((0.94 - turn) / 0.1) - 0.003
    return np.maximum((np.hypot(a, b) - reach * profile(c / CREST)) * 0.85, -c - pocket)


def cradle(x, y, z):
    """Four feet gathering into a collar that follows the shell."""
    body = shell_body(x, y, z)
    y = y - 0.012
    waist = 0.057 + 0.055 * np.clip(1 - z / 0.09, 0, 1) ** 2 + 0.35 * np.clip(z - 0.07, 0, 1)
    solid = smooth_union(body - 0.009, np.hypot(x, y) - waist, 0.03)
    for across in (0.91 * x + 0.42 * y, 0.91 * y - 0.42 * x):
        arch = (np.sqrt((across / 0.045) ** 2 + (z / 0.052) ** 2) - 1) * 0.045
        solid = smooth_subtract(solid, arch, 0.006)
    rim_plane = z - (0.151 - 0.30 * x + 0.10 * y)
    solid = -smooth_union(-solid, -rim_plane, 0.004)
    solid = -smooth_union(-solid, z, 0.003)
    return smooth_subtract(solid, body - 0.0025, 0.002)


def build():
    ebony = textured("ebony", "ash_veneer", scale=(2.2, 2.2, 2.2), tint="#2c241f", repaint=True,
                     coords="Object", bump=0.5, roughness=0.42, coat=0.15)
    stand = sdf_mesh("cradle", cradle, ((-0.15, -0.15, -0.004), (0.17, 0.17, 0.21)), 0.0014, ebony)
    fair = stand.modifiers.new("fair", "SMOOTH")
    fair.factor, fair.iterations = 0.5, 12
    skin = shade("shell", "#fff7ea", translucency=0.55, roughness=0.38)
    surface("shell", shell, 480, 560, skin, thickness=0.0036, bevel=0.0016)
    surface("channel", channel, 300, 8, skin, thickness=0.002)
    surface("light", light_strip, 300, 8, glow("ribbon", 3300, 24))
