from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, arabic_date


class ElectronicPaymentsScreen(BaseScreen):
    """شاشة المدفوعات الإلكترونية للموردين."""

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
        
        # العنوان مع أيقونة
        title = QLabel(" مدفوعات إلكترونية للموردين")
        title.setStyleSheet("""
            QLabel {
                color: #a855f7;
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
            "الإذن",
            "المورد",
            "المبلغ",
            "الطريقة",
            "التفاصيل 1",
            "التفاصيل 2"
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
                color: #a855f7;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #334155;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        # Stretch columns
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)  # التفاصيل 1
        hdr.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)  # التفاصيل 2
        for i in [0, 1, 2, 3]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.table)

        # ── Refresh Button ─────────────────────────────────────────
        refresh_btn = QPushButton("تحديث")
        refresh_btn.setFixedHeight(45)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #a855f7;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #9333ea; }
        """)
        refresh_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        refresh_btn.clicked.connect(self.refresh)
        layout.addWidget(refresh_btn)

    def _go_back(self):
        """الرجوع للشاشة الرئيسية."""
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        """تحديث البيانات وعرض المدفوعات الإلكترونية."""
        # هنا تجيب المدفوعات من الداتابيز
        # payments = db_manager.get_electronic_payments()
        
        # بيانات تجريبية
        payments = []
        
        self.table.setRowCount(len(payments))

        for i, payment in enumerate(payments):
            # الإذن
            permission = QTableWidgetItem(payment.get("permission", ""))
            permission.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, permission)

            # المورد
            supplier = QTableWidgetItem(payment.get("supplier_name", ""))
            supplier.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 1, supplier)

            # المبلغ
            amount = fmt_money(payment.get("amount", 0))
            amount_item = QTableWidgetItem(amount)
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            amount_item.setForeground(QColor("#22c55e"))
            self.table.setItem(i, 2, amount_item)

            # الطريقة
            method = QTableWidgetItem(payment.get("payment_method", ""))
            method.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, method)

            # التفاصيل 1
            details1 = QTableWidgetItem(payment.get("details1", ""))
            details1.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 4, details1)

            # التفاصيل 2
            details2 = QTableWidgetItem(payment.get("details2", ""))
            details2.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 5, details2)