"""Marisol: a jellyfish caught mid-pulse, pleated skin above, ruffled arms and glass threads below."""
import math
import random

from mathutils import Matrix, Vector

from lib.geometry import lathe, smooth_path, sphere, surface, tube
from lib.materials import brass, glow, plain, shade
from lib.stage import lamp_light

WALL = "#2f4247"
HEIGHT = 0.80
DUSK, HALO = 0.2, 0.0
HANG = 0.32
VIEWS = {
    "main": {"center": (0, 0, HANG + 0.40), "elevation": 2},
    "detail": {"fill": 1.9, "center": (0.0, 0, HANG + 0.60), "azimuth": 10, "elevation": -8, "fstop": 5.6},
}

CROWN = HANG + 0.765
PLEATS, LOBES = 64, 11
SECTION = smooth_path([(0.012, 0, 0), (0.095, 0, -0.013), (0.178, 0, -0.058), (0.226, 0, -0.122), (0.232, 0, -0.18),
                       (0.214, 0, -0.222), (0.216, 0, -0.25)], 200)
TILT = Matrix.Rotation(math.radians(9), 3, "Y") @ Matrix.Rotation(math.radians(-5), 3, "X")


def hung(x, y, z):
    """Bell space (crown at the origin) to the room, tipped as if swimming."""
    return TILT @ Vector((x, y, z)) + Vector((0, 0, CROWN))


def bell(u, v):
    angle = u * math.tau
    point = SECTION[round(v * 200)]
    fold = abs(math.sin(angle * PLEATS / 2)) ** 0.8 - 0.6
    hem = v**7
    wave = math.sin(angle * LOBES + 0.8 * math.sin(2 * angle))
    radius = point.x + 0.006 * fold * v**0.7 + 0.017 * wave * hem
    return hung(radius * math.cos(angle), radius * math.sin(angle), point.z + 0.012 * wave * hem)


def current(x, y, drop):
    """Where water would carry something hanging `drop` metres under the bell."""
    pull = drop / 0.5
    return Vector((x - 0.055 * pull**1.4 + 0.022 * math.sin(4.6 * pull + 0.6) * pull,
                   y + 0.012 * math.sin(3.8 * pull + 1.0) * pull, -drop))


def arm(index):
    """Ruffled ribbon hanging from the heart of the bell."""
    base, length = index * math.tau / 5 + 0.5, (0.60, 0.44, 0.52, 0.38, 0.48)[index]

    def fn(u, v):
        across = 2 * v - 1
        width = 0.052 * math.sin(math.pi * min(u * 1.1 + 0.12, 1) ** 0.8) ** 0.7 + 0.002
        ruffle = 0.02 * across**2 * math.sin(u * 58 + index * 2 + across * 1.2) * min(1, 6 * (1 - u))
        turn = base + 2.2 * u + index
        reach = 0.03 * (1 - 0.4 * u)
        x = reach * math.cos(base) + across * width * math.cos(turn) - ruffle * math.sin(turn)
        y = reach * math.sin(base) + across * width * math.sin(turn) + ruffle * math.cos(turn)
        point = current(x, y, 0.06 + length * u + 0.3 * ruffle)
        return hung(*point)

    return fn



def thread(rng, angle, reach, start, length):
    """One hand-pulled glass thread drifting with the current."""
    phase = rng.uniform(0, 0.5)
    points = []
    for step in range(9):
        drop = step / 8 * length
        spread = reach * (1 - 0.35 * step / 8) + 0.006 * math.sin(step * 0.9 + phase * 9)
        points.append(hung(*current(spread * math.cos(angle), spread * math.sin(angle), start + drop)))
    return points


def frosted(crown, hem):
    """Skin that lets most light through at the crown and holds it back towards the hem."""
    material = shade("frosted", "#fdf6e4", roughness=0.32)
    nodes, links = material.node_tree.nodes, material.node_tree.links
    coords, height, fade = (nodes.new(f"ShaderNode{kind}") for kind in ("TexCoord", "SeparateXYZ", "MapRange"))
    fade.interpolation_type = "SMOOTHSTEP"
    fade.inputs["From Min"].default_value, fade.inputs["From Max"].default_value = 0.1, 0.95
    fade.inputs["To Min"].default_value, fade.inputs["To Max"].default_value = crown, hem
    links.new(coords.outputs["UV"], height.inputs["Vector"])
    links.new(height.outputs["Y"], fade.inputs["Value"])
    mix = next(node for node in nodes if node.type == "MIX_SHADER")
    links.new(fade.outputs["Result"], mix.inputs[0])
    return material


def build():
    skin = shade("skin", "#fdf8ea", translucency=0.6, roughness=0.32)
    surface("bell", bell, 1536, 200, frosted(0.85, 0.16), close_u=True, thickness=0.0014)
    for index in range(5):
        surface(f"arm-{index}", arm(index), 420, 24, skin, thickness=0.0009)

    glass = plain("glass", "#f4f6f2", 0.06)
    glass.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.85
    bead = glow("bead", 3300, 3)
    rng = random.Random(4)
    for index in range(46):
        hem = index < 32
        angle = index * math.tau / 32 if hem else rng.uniform(0, math.tau)
        path = thread(rng, angle, 0.205 if hem else rng.uniform(0.04, 0.14), 0.235 if hem else 0.12,
                      rng.uniform(0.18, 0.46) if hem else rng.uniform(0.4, 0.6))
        tube(f"thread-{index}", path, 0.0011, glass, samples=90)
        sphere(f"bead-{index}", path[-1], 0.0032, bead)

    metal = brass()
    lathe("cap", [(0, 0.03), (0.007, 0.03), (0.009, 0.027), (0.011, 0.008), (0.03, 0.003), (0.031, 0), (0, 0)],
          material=metal, spline=False).location = (0, 0, CROWN)
    tube("cord", [(0, 0, CROWN + 0.02), (0, 0, CROWN + 1.5)], 0.0022, plain("cord", "#1a1715", 0.8))
    sphere("bulb", hung(0, 0, -0.056), 0.024, glow("bulb", 3300, 150))
    lamp_light("wall-pool", (0, HEIGHT * 0.62, HANG + 0.55), 26, (1.0, 0.68, 0.38), 0.08).visible_camera = False
