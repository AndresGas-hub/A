from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from repositories.loan_repository import LoanRepository
from ui.dialogs.loan_dialog import LoanDialog


class LoansPage(QWidget):
    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("loansPage")
        self.setup_ui()

    def setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(18)

        header_layout = QHBoxLayout()

        title = QLabel("Préstamos")
        title.setObjectName("pageTitle")

        self.new_loan_button = QPushButton(
            "+ Registrar préstamo"
        )
        self.new_loan_button.setObjectName(
            "primaryButton"
        )
        self.new_loan_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.new_loan_button.clicked.connect(
            self.open_loan_dialog
        )

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(
            self.new_loan_button
        )

        content = QFrame()
        content.setObjectName("pageSection")

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(
            24,
            18,
            24,
            24,
        )
        content_layout.setSpacing(14)

        section_title = QLabel(
            "Historial de préstamos"
        )
        section_title.setObjectName(
            "sectionTitle"
        )

        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFrameShape(
            QFrame.Shape.HLine
        )

        self.search_input = QLineEdit()
        self.search_input.setObjectName(
            "searchInput"
        )
        self.search_input.setPlaceholderText(
            "Buscar por empleado, herramienta "
            "o número de serie"
        )
        self.search_input.setClearButtonEnabled(
            True
        )
        self.search_input.textChanged.connect(
            self.filter_table
        )

        self.table = QTableWidget(0, 6)
        self.table.setObjectName("loansTable")
        self.table.setHorizontalHeaderLabels(
            [
                "Empleado",
                "Número de serie",
                "Herramienta",
                "Fecha préstamo",
                "Fecha devolución",
                "Estado",
            ]
        )

        self.configure_table()

        content_layout.addWidget(section_title)
        content_layout.addWidget(separator)
        content_layout.addWidget(
            self.search_input
        )
        content_layout.addWidget(self.table)

        main_layout.addLayout(header_layout)
        main_layout.addWidget(content, 1)

    def configure_table(self) -> None:
        self.table.verticalHeader().setVisible(
            False
        )
        self.table.verticalHeader().setDefaultSectionSize(
            42
        )
        self.table.setShowGrid(False)
        self.table.setWordWrap(False)
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)

        for column in range(6):
            header.setSectionResizeMode(
                column,
                header.ResizeMode.Stretch,
            )

        self.table.cellDoubleClicked.connect(
            self.open_selected_loan
        )

    def load_loans(self) -> None:
        loans = LoanRepository.get_recent_loans()

        self.table.setRowCount(len(loans))

        for row, loan in enumerate(loans):
            values = [
                loan["employee_number"],
                loan["serial_number"],
                loan["tool_name"],
                self.format_datetime(
                    loan["checkout_at"]
                ),
                self.format_datetime(
                    loan["returned_at"]
                )
                if loan["returned_at"]
                else "Pendiente",
                "Activo"
                if bool(loan["is_active"])
                else "Devuelto",
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                if column == 1:
                    item.setData(
                        Qt.ItemDataRole.UserRole,
                        loan["serial_number"],
                    )

                self.table.setItem(
                    row,
                    column,
                    item,
                )

    def open_loan_dialog(self) -> None:
        dialog = LoanDialog(self)

        if dialog.exec():
            self.load_loans()

    def open_selected_loan(
        self,
        row: int,
        _column: int,
    ) -> None:
        serial_item = self.table.item(row, 1)

        if serial_item is None:
            return

        dialog = LoanDialog(
            parent=self,
            initial_serial=serial_item.text(),
        )

        if dialog.exec():
            self.load_loans()

    def filter_table(self, text: str) -> None:
        search_text = text.strip().lower()

        for row in range(
            self.table.rowCount()
        ):
            values = []

            for column in range(
                self.table.columnCount()
            ):
                item = self.table.item(
                    row,
                    column,
                )

                if item:
                    values.append(
                        item.text().lower()
                    )

            self.table.setRowHidden(
                row,
                bool(search_text)
                and not any(
                    search_text in value
                    for value in values
                ),
            )

    @staticmethod
    def format_datetime(
        value: str | None,
    ) -> str:
        if not value:
            return ""

        try:
            date_value = datetime.fromisoformat(
                value
            )
            return date_value.strftime(
                "%d/%m/%Y %H:%M"
            )
        except ValueError:
            return value

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.load_loans()
