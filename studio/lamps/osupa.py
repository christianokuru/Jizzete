"""Osupa: the crescent as it hangs over Lagos, tipped on its back, resting in a river stone."""
import math

from lib.geometry import surface, tube
from lib.materials import glow, textured

WALL = "#7a4a36"
HEIGHT = 1.95
WALL_GLOW = 0.35
VIEWS = {
    "main": {"fill": 0.64},
    "detail": {"fill": 1.75, "center": (0.32, 0, 0.55), "azimuth": -24, "elevation": 12, "fstop": 5.6},
}

RADIUS, CENTER = 0.90, (-0.09, 1.045)
MIDDLE, SPAN = math.radians(-34), math.radians(119)
CHORD, HOLLOW, WALLS = 0.165, 0.10, 0.021
OPENING = math.radians(48)


def spine(v):
    """Angle along the crescent from lower horn to upper, and how full it is there."""
    share = 2 * v - 1
    return MIDDLE + share * SPAN, max(1 - abs(share) ** 2.2, 0) ** 1.1


def trough(v, across, face):
    """Point on the hollowed section: across runs lip to lip, face steps through the wood."""
    angle, swell = spine(v)
    bend = across * math.radians(88)
    chord = math.sin(bend) * CHORD * swell + math.sin(bend) * face
    depth = math.cos(bend) * (HOLLOW * swell + face)
    # The hollow is turned from the crescent's centre towards the room.
    radial = chord * math.sin(OPENING) + depth * math.cos(OPENING)
    back = -chord * math.cos(OPENING) + depth * math.sin(OPENING)
    reach = RADIUS - CHORD * swell * 0.72 + radial
    return CENTER[0] + reach * math.cos(angle), back, CENTER[1] + reach * math.sin(angle)


def crescent(u, v):
    turn = u * math.tau
    thick = 0.0015 + WALLS / 2 * spine(v)[1] ** 0.6
    return trough(v, math.cos(turn), math.sin(turn) * thick)


def stone(u, v):
    angle, up = u * math.tau, math.pi * (v - 0.5)
    wobble = 1 + 0.05 * math.sin(2 * angle + 0.7) + 0.03 * math.cos(3 * angle)
    flat = max(math.cos(up), 0) ** 0.7
    z = 0.12 + 0.12 * math.copysign(abs(math.sin(up)) ** 0.85, math.sin(up))
    return 0.06 + 0.34 * wobble * flat * math.cos(angle), 0.26 * wobble * flat * math.sin(angle), z


def build():
    oak = textured("oak", "ash_veneer", scale=(0.6, 2.4, 1), rotation=(0, 0, math.pi / 2), tint="#c4a47c",
                   repaint=True, roughness=0.45, coat=0.15, bump=0.6)
    surface("crescent", crescent, 160, 700, oak, close_u=True)
    surface("stone", stone, 256, 128, textured("stone", "granular_concrete", scale=(1.6, 1.6, 1.6), tint="#2b2725",
                                              repaint=True, coords="Object", roughness=0.6), close_u=True)
    along = [0.025 + 0.95 * step / 160 for step in range(161)]
    line = [trough(v, -0.80, -0.007 - 0.009 * spine(v)[1]) for v in along]
    tube("led", line, 0.0055, glow("ribbon", 3800, 14), samples=900,
         radius_fn=lambda t: 0.25 + 0.75 * math.sin(math.pi * t) ** 0.5)
