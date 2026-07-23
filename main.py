import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QLocale
from PyQt6.QtGui import QFont, QIcon

from database.db_manager import initialize_database
from utils.styles import DARK_THEME
from ui.login_window import LoginWindow
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("EL ASLY SYSTEM")
    app.setApplicationVersion("2.0")

    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

    font = QFont("Segoe UI", 10)
    app.setFont(font)

    icon_path = os.path.join(os.path.dirname(__file__), "logo.png")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    app.setStyleSheet(DARK_THEME)

    initialize_database()

    login = LoginWindow()
    if login.exec() != LoginWindow.DialogCode.Accepted:
        sys.exit(0)

    user = login.logged_user
    if not user:
        sys.exit(0)

    window = MainWindow(user)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
