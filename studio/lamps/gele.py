"""Gele: a walnut band tied around a column of light, like a head-wrap."""
import math

from lib.geometry import lathe, surface, tube
from lib.materials import brass, glow, plain, shade, textured
from lib.stage import lamp_light

WALL = "#8f7f6c"
HEIGHT = 0.52
VIEWS = {"detail": {"fill": 1.9, "center": (0.0, 0, 0.36), "azimuth": -22, "elevation": 14, "fstop": 5.6}}

COLUMN = (0.115, 0.44)


def smoothstep(value):
    value = min(max(value, 0), 1)
    return value * value * (3 - 2 * value)


def column(u, v):
    """Cylinder with shallow raked folds, as if the light were wound cloth."""
    angle = u * math.tau
    low, high = COLUMN
    z = low + (high - low) * v
    ends = smoothstep(v / 0.09) * 0.32 + 0.68 - 0.08 * smoothstep((v - 0.93) / 0.07)
    fold = 0.0014 * abs(math.sin(angle * 2 + v * 34)) ** 0.6
    radius = (0.056 + 0.003 * math.sin(v * math.pi)) * ends + fold * smoothstep(v / 0.1)
    return radius * math.cos(angle), radius * math.sin(angle), z


def band(u, v):
    """One and a quarter turns, widening as it climbs and leaning away at the tip."""
    turn = math.radians(-35) + u * math.radians(430)
    rise = 0.052 + 0.375 * smoothstep(u * 0.92 + 0.02) ** 1.1
    width = 0.058 + 0.052 * math.sin(u * math.pi) ** 0.8 + 0.03 * u
    radius = 0.094 + 0.024 * math.sin(u * math.pi) - 0.004 * u
    flare = (v - 0.5) * (0.016 - 0.045 * smoothstep(u * 1.4))
    radius += flare
    z = rise + (v - 0.5) * width
    return radius * math.cos(turn), radius * math.sin(turn), z


def build():
    walnut = textured("walnut", "black_walnut_veneer_02", scale=(1.3, 0.28, 1), tint="#a3683f", tint_mix=0.75,
                      roughness=0.36, coat=0.3, bump=0.4)
    metal = brass()
    surface("band", band, 420, 28, walnut, thickness=0.0065, bevel=0.0018)
    lathe("base", [(0, 0.002), (0.088, 0.002), (0.094, 0.008), (0.092, 0.03), (0.084, 0.046), (0.078, 0.049), (0, 0.047)],
          material=walnut)
    lathe("foot", [(0, 0), (0.086, 0), (0.086, 0.003), (0, 0.003)], material=plain("felt", "#15110f", 0.9), spline=False)
    lathe("stem", [(0, 0.045), (0.012, 0.045), (0.012, 0.09), (0, 0.09)], material=metal, spline=False)
    lathe("cup", [(0, 0.088), (0.047, 0.088), (0.0485, 0.0895), (0.0485, 0.116), (0.047, 0.1175), (0, 0.1175)],
          material=metal, spline=False)
    surface("light", column, 260, 320, shade("alabaster", "#fff1d6", translucency=0.7, veins=0.22),
            close_u=True, thickness=0.0015)
    tube("bulb", [(0, 0, 0.15), (0, 0, 0.27), (0, 0, 0.40)], 0.012, glow("filament", 3300, 15))
    lamp_light("fill", (0, 0, 0.13), 1.0)
