from metadata_io import write_metadata

from pipeline.base import (
    PipelineStage,
    ProcessingContext,
)


class MetadataWriteStage(PipelineStage):

    name = "Metadata Writer"

    def run(
        self,
        context: ProcessingContext,
    ) -> ProcessingContext:

        if context.mode != "rename_embed":
            return context

        if context.metadata is None:
            context.errors.append(
                "Metadata is missing."
            )
            context.failed = True
            return context

        try:

            write_metadata(
                context.current_path,
                context.metadata,
            )

        except Exception as exc:

            context.errors.append(
                str(exc)
            )

        return context