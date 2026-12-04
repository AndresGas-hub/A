from datetime import datetime
from ui.app_events import app_events
from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QCalendarWidget,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from repositories.dashboard_repository import DashboardRepository


class MetricCard(QFrame):
    def __init__(
        self,
        text: str,
        start_color: str,
        end_color: str,
        border_color: str,
    ) -> None:
        super().__init__()

        self.setObjectName("metricCard")
        self.setMinimumHeight(115)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        self.setStyleSheet(
        f"""
        QFrame#metricCard {{
            background: qlineargradient(
                x1: 0,
                y1: 0,
                x2: 1,
                y2: 0,
                stop: 0 {start_color},
                stop: 1 {end_color}
            );
            border: 4px solid {border_color};
            border-radius: 20px;
        }}
        """
)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 14)
        layout.setSpacing(6)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.value_label = QLabel("0")
        self.value_label.setObjectName("metricValue")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.value_label.setFixedSize(46, 46)

        text_label = QLabel(text)
        text_label.setObjectName("metricText")
        text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        text_label.setWordWrap(True)

        layout.addWidget(
            self.value_label,
            alignment=Qt.AlignmentFlag.AlignCenter,
        )
        layout.addWidget(text_label)

    def set_value(self, value: int) -> None:
        self.value_label.setText(str(value))


