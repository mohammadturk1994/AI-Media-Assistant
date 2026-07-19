from __future__ import annotations

from pathlib import Path

import cv2

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QLabel, QSizePolicy, QVBoxLayout, QWidget


class VideoPreview(QWidget):
    PREVIEW_SECONDS = 2.0
    MAX_PREVIEW_FPS = 20

    def __init__(self):
        super().__init__()

        self._thumbnail = QPixmap()
        self._pixmap = QPixmap()
        self._frames: list[QPixmap] = []
        self._frame_index = 0
        self._playing = False
        self._video_path: Path | None = None

        self.fps = 0.0
        self.duration = 0.0
        self.width = 0
        self.height = 0
        self.codec = ""
        self.extension = ""
        self.size_mb = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.next_frame)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.setAlignment(Qt.AlignCenter)

        self.preview = QLabel("No Preview")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setMinimumSize(500, 300)
        self.preview.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.preview.setStyleSheet(
            """
            QLabel{
                background:#1e1e1e;
                border:1px solid #3b3b3b;
                border-radius:8px;
            }
            """
        )

        layout.addWidget(self.preview)

    # -------------------------------------------------

    def clear(self):
        self.timer.stop()
        self._playing = False
        self._thumbnail = QPixmap()
        self._pixmap = QPixmap()
        self._frames.clear()
        self._frame_index = 0
        self._video_path = None

        self.preview.clear()
        self.preview.setText("No Preview")

        self.fps = 0.0
        self.duration = 0.0
        self.width = 0
        self.height = 0
        self.codec = ""
        self.extension = ""
        self.size_mb = 0.0

    # -------------------------------------------------

    def load_video(self, video_path: Path):
        self.clear()

        if not video_path.exists():
            return False

        self._video_path = video_path
        self.extension = video_path.suffix.upper().replace(".", "")
        self.size_mb = video_path.stat().st_size / (1024 * 1024)

        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            return False

        self.fps = cap.get(cv2.CAP_PROP_FPS)
        if self.fps <= 0:
            self.fps = 30.0

        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        self.duration = frame_count / self.fps if frame_count > 0 else 0.0

        self.width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        fourcc = int(cap.get(cv2.CAP_PROP_FOURCC))
        self.codec = "".join(
            chr((fourcc >> (8 * i)) & 0xFF) for i in range(4)
        ).strip()

        if self.duration >= self.PREVIEW_SECONDS:
            start_frame = int(self.fps * 2)
        else:
            start_frame = max(0, frame_count // 2)

        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)

        step = max(1, int(round(self.fps / self.MAX_PREVIEW_FPS)))
        max_frames = int(self.PREVIEW_SECONDS * self.MAX_PREVIEW_FPS)

        frame_counter = 0
        while frame_counter < max_frames:
            ok, frame = cap.read()
            if not ok:
                break

            if frame_counter % step == 0:
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = QImage(
                    rgb.data,
                    rgb.shape[1],
                    rgb.shape[0],
                    rgb.shape[1] * 3,
                    QImage.Format_RGB888,
                )
                pixmap = QPixmap.fromImage(image)
                self._frames.append(pixmap)

            frame_counter += 1

        cap = cv2.VideoCapture(...)

        try:
            ...
        finally:
            cap.release()
            
        if not self._frames:
            return False

        self._thumbnail = self._frames[0]
        self._pixmap = self._thumbnail
        self._update_preview()
        return True

    # -------------------------------------------------

    def metadata_text(self):
        minutes = int(self.duration // 60)
        seconds = int(self.duration % 60)

        return (
            f"{self.extension} • "
            f"{self.width} × {self.height} • "
            f"{self.fps:.2f} FPS\n"
            f"{minutes:02}:{seconds:02} • "
            f"{self.size_mb:.2f} MB • "
            f"{self.codec}"
        )

    # -------------------------------------------------

    def start_preview(self):
        

        if self._playing:
            return

        if len(self._frames) <= 1:
            return

        self._playing = True
        self._frame_index = 0

        interval = max(
            30,
            int(1000 / min(self.MAX_PREVIEW_FPS, self.fps)),
        )

        self.timer.start(interval)

    # -------------------------------------------------

    def stop_preview(self):
        self.timer.stop()
        self._playing = False
        self._frame_index = 0
        self._pixmap = self._thumbnail
        self._update_preview()

    # -------------------------------------------------

    def enterEvent(self, event):
        super().enterEvent(event)
        self.start_preview()

    # -------------------------------------------------

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.stop_preview()

    # -------------------------------------------------

    def _draw_play_overlay(self, pixmap: QPixmap) -> QPixmap:
        result = QPixmap(pixmap)
        painter = QPainter(result)
        painter.setRenderHint(QPainter.Antialiasing)

        w = result.width()
        h = result.height()
        radius = min(w, h) * 0.10
        center_x = w / 2
        center_y = h / 2

        painter.setBrush(QColor(0, 0, 0, 140))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(
            int(center_x - radius),
            int(center_y - radius),
            int(radius * 2),
            int(radius * 2),
        )

        path = QPainterPath()
        size = radius * 0.75
        path.moveTo(center_x - size * 0.30, center_y - size)
        path.lineTo(center_x - size * 0.30, center_y + size)
        path.lineTo(center_x + size, center_y)
        path.closeSubpath()

        painter.setBrush(Qt.white)
        painter.drawPath(path)
        painter.end()
        return result

    # -------------------------------------------------

    def _update_preview(self):
        if self._pixmap.isNull():
            return

        pixmap = self._pixmap
        if not self._playing:
            pixmap = self._draw_play_overlay(pixmap)

        self.preview.setPixmap(
            pixmap.scaled(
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

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_preview()