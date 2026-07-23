from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QWidget, QGroupBox
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor

from ui.base_screen import BaseScreen


class CodesListScreen(BaseScreen):
    """شاشة قائمة الأكواد."""

    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ── Header مع زرار الرجوع ─────────────────────────────────
        header = QHBoxLayout()
        
        # زرار رجوع
        back_btn = QPushButton("رجوع")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(self._go_back)
        
        # العنوان
        title = QLabel("قائمة الأكواد")
        title.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }
        """)
        
        header.addWidget(back_btn)
        header.addStretch()
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        # ── Search Bar ───────────────────────────────────────────
        search_widget = QWidget()
        search_layout = QHBoxLayout(search_widget)
        search_layout.setContentsMargins(0, 0, 0, 0)
        search_layout.setSpacing(10)

        # زرار إضافة
        add_btn = QPushButton("إضافة")
        add_btn.setFixedHeight(36)
        add_btn.setFixedWidth(60)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #22c55e;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #16a34a; }
        """)
        add_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        search_layout.addWidget(add_btn)

        # كود
        self.code_edit = QLineEdit()
        self.code_edit.setPlaceholderText("كود المنتج")
        self.code_edit.setStyleSheet("""
            QLineEdit {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 6px;
                padding: 6px 12px;
            }
        """)
        search_layout.addWidget(QLabel("كود:"))
        search_layout.addWidget(self.code_edit)

        # اسم
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("اسم المنتج")
        self.name_edit.setStyleSheet("""
            QLineEdit {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 6px;
                padding: 6px 12px;
            }
        """)
        search_layout.addWidget(QLabel("اسم:"))
        search_layout.addWidget(self.name_edit)

        search_layout.addStretch()

        layout.addWidget(search_widget)

        # ── Table ──────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["الكود", "الاسم", "القسم"])
        self.table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #1e293b;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
            }
            QTableWidget::item {
                padding: 10px;
            }
            QHeaderView::section {
                background-color: #0f172a;
                color: #f59e0b;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #334155;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        # Stretch columns
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # الاسم
        for i in [0, 2]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.table)

        # ── Bottom Button ─────────────────────────────────────────
        bottom_widget = QWidget()
        bottom_widget.setStyleSheet("""
            QWidget {
                background-color: #a855f7;
                border-radius: 8px;
            }
        """)
        bottom_widget.setFixedHeight(45)
        bottom_layout = QHBoxLayout(bottom_widget)
        bottom_layout.setContentsMargins(0, 0, 0, 0)

        # زر تحديث
        update_btn = QPushButton("تحديث")
        update_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 0.1); }
        """)
        update_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        update_btn.clicked.connect(self.refresh)
        bottom_layout.addWidget(update_btn)

        layout.addWidget(bottom_widget)

    def _go_back(self):
        """الرجوع للشاشة الرئيسية."""
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        """تحديث البيانات."""
        pass