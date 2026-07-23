from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView,
    QLineEdit, QComboBox, QDoubleSpinBox,
    QAbstractItemView, QWidget, QTextEdit, QFrame
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, today_str, confirm, info, error


class SalesScreen(BaseScreen):
    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self.products = db_manager.get_all_products()
        self.customers = db_manager.get_all_customers()
        self.items = []
        self._build_ui()
        self._load_products_to_combos()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # ── Top Bar ───────────────────────────────────────────────────────
        top_bar = QWidget()
        top_bar.setStyleSheet("background-color: #1e293b; border-bottom: 1px solid #334155;")
        top_bar.setFixedHeight(55)
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(15, 8, 15, 8)
        top_layout.setSpacing(12)

        # الإذن
        idn_label = QLabel("الإذن:")
        idn_label.setStyleSheet("color: #94a3b8; background: transparent; font-size: 13px;")
        top_layout.addWidget(idn_label)

        self.inv_number_lbl = QLabel(db_manager.get_next_invoice_number())
        self.inv_number_lbl.setStyleSheet("""
            QLabel {
                background-color: #0f172a;
                color: #f59e0b;
                font-weight: bold;
                font-size: 13px;
                padding: 5px 10px;
                border-radius: 5px;
            }
        """)
        top_layout.addWidget(self.inv_number_lbl)

        top_layout.addSpacing(20)

        # العميل
        client_label = QLabel("العميل:")
        client_label.setStyleSheet("color: #94a3b8; background: transparent; font-size: 13px;")
        top_layout.addWidget(client_label)

        self.customer_combo = QComboBox()
        self.customer_combo.setEditable(True)
        self.customer_combo.addItem("عام / نقدي", None)
        for c in self.customers:
            self.customer_combo.addItem(c["name"], c["id"])
        self.customer_combo.setStyleSheet("""
            QComboBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 5px 8px;
                min-width: 140px;
            }
        """)
        self.customer_combo.currentIndexChanged.connect(self._on_customer_changed)
        top_layout.addWidget(self.customer_combo)

        top_layout.addSpacing(10)

        # حساب سابق
        prev_label = QLabel("حساب سابق:")
        prev_label.setStyleSheet("color: #94a3b8; background: transparent; font-size: 13px;")
        top_layout.addWidget(prev_label)

        self.balance_display = QLabel("0.00")
        self.balance_display.setStyleSheet("""
            QLabel {
                background-color: #475569;
                color: white;
                font-weight: bold;
                padding: 5px 10px;
                border-radius: 5px;
                min-width: 60px;
            }
        """)
        top_layout.addWidget(self.balance_display)

        top_layout.addSpacing(10)

        # رقم الهاتف
        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("رقم الهاتف")
        self.phone_edit.setStyleSheet("""
            QLineEdit {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 5px 8px;
                min-width: 120px;
            }
        """)
        top_layout.addWidget(self.phone_edit)

        layout.addWidget(top_bar)

        # ── Product Input Section ────────────────────────────────────────
        input_section = QWidget()
        input_section.setStyleSheet("background-color: #1e293b; border-radius: 8px;")
        input_layout = QHBoxLayout(input_section)
        input_layout.setContentsMargins(10, 8, 10, 8)
        input_layout.setSpacing(8)

        # الكود
        code_lbl = QLabel("الكود:")
        code_lbl.setStyleSheet("color: #94a3b8; background: transparent; font-size: 12px;")
        input_layout.addWidget(code_lbl)

        self.code_combo = QComboBox()
        self.code_combo.setEditable(True)
        self.code_combo.setStyleSheet("""
            QComboBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 5px 8px;
                min-width: 100px;
            }
        """)
        self.code_combo.currentIndexChanged.connect(self._on_code_changed)
        input_layout.addWidget(self.code_combo)

        # الاسم
        name_lbl = QLabel("الاسم:")
        name_lbl.setStyleSheet("color: #94a3b8; background: transparent; font-size: 12px;")
        input_layout.addWidget(name_lbl)

        self.name_combo = QComboBox()
        self.name_combo.setEditable(True)
        self.name_combo.setStyleSheet("""
            QComboBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 5px 8px;
                min-width: 180px;
                max-width: 250px;
            }
        """)
        self.name_combo.currentIndexChanged.connect(self._on_name_changed)
        input_layout.addWidget(self.name_combo)

        # الرصيد
        stock_lbl = QLabel("الرصيد:")
        stock_lbl.setStyleSheet("color: #94a3b8; background: transparent; font-size: 12px;")
        input_layout.addWidget(stock_lbl)

        self.stock_lbl = QLabel("0")
        self.stock_lbl.setStyleSheet("""
            QLabel {
                background-color: #334155;
                color: white;
                padding: 5px 10px;
                border-radius: 5px;
                min-width: 50px;
            }
        """)
        input_layout.addWidget(self.stock_lbl)

        # السعر
        price_lbl = QLabel("السعر:")
        price_lbl.setStyleSheet("color: #f59e0b; background: transparent; font-size: 12px; font-weight: bold;")
        input_layout.addWidget(price_lbl)

        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0, 9999999)
        self.price_spin.setDecimals(2)
        self.price_spin.setStyleSheet("""
            QDoubleSpinBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 5px 8px;
                min-width: 90px;
            }
        """)
        input_layout.addWidget(self.price_spin)

        # الكمية
        qty_lbl = QLabel("الكمية:")
        qty_lbl.setStyleSheet("color: #94a3b8; background: transparent; font-size: 12px;")
        input_layout.addWidget(qty_lbl)

        self.qty_spin = QDoubleSpinBox()
        self.qty_spin.setRange(0.01, 999999)
        self.qty_spin.setValue(1)
        self.qty_spin.setDecimals(2)
        self.qty_spin.setStyleSheet("""
            QDoubleSpinBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 5px 8px;
                min-width: 80px;
            }
        """)
        input_layout.addWidget(self.qty_spin)

        # الوحدة
        unit_lbl = QLabel("الوحدة:")
        unit_lbl.setStyleSheet("color: #94a3b8; background: transparent; font-size: 12px;")
        input_layout.addWidget(unit_lbl)

        self.unit_combo = QComboBox()
        self.unit_combo.addItems(["قطعة", "كرتونة", "كيلو", "متر", "لتر"])
        self.unit_combo.setStyleSheet("""
            QComboBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 5px 8px;
                min-width: 80px;
            }
        """)
        input_layout.addWidget(self.unit_combo)

        # زرار إضافة
        add_btn = QPushButton(" إضافة")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #7c3aed;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
            }
            QPushButton:hover { background-color: #6d28d9; }
        """)
        add_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        add_btn.clicked.connect(self._add_item)
        input_layout.addWidget(add_btn)

        input_layout.addStretch()

        layout.addWidget(input_section)

        # ── Main Content Layout ───────────────────────────────────────────
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(12)

        # ── Right Panel (Items Table) ────────────────────────────────────
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.items_table = QTableWidget()
        self.items_table.setColumnCount(7)
        self.items_table.setHorizontalHeaderLabels(["الكود", "الاسم", "الكمية", "الوحدة", "السعر", "الإجمالي", "حذف"])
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
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for i in [0, 2, 3, 4, 5, 6]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        right_layout.addWidget(self.items_table)

        main_layout.addWidget(right_panel, 1)

        # ── Left Panel (Sidebar) ──────────────────────────────────────────
        left_panel = QWidget()
        left_panel.setFixedWidth(220)
        left_panel.setStyleSheet("background-color: #1e293b; border-radius: 8px;")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(12, 12, 12, 12)
        left_layout.setSpacing(10)

        # Total
        total_title = QLabel("إجمالي الفاتورة الحالية")
        total_title.setStyleSheet("color: #94a3b8; font-size: 11px; background: transparent;")
        total_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(total_title)

        self.total_display = QLabel("0.00")
        self.total_display.setStyleSheet("""
            QLabel {
                color: #22c55e;
                font-size: 28px;
                font-weight: bold;
                background: transparent;
            }
        """)
        self.total_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_layout.addWidget(self.total_display)

        # Payment Method
        payment_title = QLabel("طريقة الدفع:")
        payment_title.setStyleSheet("color: #94a3b8; font-size: 11px; background: transparent;")
        left_layout.addWidget(payment_title)

        self.payment_combo = QComboBox()
        self.payment_combo.addItems(["كاش (نقدي)", "آجل", "شيك", "تحويل بنكي"])
        self.payment_combo.setStyleSheet("""
            QComboBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 5px 8px;
            }
        """)
        left_layout.addWidget(self.payment_combo)

        # Notes
        notes_title = QLabel("ملاحظات:")
        notes_title.setStyleSheet("color: #94a3b8; font-size: 11px; background: transparent;")
        left_layout.addWidget(notes_title)

        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(70)
        self.notes_edit.setStyleSheet("""
            QTextEdit {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 5px;
            }
        """)
        left_layout.addWidget(self.notes_edit)

        left_layout.addStretch()

        # Buttons
        btns_layout = QHBoxLayout()
        btns_layout.setSpacing(5)

        save_print_btn = QPushButton("💾 حفظ وطباعة")
        save_print_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                font-weight: bold;
                font-size: 12px;
                border: none;
                border-radius: 5px;
                padding: 7px;
            }
            QPushButton:hover { background-color: #1d4ed8; }
        """)
        save_print_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        save_print_btn.clicked.connect(lambda: self._save_invoice(print_it=True))
        btns_layout.addWidget(save_print_btn)

        save_only_btn = QPushButton("حفظ فقط")
        save_only_btn.setStyleSheet("""
            QPushButton {
                background-color: #ea580c;
                color: white;
                font-weight: bold;
                font-size: 12px;
                border: none;
                border-radius: 5px;
                padding: 7px;
            }
            QPushButton:hover { background-color: #c2410c; }
        """)
        save_only_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        save_only_btn.clicked.connect(lambda: self._save_invoice(print_it=False))
        btns_layout.addWidget(save_only_btn)

        left_layout.addLayout(btns_layout)

        # Calculator
        self._build_calculator(left_layout)

        main_layout.addWidget(left_panel)
        layout.addWidget(main_widget)

        # Clear Cart Button
        clear_btn = QPushButton("مسح السلة بالكامل")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc2626;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 6px;
                padding: 7px 15px;
            }
            QPushButton:hover { background-color: #b91c1c; }
        """)
        clear_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        clear_btn.clicked.connect(self._clear_cart)

        clear_layout = QHBoxLayout()
        clear_layout.addStretch()
        clear_layout.addWidget(clear_btn)
        clear_layout.addStretch()
        layout.addLayout(clear_layout)

    def _load_products_to_combos(self):
        """تحميل المنتجات في الـ combos."""
        self.code_combo.blockSignals(True)
        self.name_combo.blockSignals(True)
        
        self.code_combo.clear()
        self.name_combo.clear()
        
        for p in self.products:
            code = str(p.get("code", "") or "")
            self.code_combo.addItem(code, p["id"])
            self.name_combo.addItem(p["name"], p["id"])
        
        self.code_combo.blockSignals(False)
        self.name_combo.blockSignals(False)

    def _build_calculator(self, parent_layout):
        calc_frame = QFrame()
        calc_frame.setStyleSheet("background-color: #334155; border-radius: 6px;")
        calc_layout = QVBoxLayout(calc_frame)
        calc_layout.setContentsMargins(4, 4, 4, 4)
        calc_layout.setSpacing(4)

        self.calc_display = QLineEdit()
        self.calc_display.setReadOnly(True)
        self.calc_display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.calc_display.setStyleSheet("""
            QLineEdit {
                background-color: #e2e8f0;
                color: #1e293b;
                font-size: 18px;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 6px;
            }
        """)
        calc_layout.addWidget(self.calc_display)

        buttons = [
            ["C", "/", "*", "-"],
            ["7", "8", "9", "+"],
            ["4", "5", "6", "+"],
            ["1", "2", "3", "="],
            ["0", ".", "=", "="]
        ]

        self.calc_input = ""
        btn_style = """
            QPushButton {
                background-color: #475569;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 8px;
                min-height: 36px;
            }
            QPushButton:hover { background-color: #64748b; }
        """
        btn_orange = """
            QPushButton {
                background-color: #f59e0b;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 8px;
                min-height: 36px;
            }
            QPushButton:hover { background-color: #d97706; }
        """
        btn_red = """
            QPushButton {
                background-color: #dc2626;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                padding: 8px;
                min-height: 36px;
            }
            QPushButton:hover { background-color: #b91c1c; }
        """

        for row in buttons:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(4)
            for btn_text in row:
                btn = QPushButton(btn_text)
                if btn_text in ["/", "*", "-", "+", "="]:
                    btn.setStyleSheet(btn_orange)
                elif btn_text == "C":
                    btn.setStyleSheet(btn_red)
                else:
                    btn.setStyleSheet(btn_style)
                btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
                btn.clicked.connect(lambda _, t=btn_text: self._calc_click(t))
                row_layout.addWidget(btn)
            calc_layout.addLayout(row_layout)

        parent_layout.addWidget(calc_frame)

    def _calc_click(self, text):
        if text == "C":
            self.calc_input = ""
            self.calc_display.setText("")
        elif text == "=":
            try:
                result = eval(self.calc_input)
                self.calc_input = str(result)
                self.calc_display.setText(self.calc_input)
            except:
                self.calc_display.setText("Error")
                self.calc_input = ""
        else:
            self.calc_input += text
            self.calc_display.setText(self.calc_input)

    def _on_customer_changed(self, idx):
        customer_id = self.customer_combo.itemData(idx)
        if customer_id:
            for c in self.customers:
                if c["id"] == customer_id:
                    balance = float(c.get("balance", 0))
                    self.balance_display.setText(f"{fmt_money(balance)}")
                    self.phone_edit.setText(c.get("phone") or "")
                    return
        self.balance_display.setText("0.00")
        self.phone_edit.clear()

    def _on_code_changed(self, idx):
        if idx < 0:
            return
        pid = self.code_combo.itemData(idx)
        if pid:
            self._load_product(pid)

    def _on_name_changed(self, idx):
        if idx < 0:
            return
        pid = self.name_combo.itemData(idx)
        if pid:
            self._load_product(pid)

    def _load_product(self, pid):
        for p in self.products:
            if p["id"] == pid:
                self.price_spin.setValue(float(p.get("sell_price", 0)))
                self.stock_lbl.setText(str(int(p.get("quantity", 0))))
                self.unit_combo.setCurrentText(p.get("unit", "قطعة"))
                
                self.code_combo.blockSignals(True)
                for i in range(self.code_combo.count()):
                    if self.code_combo.itemData(i) == pid:
                        self.code_combo.setCurrentIndex(i)
                        break
                self.code_combo.blockSignals(False)
                
                self.name_combo.blockSignals(True)
                for i in range(self.name_combo.count()):
                    if self.name_combo.itemData(i) == pid:
                        self.name_combo.setCurrentIndex(i)
                        break
                self.name_combo.blockSignals(False)
                break

    def _add_item(self):
        """إضافة منتج للفاتورة."""
        name = self.name_combo.currentText().strip()
        code = self.code_combo.currentText().strip()
        qty = self.qty_spin.value()
        price = self.price_spin.value()
        unit = self.unit_combo.currentText()

        if not name or name == "":
            error(self, "خطأ", "يرجى اختيار منتج من القائمة")
            return

        if qty <= 0:
            error(self, "خطأ", "يرجى إدخال كمية صحيحة")
            return

        if price <= 0:
            error(self, "خطأ", "يرجى إدخال سعر صحيح")
            return

        # التحقق من الرصيد
        stock = int(self.stock_lbl.text())
        if qty > stock:
            error(self, "خطأ", f"الكمية المطلوبة ({qty}) أكبر من الرصيد المتاح ({stock})")
            return

        pid = self.name_combo.currentData() or self.code_combo.currentData()
        total = qty * price
        
        self.items.append({
            "product_id": pid,
            "product_name": name,
            "product_code": code,
            "quantity": qty,
            "unit": unit,
            "price": price,
            "total": total,
        })
        
        self._refresh_table()

        # تفريغ الحقول
        self.name_combo.setCurrentIndex(0)
        self.code_combo.setCurrentIndex(0)
        self.qty_spin.setValue(1)
        self.price_spin.setValue(0)
        self.stock_lbl.setText("0")

    def _refresh_table(self):
        """تحديث جدول الأصناف."""
        self.items_table.setRowCount(len(self.items))
        total = 0
        
        for i, item in enumerate(self.items):
            self._set_cell(i, 0, item.get("product_code", ""))
            self._set_cell(i, 1, item["product_name"], align_right=True)
            self._set_cell(i, 2, f"{item['quantity']:.2f}")
            self._set_cell(i, 3, item["unit"])
            self._set_cell(i, 4, fmt_money(item["price"]))
            self._set_cell(i, 5, fmt_money(item["total"]))

            del_btn = QPushButton("حذف")
            del_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc2626;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-size: 11px;
                }
                QPushButton:hover { background-color: #b91c1c; }
            """)
            del_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            del_btn.clicked.connect(lambda _, idx=i: self._delete_item(idx))
            self.items_table.setCellWidget(i, 6, del_btn)

            total += item["total"]

        self.total_display.setText(fmt_money(total))

    def _set_cell(self, row, col, text, align_right=False):
        item = QTableWidgetItem(str(text))
        if align_right:
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        else:
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.items_table.setItem(row, col, item)

    def _delete_item(self, idx):
        if 0 <= idx < len(self.items):
            self.items.pop(idx)
            self._refresh_table()

    def _save_invoice(self, print_it=False):
        """حفظ الفاتورة وتحديث المخزن والخزنة."""
        if not self.items:
            error(self, "خطأ", "لا توجد أصناف في الفاتورة")
            return

        customer_id = self.customer_combo.currentData()
        customer_name = self.customer_combo.currentText()
        if customer_name == "عام / نقدي":
            customer_name = ""

        total = sum(item["total"] for item in self.items)
        date = today_str()
        inv_number = self.inv_number_lbl.text()
        notes = self.notes_edit.toPlainText()

        # تأكيد الحفظ
        if not confirm(self, "تأكيد الحفظ", f"هل تريد حفظ الفاتورة {inv_number}؟\n\nالإجمالي: {fmt_money(total)} ج.م"):
            return

        try:
            # حفظ الفاتورة (الدالة دي بتحدث المخزن والخزنة ورصيد العميل تلقائياً)
            db_manager.add_sales_invoice(
                inv_number, customer_id, customer_name, date, self.items,
                total, 0, total, total, 0, notes, self.current_user["id"]
            )
            
            msg = f"✅ تم حفظ الفاتورة {inv_number} بنجاح\n\n"
            msg += f"الإجمالي: {fmt_money(total)} ج.م\n"
            
            if customer_name:
                msg += f"العميل: {customer_name}\n"
            
            if print_it:
                msg += "\n🖨️ جاري الطباعة..."
            
            info(self, "تم الحفظ", msg)
            
            # تحديث البيانات
            self.products = db_manager.get_all_products()
            self.customers = db_manager.get_all_customers()
            self._load_products_to_combos()
            
            # تفريغ النموذج
            self._reset_form()
            
        except Exception as e:
            error(self, "خطأ في الحفظ", f"حدث خطأ أثناء حفظ الفاتورة:\n{str(e)}")

    def _reset_form(self):
        """تفريغ النموذج بعد الحفظ."""
        self.items = []
        self.items_table.setRowCount(0)
        self.total_display.setText("0.00")
        self.inv_number_lbl.setText(db_manager.get_next_invoice_number())
        self.name_combo.setCurrentIndex(0)
        self.code_combo.setCurrentIndex(0)
        self.qty_spin.setValue(1)
        self.price_spin.setValue(0)
        self.stock_lbl.setText("0")
        self.notes_edit.clear()
        self.customer_combo.setCurrentIndex(0)
        self.balance_display.setText("0.00")
        self.phone_edit.clear()

    def _clear_cart(self):
        if self.items:
            if confirm(self, "تأكيد", "هل تريد مسح جميع الأصناف من الفاتورة؟"):
                self.items = []
                self.items_table.setRowCount(0)
                self.total_display.setText("0.00")

    def refresh(self):
        self.products = db_manager.get_all_products()
        self.customers = db_manager.get_all_customers()
        self._load_products_to_combos()


# ── Alias for backward compatibility with purchases_screen ─────────────
InvoiceItemsWidget = SalesScreen