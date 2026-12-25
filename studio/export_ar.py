"""True-scale models for phone AR: python export_ar.py <slug>...  writes public/ar/<slug>.glb and .usdz

Phones cannot run the Cycles materials, so each one is reduced to its average colour, roughness and glow.
"""
import importlib
import sys
from pathlib import Path

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from lib import stage  # noqa: E402

TARGET = ROOT.parent / "public" / "ar"
MAX_TRIANGLES = 45_000
LIT = (1.0, 0.78, 0.5)


def average(image):
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    return np.mean(pixels.reshape(-1, 4)[::97, :3] ** 2.2, axis=0)


def base_color(material):
    """Average linear colour behind the Base Color socket, following textured() and shade()."""
    nodes = material.node_tree.nodes
    socket = nodes["Principled BSDF"].inputs["Base Color"]
    if not socket.links:
        return np.array(socket.default_value[:3])
    mix = socket.links[0].from_node
    if not mix.inputs["A"].links:
        return np.array(mix.inputs["A"].default_value[:3])
    tone = mix.inputs["A"].links[0].from_node
    color = average(tone.inputs["Color"].links[0].from_node.image)
    if tone.inputs["Saturation"].default_value == 0:
        color = np.ones(3)
    factor = mix.inputs["Factor"].default_value
    return color * (1 - factor + factor * np.array(mix.inputs["B"].default_value[:3]))


def flat(material):
    source = material.node_tree.nodes["Principled BSDF"].inputs
    is_bulb = "glow_strength" in material
    is_shade = any(node.type == "BSDF_TRANSLUCENT" for node in material.node_tree.nodes)
    result = bpy.data.materials.new(f"ar-{material.name}")
    result.use_nodes = True
    bsdf = result.node_tree.nodes["Principled BSDF"].inputs
    bsdf["Base Color"].default_value = (*np.clip(base_color(material), 0, 1), 1)
    bsdf["Metallic"].default_value = source["Metallic"].default_value
    bsdf["Roughness"].default_value = 0.6 if source["Roughness"].links else source["Roughness"].default_value
    bsdf["Emission Color"].default_value = (*LIT, 1)
    bsdf["Emission Strength"].default_value = 1.0 if is_bulb else 0.55 if is_shade else 0.0
    return result


def bake_objects():
    """Turn curves and modifiers into plain meshes and share out the triangle budget."""
    graph = bpy.context.evaluated_depsgraph_get()
    sources = [o for o in bpy.context.scene.objects if o.type in {"MESH", "CURVE"} and not o.hide_render]
    meshes = [bpy.data.meshes.new_from_object(o.evaluated_get(graph), depsgraph=graph) for o in sources]
    total = sum(len(mesh.loops) - 2 * len(mesh.polygons) for mesh in meshes)
    materials = {}
    baked = []
    for source, mesh in zip(sources, meshes):
        obj = bpy.data.objects.new(f"ar-{source.name}", mesh)
        obj.matrix_world = source.matrix_world.copy()
        bpy.context.collection.objects.link(obj)
        for slot, material in enumerate(mesh.materials):
            if material:
                if material.name not in materials:
                    materials[material.name] = flat(material)
                mesh.materials[slot] = materials[material.name]
        if total > MAX_TRIANGLES:
            obj.modifiers.new("budget", "DECIMATE").ratio = MAX_TRIANGLES / total
        baked.append(obj)
    for source in sources:
        bpy.data.objects.remove(source)
    return baked


def export(slug):
    stage.reset()
    lamp = importlib.import_module(f"lamps.{slug}")
    if slug == "ondine":
        lamp.RIB_DEPTH = 0  # Its 1 mm ribs crumple when the mesh is reduced for a phone.
    lamp.build()
    bpy.ops.object.select_all(action="DESELECT")
    for obj in bake_objects():
        obj.select_set(True)
    TARGET.mkdir(parents=True, exist_ok=True)
    glb, usdz = TARGET / f"{slug}.glb", TARGET / f"{slug}.usdz"
    bpy.ops.export_scene.gltf(filepath=str(glb), use_selection=True, export_apply=True, export_texcoords=False)
    bpy.ops.wm.usd_export(filepath=str(usdz), selected_objects_only=True, export_uvmaps=False,
                          convert_orientation=True, export_global_up_selection="Y", export_global_forward_selection="NEGATIVE_Z")
    print(slug, *(f"{path.suffix} {path.stat().st_size // 1024}KB" for path in (glb, usdz)))


for name in sys.argv[1:]:
    export(name)
