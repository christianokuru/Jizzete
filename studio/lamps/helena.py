"""Helena: one black line drawn into the air, holding a sail of silk that twists as it climbs."""
import math

import numpy as np
from scipy.interpolate import CubicSpline

from lib.geometry import lathe, surface, tube
from lib.materials import glow, hex_rgba, plain, shade, textured

WALL = "#6d6660"
HEIGHT = 0.70
VIEWS = {"detail": {"fill": 1.9, "center": (0.0, 0, 0.45), "azimuth": -14, "elevation": 8, "fstop": 5.6}}

FOOT, TIP = 0.022, 0.695
TURNS, START = 1.12, math.radians(112)
half_width = CubicSpline([0, 0.16, 0.34, 0.56, 0.78, 0.92, 1], [0.014, 0.098, 0.146, 0.09, 0.1, 0.068, 0.0])
sway = CubicSpline([0, 0.3, 0.6, 0.85, 1], [0, 0.02, -0.03, 0.004, 0.1])


def sail(u, v, lift=0.0):
    """S-section between two edges on opposite sides of the axis. lift moves off the silk."""
    turn = START + TURNS * math.tau * u
    reach = half_width(u) * math.cos(math.pi * v)
    billow = 0.45 * half_width(u) * math.sin(math.tau * v) + lift
    x = reach * math.cos(turn) - billow * math.sin(turn) + sway(u)
    y = reach * math.sin(turn) + billow * math.cos(turn)
    return float(x), float(y), FOOT + (TIP - FOOT) * u


def silk():
    """Ivory silk with slubs running up the ribbon."""
    material = shade("silk", "#fff5da", translucency=0.52, roughness=0.42)
    nodes, links = material.node_tree.nodes, material.node_tree.links
    slub, grain, coords = (nodes.new(f"ShaderNode{kind}") for kind in ("TexNoise", "Mapping", "TexCoord"))
    grain.inputs["Scale"].default_value = (3.5, 90, 1)
    slub.inputs["Detail"].default_value, slub.inputs["Distortion"].default_value = 5, 0.6
    links.new(coords.outputs["UV"], grain.inputs["Vector"])
    links.new(grain.outputs["Vector"], slub.inputs["Vector"])
    tone = nodes.new("ShaderNodeValToRGB")
    tone.color_ramp.elements[0].position, tone.color_ramp.elements[1].position = 0.3, 0.68
    tone.color_ramp.elements[0].color = hex_rgba("#cfb27c")
    links.new(slub.outputs["Fac"], tone.inputs["Fac"])
    tint = next(node for node in nodes if node.type == "MIX")
    tint.inputs["Factor"].default_value = 0.75
    links.new(tone.outputs["Color"], tint.inputs["B"])
    bump = nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.25, 0.001
    links.new(slub.outputs["Fac"], bump.inputs["Height"])
    links.new(bump.outputs["Normal"], nodes["Principled BSDF"].inputs["Normal"])
    return material


def build():
    black = textured("ebony", "ash_veneer", scale=(3, 3, 3), tint="#1d1916", repaint=True, coords="Object",
                     bump=0.4, roughness=0.4, coat=0.2)
    lathe("base", [(0, 0), (0.092, 0), (0.0965, 0.0015), (0.099, 0.006), (0.099, 0.017), (0.0965, 0.0225),
                   (0.09, 0.0245), (0, 0.0245)], material=black, spline=False)
    surface("sail", sail, 700, 120, silk(), thickness=0.0009)
    steps = np.linspace(0, 1, 260)
    outline = [sail(u, 0) for u in steps] + [sail(u, 1) for u in steps[-2::-1]]
    tube("frame", outline, 0.0046, plain("lacquer", "#15110f", 0.32, coat=0.4), samples=1200)
    ribbon = glow("ribbon", 3600, 40)
    for side, edge, lift in (("left", 0.045, -0.0045), ("right", 0.955, 0.0045)):
        tube(f"led-{side}", [sail(u, edge, lift) for u in steps[8:-14]], 0.0016, ribbon, samples=600)
