from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, arabic_date


class PurchaseChecksScreen(BaseScreen):
    """شاشة شيكات المشتريات الصادرة (للعرض)."""

    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ── Header ─────────────────────────────────────────────────
        header = QHBoxLayout()
        
        # زر رجوع
        back_btn = QPushButton("رجوع")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(self._go_back)
        
        # العنوان
        title = QLabel(" شيكات المشتريات الصادرة (للعرض)")
        title.setStyleSheet("""
            QLabel {
                color: #3b82f6;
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

        # ── Table ──────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "رقم الشيك",
            "البنك",
            "تاريخ الاستحقاق",
            "الإذن",
            "المورد",
            "المبلغ"
        ])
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
                padding: 12px;
            }
            QHeaderView::section {
                background-color: #0f172a;
                color: #3b82f6;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #334155;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        # Stretch columns
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)  # الإذن
        hdr.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)  # المورد
        for i in [0, 1, 2, 5]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.table)

        # ── Refresh Button ─────────────────────────────────────────
        refresh_btn = QPushButton("تحديث")
        refresh_btn.setFixedHeight(45)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #64748b;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #475569; }
        """)
        refresh_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        refresh_btn.clicked.connect(self.refresh)
        layout.addWidget(refresh_btn)

    def _go_back(self):
        """الرجوع للشاشة الرئيسية."""
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        """تحديث البيانات وعرض الشيكات."""
        # هنا تجيب الشيكات من الداتابيز
        # checks = db_manager.get_purchase_checks()
        
        # بيانات تجريبية
        checks = []
        
        self.table.setRowCount(len(checks))

        for i, check in enumerate(checks):
            # رقم الشيك
            check_num = QTableWidgetItem(check.get("check_number", ""))
            check_num.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, check_num)

            # البنك
            bank = QTableWidgetItem(check.get("bank", ""))
            bank.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 1, bank)

            # تاريخ الاستحقاق
            due_date = arabic_date(check.get("due_date", "")) if check.get("due_date") else "-"
            date_item = QTableWidgetItem(due_date)
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 2, date_item)

            # الإذن
            permission = QTableWidgetItem(check.get("permission", ""))
            permission.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, permission)

            # المورد
            supplier = QTableWidgetItem(check.get("supplier_name", ""))
            supplier.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 4, supplier)

            # المبلغ
            amount = fmt_money(check.get("amount", 0))
            amount_item = QTableWidgetItem(amount)
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            amount_item.setForeground(QColor("#ef4444"))
            self.table.setItem(i, 5, amount_item)