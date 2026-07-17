from media import rename_file

from pipeline.base import (
    PipelineStage,
    ProcessingContext,
)


class RenameStage(PipelineStage):

    name = "Rename"

    def run(
        self,
        context: ProcessingContext,
    ) -> ProcessingContext:

        if context.mode not in (
            "rename",
            "rename_embed",
        ):
            return context

        if context.metadata is None:
            context.errors.append(
                "Metadata is missing."
            )
            return context

        try:

            context.current_path = rename_file(
                context.current_path,
                context.metadata,
            )

        except Exception as exc:

            context.errors.append(
                str(exc)
            )

        return context