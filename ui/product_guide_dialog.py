from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QLineEdit, QHeaderView,
    QAbstractItemView, QWidget, QScrollArea, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QCursor

from database import db_manager
from utils.helpers import fmt_money


class ProductGuideDialog(QDialog):
    """دليل الأصناف - نافذة منبثقة لاختيار المنتجات."""
    
    product_selected = pyqtSignal(dict)  # signal لما تختار منتج

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("دليل الأصناف")
        self.setModal(True)
        self.setMinimumWidth(900)
        self.setMinimumHeight(600)
        self.products = []
        self.filtered_products = []
        self._build_ui()
        self._load_products()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ─ Header ───────────────────────────────────────────────
        header_layout = QHBoxLayout()
        
        title = QLabel("🔍 بحث وتحديد الأصناف")
        title.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 20px;
                font-weight: bold;
            }
        """)
        header_layout.addWidget(title)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        # ── Search Bar ──────────────────────────────────────────
        search_layout = QHBoxLayout()
        
        search_label = QLabel("ابحث...")
        search_label.setStyleSheet("color: #94a3b8; font-size: 13px;")
        search_layout.addWidget(search_label)
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("ابحث... أو اكتب اسم منتج جديد واضغط Enter للإضافة")
        self.search_edit.setStyleSheet("""
            QLineEdit {
                background-color: #1e293b;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                padding: 10px 15px;
                font-size: 14px;
            }
            QLineEdit:focus {
                border-color: #f59e0b;
            }
        """)
        self.search_edit.textChanged.connect(self._filter_products)
        self.search_edit.returnPressed.connect(self._add_new_product)
        search_layout.addWidget(self.search_edit)
        
        layout.addLayout(search_layout)

        # ── Main Content ────────────────────────────────────────
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        main_layout.setSpacing(15)

        # ── الجدول (يسار) ──────────────────────────────────
        table_widget = QWidget()
        table_layout = QVBoxLayout(table_widget)
        table_layout.setContentsMargins(0, 0, 0, 0)

        # عنوان الجدول
        table_title = QLabel("قائمة المنتجات")
        table_title.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 14px;
                font-weight: bold;
                background-color: #1e293b;
                padding: 8px;
                border-radius: 6px;
            }
        """)
        table_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        table_layout.addWidget(table_title)

        # الجدول
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "الكود", "اسم الصنف", "الوحدة", "الرصيد", "السعر", "إجراء"
        ])
        self.table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #0f172a;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
            }
            QTableWidget::item {
                padding: 10px;
            }
            QHeaderView::section {
                background-color: #1e293b;
                color: #f59e0b;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #334155;
                font-weight: bold;
                font-size: 13px;
            }
            QTableWidget::item:selected {
                background-color: #3b82f6;
            }
        """)
        
        # Stretch columns
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # اسم الصنف
        for i in [0, 2, 3, 4, 5]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        # Double click
        self.table.doubleClicked.connect(self._on_product_double_click)

        table_layout.addWidget(self.table)
        main_layout.addWidget(table_widget, 1)

        # ─ الأقسام (يمين) ────────────────────────────────────
        categories_widget = QWidget()
        categories_layout = QVBoxLayout(categories_widget)
        categories_layout.setContentsMargins(0, 0, 0, 0)

        categories_title = QLabel("الأقسام")
        categories_title.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 14px;
                font-weight: bold;
                background-color: #1e293b;
                padding: 8px;
                border-radius: 6px;
            }
        """)
        categories_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        categories_layout.addWidget(categories_title)

        # زرار الكل
        all_btn = QPushButton("الكل")
        all_btn.setStyleSheet("""
            QPushButton {
                background-color: #f59e0b;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 10px;
            }
            QPushButton:hover { background-color: #d97706; }
        """)
        all_btn.clicked.connect(self._show_all_products)
        categories_layout.addWidget(all_btn)

        # Scroll area للأقسام
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        self.categories_container = QWidget()
        self.categories_layout = QVBoxLayout(self.categories_container)
        self.categories_layout.setSpacing(8)
        
        scroll.setWidget(self.categories_container)
        categories_layout.addWidget(scroll)

        main_layout.addWidget(categories_widget)

        layout.addWidget(main_widget)

        # ── Bottom Info ────────────────────────────────────────
        info_label = QLabel("💡 اضغط مرتين على المنتج لاختياره مباشرة")
        info_label.setStyleSheet("""
            QLabel {
                color: #fbbf24;
                font-size: 12px;
                background: transparent;
                padding: 5px;
            }
        """)
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info_label)

    def _load_products(self):
        """تحميل المنتجات من الداتابيز."""
        self.products = db_manager.get_all_products()
        self.filtered_products = self.products.copy()
        self._update_table()
        self._load_categories()

    def _load_categories(self):
        """تحميل الأزرار للأقسام."""
        # تنظيف الأزرار القديمة
        while self.categories_layout.count() > 0:
            item = self.categories_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # زرار الكل
        all_btn = QPushButton("الكل")
        all_btn.setStyleSheet("""
            QPushButton {
                background-color: #f59e0b;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 10px;
            }
            QPushButton:hover { background-color: #d97706; }
        """)
        all_btn.clicked.connect(self._show_all_products)
        self.categories_layout.addWidget(all_btn)

        # جلب الأقسام
        categories = db_manager.get_categories()
        for cat in categories:
            btn = QPushButton(cat["name"])
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #3b82f6;
                    color: white;
                    border: none;
                    border-radius: 6px;
                    padding: 8px;
                    text-align: right;
                }
                QPushButton:hover { background-color: #2563eb; }
            """)
            btn.clicked.connect(lambda checked, c=cat: self._filter_by_category(c))
            self.categories_layout.addWidget(btn)

    def _filter_products(self, text):
        """تصفية المنتجات حسب البحث."""
        search_text = text.lower().strip()
        
        if not search_text:
            self.filtered_products = self.products.copy()
        else:
            self.filtered_products = [
                p for p in self.products
                if search_text in p.get("name", "").lower() or
                   search_text in str(p.get("code", "")).lower()
            ]
        
        self._update_table()

    def _filter_by_category(self, category):
        """تصفية حسب القسم."""
        category_id = category.get("id")
        self.filtered_products = [
            p for p in self.products
            if p.get("category_id") == category_id
        ]
        self._update_table()

    def _show_all_products(self):
        """عرض كل المنتجات."""
        self.filtered_products = self.products.copy()
        self.search_edit.clear()
        self._update_table()

    def _update_table(self):
        """تحديث الجدول."""
        self.table.setRowCount(len(self.filtered_products))
        
        for i, product in enumerate(self.filtered_products):
            # الكود
            code_item = QTableWidgetItem(str(product.get("code", "")))
            code_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 0, code_item)

            # اسم الصنف
            name_item = QTableWidgetItem(product.get("name", ""))
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 1, name_item)

            # الوحدة
            unit_item = QTableWidgetItem(product.get("unit", "قطعة"))
            unit_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 2, unit_item)

            # الرصيد
            qty = product.get("quantity", 0)
            qty_item = QTableWidgetItem(str(qty))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if qty <= product.get("min_quantity", 0):
                qty_item.setForeground(Qt.GlobalColor.red)
                qty_item.setStyleSheet("font-weight: bold; color: #ef4444;")
            else:
                qty_item.setForeground(Qt.GlobalColor.green)
            self.table.setItem(i, 3, qty_item)

            # السعر
            price_item = QTableWidgetItem(fmt_money(product.get("sell_price", 0)))
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 4, price_item)

            # زرار اختيار
            select_btn = QPushButton("اختر")
            select_btn.setStyleSheet("""
                QPushButton {
                    background-color: #22c55e;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 5px 15px;
                }
                QPushButton:hover { background-color: #16a34a; }
            """)
            select_btn.clicked.connect(lambda checked, p=product: self._select_product(p))
            self.table.setCellWidget(i, 5, select_btn)

    def _on_product_double_click(self, index):
        """عند الضغط المزدوج على منتج."""
        row = index.row()
        if 0 <= row < len(self.filtered_products):
            product = self.filtered_products[row]
            self._select_product(product)

    def _select_product(self, product):
        """اختيار منتج وإرساله للنافذة الرئيسية."""
        self.product_selected.emit(product)
        self.accept()  # إغلاق النافذة

    def _add_new_product(self):
        """إضافة منتج جديد (لو مش موجود)."""
        text = self.search_edit.text().strip()
        if not text:
            return
        
        # التحقق إن مفيش منتج بالاسم ده
        for product in self.products:
            if product.get("name", "").lower() == text.lower():
                return  # المنتج موجود
        
        # هنا ممكن تفتح نافذة إضافة منتج جديد
        # حالياً هنعمله select للمنتج الأول
        if self.filtered_products:
            self._select_product(self.filtered_products[0])

    def get_selected_product(self):
        """الرجوع للمنتج المختار."""
        return None  # هيرجع من خلال الـ signal