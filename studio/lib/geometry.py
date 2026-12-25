"""Mesh builders for organic forms. Units are metres, Z is up."""
import math

import bpy
import numpy as np
from mathutils import Vector


def mesh_object(name, vertices, faces, uvs=None, material=None, smooth=True):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(map(float, v)) for v in vertices], [], faces)
    if uvs is not None:
        layer = mesh.uv_layers.new(name="UVMap")
        for loop in mesh.loops:
            layer.data[loop.index].uv = uvs[loop.vertex_index]
    mesh.validate()
    if smooth:
        mesh.shade_smooth()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if material:
        mesh.materials.append(material)
    return obj


def surface(name, fn, nu=200, nv=80, material=None, close_u=False, thickness=0.0, bevel=0.0):
    """Grid surface from fn(u, v) -> (x, y, z), u and v in 0..1. UVs are (u, v)."""
    points = [[fn(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
    return grid(name, points, material, close_u, thickness, bevel)


def grid(name, points, material=None, close_u=False, thickness=0.0, bevel=0.0):
    """Surface from ready-made rows of points, shape (nu + 1, nv + 1, 3). Fast for numpy-built forms."""
    # A closed seam keeps its duplicate column so the texture does not smear across it.
    nu, nv = len(points) - 1, len(points[0]) - 1
    uvs = [(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
    row = nv + 1
    faces = [(i * row + j, (i + 1) * row + j, (i + 1) * row + j + 1, i * row + j + 1)
             for i in range(nu) for j in range(nv)]
    obj = mesh_object(name, [point for line in points for point in line], faces, uvs, material)
    if close_u:
        modifier = obj.modifiers.new("seam", "WELD")
        modifier.merge_threshold = 1e-5
    if thickness:
        solid = obj.modifiers.new("solid", "SOLIDIFY")
        solid.thickness, solid.offset, solid.use_even_offset = thickness, 0, True
    if bevel:
        edge = obj.modifiers.new("bevel", "BEVEL")
        edge.width, edge.segments, edge.limit_method, edge.angle_limit = bevel, 3, "ANGLE", math.radians(50)
    return obj


def lathe(name, profile, segments=192, material=None, samples=160, spline=True):
    """Revolve [(radius, z), ...] around Z. spline=True rounds it through Catmull-Rom."""
    points = smooth_path([(r, 0, z) for r, z in profile], samples) if spline else [Vector((r, 0, z)) for r, z in profile]
    count = len(points) - 1

    def fn(u, v):
        point = points[round(v * count)]
        angle = u * math.tau
        radius = max(point.x, 0)
        return radius * math.cos(angle), radius * math.sin(angle), point.z

    return surface(name, fn, segments, count, material, close_u=True)


def smooth_path(points, samples=200, closed=False):
    """Catmull-Rom through control points, evenly sampled per segment."""
    control = [Vector(p) for p in points]
    size = len(control)
    segments = size if closed else size - 1

    def at(index):
        return control[index % size] if closed else control[min(max(index, 0), size - 1)]

    result = []
    for step in range(samples + 1):
        position = step / samples * segments
        i = min(int(position), segments - 1)
        t = position - i
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        result.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    return result


def tube(name, points, radius=0.004, material=None, samples=200, closed=False, radius_fn=None):
    """Round tube through control points. radius_fn(t) in 0..1 tapers it."""
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", radius, 8
    curve.use_fill_caps = True
    path = smooth_path(points, samples, closed)
    path = path[:-1] if closed else path
    spline = curve.splines.new("POLY")
    spline.points.add(len(path) - 1)
    spline.use_cyclic_u = closed
    for index, (point, target) in enumerate(zip(path, spline.points)):
        target.co = (*point, 1)
        target.radius = radius_fn(index / (len(path) - 1)) if radius_fn else 1
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    if material:
        curve.materials.append(material)
    return obj


def sphere(name, center, radius, material=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=radius, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.data.shade_smooth()
    if material:
        obj.data.materials.append(material)
    return obj


def smooth_union(a, b, k):
    """Blend two distance fields with radius k metres."""
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smooth_subtract(a, b, k):
    """Carve b out of a with a soft lip."""
    return -smooth_union(-a, b, k)


def sdf_mesh(name, field, bounds, resolution=0.003, material=None):
    """Mesh a signed distance field. field(x, y, z) takes numpy grids, bounds is (min, max)."""
    from skimage.measure import marching_cubes

    low, high = np.array(bounds[0], float), np.array(bounds[1], float)
    axes = [np.arange(low[i], high[i] + resolution, resolution) for i in range(3)]
    values = field(*np.meshgrid(*axes, indexing="ij"))
    vertices, faces, _, _ = marching_cubes(values, 0.0, spacing=(resolution,) * 3)
    return mesh_object(name, vertices + low, faces[:, ::-1].tolist(), None, material)
