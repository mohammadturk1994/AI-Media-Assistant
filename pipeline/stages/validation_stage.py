from quality import validate_metadata

from pipeline.base import (
    PipelineStage,
    ProcessingContext,
)


class ValidationStage(PipelineStage):

    name = "Validation"

    def run(
        self,
        context: ProcessingContext,
    ) -> ProcessingContext:

        if context.analysis is None:
            context.errors.append(
                "Analysis is missing."
            )
            return context

        if context.metadata is None:
            context.errors.append(
                "Metadata is missing."
            )
            return context

        try:

            context.metadata = validate_metadata(
                context.metadata,
                context.analysis,
            )

        except Exception as exc:

            context.errors.append(
                str(exc)
            )

        return context