from datetime import datetime
from ui.app_events import app_events

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from repositories.tool_repository import ToolRepository
from ui.dialogs.tool_dialog import ToolDialog


class StatusBadge(QWidget):
    COLORS = {
        "Disponible": ("#4D91FF", False),
        "Calibracion": ("#52D33A", False),
        "Mantenimiento": ("#FFA447", False),
        "Danada": ("#FF687A", False),
        "Prestada": ("#9A8DFF", False),
        "Manufactura": ("#76AFFF", True),
    }

    DISPLAY_NAMES = {
        "Calibracion": "Calibración",
        "Danada": "Baja",
    }

    def __init__(
        self,
        status: str,
        is_loaned: bool,
    ) -> None:
        super().__init__()

        effective_status = "Prestada" if is_loaned else status
        display_name = self.DISPLAY_NAMES.get(
            effective_status,
            effective_status,
        )

        color, outlined = self.COLORS.get(
            effective_status,
            ("#BDBDBD", False),
        )

        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 0, 8, 0)
        layout.setSpacing(14)

        indicator = QFrame()
        indicator.setFixedSize(46, 22)

        if outlined:
            indicator.setStyleSheet(
                f"""
                QFrame {{
                    background-color: transparent;
                    border: 3px solid {color};
                    border-radius: 11px;
                }}
                """
            )
        else:
            indicator.setStyleSheet(
                f"""
                QFrame {{
                    background-color: {color};
                    border: none;
                    border-radius: 11px;
                }}
                """
            )

        text_label = QLabel(display_name)
        text_label.setObjectName("statusText")
        text_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft
            | Qt.AlignmentFlag.AlignVCenter
        )

        layout.addWidget(indicator)
        layout.addWidget(text_label, 1)


