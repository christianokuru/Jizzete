"""Cycles settings and web/AR exports."""
from pathlib import Path

import bpy
from PIL import Image, ImageChops, ImageFilter


def render(path: Path, size=(1080, 1350), samples=128, exposure=0.0):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    cycles = scene.cycles
    cycles.samples, cycles.use_adaptive_sampling, cycles.adaptive_threshold = samples, True, 0.025
    cycles.use_denoising, cycles.denoiser = True, "OPENIMAGEDENOISE"
    cycles.max_bounces, cycles.transmission_bounces, cycles.sample_clamp_indirect = 10, 8, 8
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    scene.view_settings.exposure = exposure
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.render.render(write_still=True)
    _bloom(path)


def _bloom(path: Path, strength=0.38):
    """Soft lens glow around blown highlights, screened over the render."""
    image = Image.open(path).convert("RGB")
    highlights = image.point(lambda value: max(0, value - 205) * 5)
    glow = highlights.filter(ImageFilter.GaussianBlur(image.width * 0.028))
    ImageChops.screen(image, glow.point(lambda value: round(value * strength))).save(path)
