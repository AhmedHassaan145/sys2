from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QTextEdit, QGroupBox,
    QWidget, QFormLayout, QScrollArea
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import confirm, info, error


class ProductEditScreen(BaseScreen):
    """شاشة تعديل / حذف منتج."""

    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self.products = db_manager.get_all_products()
        self.categories = db_manager.get_categories()
        self.suppliers = db_manager.get_all_suppliers()
        self.current_product = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ── Header ──────────────────────────────────────────────────
        header = QHBoxLayout()
        back_btn = QPushButton("رجوع للقائمة")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.clicked.connect(self._go_back)
        
        title = QLabel("تعديل / حذف منتج")
        title.setStyleSheet("color: #f59e0b; font-size: 20px; font-weight: bold;")
        
        header.addWidget(back_btn)
        header.addStretch()
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        # ── Search Section ─────────────────────────────────────────
        search_group = QGroupBox()
        search_group.setStyleSheet("""
            QGroupBox {
                background-color: #1e293b;
                border-radius: 8px;
                padding: 10px;
                border: 1px solid #334155;
            }
        """)
        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(10)

        # كود المنتج
        self.code_search = QLineEdit()
        self.code_search.setPlaceholderText("كود المنتج")
        self.code_search.setStyleSheet(self._input_style())
        search_layout.addWidget(QLabel("كود المنتج:"))
        search_layout.addWidget(self.code_search)

        # زر دليل
        guide_btn = QPushButton("دليل")
        guide_btn.setFixedSize(60, 36)
        guide_btn.setStyleSheet(self._btn_style("#7c3aed"))
        guide_btn.clicked.connect(self._open_guide)
        search_layout.addWidget(guide_btn)

        # زر بحث
        search_btn = QPushButton("بحث")
        search_btn.setFixedSize(80, 36)
        search_btn.setStyleSheet(self._btn_style("#f59e0b", bold=True))
        search_btn.clicked.connect(self._search_product)
        search_layout.addWidget(search_btn)

        layout.addWidget(search_group)

        # ── Product Form ───────────────────────────────────────────
        form_group = QGroupBox()
        form_group.setStyleSheet("""
            QGroupBox {
                background-color: #1e293b;
                border-radius: 8px;
                padding: 20px;
                border: 1px solid #334155;
            }
        """)
        form_layout = QFormLayout(form_group)
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # الاسم
        self.name_edit = QLineEdit()
        self.name_edit.setStyleSheet(self._input_style())
        form_layout.addRow("الاسم:", self.name_edit)

        # الكمية
        self.qty_edit = QLineEdit()
        self.qty_edit.setStyleSheet(self._input_style())
        form_layout.addRow("الكمية:", self.qty_edit)

        # القسم
        self.category_combo = QComboBox()
        self.category_combo.addItem("-- بدون تصنيف --", None)
        for cat in self.categories:
            self.category_combo.addItem(cat["name"], cat["id"])
        self.category_combo.setStyleSheet(self._input_style())
        form_layout.addRow("القسم:", self.category_combo)

        # الوحدة
        self.unit_combo = QComboBox()
        self.unit_combo.addItems(["قطعة", "كرتونة", "كيلو", "متر", "لتر"])
        self.unit_combo.setStyleSheet(self._input_style())
        form_layout.addRow("الوحدة:", self.unit_combo)

        # شراء
        self.buy_price = QLineEdit()
        self.buy_price.setStyleSheet(self._input_style())
        form_layout.addRow("شراء:", self.buy_price)

        # بيع
        self.sell_price = QLineEdit()
        self.sell_price.setStyleSheet(self._input_style())
        form_layout.addRow("بيع:", self.sell_price)

        # المورد
        self.supplier_combo = QComboBox()
        self.supplier_combo.addItem("-- اختر مورد --", None)
        for sup in self.suppliers:
            self.supplier_combo.addItem(sup["name"], sup["id"])
        self.supplier_combo.setStyleSheet(self._input_style())
        form_layout.addRow("المورد:", self.supplier_combo)

        # ملاحظات
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(80)
        self.notes_edit.setStyleSheet(self._input_style())
        form_layout.addRow("ملاحظات:", self.notes_edit)

        layout.addWidget(form_group)

        layout.addStretch()

        # ── Action Buttons ─────────────────────────────────────────
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        # حذف المنتج
        delete_btn = QPushButton("حذف المنتج")
        delete_btn.setFixedHeight(45)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc2626;
                color: white;
                font-size: 15px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #b91c1c; }
        """)
        delete_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        delete_btn.clicked.connect(self._delete_product)
        btn_layout.addWidget(delete_btn)

        # تعديل وحفظ
        save_btn = QPushButton("تعديل وحفظ")
        save_btn.setFixedHeight(45)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #f59e0b;
                color: white;
                font-size: 15px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #d97706; }
        """)
        save_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        save_btn.clicked.connect(self._save_product)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _input_style(self):
        return """
            QLineEdit, QTextEdit, QComboBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 8px 12px;
                min-height: 36px;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border-color: #f59e0b;
            }
        """

    def _btn_style(self, color, bold=False):
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                font-size: 13px;
                {'font-weight: bold;' if bold else ''}
                border: none;
                border-radius: 5px;
                padding: 6px 12px;
            }}
            QPushButton:hover {{ background-color: {color}dd; }}
        """

    def _open_guide(self):
        """فتح دليل المنتجات."""
        info(self, "دليل المنتجات", "سيتم فتح دليل المنتجات قريباً")

    def _search_product(self):
        """البحث عن منتج."""
        code = self.code_search.text().strip()
        if not code:
            error(self, "خطأ", "يرجى إدخال كود المنتج")
            return

        # البحث في المنتجات
        for product in self.products:
            if str(product.get("code", "")) == code or str(product["id"]) == code:
                self._load_product(product)
                return
        
        error(self, "خطأ", "لم يتم العثور على المنتج")

    def _load_product(self, product):
        """تحميل بيانات المنتج في الحقول."""
        self.current_product = product
        self.name_edit.setText(product.get("name", ""))
        self.qty_edit.setText(str(product.get("quantity", "0")))
        self.buy_price.setText(str(product.get("cost_price", "0")))
        self.sell_price.setText(str(product.get("sell_price", "0")))
        self.notes_edit.setText(product.get("notes", "") or "")
        
        # اختيار القسم
        for i in range(self.category_combo.count()):
            if self.category_combo.itemData(i) == product.get("category_id"):
                self.category_combo.setCurrentIndex(i)
                break
        
        # اختيار الوحدة
        unit = product.get("unit", "قطعة")
        index = self.unit_combo.findText(unit)
        if index >= 0:
            self.unit_combo.setCurrentIndex(index)
        
        info(self, "تم", f"تم تحميل بيانات المنتج: {product['name']}")

    def _save_product(self):
        """حفظ تعديلات المنتج."""
        if not self.current_product:
            error(self, "خطأ", "يرجى البحث عن منتج أولاً")
            return

        try:
            name = self.name_edit.text().strip()
            if not name:
                error(self, "خطأ", "يرجى إدخال اسم المنتج")
                return

            qty = float(self.qty_edit.text() or "0")
            cost_price = float(self.buy_price.text() or "0")
            sell_price = float(self.sell_price.text() or "0")
            category_id = self.category_combo.currentData()
            unit = self.unit_combo.currentText()
            notes = self.notes_edit.toPlainText().strip()

            # تحديث المنتج
            db_manager.update_product(
                self.current_product["id"],
                self.current_product.get("code"),
                name,
                category_id,
                unit,
                qty,
                self.current_product.get("min_quantity", 0),
                cost_price,
                sell_price
            )

            info(self, "تم", "تم تحديث المنتج بنجاح")
            self._clear_form()
            
        except Exception as e:
            error(self, "خطأ", f"حدث خطأ أثناء الحفظ: {str(e)}")

    def _delete_product(self):
        """حذف المنتج."""
        if not self.current_product:
            error(self, "خطأ", "يرجى البحث عن منتج أولاً")
            return

        if confirm(self, "تأكيد الحذف", 
                   f"هل أنت متأكد من حذف المنتج '{self.current_product['name']}'؟"):
            try:
                db_manager.delete_product(self.current_product["id"])
                info(self, "تم", "تم حذف المنتج بنجاح")
                self._clear_form()
            except Exception as e:
                error(self, "خطأ", f"حدث خطأ أثناء الحذف: {str(e)}")

    def _clear_form(self):
        """تفريغ النموذج."""
        self.current_product = None
        self.code_search.clear()
        self.name_edit.clear()
        self.qty_edit.clear()
        self.buy_price.clear()
        self.sell_price.clear()
        self.notes_edit.clear()
        self.category_combo.setCurrentIndex(0)
        self.unit_combo.setCurrentIndex(0)

    def _go_back(self):
        """الرجوع للشاشة الرئيسية."""
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        """تحديث البيانات."""
        self.products = db_manager.get_all_products()
        self.categories = db_manager.get_categories()
        self.suppliers = db_manager.get_all_suppliers()