class ToolsPage(QWidget):
    COLUMN_PROPORTIONS = (2, 4, 3, 3)
    HEADER_SPACING = 2



    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("toolsPage")

        self.setup_ui()

        app_events.tools_changed.connect(
            self.load_tools
        )


    def setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(18)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(14)

        title = QLabel("Herramientas")
        title.setObjectName("pageTitle")

        self.btn_new = QPushButton("+  Nueva herramienta")
        self.btn_new.setObjectName("primaryButton")
        self.btn_new.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_new.clicked.connect(self.new_tool)

        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(self.btn_new)

        content = QFrame()
        content.setObjectName("pageSection")

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(24, 18, 24, 24)
        content_layout.setSpacing(14)

        section_header = QHBoxLayout()
        section_header.setSpacing(10)

        section_icon = QLabel("♧")
        section_icon.setObjectName("sectionIcon")
        section_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        section_title = QLabel("Registro de herramientas")
        section_title.setObjectName("sectionTitle")

        section_header.addWidget(section_icon)
        section_header.addWidget(section_title)
        section_header.addStretch()

        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFrameShape(QFrame.Shape.HLine)

        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchInput")
        self.search_input.setPlaceholderText(
            "Buscar por número de serie, nombre o fecha"
        )
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(self.filter_table)

        self.table_header = QWidget()
        self.table_header.setObjectName("tableHeader")

        table_header_layout = QHBoxLayout(self.table_header)
        table_header_layout.setContentsMargins(0, 0, 0, 0)
        table_header_layout.setSpacing(self.HEADER_SPACING)

        header_data = [
            ("Número de serie", 2),
            ("Nombre de herramienta", 4),
            ("Fecha próxima calibración", 3),
            ("Estatus", 3),
        ]

        for text, proportion in header_data:
            label = QLabel(text)
            label.setObjectName("tableHeaderItem")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            label.setFixedHeight(42)
            label.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )

            table_header_layout.addWidget(label, proportion)

        self.table = QTableWidget(0, 4)
        self.table.setObjectName("toolsTable")

        self.configure_table()

        content_layout.addLayout(section_header)
        content_layout.addWidget(separator)
        content_layout.addWidget(self.search_input)
        content_layout.addWidget(self.table_header)
        content_layout.addWidget(self.table)

        main_layout.addLayout(header_layout)
        main_layout.addWidget(content, 1)

    def configure_table(self) -> None:
        self.table.horizontalHeader().hide()
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(38)

        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(False)
        self.table.setWordWrap(False)
        self.table.setCornerButtonEnabled(False)
        
        self.table.cellDoubleClicked.connect(
            self.edit_tool
        )

        self.table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

  

    def update_column_widths(self) -> None:
        viewport_width = self.table.viewport().width()

        if viewport_width <= 0:
            return

        total_proportion = sum(
            self.COLUMN_PROPORTIONS
        )

        column_widths = [
            int(
                viewport_width
                * proportion
                / total_proportion
            )
            for proportion in self.COLUMN_PROPORTIONS
        ]

        column_widths[-1] += (
            viewport_width
            - sum(column_widths)
        )

        for column, width in enumerate(column_widths):
            self.table.setColumnWidth(
                column,
                width,
            )

    def load_tools(self) -> None:
        tools = ToolRepository.get_all()

        self.table.setUpdatesEnabled(False)
        self.table.clearContents()
        self.table.setRowCount(len(tools))

        for row, tool in enumerate(tools):
            serial_item = self.create_table_item(
                tool["serial_number"],
                Qt.AlignmentFlag.AlignLeft,
            )

            serial_item.setData(
                Qt.ItemDataRole.UserRole,
                tool["id"],
            )



            name_item = self.create_table_item(
                tool["name"],
                Qt.AlignmentFlag.AlignLeft,
            )

            calibration_item = self.create_table_item(
                self.format_date(
                    tool["next_calibration_date"]
                ),
                Qt.AlignmentFlag.AlignCenter,
            )

            self.table.setItem(row, 0, serial_item)
            self.table.setItem(row, 1, name_item)
            self.table.setItem(row, 2, calibration_item)

            status_badge = StatusBadge(
                status=tool["status"],
                is_loaned=bool(tool["is_loaned"]),
            )

            status_container = QWidget()
            status_container.setObjectName("statusContainer")

            status_layout = QHBoxLayout(status_container)
            status_layout.setContentsMargins(0, 0,0,  0)
            status_layout.setSpacing(0)

            status_layout.addWidget(status_badge)

            self.table.setCellWidget(
                row,
                3,
                status_container,
            )

        self.table.setUpdatesEnabled(True)

        QTimer.singleShot(
            0,
            self.update_column_widths,
        )

    

    @staticmethod
    def create_table_item(
        text: str,
        horizontal_alignment: Qt.AlignmentFlag,
    ) -> QTableWidgetItem:
        item = QTableWidgetItem(text)

        item.setTextAlignment(
            horizontal_alignment
            | Qt.AlignmentFlag.AlignVCenter
        )

        return item

    def filter_table(self, text: str) -> None:
        search_text = text.strip().lower()

        for row in range(self.table.rowCount()):
            values = []

            for column in range(3):
                item = self.table.item(row, column)

                if item is not None:
                    values.append(item.text().lower())

            matches = (
                not search_text
                or any(
                    search_text in value
                    for value in values
                )
            )

            self.table.setRowHidden(
                row,
                not matches,
            )

    def new_tool(self) -> None:
        dialog = ToolDialog(self)
        dialog.tool_saved.connect(self.load_tools)
        dialog.exec()

        if dialog.exec():
            self.load_tools()

    @staticmethod
    def format_date(
        date_text: str | None,
    ) -> str:
        if not date_text:
            return "Sin fecha"

        try:
            date_value = datetime.strptime(
                date_text,
                "%Y-%m-%d",
            )

            return date_value.strftime("%d/%m/%Y")
        except ValueError:
            return date_text

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)

        QTimer.singleShot(
            0,
            self.update_column_widths,
        )

    def showEvent(self, event) -> None:
        super().showEvent(event)

        self.load_tools()

        QTimer.singleShot(
            0,
            self.update_column_widths,
        )
        
    def edit_tool(
        self,
        row: int,
        _column: int,
    ) -> None:
        serial_item = self.table.item(row, 0)

        if serial_item is None:
            return

        tool_id = serial_item.data(
            Qt.ItemDataRole.UserRole
        )

        tool = next(
            (
                item
                for item in ToolRepository.get_all()
                if item["id"] == tool_id
            ),
            None,
        )

        if tool is None:
            return

        dialog = ToolDialog(
            parent=self,
            tool=tool,
        )

        dialog.tool_saved.connect(self.load_tools)
        dialog.exec()
