from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QWidget, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, arabic_date


class PurchaseLogScreen(BaseScreen):
    """شاشة سجل المشتريات (ملخص الموردين)."""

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
        title = QLabel("سجل المشتريات (ملخص الموردين)")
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
        self.search_edit.setPlaceholderText("ابحث باسم المورد للوصول للفواتير...")
        self.search_edit.setStyleSheet("""
            QLineEdit {
                background-color: transparent;
                color: white;
                border: none;
                padding: 8px;
                font-size: 13px;
            }
        """)
        self.search_edit.textChanged.connect(self._filter_suppliers)
        search_layout.addWidget(self.search_edit)

        layout.addWidget(search_widget)

        # ── Table ───────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "اسم المورد",
            "عدد الفواتير",
            "إجمالي التعاملات",
            "تاريخ آخر فاتورة"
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
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)  # اسم المورد
        for i in [1, 2, 3]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        layout.addWidget(self.table)

        # ── Bottom Tip ─────────────────────────────────────────────
        tip_widget = QWidget()
        tip_widget.setStyleSheet("""
            QWidget {
                background-color: #fbbf24;
                border-radius: 8px;
            }
        """)
        tip_widget.setFixedHeight(40)
        tip_layout = QHBoxLayout(tip_widget)
        tip_layout.setContentsMargins(15, 5, 15, 5)

        # أيقونة لمبة
        bulb_icon = QLabel("💡")
        bulb_icon.setStyleSheet("font-size: 20px; background: transparent;")
        tip_layout.addWidget(bulb_icon)

        # نص التلميح
        tip_text = QLabel("تلميح: اضغط مرتين على اسم المورد لعرض فواتيره بشكل منفصل أو مجمع")
        tip_text.setStyleSheet("""
            QLabel {
                color: #1e293b;
                font-size: 13px;
                background: transparent;
                font-weight: bold;
            }
        """)
        tip_layout.addWidget(tip_text)
        tip_layout.addStretch()

        layout.addWidget(tip_widget)

    def _filter_suppliers(self, text):
        """تصفية الموردين حسب البحث."""
        for row in range(self.table.rowCount()):
            name_item = self.table.item(row, 0)
            if name_item:
                match = text.lower() in name_item.text().lower()
                self.table.setRowHidden(row, not match)

    def _go_back(self):
        """الرجوع للشاشة الرئيسية."""
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        """تحديث البيانات وعرض الموردين."""
        suppliers = db_manager.get_all_suppliers()
        self.table.setRowCount(len(suppliers))

        for i, supplier in enumerate(suppliers):
            # اسم المورد
            name_item = QTableWidgetItem(supplier["name"])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 0, name_item)

            # عدد الفواتير (هنا تحتاج تجيب البيانات من الداتابيز)
            invoice_count = 0  # db_manager.get_supplier_invoice_count(supplier["id"])
            count_item = QTableWidgetItem(str(invoice_count))
            count_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 1, count_item)

            # إجمالي التعاملات
            total_amount = 0.0  # db_manager.get_supplier_total(supplier["id"])
            total_item = QTableWidgetItem(fmt_money(total_amount))
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            total_item.setForeground(QColor("#22c55e"))
            self.table.setItem(i, 2, total_item)

            # تاريخ آخر فاتورة
            last_date = "-"  # db_manager.get_supplier_last_invoice_date(supplier["id"])
            date_item = QTableWidgetItem(last_date)
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, date_item)