"""Vesta: three carved tongues of wood wrapped round an ember, parted where the fire shows."""
import math

from scipy.interpolate import CubicSpline

from lib.geometry import lathe, surface
from lib.materials import brass, glow, shade, textured

WALL = "#6b2f25"
HEIGHT = 0.34
DUSK = 0.2
VIEWS = {"detail": {"fill": 1.8, "center": (0.0, 0, 0.17), "azimuth": 12, "elevation": 16, "fstop": 5.6}}

FOOT, SPIN = 0.012, math.radians(-46)
FLUTES, GOUGE = 7, 0.0011
STATIONS = [0, 0.27, 0.55, 0.82, 1]
#   height, angle, twist, half span, radius at each station, sideways sway of the centreline
TONGUES = {
    "tall": (0.34, 40, 120, 100, (0.050, 0.084, 0.060, 0.026, 0.004), (0, -0.010, -0.004, 0.020, -0.012)),
    "left": (0.235, 165, 85, 84, (0.050, 0.086, 0.074, 0.066, 0.082), (0, -0.008, -0.004, 0.004, -0.004)),
    "low": (0.165, 285, 75, 74, (0.050, 0.082, 0.086, 0.088, 0.108), (0, -0.004, 0, 0, 0.006)),
}


def tongue(height, angle, twist, span, radii, sway):
    radius, drift = CubicSpline(STATIONS, radii), CubicSpline(STATIONS, sway)

    def fn(u, v):
        """u runs round the lens-shaped section: outer face, edge, inner face."""
        side, face = math.cos(math.tau * u), math.sin(math.tau * u)
        width = math.radians(span) * (1 - v**1.7) ** 1.15
        thick = 0.0078 * (1 - v**3) ** 0.6 + 0.0004
        thick += GOUGE * math.cos(side * FLUTES * math.pi) * abs(face) * (1 - v) ** 0.5
        turn = math.radians(angle + twist * v) + side * width
        # One edge tucks inside its neighbour, so the bulb closes like overlapping petals.
        reach = float(radius(v)) * (1 + 0.085 * side * (1 - v)) + face * thick
        x, y = reach * math.cos(turn) + float(drift(v)), reach * math.sin(turn)
        return (x * math.cos(SPIN) - y * math.sin(SPIN), x * math.sin(SPIN) + y * math.cos(SPIN),
                FOOT + (height - FOOT) * v)

    return fn


def build():
    wood = textured("wood", "teak_veneer", scale=(0.55, 0.45, 1), rotation=(0, 0, math.pi / 2), tint="#a07046",
                    repaint=True, roughness=0.4, coat=0.25, bump=0.6)
    for name, spec in TONGUES.items():
        surface(name, tongue(*spec), 220, 320, wood, close_u=True)
    metal = brass()
    lathe("foot", [(0, 0), (0.05, 0), (0.0525, 0.002), (0.0525, 0.012), (0.05, 0.0145), (0.03, 0.017), (0.03, 0.03),
                   (0, 0.03)], material=metal, spline=False)
    lathe("ember", [(0, 0.03), (0.026, 0.031), (0.043, 0.052), (0.043, 0.08), (0.031, 0.106), (0.018, 0.129),
                    (0.008, 0.151), (0.002, 0.169), (0, 0.171)],
          material=shade("ember", "#ffe3ab", translucency=0.5, veins=0.35))
    lathe("bulb", [(0, 0.045), (0.012, 0.05), (0.014, 0.062), (0.008, 0.075), (0, 0.08)],
          material=glow("filament", 3900, 46))
