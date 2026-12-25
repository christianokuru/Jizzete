"""Shared materials. Colours are linear-ish sRGB hex strings."""
import bpy
import numpy as np

from .textures import fetch


def hex_rgba(value: str) -> tuple[float, float, float, float]:
    channels = [int(value.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels], 1.0)


def _new(name: str):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    return material, nodes, links, nodes["Principled BSDF"]


def _image(nodes, links, path, mapping, box: bool, data: bool):
    node = nodes.new("ShaderNodeTexImage")
    node.image = bpy.data.images.load(str(path), check_existing=True)
    if data:
        node.image.colorspace_settings.name = "Non-Color"
    if box:
        node.projection, node.projection_blend = "BOX", 0.25
    links.new(mapping.outputs["Vector"], node.inputs["Vector"])
    return node


def _brightness_gain(path) -> float:
    """Factor that brings a texture's average linear brightness to white."""
    image = bpy.data.images.load(str(path), check_existing=True)
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    rgb = pixels.reshape(-1, 4)[::97, :3]
    return float(1 / np.mean(rgb**2.2))


def textured(name, slug, scale=(1, 1, 1), rotation=(0, 0, 0), tint="#ffffff", tint_mix=0.0,
             coords="UV", bump=1.0, roughness=None, coat=0.0, repaint=False):
    """Poly Haven PBR material. coords='UV' follows the form, 'Object' box-projects in metres.

    repaint=True keeps only the texture's light and dark, so `tint` becomes the true colour.
    """
    maps = fetch(slug)
    material, nodes, links, bsdf = _new(name)
    source = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = scale
    mapping.inputs["Rotation"].default_value = rotation
    links.new(source.outputs[coords], mapping.inputs["Vector"])
    box = coords != "UV"

    color = _image(nodes, links, maps["color"], mapping, box, False)
    tone = nodes.new("ShaderNodeHueSaturation")
    tone.inputs["Saturation"].default_value = 0 if repaint else 1
    tone.inputs["Value"].default_value = _brightness_gain(maps["color"]) if repaint else 1
    links.new(color.outputs["Color"], tone.inputs["Color"])
    mix = nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1 if repaint else tint_mix
    links.new(tone.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = hex_rgba(tint)
    links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])

    normal = nodes.new("ShaderNodeNormalMap")
    normal.inputs["Strength"].default_value = bump
    links.new(_image(nodes, links, maps["normal"], mapping, box, True).outputs["Color"], normal.inputs["Color"])
    links.new(normal.outputs["Normal"], bsdf.inputs["Normal"])
    if roughness is None:
        links.new(_image(nodes, links, maps["roughness"], mapping, box, True).outputs["Color"], bsdf.inputs["Roughness"])
    else:
        bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Coat Roughness"].default_value = 0.25
    return material


def layered(material, pitch=0.0024, strength=0.25):
    """Add the fine horizontal lines a clay or resin printer leaves, `pitch` metres apart."""
    nodes, links = material.node_tree.nodes, material.node_tree.links
    bsdf = nodes["Principled BSDF"]
    coords, wave, bump = (nodes.new(f"ShaderNode{kind}") for kind in ("TexCoord", "TexWave", "Bump"))
    wave.bands_direction = "Z"
    # A wave texture runs 20 radians per unit of scale.
    wave.inputs["Scale"].default_value = 6.2832 / (20 * pitch)
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = strength, pitch * 0.3
    links.new(coords.outputs["Object"], wave.inputs["Vector"])
    links.new(wave.outputs["Fac"], bump.inputs["Height"])
    if bsdf.inputs["Normal"].links:
        links.new(bsdf.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return material


def plain(name, color, roughness=0.5, metallic=0.0, coat=0.0, sheen=0.0):
    material, _, _, bsdf = _new(name)
    bsdf.inputs["Base Color"].default_value = hex_rgba(color)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Coat Weight"].default_value = coat
    bsdf.inputs["Sheen Weight"].default_value = sheen
    return material


def brass(name="brass"):
    material = plain(name, "#b98a45", roughness=0.28, metallic=1.0)
    material.node_tree.nodes["Principled BSDF"].inputs["Anisotropic"].default_value = 0.6
    return material


def shade(name="shade", color="#f3e6d2", translucency=0.65, roughness=0.55, veins=0.0):
    """Light-passing skin (paper, alabaster, printed resin). Put a glow() object inside it."""
    material, nodes, links, bsdf = _new(name)
    bsdf.inputs["Roughness"].default_value = roughness
    translucent = nodes.new("ShaderNodeBsdfTranslucent")
    mix = nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = translucency
    ramp = nodes.new("ShaderNodeMix")
    ramp.data_type, ramp.blend_type = "RGBA", "MULTIPLY"
    ramp.inputs["A"].default_value = hex_rgba(color)
    ramp.inputs["Factor"].default_value = veins
    wave = nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 6
    wave.inputs["Distortion"].default_value = 9
    wave.inputs["Detail"].default_value = 4
    coords = nodes.new("ShaderNodeTexCoord")
    links.new(coords.outputs["Object"], wave.inputs["Vector"])
    links.new(wave.outputs["Color"], ramp.inputs["B"])
    for target in (bsdf.inputs["Base Color"], translucent.inputs["Color"]):
        links.new(ramp.outputs["Result"], target)
    links.new(bsdf.outputs[0], mix.inputs[1])
    links.new(translucent.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes["Material Output"].inputs["Surface"])
    return material


def glow(name="glow", kelvin=3300, strength=30.0):
    """Light source. stage.switch(lit) drives its strength, so always create bulbs with this."""
    material, nodes, links, bsdf = _new(name)
    blackbody = nodes.new("ShaderNodeBlackbody")
    blackbody.inputs[0].default_value = kelvin
    links.new(blackbody.outputs[0], bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = strength
    bsdf.inputs["Base Color"].default_value = hex_rgba("#f6efe2")
    material["glow_strength"] = strength
    return material
