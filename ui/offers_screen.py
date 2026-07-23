from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QDateEdit, QDoubleSpinBox,
    QAbstractItemView, QWidget, QGroupBox, QGridLayout, QComboBox,
    QScrollArea
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, today_str, confirm, info, error, arabic_date


class OffersScreen(BaseScreen):
    """شاشة عروض الأسعار."""

    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self.items = []
        self.current_offer_number = ""
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)

        # ── Top Bar ────────────────────────────────────────────
        top_bar = QWidget()
        top_bar.setStyleSheet("background-color: #1e293b; border-radius: 8px;")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(15, 10, 15, 10)
        top_layout.setSpacing(15)

        # رقم عرض السعر
        top_layout.addWidget(QLabel("رقم عرض السعر:"))
        self.offer_number_edit = QLineEdit()
        self.offer_number_edit.setReadOnly(True)
        self.offer_number_edit.setFixedWidth(180)
        self.offer_number_edit.setStyleSheet(self._input_style())
        top_layout.addWidget(self.offer_number_edit)

        top_layout.addSpacing(20)

        # العميل
        top_layout.addWidget(QLabel("العميل:"))
        self.customer_edit = QLineEdit()
        self.customer_edit.setPlaceholderText("اسم العميل")
        self.customer_edit.setFixedWidth(200)
        self.customer_edit.setStyleSheet(self._input_style())
        top_layout.addWidget(self.customer_edit)

        top_layout.addSpacing(20)

        # التاريخ
        top_layout.addWidget(QLabel("التاريخ:"))
        self.date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.date_edit.setFixedWidth(150)
        self.date_edit.setStyleSheet(self._input_style())
        top_layout.addWidget(self.date_edit)

        top_layout.addStretch()

        layout.addWidget(top_bar)

        # ── Main Content (2 Columns) ─────────────────────────
        content_widget = QWidget()
        main_content_layout = QHBoxLayout(content_widget)
        main_content_layout.setContentsMargins(0, 0, 0, 0)
        main_content_layout.setSpacing(20)

        # ── Right Column (Form + Table) ────────────────────
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(15)

        # ── إضافة صنف ───────────────────────────────────
        add_item_group = QGroupBox("إضافة صنف")
        add_item_group.setStyleSheet("""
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
        add_item_layout = QGridLayout(add_item_group)
        add_item_layout.setSpacing(10)

        # الصف 1: الكود
        add_item_layout.addWidget(QLabel("الكود:"), 0, 5)
        self.code_edit = QLineEdit()
        self.code_edit.setPlaceholderText("كود المنتج")
        self.code_edit.setStyleSheet(self._input_style())
        add_item_layout.addWidget(self.code_edit, 0, 4)

        search_btn = QPushButton("🔍")
        search_btn.setFixedSize(40, 36)
        search_btn.setStyleSheet(self._btn_style("#f59e0b"))
        search_btn.clicked.connect(self._search_product)
        add_item_layout.addWidget(search_btn, 0, 3)

        # الصف 2: اسم الصنف
        add_item_layout.addWidget(QLabel("اسم الصنف:"), 1, 5)
        self.product_name_edit = QLineEdit()
        self.product_name_edit.setPlaceholderText("اسم الصنف")
        self.product_name_edit.setStyleSheet(self._input_style())
        add_item_layout.addWidget(self.product_name_edit, 1, 0, 1, 5)

        # الصف 3: الرصيد
        add_item_layout.addWidget(QLabel("الرصيد:"), 2, 5)
        self.balance_edit = QLineEdit()
        self.balance_edit.setReadOnly(True)
        self.balance_edit.setStyleSheet(self._input_style_readonly("#22c55e"))
        add_item_layout.addWidget(self.balance_edit, 2, 4)

        # الصف 4: الكمية والوحدة
        add_item_layout.addWidget(QLabel("الكمية:"), 3, 3)
        self.qty_spin = QDoubleSpinBox()
        self.qty_spin.setRange(0.01, 999999)
        self.qty_spin.setValue(1)
        self.qty_spin.setDecimals(2)
        self.qty_spin.setStyleSheet(self._input_style())
        add_item_layout.addWidget(self.qty_spin, 3, 2)

        add_item_layout.addWidget(QLabel("الوحدة:"), 3, 1)
        self.unit_combo = QComboBox()
        self.unit_combo.addItems(["قطعة", "كرتونة", "كيلو", "متر", "لتر"])
        self.unit_combo.setStyleSheet(self._input_style())
        add_item_layout.addWidget(self.unit_combo, 3, 0)

        # الصف 5: السعر
        add_item_layout.addWidget(QLabel("السعر:"), 4, 1)
        self.price_spin = QDoubleSpinBox()
        self.price_spin.setRange(0, 9999999)
        self.price_spin.setDecimals(2)
        self.price_spin.setStyleSheet(self._input_style())
        add_item_layout.addWidget(self.price_spin, 4, 0)

        # زرار الإضافة
        add_btn = QPushButton("إضافة للعرض")
        add_btn.setFixedHeight(40)
        add_btn.setStyleSheet(self._btn_style("#2563eb", bold=True, size=14))
        add_btn.clicked.connect(self._add_item)
        add_item_layout.addWidget(add_btn, 5, 0, 1, 6)

        right_layout.addWidget(add_item_group)

        # ── جدول الأصناف المضافة ────────────────────────
        table_group = QGroupBox("الأصناف المضافة")
        table_group.setStyleSheet("""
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
        table_layout = QVBoxLayout(table_group)

        self.items_table = QTableWidget()
        self.items_table.setColumnCount(7)
        self.items_table.setHorizontalHeaderLabels([
            "حذف", "الإجمالي", "السعر", "الوحدة", "الكمية", "الاسم", "الكود"
        ])
        self.items_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.items_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.items_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.items_table.verticalHeader().setVisible(False)
        self.items_table.setAlternatingRowColors(True)
        self.items_table.setMinimumHeight(200)
        self.items_table.setStyleSheet("""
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
        """)
        
        hdr = self.items_table.horizontalHeader()
        hdr.setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        for i in [0, 1, 2, 3, 4, 6]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        table_layout.addWidget(self.items_table)
        right_layout.addWidget(table_group)

        main_content_layout.addWidget(right_widget, 2)

        # ── Left Column (Sidebar) ────────────────────────
        left_widget = QWidget()
        left_widget.setFixedWidth(280)
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(15)

        # الإجمالي
        total_widget = QWidget()
        total_widget.setStyleSheet("""
            QWidget {
                background-color: #1e293b;
                border-radius: 8px;
                padding: 15px;
                border: 1px solid #334155;
            }
        """)
        total_layout = QVBoxLayout(total_widget)
        total_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        total_label = QLabel("إجمالي عرض السعر")
        total_label.setStyleSheet("color: #94a3b8; font-size: 13px; background: transparent;")
        total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        total_layout.addWidget(total_label)

        self.total_amount_label = QLabel("0.00")
        self.total_amount_label.setStyleSheet("""
            QLabel {
                color: #22c55e;
                font-size: 32px;
                font-weight: bold;
                background: transparent;
            }
        """)
        self.total_amount_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        total_layout.addWidget(self.total_amount_label)

        left_layout.addWidget(total_widget)

        # زرار الطباعة
        print_btn = QPushButton("️ طباعة عرض السعر")
        print_btn.setFixedHeight(45)
        print_btn.setStyleSheet("""
            QPushButton {
                background-color: #22c55e;
                color: white;
                font-size: 15px;
                font-weight: bold;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover { background-color: #16a34a; }
        """)
        print_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        print_btn.clicked.connect(self._print_offer)
        left_layout.addWidget(print_btn)

        # الآلة الحاسبة
        calc_group = QGroupBox()
        calc_layout = QVBoxLayout(calc_group)
        calc_layout.setSpacing(5)

        self.calc_display = QLineEdit()
        self.calc_display.setReadOnly(True)
        self.calc_display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.calc_display.setStyleSheet("""
            QLineEdit {
                background-color: #d1d5db;
                color: #1f2937;
                border: none;
                border-radius: 4px;
                padding: 10px;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        calc_layout.addWidget(self.calc_display)

        calc_buttons = [
            ["C", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["0", "="]
        ]

        for row_buttons in calc_buttons:
            row_layout = QHBoxLayout()
            row_layout.setSpacing(5)
            for btn_text in row_buttons:
                btn = QPushButton(btn_text)
                btn.setFixedHeight(40)
                if btn_text in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]:
                    btn.setStyleSheet("""
                        QPushButton {
                            background-color: #4b5563;
                            color: white;
                            border: none;
                            border-radius: 4px;
                            font-size: 14px;
                            font-weight: bold;
                        }
                        QPushButton:hover { background-color: #374151; }
                    """)
                elif btn_text == "=":
                    btn.setStyleSheet("""
                        QPushButton {
                            background-color: #f59e0b;
                            color: white;
                            border: none;
                            border-radius: 4px;
                            font-size: 14px;
                            font-weight: bold;
                        }
                        QPushButton:hover { background-color: #d97706; }
                    """)
                    btn.clicked.connect(self._calculate)
                elif btn_text == "C":
                    btn.setStyleSheet("""
                        QPushButton {
                            background-color: #dc2626;
                            color: white;
                            border: none;
                            border-radius: 4px;
                            font-size: 14px;
                            font-weight: bold;
                        }
                        QPushButton:hover { background-color: #b91c1c; }
                    """)
                    btn.clicked.connect(self._clear_calculator)
                else:
                    btn.setStyleSheet("""
                        QPushButton {
                            background-color: #f59e0b;
                            color: white;
                            border: none;
                            border-radius: 4px;
                            font-size: 14px;
                            font-weight: bold;
                        }
                        QPushButton:hover { background-color: #d97706; }
                    """)
                    btn.clicked.connect(lambda checked, t=btn_text: self._calculator_operation(t))
                row_layout.addWidget(btn)
            calc_layout.addLayout(row_layout)

        left_layout.addWidget(calc_group)
        left_layout.addStretch()

        main_content_layout.addWidget(left_widget)

        layout.addWidget(content_widget)

        # ── Bottom Buttons ─────────────────────────────────
        bottom_layout = QHBoxLayout()
        bottom_layout.setSpacing(15)

        # مسح السلة
        clear_btn = QPushButton("مسح السلة")
        clear_btn.setFixedHeight(45)
        clear_btn.setStyleSheet("""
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
        clear_btn.clicked.connect(self._clear_items)
        bottom_layout.addWidget(clear_btn)

        # حفظ العرض
        save_btn = QPushButton("حفظ العرض")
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
        save_btn.clicked.connect(self._save_offer)
        bottom_layout.addWidget(save_btn)

        layout.addLayout(bottom_layout)

        self._generate_offer_number()

    def _input_style(self):
        return """
            QLineEdit, QDateEdit, QDoubleSpinBox, QComboBox {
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

    def _generate_offer_number(self):
        self.current_offer_number = db_manager.get_next_offer_number()
        self.offer_number_edit.setText(self.current_offer_number)

    def _search_product(self):
        code = self.code_edit.text().strip()
        if not code:
            error(self, "خطأ", "الرجاء إدخال كود المنتج")
            return
        
        products = db_manager.get_all_products()
        for product in products:
            if str(product.get("code", "")) == code or str(product["id"]) == code:
                self.product_name_edit.setText(product["name"])
                self.balance_edit.setText(str(product.get("quantity", 0)))
                self.price_spin.setValue(product.get("sell_price", 0))
                return
        
        error(self, "خطأ", "لم يتم العثور على المنتج")
        self.product_name_edit.clear()
        self.balance_edit.setText("0")

    def _add_item(self):
        code = self.code_edit.text().strip()
        name = self.product_name_edit.text().strip()
        qty = self.qty_spin.value()
        unit = self.unit_combo.currentText()
        price = self.price_spin.value()
        
        if not name or qty <= 0 or price <= 0:
            error(self, "خطأ", "الرجاء إدخال بيانات صنف صحيحة")
            return
        
        total = qty * price
        
        item = {
            "code": code,
            "product_name": name,
            "quantity": qty,
            "unit": unit,
            "price": price,
            "total": total
        }
        
        self.items.append(item)
        self._update_items_table()
        self._update_total()
        
        self.code_edit.clear()
        self.product_name_edit.clear()
        self.balance_edit.setText("0")
        self.qty_spin.setValue(1)
        self.price_spin.setValue(0)

    def _update_items_table(self):
        self.items_table.setRowCount(len(self.items))
        
        for i, item in enumerate(self.items):
            code_item = QTableWidgetItem(item.get("code", ""))
            code_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 6, code_item)
            
            name_item = QTableWidgetItem(item["product_name"])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.items_table.setItem(i, 5, name_item)
            
            qty_item = QTableWidgetItem(f"{item['quantity']:.2f}")
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 4, qty_item)
            
            unit_item = QTableWidgetItem(item["unit"])
            unit_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 3, unit_item)
            
            price_item = QTableWidgetItem(fmt_money(item["price"]))
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 2, price_item)
            
            total_item = QTableWidgetItem(fmt_money(item["total"]))
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.items_table.setItem(i, 1, total_item)
            
            delete_btn = QPushButton("🗑️")
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc2626;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 2px 10px;
                }
                QPushButton:hover { background-color: #b91c1c; }
            """)
            delete_btn.clicked.connect(lambda checked, idx=i: self._remove_item(idx))
            self.items_table.setCellWidget(i, 0, delete_btn)

    def _remove_item(self, index):
        if 0 <= index < len(self.items):
            self.items.pop(index)
            self._update_items_table()
            self._update_total()

    def _update_total(self):
        total = sum(item["total"] for item in self.items)
        self.total_amount_label.setText(f"{total:.2f}")

    def _clear_items(self):
        self.items = []
        self._update_items_table()
        self._update_total()

    def _save_offer(self):
        if not self.items:
            error(self, "خطأ", "لا توجد أصناف في العرض")
            return
        
        customer = self.customer_edit.text().strip() or "عميل عام"
        date = self.date_edit.date().toString("yyyy-MM-dd")
        total = sum(item["total"] for item in self.items)
        notes = ""
        user_id = self.current_user.get("id")
        
        try:
            db_manager.add_price_offer(
                offer_number=self.current_offer_number,
                customer_name=customer,
                date=date,
                items=self.items,
                total=total,
                notes=notes,
                user_id=user_id
            )
            
            info(self, "تم", f"تم حفظ عرض السعر {self.current_offer_number} بنجاح")
            
            self.items = []
            self._update_items_table()
            self._update_total()
            self.customer_edit.clear()
            self._generate_offer_number()
            
        except Exception as e:
            error(self, "خطأ", f"حدث خطأ أثناء الحفظ:\n{str(e)}")

    def _print_offer(self):
        if not self.items:
            error(self, "خطأ", "لا توجد أصناف لطباعتها")
            return
        info(self, "طباعة", "سيتم فتح نافذة الطباعة قريباً")

    def _clear_calculator(self):
        self.calc_display.clear()

    def _calculator_operation(self, operation):
        current = self.calc_display.text()
        self.calc_display.setText(current + " " + operation + " ")

    def _calculate(self):
        try:
            expression = self.calc_display.text()
            expression = expression.replace("×", "*").replace("÷", "/")
            result = eval(expression)
            self.calc_display.setText(str(result))
        except:
            self.calc_display.setText("خطأ")

    def refresh(self):
        pass