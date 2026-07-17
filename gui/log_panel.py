from PySide6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)


class LogPanel(QWidget):

    def __init__(self):

        super().__init__()

        layout = QVBoxLayout(self)

        toolbar = QHBoxLayout()

        toolbar.addStretch()

        self.clear_button = QPushButton("Clear")

        toolbar.addWidget(self.clear_button)

        layout.addLayout(toolbar)

        self.log = QPlainTextEdit()

        self.log.setReadOnly(True)

        layout.addWidget(self.log)

        self.clear_button.clicked.connect(
            self.log.clear
        )

    def write(
        self,
        text: str,
    ):

        self.log.appendPlainText(text)

    def clear(self):

        self.log.clear()