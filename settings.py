from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path


SETTINGS_FILE = Path("settings.json")


@dataclass
class AppSettings:
    # ---------- AI ----------

    vision_model: str = "gemma3:12b"
    temperature: float = 0.0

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

    output_directory: str | None = None

    # ---------- Logging ----------

    debug_logging: bool = True

    # ---------- Future ----------

    database_enabled: bool = False
    thumbnails_enabled: bool = False

    # --------------------------------------------------

    def load(self) -> None:
        if not SETTINGS_FILE.exists():
            self.save()
            return

        try:
            with SETTINGS_FILE.open(
                "r",
                encoding="utf-8",
            ) as f:
                data = json.load(f)

        except (OSError, json.JSONDecodeError):
            self.save()
            return

        for key, value in data.items():
            if hasattr(self, key):
                setattr(self, key, value)

        if isinstance(self.filename_order, list):
            self.filename_order = tuple(self.filename_order)

    # --------------------------------------------------

    def save(self) -> None:
        data = asdict(self)
        data["filename_order"] = list(self.filename_order)

        temp_file = SETTINGS_FILE.with_suffix(".tmp")

        with temp_file.open(
            "w",
            encoding="utf-8",
        ) as f:
            json.dump(
                data,
                f,
                indent=4,
                ensure_ascii=False,
            )

        temp_file.replace(SETTINGS_FILE)

    # --------------------------------------------------

    def reset(self) -> None:
        defaults = AppSettings()

        for field in defaults.__dataclass_fields__:
            setattr(
                self,
                field,
                getattr(defaults, field),
            )

        self.save()


settings = AppSettings()
settings.load()