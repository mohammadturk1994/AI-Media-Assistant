from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass
class AppSettings:

    # ---------- AI ----------

    vision_model: str = "gemma3"

    temperature: float = 0.2

    # ---------- Metadata ----------

    max_keywords: int = 49

    auto_editorial_detection: bool = True

    # ---------- Files ----------

    rename_files: bool = True

    embed_metadata: bool = True

    filename_separator: str = "_"

    filename_order: tuple[str, ...] = (
        "location",
        "subject",
        "view",
        "time",
    )

    # ---------- Output ----------

    output_directory: Path | None = None

    # ---------- Logging ----------

    debug_logging: bool = True

    # ---------- Future ----------

    database_enabled: bool = False

    thumbnails_enabled: bool = False


settings = AppSettings()