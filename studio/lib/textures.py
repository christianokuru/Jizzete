"""Poly Haven (CC0) texture downloads, cached on disk."""
import json
import urllib.request
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / ".cache"
API = "https://api.polyhaven.com/files/"
MAPS = {"Diffuse": "color", "nor_gl": "normal", "Rough": "roughness"}


def download(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "blender-studio"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def fetch(slug: str, resolution: str = "2k") -> dict[str, Path]:
    """Return local paths for the colour, normal and roughness maps of a texture."""
    folder = CACHE / f"{slug}_{resolution}"
    paths = {name: folder / f"{name}.jpg" for name in MAPS.values()}
    if all(path.exists() for path in paths.values()):
        return paths
    folder.mkdir(parents=True, exist_ok=True)
    files = json.loads(download(API + slug))
    for source, name in MAPS.items():
        paths[name].write_bytes(download(files[source][resolution]["jpg"]["url"]))
    return paths
