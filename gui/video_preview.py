from pathlib import Path

import cv2

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


class VideoPreview(QWidget):

    def __init__(self):

        super().__init__()

        self._pixmap = QPixmap()

        self._frames = []
        self._frame_index = 0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_frame)

        self._video_path = None

        self.fps = 0.0
        self.duration = 0.0
        self.width = 0
        self.height = 0
        self.codec = ""
        self.extension = ""
        self.size_mb = 0.0

        layout = QVBoxLayout(self)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignCenter)

        self.preview = QLabel("No Preview")

        self.preview.setAlignment(Qt.AlignCenter)

        self.preview.setMinimumSize(500, 300)

        self.preview.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding,
        )

        self.preview.setStyleSheet("""
        QLabel{
            background:#1e1e1e;
            border:1px solid #3b3b3b;
            border-radius:8px;
        }
        """)

        layout.addWidget(self.preview)

    # -------------------------------------------------

    def clear(self):

        self._pixmap = QPixmap()

        self._frames.clear()
        self._frame_index = 0

        self.timer.stop()

        self._video_path = None

        self.preview.clear()

        self.preview.setText(
            "No Preview"
        )

        self.fps = 0.0
        self.duration = 0.0
        self.width = 0
        self.height = 0
        self.codec = ""
        self.extension = ""
        self.size_mb = 0.0

    # -------------------------------------------------

    def load_video(
        self,
        video_path: Path,
    ):

        self.clear()

        if not video_path.exists():
            return False

        self._video_path = video_path

        self.extension = video_path.suffix.upper().replace(".", "")

        self.size_mb = (
            video_path.stat().st_size
            / (1024 * 1024)
        )

        cap = cv2.VideoCapture(
            str(video_path)
        )

        if not cap.isOpened():
            return False
        

            self.fps = cap.get(
            cv2.CAP_PROP_FPS
        )

        if self.fps <= 0:
            self.fps = 30.0

        frame_count = cap.get(
            cv2.CAP_PROP_FRAME_COUNT
        )

        self.duration = (
            frame_count / self.fps
            if frame_count > 0
            else 0
        )

        self.width = int(
            cap.get(
                cv2.CAP_PROP_FRAME_WIDTH
            )
        )

        self.height = int(
            cap.get(
                cv2.CAP_PROP_FRAME_HEIGHT
            )
        )

        fourcc = int(
            cap.get(
                cv2.CAP_PROP_FOURCC
            )
        )

        self.codec = "".join(
            [
                chr((fourcc >> 8 * i) & 0xFF)
                for i in range(4)
            ]
        ).strip()

        if self.duration >= 2:

            target_frame = int(
                self.fps * 2
            )

        else:

            target_frame = int(
                frame_count / 2
            )

        cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            target_frame,
        )

        ok, frame = cap.read()

        cap.release()

        if not ok:
            return False

        frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB,
        )

        image = QImage(
            frame.data,
            frame.shape[1],
            frame.shape[0],
            frame.shape[1] * 3,
            QImage.Format_RGB888,
        )

        self._pixmap = QPixmap.fromImage(
            image
        )

        self._update_preview()

        return True

    # -------------------------------------------------

    def metadata_text(self):

        minutes = int(
            self.duration // 60
        )

        seconds = int(
            self.duration % 60
        )

        return (
            f"{self.extension} • "
            f"{self.width} × {self.height} • "
            f"{self.fps:.2f} FPS\n"
            f"{minutes:02}:{seconds:02} • "
            f"{self.size_mb:.2f} MB • "
            f"{self.codec}"
        )
    
        # -------------------------------------------------

    def _update_preview(self):

        if self._pixmap.isNull():
            return

        self.preview.setPixmap(

            self._pixmap.scaled(

                self.preview.size(),

                Qt.KeepAspectRatio,

                Qt.SmoothTransformation,

            )

        )

    # -------------------------------------------------

    def next_frame(self):

        if not self._frames:
            return

        self._frame_index += 1

        if self._frame_index >= len(self._frames):
            self._frame_index = 0

        self._pixmap = self._frames[self._frame_index]

        self._update_preview()

    # -------------------------------------------------


    def resizeEvent(
        self,
        event,
    ):

        super().resizeEvent(event)

        self._update_preview()