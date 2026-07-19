from pathlib import Path
from time import perf_counter

from PySide6.QtCore import QObject, Signal

from logger import logger
from models import ProcessingResult

from pipeline.base import ProcessingContext
from pipeline.manager import PipelineManager

from pipeline.stages.analysis_stage import AnalysisStage
from pipeline.stages.metadata_stage import MetadataStage
from pipeline.stages.validation_stage import ValidationStage
from pipeline.stages.rename_stage import RenameStage
from pipeline.stages.metadata_write_stage import MetadataWriteStage


class ProcessingWorker(QObject):

    started = Signal(int)
    progress = Signal(int)
    current_file = Signal(object)

    result_ready = Signal(object)

    finished = Signal()
    error = Signal(str)

    def __init__(
        self,
        files: list[Path],
        mode: str = "analyze",
        area: str = "",
    ):

        super().__init__()

        self.files = files
        self.mode = mode
        self.area = area

        self.pipeline = PipelineManager(
            [
                AnalysisStage(),
                MetadataStage(),
                ValidationStage(),
                RenameStage(),
                MetadataWriteStage(),
            ]
        )

    def run(self):

        try:

            logger.info(
                f"Starting batch ({len(self.files)} files)"
            )

            self.started.emit(
                len(self.files)
            )

            for index, image in enumerate(
                self.files,
                start=1,
            ):

                start = perf_counter()

                original_path = Path(image)

                logger.info(
                    f"Processing: {original_path.name}"
                )

                self.current_file.emit(
                    (
                        index,
                        len(self.files),
                        original_path,
                    )
                )

                context = ProcessingContext(

                    original_path=original_path,

                    current_path=original_path,

                    mode=self.mode,

                    area=self.area,

                )

                context = self.pipeline.run(
                    context
                )

                context.elapsed_time = (
                    perf_counter() - start
                )

                if context.metadata is not None:
                    context.metadata.modified = True

                result = ProcessingResult(

                    original_path=context.original_path,

                    final_path=context.current_path,

                    analysis=context.analysis,

                    metadata=context.metadata,

                    elapsed_time=context.elapsed_time,

                    warnings=context.warnings,

                    errors=context.errors,

                )

                if context.success:

                    logger.info(
                        f"Finished: {context.current_path.name}"
                    )

                else:

                    for err in context.errors:

                        logger.error(err)

                self.result_ready.emit(
                    result
                )

                self.progress.emit(
                    index
                )

            logger.info(
                "Batch completed"
            )

        except Exception:

            logger.exception(
                "Processing worker crashed"
            )

            self.error.emit(
                "Processing worker crashed. See log for details."
            )

        finally:

            self.finished.emit()