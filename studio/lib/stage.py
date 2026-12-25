"""The set: a tinted plaster cove, window daylight, dusk fill and an 85mm camera.

Everything scales with the lamp height so a 30cm table lamp and a 2m floor lamp frame alike.
"""
import math

import bpy
from mathutils import Vector

from .geometry import surface
from .materials import textured

DAY, DUSK = 1.0, 0.14


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new("world")
    scene.world.use_nodes = True
    return scene


def cove(wall: str, height: float):
    """Floor sweeping up into the wall, painted in the lamp's wall colour."""
    width, depth, radius = height * 9, height * 1.5, height * 0.35
    top = height * 5

    def fn(u, v):
        x = (u - 0.5) * width
        if v < 0.4:
            return x, -height * 5 + v / 0.4 * (height * 5 + depth - radius), 0
        if v < 0.6:
            angle = (v - 0.4) / 0.2 * math.pi / 2
            return x, depth - radius + radius * math.sin(angle), radius - radius * math.cos(angle)
        return x, depth, radius + (v - 0.6) / 0.4 * (top - radius)

    repeat = 0.55 / height
    paint = textured("cove", "clay_plaster", scale=(repeat,) * 3, tint=wall, repaint=True,
                     coords="Object", bump=0.3, roughness=0.86)
    return surface("cove", fn, 2, 160, paint)


def _area(name, location, target, size, power, color):
    data = bpy.data.lights.new(name, "AREA")
    data.size, data.color = size, color
    data["day_power"] = power
    light = bpy.data.objects.new(name, data)
    light.location = location
    light.rotation_euler = (Vector(target) - Vector(location)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(light)
    return light


def daylight(height: float):
    h, middle = height, (0, 0, height * 0.5)
    _area("window", (-2.6 * h, -1.6 * h, 2.4 * h), middle, 1.5 * h, 95 * h * h, (1.0, 0.93, 0.84))
    _area("bounce", (2.8 * h, -2.2 * h, 1.2 * h), middle, 2.6 * h, 16 * h * h, (0.86, 0.91, 1.0))
    _area("rim", (1.7 * h, 1.1 * h, 2.3 * h), middle, 0.7 * h, 20 * h * h, (1.0, 0.95, 0.9))


def switch(lit: bool, dusk: float = DUSK):
    """Turn the lamp on (room at dusk) or off (room in daylight)."""
    level = dusk if lit else DAY
    for light in bpy.data.lights:
        if "day_power" in light:
            light.energy = light["day_power"] * level
        elif "lamp_power" in light:
            light.energy = light["lamp_power"] if lit else 0
    for material in bpy.data.materials:
        if "glow_strength" in material:
            bsdf = material.node_tree.nodes["Principled BSDF"]
            bsdf.inputs["Emission Strength"].default_value = material["glow_strength"] if lit else 0
    background = bpy.context.scene.world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (0.75, 0.82, 1.0, 1)
    background.inputs["Strength"].default_value = 0.16 * level


def lamp_light(name, location, power, color=(1.0, 0.72, 0.42), size=0.02):
    """Helper point light for sources too small to sample well. Follows switch()."""
    data = bpy.data.lights.new(name, "POINT")
    data.shadow_soft_size, data.color = size, color
    data["lamp_power"] = power
    light = bpy.data.objects.new(name, data)
    light.location = location
    bpy.context.collection.objects.link(light)
    return light


def halo(height, power=1.0, color=(1.0, 0.68, 0.38)):
    """Warm pool on the wall behind the lamp, hidden from camera by the lamp itself."""
    light = lamp_light("halo", (0, height * 0.45, height * 0.62), power * 14 * height * height, color, height * 0.1)
    light.visible_camera = False
    return light


def camera(target, distance, azimuth=0.0, elevation=6.0, lens=85, fstop=None):
    """Orbit camera: azimuth 0 faces the lamp front (-Y), positive swings to its right."""
    data = bpy.data.cameras.new("camera")
    data.lens, data.sensor_fit, data.sensor_height = lens, "VERTICAL", 36
    side, up = math.radians(azimuth), math.radians(elevation)
    offset = Vector((math.sin(side) * math.cos(up), -math.cos(side) * math.cos(up), math.sin(up))) * distance
    obj = bpy.data.objects.new("camera", data)
    obj.location = Vector(target) + offset
    obj.rotation_euler = (-offset).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        data.dof.use_dof, data.dof.focus_distance, data.dof.aperture_fstop = True, distance, fstop
    bpy.context.collection.objects.link(obj)
    bpy.context.scene.camera = obj
    return obj


def frame(height: float, fill=0.62, center=None, lens=85, **orbit):
    """Place the camera so `height` metres fill that share of the image height."""
    distance = height / fill * lens / 36
    return camera(center or (0, 0, height * 0.5), distance, lens=lens, **orbit)
