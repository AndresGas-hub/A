from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ui.dashboard_page import DashboardPage
from ui.loans_page import LoansPage
from ui.history_page import HistoryPage

class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.navigation_buttons: list[QPushButton] = []

        self.setWindowTitle("Tool Control Center")
        self.setMinimumSize(1180, 720)
        self.resize(1360, 850)

        self.setup_ui()
  
        self.change_page(0)

    def setup_ui(self) -> None:
        central_widget = QWidget()

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = self.create_sidebar()

        self.pages = QStackedWidget()
        self.pages.setObjectName("pages")

        self.pages.addWidget(DashboardPage())

        from ui.tools_page import ToolsPage
        self.pages.addWidget(ToolsPage())

        self.pages.addWidget(LoansPage())

        self.pages.addWidget(HistoryPage())

        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.pages, 1)

        self.setCentralWidget(central_widget)

    def create_sidebar(self) -> QFrame:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(260)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(22, 35, 22, 28)
        layout.setSpacing(14)

        title = QLabel("Tool\nControl\nCenter")
        title.setObjectName("sidebarTitle")

        layout.addWidget(title)
        layout.addSpacing(25)

        menu_items = [
            ("Dashboard", 0),
            ("Herramientas", 1),
            ("Préstamos", 2),
            ("Historial", 3),
            ("Ipads",4)
        ]

        for text, page_index in menu_items:
            button = self.create_navigation_button(text, page_index)
            self.navigation_buttons.append(button)
            layout.addWidget(button)

        layout.addStretch()

        close_session_button = QPushButton("Cerrar sesión")
        close_session_button.setObjectName("logoutButton")
        close_session_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        close_session_button.setFixedHeight(48)
        close_session_button.clicked.connect(self.close)

        layout.addWidget(close_session_button)

        return sidebar

    def create_navigation_button(
        self,
        text: str,
        page_index: int,
    ) -> QPushButton:
        button = QPushButton(text)
        button.setObjectName("navigationButton")
        button.setCheckable(True)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setMinimumHeight(58)
        button.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        button.clicked.connect(
            lambda checked=False, index=page_index: self.change_page(index)
        )

        return button

    def create_placeholder_page(
        self,
        title_text: str,
        description_text: str,
    ) -> QWidget:
        page = QWidget()
        page.setObjectName("placeholderPage")

        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 35, 40, 35)
        layout.setSpacing(8)

        title = QLabel(title_text)
        title.setObjectName("pageTitle")

        description = QLabel(description_text)
        description.setObjectName("pageDescription")

        content = QFrame()
        content.setObjectName("contentCard")
        content.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        content_layout = QVBoxLayout(content)

        placeholder = QLabel("Contenido pendiente")
        placeholder.setObjectName("placeholderText")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)

        content_layout.addWidget(placeholder)

        layout.addWidget(title)
        layout.addWidget(description)
        layout.addSpacing(20)
        layout.addWidget(content)

        return page

    def change_page(self, page_index: int) -> None:
        self.pages.setCurrentIndex(page_index)

        for index, button in enumerate(self.navigation_buttons):
            button.setChecked(index == page_index)

