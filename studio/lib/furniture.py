"""Poly Haven (CC0) furniture, downloaded once and imported at real size."""
import json

import bpy

from .textures import API, CACHE, download


def fetch_model(slug: str, resolution: str = "1k"):
    folder = CACHE / f"model_{slug}_{resolution}"
    scene = folder / f"{slug}.gltf"
    if scene.exists():
        return scene
    entry = json.loads(download(API + slug))["gltf"][resolution]["gltf"]
    for name, item in entry["include"].items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(download(item["url"]))
    scene.write_bytes(download(entry["url"]))
    return scene


def place(slug, location, turn=0.0, scale=1.0):
    """Import a model and stand it at location, turned about Z in radians."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(fetch_model(slug)))
    added = [obj for obj in bpy.data.objects if obj not in before]
    holder = bpy.data.objects.new(slug, None)
    bpy.context.collection.objects.link(holder)
    for obj in added:
        if obj.parent is None:
            obj.parent = holder
    holder.location, holder.rotation_euler.z, holder.scale = location, turn, (scale,) * 3
    return holder
