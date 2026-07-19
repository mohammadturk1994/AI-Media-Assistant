from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
)



from settings import settings
from services.ollama_service import OllamaService

MODEL_DESCRIPTIONS = {
    "gemma3:12b": "Recommended • Best balance",
    "gemma3:27b": "Highest quality • Slower",
    "qwen3": "Fast • Good quality",
    "qwen2.5vl": "Best image understanding",
    "llava": "Fast vision model",
    "llama3.2-vision": "General vision model",
    "phi4": "Lightweight • Lowest RAM",
}


class SettingsDialog(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle("Settings")

        self.setMinimumWidth(420)

        layout = QVBoxLayout(self)

        form = QFormLayout()

        self.model_combo = QComboBox()

        self.manage_models_button = QPushButton(
            "Manage Models..."
        )

        self.status_label = QLabel("🟢 Ollama Running")

        model_layout = QHBoxLayout()

        model_layout.addWidget(
            self.model_combo,
            1,
        )

        model_layout.addWidget(
            self.manage_models_button,
        )

        self.manage_models_button.clicked.connect(
            self.open_model_manager
        )

        self.load_models()

        self.max_keywords = QSpinBox()

        self.max_keywords.setRange(
            1,
            100,
        )

        self.max_keywords.setValue(
            settings.max_keywords
        )

        self.rename_files = QCheckBox()

        self.rename_files.setChecked(
            settings.rename_files
        )

        self.embed_metadata = QCheckBox()

        self.embed_metadata.setChecked(
            settings.embed_metadata
        )

        self.debug_logging = QCheckBox()

        self.debug_logging.setChecked(
            settings.debug_logging
        )

        form.addRow(
            "Vision Model",
            model_layout,
        )

        form.addRow(
            "Ollama",
            self.status_label,
        )

        form.addRow(
            "Max Keywords",
            self.max_keywords,
        )

        form.addRow(
            "Rename Files",
            self.rename_files,
        )

        form.addRow(
            "Embed Metadata",
            self.embed_metadata,
        )

        form.addRow(
            "Debug Logging",
            self.debug_logging,
        )

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Save
            |
            QDialogButtonBox.Cancel
        )

        buttons.accepted.connect(
            self.save_settings
        )

        buttons.rejected.connect(
            self.reject
        )

        layout.addWidget(
            buttons
        )


    def load_models(self):

        self.model_combo.clear()

        if not OllamaService.is_installed():

            self.status_label.setText("⚫ Ollama Not Installed")
            return

        if not OllamaService.is_running():

            self.status_label.setText("🔴 Ollama Not Running")
            return

        supported = OllamaService.supported_models()

        installed_count = sum(
            model["installed"]
            for model in supported
        )

        self.status_label.setText(
            f"🟢 Ollama Running ({installed_count}/3 models installed)"
        )

        for model in supported:

            if model["installed"]:

                text = (
                    f"✅ {model['name']} "
                    f"({model['description']})"
                )

            else:

                text = (
                    f"⬇ {model['name']} "
                    f"({model['description']})"
                )

            self.model_combo.addItem(
                text,
                model["id"],
            )

        index = self.model_combo.findData(
            settings.vision_model
        )

        if index >= 0:
            self.model_combo.setCurrentIndex(index)


    def open_model_manager(self):

        from gui.model_manager_dialog import ModelManagerDialog

        dialog = ModelManagerDialog(self)

        if dialog.exec():

            self.load_models()


    def save_settings(self):

        settings.vision_model = (
            self.model_combo.currentData()
        )

        settings.max_keywords = (
            self.max_keywords.value()
        )

        settings.rename_files = (
            self.rename_files.isChecked()
        )

        settings.embed_metadata = (
            self.embed_metadata.isChecked()
        )

        settings.debug_logging = (
            self.debug_logging.isChecked()
        )

        settings.save()

        self.accept()