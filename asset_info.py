from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from PIL import Image, ExifTags

from equipment import (
    normalize_camera_make,
    normalize_camera_model,
    normalize_lens,
)


@dataclass
class AssetInfo:

    path: Path

    filename: str

    extension: str

    file_size: int

    width: int

    height: int

    orientation: str

    aspect_ratio: str

    sha256: str

    camera_make: str = ""

    camera_model: str = ""

    lens: str = ""

    focal_length: str = ""

    aperture: str = ""

    shutter_speed: str = ""

    iso: str = ""

    capture_date: str = ""

    gps_latitude: str = ""

    gps_longitude: str = ""

    color_space: str = ""


def _calculate_sha256(path: Path) -> str:

    hasher = sha256()

    with path.open("rb") as f:

        while True:

            chunk = f.read(1024 * 1024)

            if not chunk:
                break

            hasher.update(chunk)

    return hasher.hexdigest()


def _aspect_ratio(width: int, height: int) -> str:

    if width == 0 or height == 0:
        return ""

    from math import gcd

    d = gcd(width, height)

    return f"{width // d}:{height // d}"


def _orientation(width: int, height: int) -> str:

    if width > height:
        return "Landscape"

    if height > width:
        return "Portrait"

    return "Square"


def _read_exif(image: Image.Image) -> dict:

    try:

        raw = image.getexif()

        if not raw:
            return {}

        return {
            ExifTags.TAGS.get(tag, tag): value
            for tag, value in raw.items()
        }

    except Exception:
        return {}


def read_asset_info(path: str | Path) -> AssetInfo:

    path = Path(path)

    with Image.open(path) as image:

        width = image.width
        height = image.height

        exif = _read_exif(image)

    camera_make = normalize_camera_make(
        str(exif.get("Make", ""))
    )

    camera_model = normalize_camera_model(
        str(exif.get("Model", ""))
    )

    lens = normalize_lens(
        str(exif.get("LensModel", ""))
    )

    return AssetInfo(

        path=path,

        filename=path.stem,

        extension=path.suffix.lower(),

        file_size=path.stat().st_size,

        width=width,

        height=height,

        orientation=_orientation(width, height),

        aspect_ratio=_aspect_ratio(width, height),

        sha256=_calculate_sha256(path),

        camera_make=camera_make,

        camera_model=camera_model,

        lens=lens,

        focal_length=str(exif.get("FocalLength", "")),

        aperture=str(exif.get("FNumber", "")),

        shutter_speed=str(exif.get("ExposureTime", "")),

        iso=str(exif.get("ISOSpeedRatings", "")),

        capture_date=str(exif.get("DateTimeOriginal", "")),
    )