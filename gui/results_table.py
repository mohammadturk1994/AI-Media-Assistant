from PySide6.QtCore import Qt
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

        self.setHorizontalHeaderLabels(
            self.HEADERS
        )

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

        self.verticalHeader().setVisible(False)

        header = self.horizontalHeader()

        header.setStretchLastSection(False)

        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeToContents,
        )

        header.setSectionResizeMode(
            1,
            QHeaderView.Stretch,
        )

        header.setSectionResizeMode(
            2,
            QHeaderView.Stretch,
        )

        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeToContents,
        )

        header.setSectionResizeMode(
            4,
            QHeaderView.ResizeToContents,
        )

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
                (
                    "Editorial"
                    if metadata.editorial
                    else "Commercial"
                ),
            ]

        for column, value in enumerate(values):

            item = QTableWidgetItem(
                str(value)
            )

            if column == 0:

                item.setTextAlignment(
                    Qt.AlignCenter
                )

            self.setItem(
                row,
                column,
                item,
            )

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

            color = QColor(
                210,
                255,
                210,
            )

        elif score >= 70:

            color = QColor(
                255,
                248,
                210,
            )

        else:

            color = QColor(
                255,
                220,
                220,
            )

        brush = QBrush(color)

        for column in range(
            self.columnCount()
        ):

            item = self.item(
                row,
                column,
            )

            if item is not None:

                item.setBackground(
                    brush
                )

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