from PySide6.QtCore import QObject, Signal, Slot

from services.ollama_service import OllamaService


class ModelInstallWorker(QObject):

    progress = Signal(str)
    finished = Signal(bool)
    error = Signal(str)

    def __init__(self, model_name):

        super().__init__()

        self.model_name = model_name

    @Slot()
    def run(self):

        try:

            success = OllamaService.install_model(
                self.model_name,
                callback=self.progress.emit,
            )

            self.finished.emit(success)

        except Exception as e:

            self.error.emit(str(e))