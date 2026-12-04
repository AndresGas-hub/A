import sys
from config.settings import FONT_PATH, FONTS_DIR

from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import (
    QApplication,
    QMessageBox,
)

from config.settings import APP_NAME, FONT_PATH
from database.schema import initialize_database
from ui.main_window import MainWindow



def load_application_font(app: QApplication) -> None:
    QFontDatabase.addApplicationFont(
        str(FONTS_DIR / "InstrumentSans-Regular.ttf")
    )

    QFontDatabase.addApplicationFont(
        str(FONTS_DIR / "InstrumentSans-SemiBold.ttf")
    )

    QFontDatabase.addApplicationFont(
        str(FONTS_DIR / "InstrumentSans-Bold.ttf")
    )

    font_id = QFontDatabase.addApplicationFont(
        str(FONT_PATH)
    )

    if font_id == -1:
        app.setFont(QFont("Segoe UI", 11))
        return

    families = QFontDatabase.applicationFontFamilies(
        font_id
    )

    print(families)

    app.setFont(
        QFont(families[0], 11)
    )


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    load_application_font(app)
    with open(
        "ui/styles/app.qss",
        "r",
        encoding="utf-8"
    ) as file:
        app.setStyleSheet(file.read())

    

    try:
        from config.settings import DATABASE_PATH, DATA_DIR

        print("DATA_DIR =", DATA_DIR)
        print("DATABASE_PATH =", DATABASE_PATH)
        print("FONT_PATH =", FONT_PATH)
        print("FONT EXISTS =", FONT_PATH.exists())
        initialize_database()
    except Exception as error:
        print(type(error))
        print(error)
        raise


    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())