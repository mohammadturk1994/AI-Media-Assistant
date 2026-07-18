from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QLineEdit,
    QLabel,
)


class KeywordDialog(QDialog):

    keywords_changed = Signal(list)

    def __init__(self, keywords, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Edit Keywords")
        self.resize(500, 650)

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Keywords"))

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search...")
        layout.addWidget(self.search)

        self.list = QListWidget()
        self.list.setSelectionMode(
            QListWidget.ExtendedSelection
        )
        layout.addWidget(self.list)

        bottom = QHBoxLayout()

        self.new_keyword = QLineEdit()
        self.new_keyword.setPlaceholderText(
            "New keyword..."
        )

        self.add_button = QPushButton("Add")
        self.remove_button = QPushButton("Remove Selected")

        bottom.addWidget(self.new_keyword)
        bottom.addWidget(self.add_button)
        bottom.addWidget(self.remove_button)

        layout.addLayout(bottom)

        buttons = QHBoxLayout()

        buttons.addStretch()

        self.cancel_button = QPushButton("Cancel")
        self.ok_button = QPushButton("Apply")

        buttons.addWidget(self.cancel_button)
        buttons.addWidget(self.ok_button)

        layout.addLayout(buttons)

        for keyword in keywords:
            if keyword:
                self.list.addItem(
                    QListWidgetItem(keyword)
                )

        self.search.textChanged.connect(
            self.filter_items
        )

        self.add_button.clicked.connect(
            self.add_keyword
        )

        self.remove_button.clicked.connect(
            self.remove_keywords
        )

        self.cancel_button.clicked.connect(
            self.reject
        )

        self.ok_button.clicked.connect(
            self.accept_dialog
        )

    def filter_items(self, text):
        text = text.lower().strip()

        for i in range(self.list.count()):
            item = self.list.item(i)

            item.setHidden(
                text not in item.text().lower()
                if text
                else False
            )

    def add_keyword(self):
        keyword = self.new_keyword.text().strip()

        if not keyword:
            return

        existing = [
            self.list.item(i).text().lower()
            for i in range(self.list.count())
        ]

        if keyword.lower() in existing:
            return

        self.list.addItem(keyword)

        self.new_keyword.clear()

    def remove_keywords(self):
        for item in self.list.selectedItems():
            self.list.takeItem(
                self.list.row(item)
            )

    def keywords(self):
        return [
            self.list.item(i).text()
            for i in range(self.list.count())
        ]

    def accept_dialog(self):
        self.keywords_changed.emit(
            self.keywords()
        )

        self.accept()