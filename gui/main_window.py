from pathlib import Path
from settings import settings
from gui.settings_dialog import SettingsDialog
from PySide6.QtWidgets import QScrollArea, QFrame
from PySide6.QtCore import Qt, QThread
from PySide6.QtWidgets import (
    QFileDialog,
    QButtonGroup,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QRadioButton,
    QSplitter,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from ai import regenerate_field

from config import APP_NAME, APP_VERSION

from media import get_media_files
from services.asset_service import AssetService
from worker import ProcessingWorker

from gui.asset_preview import AssetPreview
from gui.log_panel import LogPanel
from gui.metadata_editor import MetadataEditor
from gui.quality_panel import QualityPanel
from gui.results_table import ResultsTable

from quality_engine import MetadataQualityEngine

class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.folder = None
        self.thread = None
        self.worker = None

        self.quality_engine = MetadataQualityEngine()

        self.setWindowTitle(
            f"{APP_NAME} v{APP_VERSION}"
        )

        self.resize(1400, 850)
        self.setMinimumSize(1100, 700)

        self._build_ui()

    # --------------------------------------------------

    def _build_ui(self):

        central = QWidget()

        self.setCentralWidget(central)

        root = QVBoxLayout(central)

        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(12)

        folder_group = QGroupBox("Media Folder")
        folder_layout = QHBoxLayout(folder_group)

        folder_layout.setContentsMargins(10, 10, 10, 10)
        folder_layout.setSpacing(10)

        self.folder_label = QLabel("No folder selected")
        self.folder_label.setAlignment(
            Qt.AlignLeft | Qt.AlignVCenter
        )

        self.browse_button = QPushButton("Browse...")
        self.browse_button.clicked.connect(
            self.select_folder
        )

        folder_layout.addWidget(
            self.folder_label,
            1,
        )

        folder_layout.addWidget(
            self.browse_button
        )

        root.addWidget(folder_group)


        area_group = QGroupBox(
           "Area"
        )

        area_layout = QHBoxLayout(
            area_group
        )

        area_layout.setContentsMargins(10, 10, 10, 10)
        area_layout.setSpacing(10)

        self.area_input = QLineEdit()

        self.area_input.setPlaceholderText(
           "Example: Oba"
        )

        area_layout.addWidget(
           self.area_input
        )

        root.addWidget(
           area_group
        )

        mode_group = QGroupBox(
           "Processing Mode"
        )

        mode_layout = QHBoxLayout(
            mode_group
        )

        mode_layout.setContentsMargins(10, 10, 10, 10)
        mode_layout.setSpacing(10)

        self.analyze_radio = QRadioButton(
            "Analyze Only"
        )
        self.rename_radio = QRadioButton(
            "Rename Files"
        )

        self.rename_embed_radio = QRadioButton(
            "Rename + Embed Metadata"
        )

        self.analyze_radio.setChecked(True)

        button_group = QButtonGroup(self)

        button_group.addButton(
            self.analyze_radio
        )

        button_group.addButton(
            self.rename_radio
        )

        button_group.addButton(
            self.rename_embed_radio
        )

        mode_layout.addWidget(
            self.analyze_radio
        )

        mode_layout.addWidget(
            self.rename_radio
        )

        mode_layout.addWidget(
            self.rename_embed_radio
        )

        mode_layout.addStretch()

        root.addWidget(mode_group)

        self.progress = QProgressBar()
        self.progress.setFixedHeight(22)

        root.addWidget(self.progress)

        splitter = QSplitter()

        splitter.setChildrenCollapsible(False)

        self.results_table = ResultsTable()
        self.asset_preview = AssetPreview()
        self.metadata_editor = MetadataEditor()
        self.quality_panel = QualityPanel()

        self.metadata_editor.setMinimumWidth(420)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        right_layout.setContentsMargins(10, 10, 10, 10)
        right_layout.setSpacing(10)

        right_layout.addWidget(self.metadata_editor)
        right_layout.addWidget(self.quality_panel)
        right_layout.addStretch()

        metadata_scroll = QScrollArea()
        metadata_scroll.setWidgetResizable(True)
        metadata_scroll.setFrameShape(QFrame.NoFrame)
        metadata_scroll.setWidget(right_panel)

        splitter.addWidget(self.results_table)
        splitter.addWidget(self.asset_preview)
        splitter.addWidget(metadata_scroll)

        splitter.setStretchFactor(0, 3)
        splitter.setStretchFactor(1, 3)
        splitter.setStretchFactor(2, 3)

        splitter.setSizes([
            420,
            520,
            520,
        ])

        splitter.setMinimumHeight(400)

        root.addWidget(
            splitter,
            1
        )

        self.log_panel = LogPanel()

        self.log_panel.setMaximumHeight(100)
        self.log_panel.setMinimumHeight(70)

        root.addWidget(
            self.log_panel
        )

        buttons = QHBoxLayout()

        buttons.setContentsMargins(10, 10, 10, 10)
        buttons.setSpacing(10)

        self.settings_button = QPushButton(
            "Settings"
        )

        self.settings_button.clicked.connect(
            self.open_settings
        )

        buttons.addWidget(
            self.settings_button
        )

        buttons.addStretch()

        self.start_button = QPushButton(
            "Start Processing")
        
        self.start_button.setMinimumHeight(
            40
        )

        self.start_button.clicked.connect(
            self.process_files
        )

        buttons.addWidget(
            self.start_button
        )

        root.addLayout(buttons)

        self.setStatusBar(QStatusBar())

        self.statusBar().showMessage("Ready")

        self.results_table.itemSelectionChanged.connect(
            self.selection_changed
        )

        self.metadata_editor.metadata_changed.connect(
            self.metadata_changed
        )

        self.metadata_editor.apply_requested.connect(
            self.apply_changes
        )

        self.metadata_editor.regenerate_requested.connect(
            self.regenerate_metadata
        )

        self.quality_panel.auto_fix_requested.connect(
            self.auto_fix_metadata
        )

    # --------------------------------------------------

    def write(
        self,
        text,
    ):

        self.log_panel.write(text)

    # --------------------------------------------------

    def select_folder(self):

        folder = QFileDialog.getExistingDirectory(
            self,
            "Select Media Folder",
        )

        if not folder:
            return

        self.folder = Path(folder)

        self.folder_label.setText(folder)

        self.statusBar().showMessage(folder)

    # --------------------------------------------------

    def current_mode(self):

        if self.rename_embed_radio.isChecked():
            return "rename_embed"

        if self.rename_radio.isChecked():
            return "rename"

        return "analyze"

    # --------------------------------------------------

    def open_settings(self):

        dialog = SettingsDialog(self)

        if dialog.exec():

            self.statusBar().showMessage(
                "Settings saved.",
                3000,
            )

    # --------------------------------------------------


    def process_files(self):

        if self.folder is None:

            QMessageBox.warning(
                self,
                "No Folder",
                "Please select a media folder first.",
            )

            return

        files = get_media_files(
            self.folder
        )

        if not files:

            QMessageBox.information(
                self,
                "No Images",
                "No supported media files were found.",
            )

            return

        self.results_table.clear_results()
        self.asset_preview.clear()
        self.metadata_editor.clear()
        self.quality_panel.clear()
        self.log_panel.clear()

        self.thread = QThread()

        self.worker = ProcessingWorker(
            files=files,
            mode=self.current_mode(),
            area=self.area_input.text().strip(),
        )

        self.worker.moveToThread(
            self.thread
        )

        self.thread.started.connect(
            self.worker.run
        )

        self.worker.started.connect(
            self.processing_started
        )

        self.worker.current_file.connect(
            self.processing_current_file
        )

        self.worker.result_ready.connect(
            self.processing_result
        )

        self.worker.progress.connect(
            self.progress.setValue
        )

        self.worker.finished.connect(
            self.processing_finished
        )

        self.worker.error.connect(
            self.processing_error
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

        self.start_button.setEnabled(False)

        self.thread.start()

    # --------------------------------------------------

    def processing_started(
        self,
        total,
    ):

        self.progress.setMaximum(total)

        self.progress.setValue(0)

        self.statusBar().showMessage(
            f"Processing {total} file(s)..."
        )

        self.write(
            f"Found {total} file(s)."
        )

    # --------------------------------------------------

    def processing_current_file(
        self,
        data,
    ):

        index, total, image = data

        self.write(
            f"[{index}/{total}] Processing: {image.name}"
        )

        self.statusBar().showMessage(
            f"Processing {index}/{total}: {image.name}"
        )
    # --------------------------------------------------

    def processing_result(
        self,
        result,
    ):

        self.results_table.add_result(
            result
        )

        if result.success:

            self.write(
                f"✓ {result.final_path.name}"
            )

        else:

            self.write(
                f"✗ {result.original_path.name}"
            )

            for error in result.errors:

                self.write(
                    f"   {error}"
                )

    # --------------------------------------------------

    def selection_changed(self):

        result = self.results_table.current_result()

        if result is None:

            self.asset_preview.clear()
            self.metadata_editor.clear()
            self.quality_panel.clear()

            return

        self.asset_preview.display_asset(
            result.final_path
        )

        self.metadata_editor.display_result(
            result
        )
        
        report = self.quality_engine.evaluate(
            result.metadata
        )

        self.quality_panel.display_report(
            report
        )
                
    # --------------------------------------------------

    def metadata_changed(
        self,
        result,
    ):

        if result is None:
           return

        self.results_table.refresh_result(
                result
            )

    # --------------------------------------------------

    def apply_changes(
        self,
        result,
    ):

        if result is None:
            return
        

        result.metadata.area = (
            self.area_input.text().strip()
        )

        result.metadata.location = (
            self.area_input.text().strip()
        )

        result.metadata.modified = True


        try:

            rename = True

            write = True

            result = AssetService.apply_changes(
                result,
                rename=rename,
                write=write,
            )

            self.results_table.refresh_result(
                result
            )

            self.asset_preview.display_asset(
                result.final_path
            )

            self.metadata_editor.display_result(
                result
            )

            self.results_table.refresh_current()

            self.statusBar().showMessage(
                "Changes applied."
            )

            self.write(
                f"Applied: {result.final_path.name}"
            )

        except Exception as exc:

            QMessageBox.critical(
                self,
                "Apply Changes",
                str(exc),
            )

    # --------------------------------------------------

    def regenerate_metadata(
        self,
        field,
    ):

       result = self.results_table.current_result()

       if result is None:
            return

       metadata = result.metadata

       try:

            if field == "title":

                metadata.title = regenerate_field(
                    metadata=metadata,
                    field="title",
                )

            elif field == "description":

                metadata.description = regenerate_field(
                    metadata=metadata,
                    field="description",
                )

            elif field == "keywords":

                metadata.keywords = regenerate_field(
                    metadata=metadata,
                    field="keywords",
                )

            elif field == "all":

                metadata.title = regenerate_field(
                    metadata=metadata,
                    field="title",
                )

                metadata.description = regenerate_field(
                    metadata=metadata,
                    field="description",
                )

                metadata.keywords = regenerate_field(
                    metadata=metadata,
                    field="keywords",
                )

            metadata.modified = True

            self.metadata_editor.display_result(
                result
            )

            self.metadata_editor.apply_button.setEnabled(
                True
            )

            self.results_table.refresh_current()

            self.statusBar().showMessage(
                "Metadata regenerated."
            )

       except Exception as e:

            QMessageBox.critical(
                self,
                "AI Error",
                str(e),
            )

    # --------------------------------------------------


    def auto_fix_metadata(self):

        result = self.results_table.current_result()

        if result is None:
            return

        try:

            metadata = self.quality_engine.optimize(
                result.metadata
            )

            result.metadata = metadata

            report = self.quality_engine.evaluate(
                metadata
            )

            self.metadata_editor.display_result(
                result
            )

            self.quality_panel.display_report(
                report
            )

            self.results_table.refresh_current()

            self.statusBar().showMessage(
                "Metadata optimized."
            )

            self.write(
                "✓ Metadata optimized."
            )

        except Exception as exc:

            QMessageBox.critical(
                self,
                "Auto Fix",
                str(exc),
            )

    # --------------------------------------------------

    def processing_finished(self):

        self.start_button.setEnabled(True)

        total = self.results_table.rowCount()

        success = 0

        failed = 0

        elapsed = 0.0

        for row in range(total):

            result = self.results_table.result_at(row)

            elapsed += result.elapsed_time

            if result.success:
                success += 1
            else:
                failed += 1

        minutes = int(elapsed // 60)

        seconds = elapsed % 60

        if minutes:

            time_text = (
                f"{minutes}m {seconds:.1f}s"
            )

        else:

            time_text = (
                f"{seconds:.1f}s"
            )

        self.statusBar().showMessage(
            "Finished."
        )

        self.write("")

        self.write("=" * 40)

        self.write("Batch Completed")

        self.write("")

        self.write(f"Processed : {total}")

        self.write(f"Successful: {success}")

        self.write(f"Failed    : {failed}")

        self.write(f"Elapsed   : {time_text}")

        self.write("=" * 40)

    # --------------------------------------------------

    def processing_error(
        self,
        message,
    ):

        self.write(
            f"ERROR: {message}"
        )

        QMessageBox.critical(
            self,
            "Error",
            message,
        )