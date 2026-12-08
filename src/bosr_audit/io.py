"""Lossless image adapters; JSON fixtures require no external dependencies."""
import json
from pathlib import Path
from .contracts import Raster


def read_raster(path: str | Path, *, mask: bool = False) -> Raster:
    path = Path(path)
    if path.suffix.lower() == ".json":
        payload = json.loads(path.read_text(encoding="utf-8"))
        return Raster(payload["width"], payload["height"], payload["channels"],
                      tuple(payload["values"]))
    if path.suffix.lower() not in (".png", ".bmp", ".tif", ".tiff"):
        raise ValueError("Use lossless PNG/BMP/TIFF or the documented JSON raster")
    try:
        from PIL import Image
    except ImportError as error:
        raise RuntimeError("Install endobosr-audit[images] to read image files") from error
    with Image.open(path) as source:
        expected = "L" if mask else "RGB"
        if source.mode != expected:
            raise ValueError(f"Expected {expected} image, got {source.mode}; convert explicitly")
        return Raster(source.width, source.height, 1 if mask else 3,
                      tuple(source.tobytes()))
