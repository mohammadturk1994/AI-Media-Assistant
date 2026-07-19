from quality_engine import QualityReport

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGroupBox,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QProgressBar,
)


class QualityPanel(QGroupBox):

    auto_fix_requested = Signal()

    def __init__(self):

        super().__init__("Metadata Quality")

        layout = QVBoxLayout(self)

        self.score = QLabel("Score: -")
        self.score.setAlignment(Qt.AlignCenter)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)

        self.status = QLabel("-")
        self.status.setTextFormat(Qt.RichText)

        self.warnings = QTextEdit()
        self.warnings.setReadOnly(True)
        self.warnings.setMaximumHeight(90)

        self.suggestions = QTextEdit()
        self.suggestions.setReadOnly(True)
        self.suggestions.setMaximumHeight(90)

        self.validate_button = QPushButton(
            "Validate Metadata"
        )

        self.validate_button.clicked.connect(
            self.auto_fix_requested.emit
        )

        self.validate_button.setEnabled(False)

        layout.addWidget(self.score)
        layout.addWidget(self.progress)
        layout.addWidget(self.status)

        layout.addWidget(QLabel("Warnings"))
        layout.addWidget(self.warnings)

        layout.addWidget(QLabel("Suggestions"))
        layout.addWidget(self.suggestions)

        layout.addWidget(self.validate_button)

        self.clear()

    def clear(self):

        self.score.setText("Score: -")

        self.score.setStyleSheet("""
        QLabel{
            font-size:24px;
            font-weight:bold;
        }
        """)

        self.progress.setValue(0)

        self.status.setText("-")

        self.warnings.clear()

        self.suggestions.clear()

        self.validate_button.setEnabled(False)

    def _score_color(
        self,
        score: int,
    ) -> str:

        if score >= 95:
            return "#27ae60"

        if score >= 85:
            return "#2ecc71"

        if score >= 70:
            return "#f1c40f"

        if score >= 50:
            return "#e67e22"

        return "#e74c3c"

    def _rating(
        self,
        score: int,
    ) -> str:

        if score >= 95:
            return "Excellent"

        if score >= 85:
            return "Very Good"

        if score >= 70:
            return "Good"

        if score >= 50:
            return "Needs Work"

        return "Poor"

    def _status_row(
        self,
        name: str,
        ok: bool,
    ) -> str:

        if ok:

            return (
                f"<b>{name}</b> "
                "<span style='color:#2ecc71;'>● PASS</span>"
            )

        return (
            f"<b>{name}</b> "
            "<span style='color:#e74c3c;'>● FAIL</span>"
        )

    def display_report(
        self,
        report: QualityReport,
    ):

        color = self._score_color(
            report.score
        )

        rating = self._rating(
            report.score
        )

        self.score.setStyleSheet(f"""
        QLabel{{
            font-size:24px;
            font-weight:bold;
            color:{color};
        }}
        """)

        self.score.setText(
            f"{report.score}/100 — {rating}"
        )

        self.progress.setValue(
            report.score
        )

        self.status.setText(
            "<br>".join([
                self._status_row(
                    "Filename",
                    report.filename_ok,
                ),
                self._status_row(
                    "Title",
                    report.title_ok,
                ),
                self._status_row(
                    "Description",
                    report.description_ok,
                ),
                self._status_row(
                    "Keywords",
                    report.keywords_ok,
                ),
                self._status_row(
                    "Commercial",
                    report.commercial_ok,
                ),
            ])
        )

        self.warnings.setPlainText(
            "\n".join(report.warnings)
            if report.warnings
            else "No warnings."
        )

        self.suggestions.setPlainText(
            "\n".join(report.suggestions)
            if report.suggestions
            else "Metadata quality is excellent."
        )

        self.validate_button.setEnabled(True)