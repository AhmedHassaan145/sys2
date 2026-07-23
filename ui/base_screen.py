from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QAbstractItemView, QSizePolicy
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor


class BaseScreen(QWidget):
    def __init__(self, user):
        super().__init__()
        self.current_user = user

    def make_header_bar(self, title, buttons=None):
        bar = QHBoxLayout()
        bar.setContentsMargins(0, 0, 0, 0)
        title_lbl = QLabel(title)
        title_lbl.setObjectName("section_label")
        title_lbl.setStyleSheet("color: #f59e0b; font-size: 17px; font-weight: bold;")
        bar.addStretch()
        bar.addWidget(title_lbl)
        if buttons:
            for btn in reversed(buttons):
                bar.insertWidget(0, btn)
        return bar

    def make_table(self, columns, stretch_col=None):
        table = QTableWidget()
        table.setColumnCount(len(columns))
        table.setHorizontalHeaderLabels(columns)
        table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.setShowGrid(True)
        table.verticalHeader().setDefaultSectionSize(36)
        header = table.horizontalHeader()
        header.setMinimumHeight(38)
        for i in range(len(columns)):
            if stretch_col is not None and i == stretch_col:
                header.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
            else:
                header.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        return table

    def make_separator(self):
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #1a1d28;")
        return sep

    def make_btn(self, label, color="default"):
        btn = QPushButton(label)
        btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        if color == "green":
            btn.setObjectName("btn_green")
        elif color == "red":
            btn.setObjectName("btn_red")
        elif color == "blue":
            btn.setObjectName("btn_blue")
        elif color == "orange":
            btn.setObjectName("btn_orange")
        elif color == "gold":
            btn.setObjectName("btn_gold")
        return btn

    def set_table_item(self, table, row, col, text, align=Qt.AlignmentFlag.AlignCenter):
        item = QTableWidgetItem(str(text) if text is not None else "")
        item.setTextAlignment(align)
        table.setItem(row, col, item)

    def make_stat_card(self, title, value, color="#f59e0b"):
        widget = QWidget()
        widget.setObjectName("card")
        widget.setStyleSheet("""
            QWidget#card {
                background-color: #161820;
                border-radius: 10px;
                border: 1px solid #1a1d28;
            }
        """)
        widget.setMinimumHeight(72)
        vl = QVBoxLayout(widget)
        vl.setContentsMargins(14, 8, 14, 8)
        vl.setSpacing(4)
        t = QLabel(title)
        t.setStyleSheet("color: #94a3b8; font-size: 12px;")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        v = QLabel(value)
        v.setStyleSheet(f"color: {color}; font-size: 17px; font-weight: bold;")
        v.setAlignment(Qt.AlignmentFlag.AlignCenter)
        vl.addWidget(t)
        vl.addWidget(v)
        return {"widget": widget, "label": v}

    def make_empty_state(self, message="لا توجد بيانات"):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon = QLabel("📭")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setStyleSheet("font-size: 48px; color: #333;")
        msg = QLabel(message)
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msg.setStyleSheet("color: #555; font-size: 14px;")
        layout.addWidget(icon)
        layout.addWidget(msg)
        return widget

    def make_action_buttons(self, buttons_config):
        """buttons_config: list of (label, color, callback)"""
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(4)
        for label, color, callback in buttons_config:
            btn = QPushButton(label)
            btn.setObjectName(f"btn_{color}")
            btn.setFixedHeight(28)
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.clicked.connect(callback)
            layout.addWidget(btn)
        return widget

    def refresh(self):
        pass
