from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QComboBox, QDateEdit, 
    QDoubleSpinBox, QAbstractItemView, QWidget, QGroupBox, QGridLayout
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QCursor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, today_str, confirm, info, error


class PurchaseInvoiceScreen(BaseScreen):
    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self.suppliers = db_manager.get_all_suppliers()
        self.products = db_manager.get_all_products()
        self.items = []
        self.current_product = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ── Header ─────────────────────────────────────────────────
        header = QHBoxLayout()
        back_btn = QPushButton("رجوع")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(self._go_back)
        
        title = QLabel("فاتورة مشتريات / وارد مخزني")
        title.setStyleSheet("color: #f59e0b; font-size: 20px; font-weight: bold;")
        
        header.addWidget(back_btn)
        header.addStretch()
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)
        layout.addWidget(self.make_separator())

        # ─ Scroll Area ───────────────────────────────────────────
        scroll = QWidget()
        main_layout = QHBoxLayout(scroll)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(15)

        # ── Right Side (Form) ───────────────────────────────────
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(15)

        # ── Invoice Data ──────────────────────────────────────
        invoice_group = QGroupBox("بيانات الفاتورة")
        invoice_group.setStyleSheet("""
            QGroupBox {
                background-color: #1e293b;
                border-radius: 8px;
                padding: 15px;
                border: 1px solid #334155;
            }
            QGroupBox::title {
                color: #f59e0b;
                subcontrol-origin: margin;
                subcontrol-position: top right;
                padding: 0 10px;
            }
        """)
        invoice_layout = QGridLayout(invoice_group)
        invoice_layout.setSpacing(10)

        # الصف 1: التاريخ ورقم الإذن
        invoice_layout.addWidget(QLabel("التاريخ:"), 0, 3)
        self.date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        self.date_edit.setStyleSheet(self._input_style())
        invoice_layout.addWidget(self.date_edit, 0, 2)

        invoice_layout.addWidget(QLabel("رقم الإذن:"), 0, 1)
        self.permission_num = QLineEdit("1")
        self.permission_num.setStyleSheet(self._input_style())
        invoice_layout.addWidget(self.permission_num, 0, 0)

        # الصف 2: المورد ورقم فاتورة المورد
        invoice_layout.addWidget(QLabel("المورد:"), 1, 3)
        self.supplier_combo = QComboBox()
        self.supplier_combo.setEditable(True)
        self.supplier_combo.addItem("-- اختر مورد --", None)
        for s in self.suppliers:
            self.supplier_combo.addItem(s["name"], s["id"])
        self.supplier_combo.setStyleSheet(self._input_style())
        invoice_layout.addWidget(self.supplier_combo, 1, 2)

        invoice_layout.addWidget(QLabel("ف. مورد:"), 1, 1)
        self.supplier_invoice = QLineEdit()
        self.supplier_invoice.setPlaceholderText("رقم فاتورة المورد")
        self.supplier_invoice.setStyleSheet(self._input_style())
        invoice_layout.addWidget(self.supplier_invoice, 1, 0)

        # الصف 3: ملاحظات
        invoice_layout.addWidget(QLabel("ملاحظات:"), 2, 3)
        self.notes_edit = QLineEdit()
        self.notes_edit.setPlaceholderText("ملاحظات عامة بالفاتورة")
        self.notes_edit.setStyleSheet(self._input_style())
        invoice_layout.addWidget(self.notes_edit, 2, 0, 1, 3)

        right_layout.addWidget(invoice_group)

        # ── Add Product ──────────────────────────────────────
        product_group = QGroupBox("إضافة صنف")
        product_group.setStyleSheet("""
            QGroupBox {
                background-color: #1e293b;
                border-radius: 8px;
                padding: 15px;
                border: 1px solid #334155;
            }
            QGroupBox::title {
                color: #f59e0b;
                subcontrol-origin: margin;
                subcontrol-position: top right;
                padding: 0 10px;
            }
        """)
        product_layout = QGridLayout(product_group)
        product_layout.setSpacing(10)

        # الصف 1: الكود
        product_layout.addWidget(QLabel("الكود:"), 0, 5)
        self.code_edit = QLineEdit()
        self.code_edit.setPlaceholderText("أدخل كود الصنف")
        self.code_edit.setStyleSheet(self._input_style())
        product_layout.addWidget(self.code_edit, 0, 4)

        search_btn = QPushButton("🔍")
        search_btn.setFixedSize(40, 36)
        search_btn.setStyleSheet(self._btn_style("#f59e0b"))
        search_btn.clicked.connect(self._search_product)
        product_layout.addWidget(search_btn, 0, 3)

        # الصف 2: اسم الصنف
        product_layout.addWidget(QLabel("اسم الصنف:"), 1, 5)
        self.product_name = QLineEdit()
        self.product_name.setPlaceholderText("اسم الصنف")
        self.product_name.setStyleSheet(self._input_style())
        product_layout.addWidget(self.product_name, 1, 0, 1, 5)

        # الصف 3: الرصيد الحالي + الوحدة
        product_layout.addWidget(QLabel("الرصيد الحالي:"), 2, 5)
        self.current_balance = QLineEdit("0")
        self.current_balance.setStyleSheet(self._input_style_readonly("#22c55e"))
        self.current_balance.setReadOnly(True)
        product_layout.addWidget(self.current_balance, 2, 4)

        product_layout.addWidget(QLabel("الوحدة:"), 2, 3)
        self.unit_combo = QComboBox()
        self.unit_combo.addItems(["قطعة", "كرتونة", "كيلو", "متر", "لتر"])
        self.unit_combo.setStyleSheet(self._input_style())
        product_layout.addWidget(self.unit_combo, 2, 2)

        # الصف 4: الكمية وسعر الشراء
        product_layout.addWidget(QLabel("الكمية:"), 3, 3)
        self.qty_spin = QDoubleSpinBox()
        self.qty_spin.setRange(0.01, 999999)
        self.qty_spin.setValue(1)
        self.qty_spin.setDecimals(2)
        self.qty_spin.setStyleSheet(self._input_style())
        product_layout.addWidget(self.qty_spin, 3, 2)

        product_layout.addWidget(QLabel("سعر الشراء:"), 3, 1)
        self.buy_price = QDoubleSpinBox()
        self.buy_price.setRange(0, 9999999)
        self.buy_price.setValue(0.00)
        self.buy_price.setDecimals(2)
        self.buy_price.setStyleSheet(self._input_style())
        product_layout.addWidget(self.buy_price, 3, 0)

        # الصف 5: الإجمالي وسعر البيع
        product_layout.addWidget(QLabel("إجمالي الشراء:"), 4, 3)
        self.total_buy = QLineEdit("0.00")
        self.total_buy.setStyleSheet(self._input_style_readonly("#f59e0b"))
        self.total_buy.setReadOnly(True)
        product_layout.addWidget(self.total_buy, 4, 2)

        product_layout.addWidget(QLabel("سعر البيع:"), 4, 1)
        self.sell_price = QDoubleSpinBox()
        self.sell_price.setRange(0, 9999999)
        self.sell_price.setValue(0.00)
        self.sell_price.setDecimals(2)
        self.sell_price.setStyleSheet(self._input_style())
        product_layout.addWidget(self.sell_price, 4, 0)

        # الصف 6: أزرار
        add_btn = QPushButton("➕ إضافة للجدول")
        add_btn.setFixedHeight(40)
        add_btn.setStyleSheet(self._btn_style("#2563eb", bold=True, size=14))
        add_btn.clicked.connect(self._add_item)
        product_layout.addWidget(add_btn, 5, 0, 1, 3)

        clear_btn = QPushButton("تفريغ الحقول")
        clear_btn.setFixedHeight(40)
        clear_btn.setStyleSheet(self._btn_style("#6b7280", bold=True, size=14))
        clear_btn.clicked.connect(self._clear_fields)
        product_layout.addWidget(clear_btn, 5, 3, 1, 3)

        right_layout.addWidget(product_group)
        right_layout.addStretch()

        main_layout.addWidget(right_widget, 1)

        # ── Left Side (Table) ─────────────────────────────────
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(12)

        # جدول الأصناف
        self.items_table = QTableWidget()
        self.items_table.setColumnCount(8)
        self.items_table.setHorizontalHeaderLabels([
            "حذف", "الإجمالي", "بيع", "شراء", "الوحدة", "الكمية", "الصنف", "الكود"
        ])
        self.items_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.items_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.items_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.setAlternatingRowColors(True)
        self.items_table.setStyleSheet("""
            QTableWidget {
                background-color: #1e293b;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
            }
            QTableWidget::item {
                padding: 8px;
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
        hdr = self.items_table.horizontalHeader()
        hdr.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        for i in [0, 1, 2, 3, 4, 5, 7]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        left_layout.addWidget(self.items_table)

        # الإجمالي الكلي
        total_widget = QWidget()
        total_layout = QHBoxLayout(total_widget)
        total_layout.setContentsMargins(0, 0, 0, 0)
        self.total_lbl = QLabel("الإجمالي الكلي: 0.00")
        self.total_lbl.setStyleSheet("""
            QLabel {
                color: #22c55e;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
            }
        """)
        total_layout.addWidget(self.total_lbl)
        total_layout.addStretch()
        left_layout.addWidget(total_widget)

        # طريقة الدفع
        payment_widget = QWidget()
        payment_layout = QHBoxLayout(payment_widget)
        payment_layout.setContentsMargins(0, 0, 0, 0)
        payment_layout.addWidget(QLabel("طريقة الدفع:"))
        self.payment_method = QComboBox()
        self.payment_method.addItems(["كاش (نقدي)", "آجل", "شيك", "تحويل بنكي"])
        self.payment_method.setStyleSheet(self._input_style())
        payment_layout.addWidget(self.payment_method)
        payment_layout.addStretch()
        left_layout.addWidget(payment_widget)

        # زر الحفظ
        save_btn = QPushButton(" حفظ الفاتورة وتحديث المخزن")
        save_btn.setFixedHeight(50)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #22c55e;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #16a34a; }
        """)
        save_btn.clicked.connect(self._save_invoice)
        left_layout.addWidget(save_btn)

        main_layout.addWidget(left_widget)

        layout.addWidget(scroll)

    def _input_style(self):
        return """
            QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 6px 10px;
                min-height: 32px;
            }
        """

    def _input_style_readonly(self, color):
        return f"""
            QLineEdit {{
                background-color: #1e293b;
                color: {color};
                font-weight: bold;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 6px 10px;
            }}
        """

    def _btn_style(self, color, bold=False, size=13):
        return f"""
            QPushButton {{
                background-color: {color};
                color: white;
                font-size: {size}px;
                {'font-weight: bold;' if bold else ''}
                border: none;
                border-radius: 5px;
                padding: 6px 12px;
            }}
            QPushButton:hover {{ background-color: {color}dd; }}
        """

    def _search_product(self):
        code = self.code_edit.text().strip()
        if not code:
            error(self, "خطأ", "الرجاء إدخال كود المنتج")
            return
        
        for product in self.products:
            if str(product.get("code", "")) == code or str(product["id"]) == code:
                self.current_product = product
                self.product_name.setText(product["name"])
                self.current_balance.setText(str(product.get("quantity", 0)))
                unit = product.get("unit", "قطعة")
                index = self.unit_combo.findText(unit)
                if index >= 0:
                    self.unit_combo.setCurrentIndex(index)
                self.buy_price.setValue(product.get("cost_price", 0))
                self.sell_price.setValue(product.get("sell_price", 0))
                self.qty_spin.setFocus()
                self.qty_spin.selectAll()
                self._calculate_item_total()
                return
        
        error(self, "خطأ", "لم يتم العثور على منتج بهذا الكود")
        self.current_product = None
        self.product_name.clear()
        self.current_balance.setText("0")

    def _calculate_item_total(self):
        qty = self.qty_spin.value()
        price = self.buy_price.value()
        total = qty * price
        self.total_buy.setText(f"{total:.2f}")

    def _add_item(self):
        qty = self.qty_spin.value()
        if qty <= 0:
            error(self, "خطأ", "الرجاء إدخال كمية صحيحة")
            return
        
        buy_price = self.buy_price.value()
        sell_price = self.sell_price.value()
        total = qty * buy_price
        
        if self.current_product:
            product_id = self.current_product["id"]
            product_name = self.current_product["name"]
            code = self.current_product.get("code", "")
        else:
            product_id = None
            product_name = self.product_name.text().strip()
            code = self.code_edit.text().strip()
            if not product_name:
                error(self, "خطأ", "الرجاء إدخال اسم الصنف أو البحث عن منتج")
                return
        
        item = {
            "product_id": product_id,
            "product_name": product_name,
            "code": code,
            "quantity": qty,
            "unit": self.unit_combo.currentText(),
            "buy_price": buy_price,
            "sell_price": sell_price,
            "total": total
        }
        
        self.items.append(item)
        self._update_table()
        self._clear_fields()
        self.code_edit.setFocus()

    def _update_table(self):
        self.items_table.setRowCount(len(self.items))
        grand_total = 0
        
        for i, item in enumerate(self.items):
            code_item = QTableWidgetItem(item["code"])
            code_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 7, code_item)
            
            name_item = QTableWidgetItem(item["product_name"])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.items_table.setItem(i, 6, name_item)
            
            qty_item = QTableWidgetItem(f"{item['quantity']:.2f}")
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 5, qty_item)
            
            unit_item = QTableWidgetItem(item["unit"])
            unit_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 4, unit_item)
            
            buy_item = QTableWidgetItem(f"{item['buy_price']:.2f}")
            buy_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 3, buy_item)
            
            sell_item = QTableWidgetItem(f"{item['sell_price']:.2f}")
            sell_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 2, sell_item)
            
            total_item = QTableWidgetItem(f"{item['total']:.2f}")
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 1, total_item)
            
            grand_total += item["total"]
            
            delete_btn = QPushButton("🗑️")
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc2626;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 5px 10px;
                }
                QPushButton:hover { background-color: #b91c1c; }
            """)
            delete_btn.clicked.connect(lambda checked, idx=i: self._remove_item(idx))
            self.items_table.setCellWidget(i, 0, delete_btn)
        
        self.total_lbl.setText(f"الإجمالي الكلي: {grand_total:.2f}")

    def _remove_item(self, index):
        if 0 <= index < len(self.items):
            self.items.pop(index)
            self._update_table()

    def _clear_fields(self):
        self.code_edit.clear()
        self.product_name.clear()
        self.current_balance.setText("0")
        self.qty_spin.setValue(1)
        self.buy_price.setValue(0)
        self.sell_price.setValue(0)
        self.total_buy.setText("0.00")
        self.current_product = None

    def _save_invoice(self):
        """حفظ الفاتورة في الداتابيز."""
        # التحقق من وجود أصناف
        if not self.items:
            error(self, "خطأ", "لا توجد أصناف في الفاتورة")
            return
        
        # ✅ الحل: البحث عن المورد بالاسم
        supplier_id = self.supplier_combo.currentData()
        supplier_name = self.supplier_combo.currentText().strip()
        
        # لو currentData رجع None (يعني المستخدم كتب اسم المورد يدوي)
        if not supplier_id and supplier_name and supplier_name != "-- اختر مورد --":
            for s in self.suppliers:
                if s["name"].strip() == supplier_name:
                    supplier_id = s["id"]
                    break
        
        if not supplier_id or supplier_name == "-- اختر مورد --":
            error(self, "خطأ", "الرجاء اختيار مورد من القائمة أو كتابة اسمه بشكل صحيح")
            return
        
        invoice_number = self.permission_num.text().strip() or "1"
        date = self.date_edit.date().toString("yyyy-MM-dd")
        notes = self.notes_edit.text().strip()
        
        # حساب الإجماليات
        total = sum(item["total"] for item in self.items)
        
        # تحديد طريقة الدفع
        payment_method = self.payment_method.currentText()
        
        if "كاش" in payment_method:
            paid = total
            remaining = 0
        else:
            paid = 0
            remaining = total
        
        user_id = self.current_user.get("id")
        
        # تأكيد الحفظ
        if not confirm(self, "تأكيد الحفظ", 
                      f"هل تريد حفظ فاتورة المشتريات {invoice_number}؟\n\n"
                      f"المورد: {supplier_name}\n"
                      f"الإجمالي: {fmt_money(total)} ج.م\n"
                      f"عدد الأصناف: {len(self.items)}"):
            return
        
        try:
            # حفظ الفاتورة
            inv_id = db_manager.add_purchase_invoice(
                invoice_number=invoice_number,
                supplier_id=supplier_id,
                supplier_name=supplier_name,
                date=date,
                items=self.items,
                total=total,
                paid=paid,
                remaining=remaining,
                notes=notes,
                user_id=user_id
            )
            
            info(self, "تم", f"✅ تم حفظ فاتورة المشتريات {invoice_number} بنجاح\n"
                           f"المورد: {supplier_name}\n"
                           f"الإجمالي: {fmt_money(total)} ج.م\n"
                           f"تم تحديث المخزن والخزنة تلقائياً")
            
            # تفريغ كل حاجة
            self.items = []
            self._update_table()
            self.permission_num.setText(str(int(invoice_number.split('-')[1]) + 1 if '-' in invoice_number else 2))
            self.notes_edit.clear()
            self.supplier_combo.setCurrentIndex(0)
            self._clear_fields()
            
        except Exception as e:
            error(self, "خطأ", f"حدث خطأ أثناء الحفظ:\n{str(e)}")

    def _go_back(self):
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        self.products = db_manager.get_all_products()
        self.suppliers = db_manager.get_all_suppliers()