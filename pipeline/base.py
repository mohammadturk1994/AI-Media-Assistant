from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from models import (
    MediaAnalysis,
    Metadata,
)


@dataclass(slots=True)
class ProcessingContext:
    """
    Shared state flowing through every pipeline stage.
    """

    # --------------------------
    # Input
    # --------------------------

    original_path: Path

    # Current working file.
    # May change after rename.
    current_path: Path

    # --------------------------
    # AI results
    # --------------------------

    analysis: MediaAnalysis | None = None

    metadata: Metadata | None = None

    # AssetService object
    asset_info: Any = None

    # --------------------------
    # Runtime
    # --------------------------

    warnings: list[str] = field(default_factory=list)

    errors: list[str] = field(default_factory=list)

    elapsed_time: float = 0.0

    # analyze
    # rename
    # rename_embed
    mode: str = "analyze"

    # User selected area/location
    area: str = ""

    # --------------------------
    # Convenience
    # --------------------------

    @property
    def success(self) -> bool:
        return not self.errors

    @property
    def failed(self) -> bool:
        return bool(self.errors)

    @property
    def renamed(self) -> bool:
        return self.original_path != self.current_path


class PipelineStage:
    """
    Base class for every pipeline stage.
    """

    name = "Pipeline Stage"

    def run(
        self,
        context: ProcessingContext,
    ) -> ProcessingContext:
        """
        Process the supplied context.

        Stages should modify the existing context
        instead of creating a new one.
        """

        return context