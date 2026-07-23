from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QWidget
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, arabic_date


class SalesLogScreen(BaseScreen):
    """شاشة سجل فواتير المبيعات."""

    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ── Header ──────────────────────────────────────────────────
        header = QHBoxLayout()
        
        # زر رجوع
        back_btn = QPushButton("رجوع")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(self._go_back)
        
        # العنوان
        title = QLabel("سجل فواتير المبيعات")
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

        # ── Search Bar ─────────────────────────────────────────────
        search_widget = QWidget()
        search_widget.setStyleSheet("""
            QWidget {
                background-color: #1e293b;
                border-radius: 8px;
            }
        """)
        search_layout = QHBoxLayout(search_widget)
        search_layout.setContentsMargins(15, 10, 15, 10)

        # أيقونة بحث
        search_icon = QLabel("🔍")
        search_icon.setStyleSheet("font-size: 16px; background: transparent;")
        search_layout.addWidget(search_icon)

        # حقل البحث
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("ابحث برقم الفاتورة أو اسم المشروع...")
        self.search_edit.setStyleSheet("""
            QLineEdit {
                background-color: transparent;
                color: white;
                border: none;
                padding: 8px;
                font-size: 13px;
            }
        """)
        self.search_edit.textChanged.connect(self._filter_invoices)
        search_layout.addWidget(self.search_edit)

        layout.addWidget(search_widget)

        # ── Table ──────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "رقم الفاتورة",
            "المشروع/العميل",
            "تاريخ الصرف",
            "الإجمالي"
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
                color: #f59e0b;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #334155;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        # Stretch columns
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # المشروع/العميل
        for i in [0, 2, 3]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.table)

    def _filter_invoices(self, text):
        """تصفية الفواتير حسب البحث."""
        for row in range(self.table.rowCount()):
            invoice_num = self.table.item(row, 0)
            customer_name = self.table.item(row, 1)
            
            match = False
            if invoice_num and text.lower() in invoice_num.text().lower():
                match = True
            if customer_name and text.lower() in customer_name.text().lower():
                match = True
            
            self.table.setRowHidden(row, not match)

    def _go_back(self):
        """الرجوع للشاشة الرئيسية."""
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        """تحديث البيانات وعرض فواتير المبيعات."""
        invoices = db_manager.get_all_sales_invoices()
        self.table.setRowCount(len(invoices))

        for i, inv in enumerate(invoices):
            # رقم الفاتورة
            invoice_num = QTableWidgetItem(inv.get("invoice_number", ""))
            invoice_num.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, invoice_num)

            # المشروع/العميل
            customer = QTableWidgetItem(inv.get("customer_name") or "نقدي")
            customer.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 1, customer)

            # تاريخ الصرف
            date_str = arabic_date(inv.get("date", "")) if inv.get("date") else "-"
            date_item = QTableWidgetItem(date_str)
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 2, date_item)

            # الإجمالي
            total = fmt_money(inv.get("final_total", 0))
            total_item = QTableWidgetItem(total)
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, total_item)