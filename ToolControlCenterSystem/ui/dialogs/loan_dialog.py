import sqlite3
from datetime import datetime
from PySide6.QtWidgets import QSizePolicy
from ui.app_events import app_events
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from repositories.loan_repository import LoanRepository


class LoanDialog(QDialog):
    def __init__(
        self,
        parent=None,
        initial_serial: str = "",
    ) -> None:
        super().__init__(parent)

        self.current_tool: dict | None = None
        self.current_loan: dict | None = None

        self.setObjectName("loanDialog")
        self.setWindowTitle("Registro de préstamo")
        self.setModal(True)
        self.setMinimumSize(620, 620)

        self.setup_ui()

        if initial_serial:
            self.serial_input.setText(initial_serial)
            self.search_tool()

    def setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(42, 34, 42, 32)
        main_layout.setSpacing(12)

        self.title_label = QLabel(
            "Registro de préstamo"
        )
        self.title_label.setObjectName("dialogTitle")

        serial_label = QLabel(
            "Número de serie de la herramienta:"
        )
        serial_label.setObjectName("dialogFieldLabel")

        serial_layout = QHBoxLayout()
        serial_layout.setSpacing(10)

        self.serial_input = QLineEdit()
        self.serial_input.setObjectName("dialogInput")
        self.serial_input.setPlaceholderText(
            "Ingresa o escanea el número de serie"
        )
        self.serial_input.setMinimumHeight(44)
        self.serial_input.returnPressed.connect(
            self.search_tool
        )

        self.search_button = QPushButton("Buscar")
        self.search_button.setObjectName(
            "dialogPrimaryButton"
        )
        self.search_button.setMinimumSize(100, 44)
        self.search_button.clicked.connect(
            self.search_tool
        )

        serial_layout.addWidget(self.serial_input, 1)
        serial_layout.addWidget(self.search_button)

        self.tool_information = QFrame()
        self.tool_information.setFixedHeight(125)
        self.tool_information.setObjectName(
            "loanInformationCard"
        )
        self.tool_information.setVisible(False)

        information_layout = QVBoxLayout(
            self.tool_information
        )
        information_layout.setContentsMargins(
            18,
            16,
            18,
            16,
        )
        information_layout.setSpacing(4)

        self.tool_name_label = QLabel()
        self.tool_name_label.setObjectName(
            "loanInformationTitle"
        )
        self.tool_name_label.setWordWrap(False)

        self.tool_name_label.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        self.tool_serial_label = QLabel()
        self.tool_status_label = QLabel()
        self.loan_employee_label = QLabel()
        self.loan_date_label = QLabel()

        for label in (
            self.tool_serial_label,
            self.tool_status_label,
            self.loan_employee_label,
            self.loan_date_label,
        ):
            label.setObjectName(
                "loanInformationText"
            )
            label.setWordWrap(True)

        information_layout.addWidget(
            self.tool_name_label
        )
        information_layout.addWidget(
            self.tool_serial_label
        )
        information_layout.addWidget(
            self.tool_status_label
        )
        information_layout.addWidget(
            self.loan_employee_label
        )
        information_layout.addWidget(
            self.loan_date_label
        )

        self.employee_container = QWidget()
        employee_layout = QVBoxLayout(
            self.employee_container
        )
        employee_layout.setContentsMargins(0, 0, 0, 0)
        employee_layout.setSpacing(6)

        employee_label = QLabel(
            "Número de empleado:"
        )
        employee_label.setObjectName(
            "dialogFieldLabel"
        )

        self.employee_input = QLineEdit()
        self.employee_input.setObjectName(
            "dialogInput"
        )
        self.employee_input.setPlaceholderText(
            "Ingresa o escanea el número de empleado"
        )
        self.employee_input.setMinimumHeight(44)

        employee_layout.addWidget(employee_label)
        employee_layout.addWidget(
            self.employee_input
        )

        observations_label = QLabel(
            "Observaciones:"
        )
        observations_label.setObjectName(
            "dialogFieldLabel"
        )

        self.observations_input = QTextEdit()
        self.observations_input.setObjectName(
            "dialogTextArea"
        )
        self.observations_input.setPlaceholderText(
            "Escribe alguna observación (opcional)"
        )
        self.observations_input.setFixedHeight(110)

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(16)
        buttons_layout.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.action_button = QPushButton(
            "Prestar y cerrar"
        )
        self.action_button.setObjectName(
            "dialogPrimaryButton"
        )
        self.action_button.setMinimumSize(145, 48)
        self.action_button.setEnabled(False)
        self.action_button.clicked.connect(
            self.execute_action
        )

        self.continue_button = QPushButton(
            "Prestar y continuar"
        )
        self.continue_button.setObjectName(
            "dialogPrimaryButton"
        )
        self.continue_button.setMinimumSize(150, 48)
        self.continue_button.setEnabled(False)
        self.continue_button.clicked.connect(
            self.execute_and_continue
        )

        close_button = QPushButton("Cerrar")
        close_button.setObjectName(
            "dialogSecondaryButton"
        )
        close_button.setMinimumSize(110, 48)
        close_button.clicked.connect(self.reject)

        buttons_layout.addWidget(
            self.action_button
        )
        buttons_layout.addWidget(
            self.continue_button
        )
        buttons_layout.addWidget(close_button)

        main_layout.addWidget(self.title_label)
        main_layout.addSpacing(6)
        main_layout.addWidget(serial_label)
        main_layout.addLayout(serial_layout)
        main_layout.addWidget(
            self.tool_information
        )
        main_layout.addWidget(
            self.employee_container
        )
        main_layout.addWidget(
            observations_label
        )
        main_layout.addWidget(
            self.observations_input
        )
        main_layout.addStretch()
        main_layout.addLayout(buttons_layout)

        self.employee_container.setVisible(False)

    def search_tool(self) -> None:
        serial_number = (
            self.serial_input.text().strip()
        )

        if not serial_number:
            QMessageBox.warning(
                self,
                "Número de serie requerido",
                "Capture el número de serie "
                "de la herramienta.",
            )
            self.serial_input.setFocus()
            return

        try:
            tool = (
                LoanRepository.find_tool_by_serial(
                    serial_number
                )
            )
        except sqlite3.Error as error:
            QMessageBox.critical(
                self,
                "Error de base de datos",
                str(error),
            )
            return

        if tool is None:
            self.clear_tool_information()

            QMessageBox.warning(
                self,
                "Herramienta no encontrada",
                "No existe una herramienta con "
                "ese número de serie.",
            )
            self.serial_input.selectAll()
            self.serial_input.setFocus()
            return

        self.current_tool = tool

        try:
            self.current_loan = (
                LoanRepository
                .get_active_loan_by_tool(
                    tool["id"]
                )
            )
        except sqlite3.Error as error:
            QMessageBox.critical(
                self,
                "Error de base de datos",
                str(error),
            )
            return

        self.show_tool_information()

    def show_tool_information(self) -> None:
        if self.current_tool is None:
            return

        tool = self.current_tool

        self.tool_name_label.setText(
            tool["name"]
        )
        self.tool_name_label.adjustSize()
        self.tool_serial_label.setText(
            f"Número de serie: "
            f"{tool['serial_number']}"
        )

        if self.current_loan is not None:
            loan = self.current_loan

            self.setWindowTitle(
                "Registro de devolución"
            )
            self.title_label.setText(
                "Registro de devolución"
            )
            self.tool_status_label.setText(
                "Estado: Prestada"
            )
            self.loan_employee_label.setText(
                f"Número de empleado: "
                f"{loan['employee_number']}"
            )
            self.loan_date_label.setText(
                f"Fecha de préstamo: "
                f"{self.format_datetime(loan['checkout_at'])}"
            )

            self.employee_container.setVisible(
                False
            )

            self.action_button.setText(
                "Devolver y cerrar"
            )
            self.continue_button.setText(
                "Devolver y continuar"
            )

            self.action_button.setEnabled(True)
            self.continue_button.setEnabled(True)

        else:
            self.setWindowTitle(
                "Registro de préstamo"
            )
            self.title_label.setText(
                "Registro de préstamo"
            )

            self.tool_status_label.setText(
                f"Estado: "
                f"{self.format_status(tool['status'])}"
            )
            self.loan_employee_label.clear()
            self.loan_date_label.clear()

            can_be_loaned = (
                bool(tool["is_active"])
                and not bool(tool["is_loaned"])
                and tool["status"] == "Disponible"
            )

            self.employee_container.setVisible(
                can_be_loaned
            )

            self.action_button.setText(
                "Prestar y cerrar"
            )
            self.continue_button.setText(
                "Prestar y continuar"
            )

            self.action_button.setEnabled(
                can_be_loaned
            )
            self.continue_button.setEnabled(
                can_be_loaned
            )

            if can_be_loaned:
                self.employee_input.setFocus()
            elif not bool(tool["is_active"]):
                self.tool_status_label.setText(
                    "Estado: Herramienta inactiva"
                )
            elif bool(tool["is_loaned"]):
                self.tool_status_label.setText(
                    "Estado: Préstamo inconsistente"
                )

        self.tool_information.setVisible(True)

    def execute_action(self) -> None:
        if self.process_action():
            self.accept()

    def execute_and_continue(self) -> None:
        if not self.process_action():
            return

        self.reset_form()
        self.serial_input.setFocus()

    def process_action(self) -> bool:
        if self.current_tool is None:
            QMessageBox.warning(
                self,
                "Herramienta requerida",
                "Primero busque una herramienta.",
            )
            return False

        observations = (
            self.observations_input
            .toPlainText()
            .strip()
        )

        try:
            if self.current_loan is not None:
                LoanRepository.return_tool(
                    loan_id=self.current_loan["id"],
                    observations=observations,
                )
                app_events.tools_changed.emit()
                app_events.loans_changed.emit()
                app_events.history_changed.emit()
                app_events.dashboard_changed.emit()

                QMessageBox.information(
                    self,
                    "Devolución registrada",
                    "La devolución se registró "
                    "correctamente.",
                )
            else:
                employee_number = (
                    self.employee_input
                    .text()
                    .strip()
                )

                if not employee_number:
                    QMessageBox.warning(
                        self,
                        "Número de empleado requerido",
                        "Capture el número de empleado.",
                    )
                    self.employee_input.setFocus()
                    return False

                LoanRepository.create_loan(
                    tool_id=self.current_tool["id"],
                    employee_number=employee_number,
                    observations=observations,
                )
                app_events.tools_changed.emit()
                app_events.loans_changed.emit()
                app_events.dashboard_changed.emit()

                QMessageBox.information(
                    self,
                    "Préstamo registrado",
                    "El préstamo se registró "
                    "correctamente.",
                )

        except (sqlite3.Error, ValueError) as error:
            QMessageBox.critical(
                self,
                "No se pudo completar la operación",
                str(error),
            )
            return False

        return True

    def reset_form(self) -> None:
        self.current_tool = None
        self.current_loan = None

        self.serial_input.clear()
        self.employee_input.clear()
        self.observations_input.clear()

        self.tool_information.setVisible(False)
        self.employee_container.setVisible(False)

        self.action_button.setEnabled(False)
        self.continue_button.setEnabled(False)

        self.setWindowTitle(
            "Registro de préstamo"
        )
        self.title_label.setText(
            "Registro de préstamo"
        )

    def clear_tool_information(self) -> None:
        self.current_tool = None
        self.current_loan = None
        self.tool_information.setVisible(False)
        self.employee_container.setVisible(False)
        self.action_button.setEnabled(False)
        self.continue_button.setEnabled(False)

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

    @staticmethod
    def format_status(status: str) -> str:
        display_names = {
            "Calibracion": "Calibración",
            "Danada": "Dañada",
        }

        return display_names.get(
            status,
            status,
        )