class DashboardPage(QWidget):
    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("dashboardPage")
        self.metric_cards = {}

        self.setup_ui()

        app_events.dashboard_changed.connect(
            self.load_data
        )

        self.load_data()

    def setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 25, 30, 25)
        main_layout.setSpacing(24)

        title = QLabel("Dashboard")
        title.setObjectName("pageTitle")

        main_layout.addWidget(title)
        main_layout.addLayout(self.create_metrics_layout())
        main_layout.addLayout(self.create_middle_layout())
        main_layout.addWidget(self.create_loans_section(), 1)

    def create_metrics_layout(self) -> QGridLayout:
        layout = QGridLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setHorizontalSpacing(14)
        layout.setVerticalSpacing(14)

        card_configuration = [
            (
                "loaned",
                "Herramientas\nen uso",
                "#806BFF",
                "#B3ABFF",
                "#8D7CFF",
            ),
            (
                "available",
                "Herramientas\ndisponibles",
                "#3D91FF",
                "#80D3EE",
                "#55A9F5",
            ),
            (
                "calibration",
                "Herramientas en\ncalibración",
                "#19BE08",
                "#92E791",
                "#58B65A",
            ),
            (
                "maintenance",
                "Herramientas en\nmantenimiento",
                "#FF8D27",
                "#FFD695",
                "#FFAE58",
            ),
            (
                "damaged",
                "Herramientas\ndañadas",
                "#FF3658",
                "#F69AA5",
                "#ED687B",
            ),
        ]

        for column, configuration in enumerate(card_configuration):
            key, text, start_color, end_color, border_color = configuration

            card = MetricCard(
                text,
                start_color,
                end_color,
                border_color,
            )

            self.metric_cards[key] = card

            layout.addWidget(card, 0, column)
            layout.setColumnStretch(column, 1)

        return layout

    def create_middle_layout(self) -> QHBoxLayout:
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(24)

        layout.addWidget(self.create_status_section(), 3)
        layout.addWidget(self.create_calendar_section(), 2)

        return layout

    def create_status_section(self) -> QFrame:
        section = QFrame()
        section.setObjectName("dashboardSection")
        section.setMinimumHeight(260)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(24, 18, 24, 18)
        layout.setSpacing(12)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        icon = QLabel("▣")
        icon.setObjectName("sectionIcon")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setFixedSize(32, 32)

        title = QLabel("Herramientas que requieren atención")
        title.setObjectName("sectionTitle")

        header_layout.addWidget(icon)
        header_layout.addWidget(title)
        header_layout.addStretch()

        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFrameShape(QFrame.Shape.HLine)

        information = QLabel(
            "Aquí se mostrarán las herramientas próximas a vencer "
            "cuando se agregue el control de calibraciones."
        )
        information.setObjectName("emptyMessage")
        information.setWordWrap(True)
        information.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addLayout(header_layout)
        layout.addWidget(separator)
        layout.addWidget(information, 1)

        return section

    def create_calendar_section(self) -> QFrame:
        section = QFrame()
        section.setObjectName("dashboardSection")
        section.setMinimumHeight(260)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(12, 12, 12, 12)

        calendar = QCalendarWidget()
        calendar.setObjectName("dashboardCalendar")
        calendar.setGridVisible(False)
        calendar.setNavigationBarVisible(True)
        calendar.setVerticalHeaderFormat(
            QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader
        )
        calendar.setHorizontalHeaderFormat(
            QCalendarWidget.HorizontalHeaderFormat.ShortDayNames
        )
        calendar.setSelectedDate(QDate.currentDate())
        calendar.setMinimumDate(QDate(2020, 1, 1))
        calendar.setMaximumDate(QDate(2100, 12, 31))

        weekend_format = calendar.weekdayTextFormat(
            Qt.DayOfWeek.Saturday
        )
        weekend_format.setForeground(QColor("#5E54D9"))

        calendar.setWeekdayTextFormat(
            Qt.DayOfWeek.Saturday,
            weekend_format,
        )
        calendar.setWeekdayTextFormat(
            Qt.DayOfWeek.Sunday,
            weekend_format,
        )

        layout.addWidget(calendar)

        return section

    def create_loans_section(self) -> QFrame:
        section = QFrame()
        section.setObjectName("dashboardSection")
        section.setMinimumHeight(250)

        layout = QVBoxLayout(section)
        layout.setContentsMargins(24, 18, 24, 20)
        layout.setSpacing(12)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        icon = QLabel("♧")
        icon.setObjectName("sectionIcon")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setFixedSize(32, 32)

        title = QLabel("Préstamos recientes")
        title.setObjectName("sectionTitle")

        header_layout.addWidget(icon)
        header_layout.addWidget(title)
        header_layout.addStretch()

        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFrameShape(QFrame.Shape.HLine)

        self.loans_table = QTableWidget(0, 4)
        self.loans_table.setObjectName("loansTable")
        self.loans_table.setHorizontalHeaderLabels(
            [
                "Empleado",
                "Herramienta",
                "Fecha",
                "Estado",
            ]
        )

        self.loans_table.verticalHeader().setVisible(False)
        self.loans_table.horizontalHeader().setVisible(False)
        self.loans_table.setShowGrid(False)
        self.loans_table.setSelectionMode(
            QTableWidget.SelectionMode.NoSelection
        )
        self.loans_table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.loans_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.loans_table.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.loans_table.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        header = self.loans_table.horizontalHeader()
        header.setSectionResizeMode(
            0,
            QHeaderView.ResizeMode.Stretch,
        )
        header.setSectionResizeMode(
            1,
            QHeaderView.ResizeMode.Stretch,
        )
        header.setSectionResizeMode(
            2,
            QHeaderView.ResizeMode.ResizeToContents,
        )
        header.setSectionResizeMode(
            3,
            QHeaderView.ResizeMode.ResizeToContents,
        )

        layout.addLayout(header_layout)
        layout.addWidget(separator)
        layout.addWidget(self.loans_table)
        layout.addStretch()

        return section

    def load_data(self) -> None:
        metrics = DashboardRepository.get_metrics()

        for key, card in self.metric_cards.items():
            card.set_value(metrics.get(key, 0))

        loans = DashboardRepository.get_recent_loans(limit=5)
        self.load_recent_loans(loans)

    def load_recent_loans(self, loans: list[dict]) -> None:
        self.loans_table.clearContents()
        self.loans_table.setRowCount(len(loans))

        for row, loan in enumerate(loans):
            employee_name = loan["employee_name"]
            tool_name = (
                f"{loan['tool_name']} "
                f"{loan['serial_number']}"
            )
            checkout_date = self.format_date(
                loan["checkout_at"]
            )
            status = (
                "Activo"
                if loan["is_active"] == 1
                else "Cerrado"
            )

            self.loans_table.setItem(
                row,
                0,
                QTableWidgetItem(employee_name),
            )
            self.loans_table.setItem(
                row,
                1,
                QTableWidgetItem(tool_name),
            )
            self.loans_table.setItem(
                row,
                2,
                QTableWidgetItem(checkout_date),
            )

            status_label = QLabel(status)
            status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

            if loan["is_active"] == 1:
                status_label.setObjectName("activeStatus")
            else:
                status_label.setObjectName("closedStatus")

            status_container = QWidget()
            status_layout = QHBoxLayout(status_container)
            status_layout.setContentsMargins(10, 4, 10, 4)
            status_layout.addWidget(status_label)

            self.loans_table.setCellWidget(
                row,
                3,
                status_container,
            )
            self.loans_table.setRowHeight(row, 38)

        minimum_height = max(120, (len(loans) * 38) + 10)
        self.loans_table.setFixedHeight(minimum_height)

    @staticmethod
    def format_date(date_text: str) -> str:
        try:
            date_value = datetime.fromisoformat(date_text)
            return date_value.strftime("%d/%m/%Y")
        except (TypeError, ValueError):
            return date_text or ""

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.load_data()

        
