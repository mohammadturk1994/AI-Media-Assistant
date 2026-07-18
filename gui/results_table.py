from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QColor, QBrush
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QTableWidget,
    QTableWidgetItem,
)

from models import ProcessingResult


class ResultsTable(QTableWidget):

    HEADERS = [
        "Status",
        "Filename",
        "Title",
        "Quality",
        "License",
    ]

    def __init__(self):
        super().__init__(0, len(self.HEADERS))

        self.results: list[ProcessingResult] = []

        self.setHorizontalHeaderLabels(self.HEADERS)

        self.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )
        self.setSelectionMode(
            QAbstractItemView.ExtendedSelection
        )
        self.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.setAlternatingRowColors(True)
        self.setSortingEnabled(False)

        self.setShowGrid(False)
        self.setFocusPolicy(Qt.NoFocus)
        self.setStyleSheet("""
        QTableWidget::item {
            padding: 4px;
        }

        QTableWidget::item:selected {
            background-color: #2d5f9a;
            color: white;
        }

        QTableWidget::item:focus {
            outline: none;
        }
        """)
        self.setWordWrap(False)

        self.setIconSize(QSize(18, 18))

        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(34)

        header = self.horizontalHeader()
        header.setStretchLastSection(False)
        header.setDefaultAlignment(
            Qt.AlignLeft | Qt.AlignVCenter
        )
        header.setMinimumSectionSize(60)

        header.setSectionResizeMode(
            0,
            QHeaderView.Fixed,
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeToContents,
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.Stretch,
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.Fixed,
        )

        header.setSectionResizeMode(
            4,
            QHeaderView.Fixed,
        )

        self.setColumnWidth(0, 80)
        self.setColumnWidth(2, 320)
        self.setColumnWidth(3, 75)
        self.setColumnWidth(4, 110)

    # -------------------------------------------------

    def clear_results(self):
        self.results.clear()
        self.setRowCount(0)

    # -------------------------------------------------

    def add_result(
        self,
        result: ProcessingResult,
    ):
        row = self.rowCount()

        self.insertRow(row)

        self.results.append(result)

        self._populate_row(
            row,
            result,
        )

    # -------------------------------------------------

    def refresh_result(
        self,
        result: ProcessingResult,
    ):
        try:
            row = self.results.index(result)

        except ValueError:
            return

        self._populate_row(
            row,
            result,
        )

    # -------------------------------------------------

    def refresh_current(self):
        result = self.current_result()

        if result is None:
            return

        self.refresh_result(result)

    # -------------------------------------------------

    def _populate_row(
        self,
        row: int,
        result: ProcessingResult,
    ):
        metadata = result.metadata

        if metadata is None:

            values = [
                "✗",
                result.final_path.name,
                "",
                "",
                "",
            ]

        else:

            status = "✓" if result.success else "✗"

            if metadata.modified:
                status += " *"

            values = [
                status,
                result.final_path.name,
                metadata.title,
                str(metadata.quality_score),
                "Editorial"
                if metadata.editorial
                else "Commercial",
            ]

        for column, value in enumerate(values):

            item = QTableWidgetItem(str(value))

            if column == 0:
                item.setTextAlignment(Qt.AlignCenter)

            self.setItem(row, column, item)

            if column == 3:
                item.setSelected(False)

        if metadata is not None:
            self._apply_quality_color(
                row,
                metadata.quality_score,
            )

    # -------------------------------------------------

    def _apply_quality_color(
        self,
        row: int,
        score: int,
    ):
        if score >= 90:
            color = QColor(210, 255, 210)

        elif score >= 70:
            color = QColor(255, 248, 210)

        else:
            color = QColor(255, 220, 220)

        brush = QBrush(color)

        item = self.item(row, 3)
            
        if score >= 90:
            item.setForeground(QBrush(QColor("#66d17a")))   # Green

        elif score >= 70:
            item.setForeground(QBrush(QColor("#e5c95c")))   # Yellow

        else:
            item.setForeground(QBrush(QColor("#e06666")))   # Red
    # -------------------------------------------------

    def current_result(
        self,
    ) -> ProcessingResult | None:

        row = self.currentRow()

        if (
            row < 0
            or row >= len(self.results)
        ):
            return None

        return self.results[row]

    # -------------------------------------------------

    def selected_results(
        self,
    ) -> list[ProcessingResult]:

        rows = sorted(
            {
                index.row()
                for index in self.selectedIndexes()
            }
        )

        return [
            self.results[row]
            for row in rows
            if row < len(self.results)
        ]