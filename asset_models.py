from dataclasses import dataclass, field
from pathlib import Path
from typing import List


@dataclass
class AssetRecord:

    # Identity

    original_path: Path
    current_path: Path

    # File information

    filename: str = ""
    extension: str = ""

    file_size: int = 0

    width: int = 0
    height: int = 0

    # Hashes

    sha256: str = ""

    # Structured metadata

    location: str = ""
    subject: str = ""
    view: str = ""
    time: str = ""
    season: str = ""

    # Publishing metadata

    title: str = ""
    description: str = ""

    keywords: List[str] = field(default_factory=list)

    editorial: bool = False
    editorial_reason: str = ""

    quality_score: int = 0

    # Technical metadata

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

    # AI

    scene: str = ""
    notes: str = ""

    # Processing

    processing_time: float = 0.0