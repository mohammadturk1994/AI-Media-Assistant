from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class AssetPreview(QWidget):

    def __init__(self):

        super().__init__()

        self._pixmap = QPixmap()

        layout = QVBoxLayout(self)

        self.image = QLabel("No Preview")

        self.image.setAlignment(
            Qt.AlignCenter
        )

        self.image.setMinimumSize(
            500,
            500,
        )

        self.image.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding,
        )

        self.image.setStyleSheet(
            """
            QLabel{
                background:#202020;
                border:1px solid #555;
            }
            """
        )

        layout.addWidget(self.image)

    # -------------------------------------------------

    def clear(self):

        self._pixmap = QPixmap()

        self.image.clear()

        self.image.setText(
            "No Preview"
        )

    # -------------------------------------------------

    def display_image(
        self,
        image_path: Path,
    ):

        self.clear()

        if not image_path.exists():
            return

        pixmap = QPixmap(
            str(image_path)
        )

        if pixmap.isNull():
            return

        self._pixmap = pixmap

        self._update_preview()

    # -------------------------------------------------

    def _update_preview(self):

        if self._pixmap.isNull():
            return

        self.image.setPixmap(

            self._pixmap.scaled(

                self.image.size(),

                Qt.KeepAspectRatio,

                Qt.SmoothTransformation,

            )

        )

    # -------------------------------------------------

    def resizeEvent(
        self,
        event,
    ):

        super().resizeEvent(event)

        self._update_preview()