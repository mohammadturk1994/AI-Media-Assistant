from metadata import generate_metadata

from pipeline.base import (
    PipelineStage,
    ProcessingContext,
)


class MetadataStage(PipelineStage):

    name = "Metadata"

    def run(
        self,
        context: ProcessingContext,
    ) -> ProcessingContext:

        if context.analysis is None:
            context.errors.append(
                "Analysis is missing."
            )
            return context

        try:

            context.metadata = generate_metadata(
                context.analysis
            )

        except Exception as exc:

            context.errors.append(
                str(exc)
            )

        return context