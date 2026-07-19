from gui.video_preview import VideoPreview
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
    QStackedWidget,
)

IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
    ".tif",
    ".tiff",
    ".webp",
}

VIDEO_EXTENSIONS = {
    ".mp4",
    ".mov",
    ".avi",
    ".mkv",
    ".m4v",
}


class AssetPreview(QWidget):

    def __init__(self):

        super().__init__()

        self._pixmap = QPixmap()
        self._image_path = None

        layout = QVBoxLayout(self)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.setAlignment(Qt.AlignCenter)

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

        self.image.setStyleSheet("""
        QLabel{
            background:#1e1e1e;
            border:1px solid #3b3b3b;
            border-radius:8px;
        }
        """)

        self.video = VideoPreview()

        self.stack = QStackedWidget()

        self.stack.addWidget(self.image)
        self.stack.addWidget(self.video)

        layout.addWidget(self.stack)

        self.info = QLabel("")

        self.info.setAlignment(Qt.AlignCenter)

        self.info.setStyleSheet("""
        QLabel{
            color:#9a9a9a;
            padding-top:6px;
        }
        """)

        layout.addWidget(self.info)

    # -------------------------------------------------

    def clear(self):

        self._pixmap = QPixmap()

        self._image_path = None

        self.image.clear()

        self.image.setText(
            "No Preview"
        )

        self.info.clear()

        self.stack.setCurrentWidget(self.image)
        self.video.clear()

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

        self._image_path = image_path

        size_mb = image_path.stat().st_size / (1024 * 1024)

        self.info.setText(
            f"{image_path.name}    •    "
            f"{pixmap.width()} × {pixmap.height()}    •    "
            f"{size_mb:.2f} MB"
        )

        self._update_preview()

        # -------------------------------------------------

    def display_asset(
        self,
        path: Path,
    ):

        if not path.exists():
            self.clear()
            return

        suffix = path.suffix.lower()

        if suffix in IMAGE_EXTENSIONS:

            self.stack.setCurrentWidget(self.image)
            self.display_image(path)
            return

        if suffix in VIDEO_EXTENSIONS:

            self.stack.setCurrentWidget(self.video)

            if self.video.load_video(path):

                self.info.setText(
                    f"{path.name}\n\n"
                    f"{self.video.metadata_text()}"
                )

            return

        self.clear()
        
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