from PySide6.QtCore import Signal
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QSizePolicy
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from gui.keyword_manager import KeywordManager
from media import generate_filename
from models import Metadata, ProcessingResult


class MetadataEditor(QWidget):

    metadata_changed = Signal(object)

    apply_requested = Signal(object)

    regenerate_requested = Signal(str)


    def __init__(self):

        super().__init__()

        self.setMinimumWidth(460)
        self.setMinimumHeight(650)

        self.current_result = None


        self.current_result = None

        self.current_suffix = ""


        self.filename = QLineEdit()

        self.filename.setReadOnly(True)
        self.filename.setMinimumHeight(30)


        self.title = QLineEdit()
        self.title.setMinimumHeight(30)


        self.description = QTextEdit()

        self.description.setMinimumHeight(
            80
        )

        self.description.setMaximumHeight(
            140
        )


        self.keyword_editor = KeywordManager()


        self.location = QLineEdit()
        self.location.setMinimumHeight(30)

        self.subject = QLineEdit()
        self.subject.setMinimumHeight(30)

        self.view = QLineEdit()
        self.view.setMinimumHeight(30)

        self.time = QLineEdit()
        self.time.setMinimumHeight(30)

        self.season = QLineEdit()
        self.season.setMinimumHeight(30)


        self.quality = QLabel("-")

        self.editorial = QLabel("-")

        self.processing_time = QLabel("-")

        self._build_ui()

        self._connect_signals()


    # -------------------------------------------------

    def _build_ui(self):

        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        metadata_group = QGroupBox(
            "Metadata"
        )
        metadata_group.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding,
        )


        form = QFormLayout(
            metadata_group
        )

        form.setRowWrapPolicy(QFormLayout.DontWrapRows)
        form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)

        form.setLabelAlignment(Qt.AlignLeft | Qt.AlignTop)
        form.setHorizontalSpacing(15)
        form.setVerticalSpacing(8)
        form.setFieldGrowthPolicy(
            QFormLayout.ExpandingFieldsGrow
        )


        form.addRow(
            "Filename",
            self.filename,
        )


        form.addRow(
            "Title",
            self.title,
        )


        form.addRow(
            "Description",
            self.description,
        )


        keyword_container = QWidget()

        keyword_container.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding,
        )

        keyword_layout = QVBoxLayout(keyword_container)

        keyword_layout.setContentsMargins(0, 0, 0, 0)
        keyword_layout.setSpacing(0)

        self.keyword_editor.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Expanding,
        )

        keyword_layout.addWidget(
            self.keyword_editor
        )

        form.addRow(
            "Keywords",
            keyword_container,
        )


        form.addRow(
            "Location",
            self.location,
        )


        form.addRow(
            "Subject",
            self.subject,
        )


        form.addRow(
            "View",
            self.view,
        )


        form.addRow(
            "Time",
            self.time,
        )


        form.addRow(
            "Season",
            self.season,
        )


        root.addWidget(
            metadata_group,
        )


        regenerate_group = QGroupBox(
            "AI Regenerate"
        )


        regenerate_layout = QHBoxLayout(
            regenerate_group
        )


        self.regenerate_title_button = QPushButton(
            "Title"
        )

        self.regenerate_description_button = QPushButton(
            "Description"
        )

        self.regenerate_keywords_button = QPushButton(
            "Keywords"
        )

        self.regenerate_all_button = QPushButton(
            "All"
        )


        regenerate_layout.addWidget(
            self.regenerate_title_button
        )

        regenerate_layout.addWidget(
            self.regenerate_description_button
        )

        regenerate_layout.addWidget(
            self.regenerate_keywords_button
        )

        regenerate_layout.addWidget(
            self.regenerate_all_button
        )


        root.addWidget(
            regenerate_group
        )


        info_group = QGroupBox(
            "Info"
        )


        info_layout = QFormLayout(
            info_group
        )


        info_layout.addRow(
            "Quality",
            self.quality,
        )

        info_layout.addRow(
            "License",
            self.editorial,
        )

        info_layout.addRow(
            "Processing Time",
            self.processing_time,
        )


        root.addWidget(
            info_group
        )


        buttons = QHBoxLayout()


        self.reset_button = QPushButton(
            "Reset AI"
        )


        self.apply_button = QPushButton(
            "Apply Changes"
        )


        buttons.addWidget(
            self.reset_button
        )


        buttons.addStretch()


        buttons.addWidget(
            self.apply_button
        )


        root.addLayout(
            buttons
        )
            # -------------------------------------------------

    def _connect_signals(self):

        for widget in (
            self.location,
            self.subject,
            self.view,
            self.time,
            self.season,
        ):

            widget.textChanged.connect(
                self._mark_modified
            )


        self.title.textChanged.connect(
            self._mark_modified
        )


        self.description.textChanged.connect(
            self._mark_modified
        )


        self.keyword_editor.keywords_changed.connect(
            self._mark_modified
        )


        self.apply_button.clicked.connect(
            self.apply_changes
        )


        self.regenerate_title_button.clicked.connect(
            lambda:
            self.regenerate_requested.emit(
                "title"
            )
        )


        self.regenerate_description_button.clicked.connect(
            lambda:
            self.regenerate_requested.emit(
                "description"
            )
        )


        self.regenerate_keywords_button.clicked.connect(
            lambda:
            self.regenerate_requested.emit(
                "keywords"
            )
        )


        self.regenerate_all_button.clicked.connect(
            lambda:
            self.regenerate_requested.emit(
                "all"
            )
        )

    # -------------------------------------------------

    def clear(self):

        self.current_result = None

        self.current_suffix = ""


        self.filename.setText(
            "-"
        )


        self.title.clear()

        self.description.clear()

        self.keyword_editor.clear()

        self.location.clear()

        self.subject.clear()

        self.view.clear()

        self.time.clear()

        self.season.clear()


        self.quality.setText(
            "-"
        )

        self.editorial.setText(
            "-"
        )

        self.processing_time.setText(
            "-"
        )


        self.apply_button.setEnabled(
            False
        )


    # -------------------------------------------------

    def _mark_modified(self):

        if self.current_result is None:
            return


        self.apply_button.setEnabled(
            True
        )


    # -------------------------------------------------

    def _preview_metadata(self):

        metadata = Metadata()


        if self.current_result and self.current_result.metadata:

            original = self.current_result.metadata


            metadata.area = original.area

            metadata.camera_type = original.camera_type

            metadata.movement = original.movement


        metadata.location = (
            self.location.text()
        )

        metadata.subject = (
            self.subject.text()
        )

        metadata.view = (
            self.view.text()
        )

        metadata.time = (
            self.time.text()
        )

        metadata.season = (
            self.season.text()
        )


        return metadata


    # -------------------------------------------------

    def update_filename_preview(self):

        if self.current_result is None:
            return


        filename = generate_filename(
            self._preview_metadata(),
            self.current_result.original_path,
        )


        self.filename.setText(
            filename + self.current_suffix
        )

            # -------------------------------------------------

    def display_result(
        self,
        result: ProcessingResult,
    ):

        if result.metadata is None:

            self.clear()

            return


        self.clear()


        self.current_result = result


        self.current_suffix = (
            result.final_path.suffix.lower()
        )


        metadata = result.metadata


        self.title.setText(
            metadata.title
        )


        self.description.setPlainText(
            metadata.description
        )


        self.keyword_editor.set_keywords(
            metadata.keywords
        )


        self.location.setText(
            metadata.location
        )


        self.subject.setText(
            metadata.subject
        )


        self.view.setText(
            metadata.view
        )


        self.time.setText(
            metadata.time
        )


        self.season.setText(
            metadata.season
        )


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


        self.apply_button.setEnabled(
            True
        )


        self.regenerate_title_button.setEnabled(
            True
        )

        self.regenerate_description_button.setEnabled(
            True
        )

        self.regenerate_keywords_button.setEnabled(
            True
        )

        self.regenerate_all_button.setEnabled(
            True
        )


    # -------------------------------------------------

    def emit_changes(self):

        if self.current_result is None:
            return


        metadata = self.current_result.metadata


        metadata.title = (
            self.title.text().strip()
        )


        metadata.description = (
            self.description
            .toPlainText()
            .strip()
        )


        metadata.location = (
            self.location.text().strip()
        )


        metadata.subject = (
            self.subject.text().strip()
        )


        metadata.view = (
            self.view.text().strip()
        )


        metadata.time = (
            self.time.text().strip()
        )


        metadata.season = (
            self.season.text().strip()
        )


        metadata.keywords = (
            self.keyword_editor.keywords()
        )


        metadata.filename = generate_filename(
            metadata,
            self.current_result.original_path,
        )


        metadata.modified = True


        self.filename.setText(
            metadata.filename
            + self.current_suffix
        )


        self.metadata_changed.emit(
            self.current_result
        )


    # -------------------------------------------------

    def apply_changes(self):

        self.emit_changes()


        self.apply_button.setEnabled(
            False
        )


        self.apply_requested.emit(
            self.current_result
        )


    # -------------------------------------------------

    def refresh_metadata(self):

        if self.current_result is None:
            return


        self.display_result(
            self.current_result
        )


    # -------------------------------------------------

    def set_title(
        self,
        value: str,
    ):

        self.title.setText(
            value.strip()
        )

        self._mark_modified()


    # -------------------------------------------------

    def set_description(
        self,
        value: str,
    ):

        self.description.setPlainText(
            value.strip()
        )

        self._mark_modified()


    # -------------------------------------------------

    def set_keywords(
        self,
        keywords: list[str],
    ):

        self.keyword_editor.set_keywords(
            keywords
        )

        self._mark_modified()