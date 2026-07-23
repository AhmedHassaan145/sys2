from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QWidget, QGroupBox,
    QGridLayout, QScrollArea
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, info, error


class InventoryScreen(BaseScreen):
    """شاشة جرد المخزن."""

    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self.current_view = "categories"  # categories أو products
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ── Header ─────────────────────────────────────────────────
        header = QHBoxLayout()
        
        # زرار رجوع
        back_btn = QPushButton("رجوع")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(self._go_back)
        
        # العنوان
        title = QLabel("جرد المخزن")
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

        # ── Category Selection (في البداية) ──────────────────────
        self.category_widget = QWidget()
        category_layout = QVBoxLayout(self.category_widget)
        category_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        select_label = QLabel("اختر القسم")
        select_label.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 18px;
                font-weight: bold;
                background: transparent;
            }
        """)
        select_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        category_layout.addWidget(select_label)

        # زرار عرض الكل
        show_all_btn = QPushButton("عرض الكل 📦")
        show_all_btn.setFixedSize(150, 100)
        show_all_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: none;
                border-radius: 12px;
            }
            QPushButton:hover { background-color: #2563eb; }
        """)
        show_all_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        show_all_btn.clicked.connect(self._show_all_products)
        category_layout.addWidget(show_all_btn)

        layout.addWidget(self.category_widget)

        # ── Products View (مخفي في البداية) ───────────────────────
        self.products_widget = QWidget()
        products_layout = QVBoxLayout(self.products_widget)
        products_layout.setContentsMargins(0, 0, 0, 0)

        # ── Search Bar ─────────────────────────────────────────
        search_widget = QWidget()
        search_widget.setStyleSheet("background-color: #334155; border-radius: 8px;")
        search_layout = QHBoxLayout(search_widget)
        search_layout.setContentsMargins(15, 10, 15, 10)

        # زرار رجوع للأقسام
        back_to_categories = QPushButton("رجوع للأقسام")
        back_to_categories.setStyleSheet("""
            QPushButton {
                background-color: #64748b;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
            }
            QPushButton:hover { background-color: #475569; }
        """)
        back_to_categories.clicked.connect(self._back_to_categories)
        search_layout.addWidget(back_to_categories)

        # حقل البحث
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("ابحث بالكود أو اسم المنتج...")
        self.search_edit.setStyleSheet("""
            QLineEdit {
                background-color: transparent;
                color: white;
                border: none;
                padding: 8px;
                font-size: 13px;
            }
        """)
        self.search_edit.textChanged.connect(self._filter_products)
        search_layout.addWidget(self.search_edit)

        products_layout.addWidget(search_widget)

        # ── Table ──────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "الكود",
            "الاسم",
            "القسم",
            "الوحدة",
            "الكمية",
            "شراء",
            "بيع",
            "إجمالي القيمة",
            "حد الطلب (تنبيه)",
            "الملاحظات"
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
                padding: 10px;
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
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # الاسم
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # القسم
        for i in range(10):
            if i not in [1, 2]:
                hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        products_layout.addWidget(self.table)

        # ── Bottom Info ────────────────────────────────────────
        info_label = QLabel(" معلومة: يمكنك كتابة رقم 'حد الطلب' مباشرة في الجدول وسيتم حفظه فوراً")
        info_label.setStyleSheet("""
            QLabel {
                color: #22c55e;
                font-size: 12px;
                background: transparent;
                padding: 5px;
            }
        """)
        products_layout.addWidget(info_label)

        self.products_widget.setVisible(False)
        layout.addWidget(self.products_widget)

    def _show_all_products(self):
        """عرض كل المنتجات."""
        self.current_view = "products"
        self.category_widget.setVisible(False)
        self.products_widget.setVisible(True)
        self.refresh()

    def _back_to_categories(self):
        """الرجوع لاختيار القسم."""
        self.current_view = "categories"
        self.category_widget.setVisible(True)
        self.products_widget.setVisible(False)

    def _filter_products(self, text):
        """تصفية المنتجات حسب البحث."""
        for row in range(self.table.rowCount()):
            code_item = self.table.item(row, 0)
            name_item = self.table.item(row, 1)
            
            match = False
            if code_item and text.lower() in code_item.text().lower():
                match = True
            if name_item and text.lower() in name_item.text().lower():
                match = True
            
            self.table.setRowHidden(row, not match)

    def _go_back(self):
        """الرجوع للشاشة الرئيسية."""
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        """تحديث البيانات وعرض المنتجات."""
        if self.current_view != "products":
            return

        products = db_manager.get_all_products()
        self.table.setRowCount(len(products))

        for i, product in enumerate(products):
            # الكود
            code_item = QTableWidgetItem(str(product.get("code", "")))
            code_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, code_item)

            # الاسم
            name_item = QTableWidgetItem(product.get("name", ""))
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 1, name_item)

            # القسم
            category = product.get("category_name") or "-"
            category_item = QTableWidgetItem(category)
            category_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 2, category_item)

            # الوحدة
            unit = product.get("unit", "قطعة")
            unit_item = QTableWidgetItem(unit)
            unit_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, unit_item)

            # الكمية
            qty = str(product.get("quantity", "0"))
            qty_item = QTableWidgetItem(qty)
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 4, qty_item)

            # سعر الشراء
            buy_price = fmt_money(product.get("cost_price", 0))
            buy_item = QTableWidgetItem(buy_price)
            buy_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 5, buy_item)

            # سعر البيع
            sell_price = fmt_money(product.get("sell_price", 0))
            sell_item = QTableWidgetItem(sell_price)
            sell_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 6, sell_item)

            # إجمالي القيمة
            total = fmt_money(product.get("cost_price", 0) * product.get("quantity", 0))
            total_item = QTableWidgetItem(total)
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 7, total_item)

            # حد الطلب
            min_qty = str(product.get("min_quantity", "0"))
            min_item = QTableWidgetItem(min_qty)
            min_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 8, min_item)

            # الملاحظات
            notes = product.get("notes") or "-"
            notes_item = QTableWidgetItem(notes)
            notes_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 9, notes_item)