from __future__ import annotations

from pipeline.base import (
    PipelineStage,
    ProcessingContext,
)


class PipelineManager:
    """
    Executes pipeline stages sequentially.
    """

    def __init__(
        self,
        stages: list[PipelineStage],
    ):
        self.stages = stages

    def run(
        self,
        context: ProcessingContext,
    ) -> ProcessingContext:

        for stage in self.stages:

            context = stage.run(
                context
            )

            if context.failed:
                break

        return context