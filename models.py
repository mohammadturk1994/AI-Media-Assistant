from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True, kw_only=True)
class MediaAnalysis:

    media_type: str

    scene: str

    main_subject: str = ""

    subjects: list[str] = field(
        default_factory=list
    )

    # --------------------------
    # Location
    # --------------------------

    location: str = ""

    area: str = ""

    location_type: str = ""

    # --------------------------
    # Environment
    # --------------------------

    architecture: str = ""

    weather: str = ""

    lighting: str = ""

    time_of_day: str = ""

    season: str = ""

    colors: list[str] = field(
        default_factory=list
    )

    mood: str = ""

    # --------------------------
    # Camera / Photography
    # --------------------------

    camera_angle: str = ""

    shot_type: str = ""

    # --------------------------
    # Video-specific
    # --------------------------

    video_type: str = ""

    camera_type: str = ""

    camera_movement: str = ""

    movement_direction: str = ""

    start_scene: str = ""

    end_scene: str = ""

    reveal: str = ""

    # --------------------------
    # Detection
    # --------------------------

    indoor: bool = False

    people_visible: bool = False

    recognizable_people: bool = False

    logos_visible: bool = False

    text_visible: bool = False

    text_content: str = ""

    landmarks: list[str] = field(
        default_factory=list
    )

    commercial_possible: bool = True

    notes: str = ""


@dataclass(slots=True, kw_only=True)
class Metadata:

    filename: str = ""

    location: str = ""

    area: str = ""

    subject: str = ""

    view: str = ""

    time: str = ""

    season: str = ""

    movement: str = ""

    camera_type: str = ""

    title: str = ""

    description: str = ""

    keywords: list[str] = field(
        default_factory=list
    )

    editorial: bool = False

    editorial_reason: str = ""

    quality_score: int = 0

    quality_issues: list[str] = field(
        default_factory=list
    )

    modified: bool = False

    @property
    def has_keywords(self) -> bool:

        return bool(
            self.keywords
        )

    @property
    def is_editorial(self) -> bool:

        return self.editorial


@dataclass(slots=True, kw_only=True)
class ProcessingResult:

    original_path: Path

    final_path: Path

    analysis: MediaAnalysis | None = None

    metadata: Metadata | None = None

    elapsed_time: float = 0.0

    warnings: list[str] = field(
        default_factory=list
    )

    errors: list[str] = field(
        default_factory=list
    )

    @property
    def renamed(self) -> bool:

        return (
            self.original_path
            != self.final_path
        )

    @property
    def success(self) -> bool:

        return not self.errors

    @property
    def has_warnings(self) -> bool:

        return bool(
            self.warnings
        )