from PySide6.QtWidgets import (
    QDialog,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
)

from services.ollama_service import OllamaService

from PySide6.QtWidgets import (
    QMessageBox,
    QTextEdit,
)

from PySide6.QtCore import QThread
from PySide6.QtWidgets import QTextEdit, QMessageBox

from workers.model_install_worker import ModelInstallWorker


class ModelManagerDialog(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle("AI Model Manager")

        self.setMinimumWidth(650)

        self.layout = QVBoxLayout(self)

        title = QLabel("<h2>AI Models</h2>")

        self.layout.addWidget(title)

        self.cards_layout = QVBoxLayout()

        self.layout.addLayout(self.cards_layout)

        close = QPushButton("Close")

        close.clicked.connect(self.accept)

        self.layout.addWidget(close)

        self.refresh_cards()

    # --------------------------------------------------

    def create_model_card(self, model):

        frame = QFrame()

        frame.setFrameShape(QFrame.StyledPanel)

        layout = QHBoxLayout(frame)

        info = QVBoxLayout()

        name = QLabel(
            f"<b>{model['name']}</b>"
        )

        description = QLabel(
            model["description"]
        )

        info.addWidget(name)

        info.addWidget(description)

        layout.addLayout(info)

        layout.addStretch()

        if model["installed"]:

            button = QPushButton("Installed")

            button.setEnabled(False)

        else:

            button = QPushButton("Install")

            button.clicked.connect(
                lambda _, m=model["id"]:
                self.install_model(m)
            )

        layout.addWidget(button)

        return frame
    
    # --------------------------------------------------

    def refresh_cards(self):

        while self.cards_layout.count():

            item = self.cards_layout.takeAt(0)

            widget = item.widget()

            if widget is not None:

                widget.deleteLater()

        for model in OllamaService.supported_models():

            self.cards_layout.addWidget(
                self.create_model_card(model)
            )

    # --------------------------------------------------

    def install_model(self, model_name):

        self.log = QTextEdit()

        self.log.setWindowTitle("Installing AI Model")

        self.log.setReadOnly(True)

        self.log.resize(700, 400)

        self.log.show()

        self.thread = QThread()

        self.worker = ModelInstallWorker(model_name)

        self.worker.moveToThread(self.thread)

        self.thread.started.connect(
            self.worker.run
        )

        self.worker.progress.connect(
            self.append_log
        )

        self.worker.finished.connect(
            self.install_finished
        )

        self.worker.error.connect(
            self.install_error
        )

        self.worker.finished.connect(
            self.thread.quit
        )

        self.worker.finished.connect(
            self.worker.deleteLater
        )

        self.thread.finished.connect(
            self.thread.deleteLater
        )

        self.thread.start()

     # --------------------------------------------------

    def run_install(self, model_name):

        success = OllamaService.install_model(
            model_name,
            callback=self.append_log,
        )

        if success:

            self.append_log("")
            self.append_log("Installation completed.")

        else:

            self.append_log("")
            self.append_log("Installation failed.")

    def append_log(self, text):

        self.log.append(text)

    def install_finished(self, success):

        if success:

            self.append_log("")
            self.append_log("✅ Installation completed.")

            QMessageBox.information(
                self,
                "Finished",
                "Model installed successfully.",
            )

        else:

            QMessageBox.warning(
                self,
                "Installation Failed",
                "Ollama reported an error.",
            )

        self.refresh_cards()
        
    def install_error(self, message):

        QMessageBox.critical(
            self,
            "Installation Error",
            message,
        )