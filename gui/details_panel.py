from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from media import generate_filename
from models import Metadata, ProcessingResult


class DetailsPanel(QWidget):

    metadata_changed = Signal(object)

    def __init__(self):

        super().__init__()

        self.current_result = None
        self.current_suffix = ""

        root = QVBoxLayout(self)

        self.preview = QLabel("No Image")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumHeight(350)
        self.preview.setStyleSheet("""
        QLabel{
            border:1px solid #555;
            background:#202020;
        }
        """)

        root.addWidget(self.preview)

        group = QGroupBox("Metadata")

        form = QFormLayout(group)

        self.filename = QLabel("-")
        self.filename.setStyleSheet("font-weight:bold;")

        self.title = QLineEdit()

        self.description = QTextEdit()
        self.description.setMaximumHeight(120)

        self.keywords = QPlainTextEdit()
        self.keywords.setMaximumHeight(90)
        self.keywords.setPlaceholderText(
            "Comma separated keywords..."
        )

        self.location = QLineEdit()
        self.subject = QLineEdit()
        self.view = QLineEdit()
        self.time = QLineEdit()
        self.season = QLineEdit()

        self.quality = QLabel("-")
        self.editorial = QLabel("-")
        self.processing_time = QLabel("-")

        form.addRow("Filename", self.filename)
        form.addRow("Title", self.title)
        form.addRow("Description", self.description)
        form.addRow("Keywords", self.keywords)
        form.addRow("Location", self.location)
        form.addRow("Subject", self.subject)
        form.addRow("View", self.view)
        form.addRow("Time", self.time)
        form.addRow("Season", self.season)
        form.addRow("Quality", self.quality)
        form.addRow("Editorial", self.editorial)
        form.addRow("Processing", self.processing_time)

        root.addWidget(group)

        buttons = QHBoxLayout()

        self.reset_button = QPushButton("Reset AI")
        self.apply_button = QPushButton("Apply Changes")

        self.reset_button.setEnabled(False)
        self.apply_button.setEnabled(False)

        buttons.addWidget(self.reset_button)
        buttons.addStretch()
        buttons.addWidget(self.apply_button)

        root.addLayout(buttons)

        for widget in (
            self.location,
            self.subject,
            self.view,
            self.time,
            self.season,
        ):
            widget.textChanged.connect(
                self.update_filename_preview
            )

        self.apply_button.clicked.connect(
            self.apply_changes
        )

    def clear(self):

        self.current_result = None
        self.current_suffix = ""

        self.preview.setPixmap(QPixmap())
        self.preview.setText("No Image")

        self.filename.setText("-")

        self.title.clear()
        self.description.clear()
        self.keywords.clear()

        self.location.clear()
        self.subject.clear()
        self.view.clear()
        self.time.clear()
        self.season.clear()

        self.quality.setText("-")
        self.editorial.setText("-")
        self.processing_time.setText("-")

        self.reset_button.setEnabled(False)
        self.apply_button.setEnabled(False)

    def _preview_metadata(self) -> Metadata:

        return Metadata(
            location=self.location.text(),
            subject=self.subject.text(),
            view=self.view.text(),
            time=self.time.text(),
            season=self.season.text(),
        )

    def update_filename_preview(self):

        if self.current_result is None:
            return

        metadata = self._preview_metadata()

        filename = generate_filename(metadata)

        self.filename.setText(
            filename + self.current_suffix
        )

    def apply_changes(self):

        if self.current_result is None:
            return

        metadata = self.current_result.metadata

        metadata.title = self.title.text().strip()

        metadata.description = (
            self.description.toPlainText().strip()
        )

        metadata.location = self.location.text().strip()
        metadata.subject = self.subject.text().strip()
        metadata.view = self.view.text().strip()
        metadata.time = self.time.text().strip()
        metadata.season = self.season.text().strip()

        metadata.keywords = [
            keyword.strip()
            for keyword in self.keywords
            .toPlainText()
            .split(",")
            if keyword.strip()
        ]

        metadata.filename = generate_filename(
            metadata
        )

        metadata.modified = True

        self.filename.setText(
            metadata.filename + self.current_suffix
        )

        self.metadata_changed.emit(
            self.current_result
        )

    def display_result(
        self,
        result: ProcessingResult,
    ):

        self.clear()

        self.current_result = result

        image = Path(result.final_path)

        self.current_suffix = image.suffix.lower()

        if image.exists():

            pixmap = QPixmap(str(image))

            if not pixmap.isNull():

                self.preview.setPixmap(
                    pixmap.scaled(
                        500,
                        500,
                        Qt.KeepAspectRatio,
                        Qt.SmoothTransformation,
                    )
                )

        metadata = result.metadata

        self.title.setText(metadata.title)

        self.description.setPlainText(
            metadata.description
        )

        self.keywords.setPlainText(
            ", ".join(metadata.keywords)
        )

        self.location.setText(metadata.location)
        self.subject.setText(metadata.subject)
        self.view.setText(metadata.view)
        self.time.setText(metadata.time)
        self.season.setText(metadata.season)

        self.update_filename_preview()

        self.quality.setText(
            f"{metadata.quality_score}/100"
        )

        self.editorial.setText(
            "Editorial"
            if metadata.editorial
            else "Commercial"
        )

        self.processing_time.setText(
            f"{result.elapsed_time:.2f} sec"
        )

        self.reset_button.setEnabled(True)
        self.apply_button.setEnabled(True)