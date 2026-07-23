from datetime import datetime
from PyQt6.QtWidgets import QMessageBox, QWidget
from PyQt6.QtCore import Qt


def fmt_money(value):
    try:
        return f"{float(value):,.2f}"
    except (ValueError, TypeError):
        return "0.00"


def today_str():
    return datetime.now().strftime("%Y-%m-%d")


def now_display():
    return datetime.now().strftime("%Y-%m-%d | %I:%M:%S %p")


def arabic_date(date_str):
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d")
        return d.strftime("%d/%m/%Y")
    except Exception:
        return date_str


def confirm(parent, title, message):
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(message)
    box.setStandardButtons(
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
    )
    box.setDefaultButton(QMessageBox.StandardButton.No)
    box.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    yes_btn = box.button(QMessageBox.StandardButton.Yes)
    no_btn = box.button(QMessageBox.StandardButton.No)
    if yes_btn:
        yes_btn.setText("نعم")
    if no_btn:
        no_btn.setText("لا")
    return box.exec() == QMessageBox.StandardButton.Yes


def info(parent, title, message):
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(message)
    box.setIcon(QMessageBox.Icon.Information)
    box.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    box.exec()


def warn(parent, title, message):
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(message)
    box.setIcon(QMessageBox.Icon.Warning)
    box.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    box.exec()


def error(parent, title, message):
    box = QMessageBox(parent)
    box.setWindowTitle(title)
    box.setText(message)
    box.setIcon(QMessageBox.Icon.Critical)
    box.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
    box.exec()
