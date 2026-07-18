from __future__ import annotations

from typing import List

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QToolButton,
    QVBoxLayout,
    QWidget,
)


class KeywordItem(QFrame):
    remove_requested = Signal(object)
    text_changed = Signal()

    def __init__(self, keyword: str):
        super().__init__()

        self.setFrameShape(QFrame.StyledPanel)
        self.setSizePolicy(
            QSizePolicy.Expanding,
            QSizePolicy.Fixed,
        )
        self.setMinimumHeight(38)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)

        self.handle = QLabel("☰")
        self.handle.setAlignment(Qt.AlignCenter)
        self.handle.setFixedWidth(18)

        self.editor = QLineEdit(keyword)
        self.editor.editingFinished.connect(
            self.text_changed.emit
        )

        self.remove_button = QToolButton()
        self.remove_button.setText("✕")
        self.remove_button.clicked.connect(
            lambda: self.remove_requested.emit(self)
        )

        layout.addWidget(self.handle)
        layout.addWidget(self.editor, 1)
        layout.addWidget(self.remove_button)

    def keyword(self) -> str:
        return self.editor.text().strip()

    def set_keyword(self, value: str):
        self.editor.setText(value.strip())


class KeywordManager(QWidget):
    keywords_changed = Signal(list)

    MAX_KEYWORDS = 49

    def __init__(self):
        super().__init__()

        self._items: List[KeywordItem] = []
        self._ignore_signal = False

        self._build_ui()
        self._create_shortcuts()
        self._connect()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(8)

        top = QHBoxLayout()
        top.addStretch()

        self.counter = QLabel("0 / 49")
        top.addWidget(self.counter)

        root.addLayout(top)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Search...")
        root.addWidget(self.search)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarAlwaysOff
        )
        self.scroll.setMinimumHeight(260)

        self.container = QWidget()

        self.items_layout = QVBoxLayout(self.container)
        self.items_layout.setContentsMargins(4, 4, 4, 4)
        self.items_layout.setSpacing(4)
        self.items_layout.addStretch()

        self.scroll.setWidget(self.container)

        root.addWidget(self.scroll, 1)

        bottom = QHBoxLayout()

        self.new_keyword = QLineEdit()
        self.new_keyword.setPlaceholderText(
            "New keyword..."
        )

        self.add_button = QPushButton("Add")

        bottom.addWidget(self.new_keyword, 1)
        bottom.addWidget(self.add_button)

        root.addLayout(bottom)

        actions = QHBoxLayout()

        self.delete_button = QPushButton(
            "Delete Selected"
        )

        self.sort_button = QPushButton(
            "Sort A → Z"
        )

        actions.addWidget(self.delete_button)
        actions.addStretch()
        actions.addWidget(self.sort_button)

        root.addLayout(actions)

    def _create_shortcuts(self):
        QShortcut(
            QKeySequence.Delete,
            self,
            activated=self.delete_selected,
        )

        QShortcut(
            QKeySequence.Copy,
            self,
            activated=self.copy_selected,
        )

        QShortcut(
            QKeySequence.Paste,
            self,
            activated=self.paste_keywords,
        )

        QShortcut(
            QKeySequence.SelectAll,
            self,
            activated=self.select_all,
        )

    def _connect(self):
        self.add_button.clicked.connect(
            self.add_from_input
        )

        self.new_keyword.returnPressed.connect(
            self.add_from_input
        )

        self.delete_button.clicked.connect(
            self.delete_selected
        )

        self.sort_button.clicked.connect(
            self.sort_keywords
        )

        self.search.textChanged.connect(
            self.filter_keywords
        )

    def keywords(self) -> List[str]:
        result = []

        for item in self._items:
            text = item.keyword()

            if text:
                result.append(text)

        return result

    def set_keywords(
        self,
        keywords: List[str],
    ):
        self._ignore_signal = True

        self.clear()

        seen = set()

        for keyword in keywords:
            keyword = keyword.strip()

            if not keyword:
                continue

            lower = keyword.lower()

            if lower in seen:
                continue

            seen.add(lower)

            self._add_item(keyword)

        self._ignore_signal = False

        self.update_counter()
        self.emit_keywords()

    def _add_item(
        self,
        keyword: str,
    ):
        item = KeywordItem(keyword)

        item.remove_requested.connect(
            self.remove_widget
        )

        item.text_changed.connect(
            self.keyword_changed
        )

        self._items.append(item)

        self.items_layout.insertWidget(
            self.items_layout.count() - 1,
            item,
        )

    def add_from_input(self):
        text = self.new_keyword.text().strip()

        self.new_keyword.clear()

        if not text:
            return

        text = text.replace(";", ",")
        text = text.replace("\n", ",")

        for keyword in text.split(","):
            keyword = keyword.strip()

            if keyword:
                self.add_keyword(keyword)

    def add_keyword(
        self,
        keyword: str,
    ):
        keyword = keyword.strip()

        if not keyword:
            return

        if len(self._items) >= self.MAX_KEYWORDS:
            QMessageBox.warning(
                self,
                "Limit reached",
                f"Maximum {self.MAX_KEYWORDS} keywords.",
            )
            return

        existing = {
            k.lower()
            for k in self.keywords()
        }

        if keyword.lower() in existing:
            return

        self._add_item(keyword)

        self.update_counter()
        self.emit_keywords()

    def remove_widget(
        self,
        widget,
    ):
        if widget not in self._items:
            return

        self._items.remove(widget)

        self.items_layout.removeWidget(widget)

        widget.deleteLater()

        self.update_counter()
        self.emit_keywords()

    def keyword_changed(self):
        seen = set()

        for item in self._items:
            text = item.keyword()

            if not text:
                continue

            lower = text.lower()

            if lower in seen:
                QMessageBox.warning(
                    self,
                    "Duplicate keyword",
                    "Duplicate keywords are not allowed.",
                )
                break

            seen.add(lower)

        self.update_counter()
        self.emit_keywords()

    def delete_selected(self):
        selected = []

        for item in self._items:
            if item.editor.hasFocus() or item.underMouse():
                selected.append(item)

        if not selected:
            return

        for item in selected:
            self.items_layout.removeWidget(item)
            self._items.remove(item)
            item.deleteLater()

        self.update_counter()
        self.emit_keywords()

    def sort_keywords(self):
        self.set_keywords(
            sorted(
                self.keywords(),
                key=str.lower,
            )
        )

    def filter_keywords(self, text: str):
        text = text.lower().strip()

        for item in self._items:
            item.setVisible(
                not text
                or text in item.keyword().lower()
            )

    def update_counter(self):
        self.counter.setText(
            f"{len(self._items)} / {self.MAX_KEYWORDS}"
        )

    def emit_keywords(self):
        if self._ignore_signal:
            return

        self.update_counter()

        self.keywords_changed.emit(
            self.keywords()
        )

    def select_all(self):
        if not self._items:
            return

        for item in self._items:
            item.editor.selectAll()

        self._items[0].editor.setFocus()

    def copy_selected(self):
        values = []

        for item in self._items:
            if item.editor.hasFocus():
                values.append(item.keyword())

        if values:
            QApplication.clipboard().setText(
                ", ".join(values)
            )

    def paste_keywords(self):
        text = QApplication.clipboard().text().strip()

        if not text:
            return

        text = text.replace(";", ",")
        text = text.replace("\n", ",")

        for keyword in text.split(","):
            keyword = keyword.strip()

            if keyword:
                self.add_keyword(keyword)

    def clear(self):
        while self._items:
            item = self._items.pop()

            self.items_layout.removeWidget(item)
            item.deleteLater()

        self.update_counter()

        if not self._ignore_signal:
            self.emit_keywords()       