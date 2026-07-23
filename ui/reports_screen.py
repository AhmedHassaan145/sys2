from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QFormLayout,
    QLineEdit, QDateEdit, QDoubleSpinBox, QAbstractItemView,
    QWidget, QGroupBox, QComboBox, QCheckBox, QGridLayout
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, today_str, confirm, info, error, arabic_date


# ═══════════════════════════════════════════════════════════════════
# Dialog: إضافة شيك يدوي
# ═══════════════════════════════════════════════════════════════════

class AddCheckDialog(QDialog):
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle("إضافة شيك يدوي")
        self.setFixedSize(400, 320)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        form = QFormLayout()
        form.setSpacing(10)

        self.customer_edit = QLineEdit()
        self.customer_edit.setPlaceholderText("اسم العميل")
        self.customer_edit.setStyleSheet(self._input_style())
        form.addRow("اسم العميل:", self.customer_edit)

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 9999999)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setSuffix(" ج.م")
        self.amount_spin.setStyleSheet(self._input_style())
        form.addRow("مبلغ الشيك:", self.amount_spin)

        self.bank_edit = QLineEdit()
        self.bank_edit.setPlaceholderText("مثال: شيك رقم 12345 بنك مصر")
        self.bank_edit.setStyleSheet(self._input_style())
        form.addRow("بيانات الشيك:", self.bank_edit)

        self.due_date = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.due_date.setCalendarPopup(True)
        self.due_date.setDisplayFormat("dd/MM/yyyy")
        self.due_date.setStyleSheet(self._input_style())
        form.addRow("تاريخ الاستحقاق:", self.due_date)

        layout.addLayout(form)

        save_btn = QPushButton("حفظ الشيك")
        save_btn.setFixedHeight(40)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #22c55e;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #16a34a; }
        """)
        save_btn.clicked.connect(self._save)
        layout.addWidget(save_btn)

    def _input_style(self):
        return """
            QLineEdit, QDateEdit, QDoubleSpinBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 6px 10px;
                min-height: 32px;
            }
        """

    def _save(self):
        customer = self.customer_edit.text().strip()
        if not customer:
            error(self, "خطأ", "يرجى إدخال اسم العميل")
            return
        amount = self.amount_spin.value()
        bank = self.bank_edit.text().strip()
        due = self.due_date.date().toString("yyyy-MM-dd")
        db_manager.add_check(None, customer, amount, bank, today_str(), due)
        info(self, "تم", "تم حفظ الشيك بنجاح")
        self.accept()


# ══════════════════════════════════════════════════════════════════
# Dialog: سداد مديونية
# ═══════════════════════════════════════════════════════════════════

class PayDebtDialog(QDialog):
    def __init__(self, parent, user, invoice):
        super().__init__(parent)
        self.user = user
        self.invoice = invoice
        self.setWindowTitle(f"سداد مديونية - {invoice.get('customer_name', '')}")
        self.setFixedSize(400, 280)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        title = QLabel(f"سداد مديونية - {self.invoice.get('customer_name', '')}")
        title.setStyleSheet("color: #f59e0b; font-size: 15px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        form.addRow("رقم الفاتورة:", QLabel(self.invoice.get("invoice_number", "")))
        form.addRow("الإجمالي:", QLabel(f"{fmt_money(self.invoice.get('final_total', 0))} ج.م"))
        form.addRow("المتبقي:", QLabel(f"{fmt_money(self.invoice.get('remaining', 0))} ج.م"))

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, float(self.invoice.get("remaining", 0)))
        self.amount_spin.setValue(float(self.invoice.get("remaining", 0)))
        self.amount_spin.setDecimals(2)
        self.amount_spin.setSuffix(" ج.م")
        form.addRow("مبلغ السداد:", self.amount_spin)

        self.date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        form.addRow("التاريخ:", self.date_edit)

        layout.addLayout(form)

        save_btn = QPushButton("سداد نقدي")
        save_btn.setFixedHeight(40)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #22c55e;
                color: white;
                font-size: 14px;
                font-weight: bold;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover { background-color: #16a34a; }
        """)
        save_btn.clicked.connect(self._save)
        layout.addWidget(save_btn)

    def _save(self):
        amount = self.amount_spin.value()
        date = self.date_edit.date().toString("yyyy-MM-dd")
        db_manager.collect_sales_payment(self.invoice["id"], amount, date, self.user["id"])
        info(self, "تم", "تم سداد المديونية بنجاح")
        self.accept()


# ═══════════════════════════════════════════════════════════════════
# الشاشة الرئيسية للتقارير
# ═══════════════════════════════════════════════════════════════════

class ReportsScreen(BaseScreen):
    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(15)

        # ── Stacked Widget ─────────────────────────────────────────
        self.stacked = QWidget()
        self.stacked_layout = QVBoxLayout(self.stacked)
        self.stacked_layout.setContentsMargins(0, 0, 0, 0)
        
        # الشاشة الرئيسية (الأزرار الأربعة)
        self.main_view = self._build_main_view()
        self.stacked_layout.addWidget(self.main_view)
        
        # الشاشات الفرعية
        self.checks_view = self._build_checks_view()
        self.checks_view.setVisible(False)
        self.stacked_layout.addWidget(self.checks_view)
        
        self.projects_view = self._build_projects_view()
        self.projects_view.setVisible(False)
        self.stacked_layout.addWidget(self.projects_view)
        
        self.customers_view = self._build_customers_view()
        self.customers_view.setVisible(False)
        self.stacked_layout.addWidget(self.customers_view)
        
        self.sales_view = self._build_sales_view()
        self.sales_view.setVisible(False)
        self.stacked_layout.addWidget(self.sales_view)
        
        layout.addWidget(self.stacked)

    def _show_main_view(self):
        self.main_view.setVisible(True)
        self.checks_view.setVisible(False)
        self.projects_view.setVisible(False)
        self.customers_view.setVisible(False)
        self.sales_view.setVisible(False)

    def _show_checks_view(self):
        self.main_view.setVisible(False)
        self.checks_view.setVisible(True)
        self.projects_view.setVisible(False)
        self.customers_view.setVisible(False)
        self.sales_view.setVisible(False)
        self._load_checks()

    def _show_projects_view(self):
        self.main_view.setVisible(False)
        self.checks_view.setVisible(False)
        self.projects_view.setVisible(True)
        self.customers_view.setVisible(False)
        self.sales_view.setVisible(False)

    def _show_customers_view(self):
        self.main_view.setVisible(False)
        self.checks_view.setVisible(False)
        self.projects_view.setVisible(False)
        self.customers_view.setVisible(True)
        self.sales_view.setVisible(False)
        self._load_customers_debts()

    def _show_sales_view(self):
        self.main_view.setVisible(False)
        self.checks_view.setVisible(False)
        self.projects_view.setVisible(False)
        self.customers_view.setVisible(False)
        self.sales_view.setVisible(True)
        self._load_sales_report()

    # ═══════════════════════════════════════════════════════════════
    # الشاشة الرئيسية (4 أزرار)
    # ═══════════════════════════════════════════════════════════════

    def _build_main_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(30)

        layout.addSpacing(30)



        title = QLabel("مركز التقارير والرقابة المالية")
        title.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 24px;
                font-weight: bold;
            }
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(30)
        # Grid للأزرار
        grid = QGridLayout()
        grid.setSpacing(20)

        # الصف الأول
        btn_projects = self._create_big_button("كشف حساب المشاريع", "#3b82f6", "📁")
        btn_projects.clicked.connect(self._show_projects_view)
        grid.addWidget(btn_projects, 0, 0)

        btn_sales = self._create_big_button("المبيعات الإلكترونية", "#22c55e", "🧾")
        btn_sales.clicked.connect(self._show_sales_view)
        grid.addWidget(btn_sales, 0, 1)

        # الصف الثاني
        btn_customers = self._create_big_button("مديونيات العملاء", "#ef4444", "💰")
        btn_customers.clicked.connect(self._show_customers_view)
        grid.addWidget(btn_customers, 1, 0)

        btn_checks = self._create_big_button("متابعة الشيكات", "#eab308", "🏦")
        btn_checks.clicked.connect(self._show_checks_view)
        grid.addWidget(btn_checks, 1, 1)

        layout.addLayout(grid)
        layout.addStretch()
        return widget

    def _create_big_button(self, text, color, icon):
        btn = QPushButton(f"{icon}\n{text}")
        btn.setFixedSize(280, 120)
        btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #1e293b;
                color: white;
                font-size: 16px;
                font-weight: bold;
                border: 2px solid {color};
                border-radius: 12px;
            }}
            QPushButton:hover {{
                background-color: {color}22;
            }}
        """)
        btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        return btn

    # ═══════════════════════════════════════════════════════════════
    # شاشة متابعة الشيكات
    # ═══════════════════════════════════════════════════════════════

    def _build_checks_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        
        back_btn = QPushButton("رجوع")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #6b7280;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
        """)
        back_btn.clicked.connect(self._show_main_view)
        header.addWidget(back_btn)

        add_btn = QPushButton("إضافة شيك يدوي")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #22c55e;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
        """)
        add_btn.clicked.connect(self._add_check)
        header.addWidget(add_btn)

        header.addStretch()

        title = QLabel("متابعة فواتير الشيكات")
        title.setStyleSheet("color: #f59e0b; font-size: 18px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        layout.addLayout(header)

        # Table
        self.checks_table = QTableWidget()
        self.checks_table.setColumnCount(8)
        self.checks_table.setHorizontalHeaderLabels([
            "تم الصرف؟", "رقم الفاتورة", "العميل", "تاريخ الإصدار",
            "تاريخ الاستحقاق", "الإجمالي", "المدفوع", "المتبقي"
        ])
        self.checks_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.checks_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.checks_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.checks_table.setAlternatingRowColors(True)
        self.checks_table.verticalHeader().setVisible(False)
        self.checks_table.setStyleSheet("""
            QTableWidget {
                background-color: #0f172a;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
            }
            QTableWidget::item { padding: 10px; }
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
        hdr = self.checks_table.horizontalHeader()
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        for i in [0, 1, 3, 4, 5, 6, 7]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.checks_table)

        # Action buttons
        action_row = QHBoxLayout()
        
        cash_btn = QPushButton("تحديد مصروف")
        cash_btn.setStyleSheet("""
            QPushButton {
                background-color: #22c55e;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
        """)
        cash_btn.clicked.connect(self._mark_cashed)
        action_row.addWidget(cash_btn)

        del_btn = QPushButton("حذف")
        del_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc2626;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
        """)
        del_btn.clicked.connect(self._delete_check)
        action_row.addWidget(del_btn)

        action_row.addStretch()
        layout.addLayout(action_row)

        return widget

    def _add_check(self):
        dlg = AddCheckDialog(self)
        dlg.exec()
        self._load_checks()

    def _mark_cashed(self):
        selected = self.checks_table.selectedItems()
        if not selected:
            info(self, "تنبيه", "يرجى تحديد شيك أولاً")
            return
        row = self.checks_table.currentRow()
        check_id_item = self.checks_table.item(row, 0)
        if not check_id_item:
            return
        cid = check_id_item.data(Qt.ItemDataRole.UserRole)
        if cid is None:
            return
        db_manager.mark_check_cashed(cid, today_str(), self.current_user["id"])
        self._load_checks()

    def _delete_check(self):
        selected = self.checks_table.selectedItems()
        if not selected:
            info(self, "تنبيه", "يرجى تحديد شيك أولاً")
            return
        row = self.checks_table.currentRow()
        item = self.checks_table.item(row, 0)
        if not item:
            return
        cid = item.data(Qt.ItemDataRole.UserRole)
        if cid and confirm(self, "تأكيد الحذف", "هل تريد حذف هذا الشيك؟"):
            db_manager.delete_check(cid)
            self._load_checks()

    def _load_checks(self):
        checks = db_manager.get_all_checks()
        self.checks_table.setRowCount(len(checks))
        for i, c in enumerate(checks):
            is_cashed = bool(c.get("is_cashed"))
            status_text = "نعم" if is_cashed else "لا"
            status_item = QTableWidgetItem(status_text)
            status_item.setData(Qt.ItemDataRole.UserRole, c["id"])
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if is_cashed:
                status_item.setForeground(QColor("#22c55e"))
            else:
                status_item.setForeground(QColor("#ef4444"))
            self.checks_table.setItem(i, 0, status_item)
            self.checks_table.setItem(i, 1, QTableWidgetItem(c.get("invoice_number") or "-"))
            self.checks_table.setItem(i, 2, QTableWidgetItem(c.get("customer_name") or "-"))
            self.checks_table.setItem(i, 3, QTableWidgetItem(arabic_date(c.get("issue_date") or "")))
            self.checks_table.setItem(i, 4, QTableWidgetItem(arabic_date(c.get("due_date") or "")))
            amount_item = QTableWidgetItem(f"{fmt_money(c.get('amount', 0))} ج.م")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.checks_table.setItem(i, 5, amount_item)
            paid_item = QTableWidgetItem("مصروف" if is_cashed else "0.00 ج.م")
            paid_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.checks_table.setItem(i, 6, paid_item)
            remaining_item = QTableWidgetItem("0.00 ج.م" if is_cashed else f"{fmt_money(c.get('amount', 0))} ج.م")
            remaining_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.checks_table.setItem(i, 7, remaining_item)

    # ═══════════════════════════════════════════════════════════════
    # شاشة كشف حساب المشاريع
    # ═══════════════════════════════════════════════════════════════

    def _build_projects_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        
        back_btn = QPushButton("رجوع")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #6b7280;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
        """)
        back_btn.clicked.connect(self._show_main_view)
        header.addWidget(back_btn)

        header.addStretch()

        title = QLabel("كشف حساب المشاريع (فلتر شامل)")
        title.setStyleSheet("color: #f59e0b; font-size: 18px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        layout.addLayout(header)

        # Filter bar
        filter_bar = QHBoxLayout()
        
        filter_bar.addWidget(QLabel("من:"))
        self.proj_from_date = QDateEdit(QDate.currentDate().addMonths(-1))
        self.proj_from_date.setCalendarPopup(True)
        self.proj_from_date.setDisplayFormat("dd/MM/yyyy")
        self.proj_from_date.setStyleSheet(self._input_style())
        filter_bar.addWidget(self.proj_from_date)

        filter_bar.addWidget(QLabel("إلى:"))
        self.proj_to_date = QDateEdit(QDate.currentDate())
        self.proj_to_date.setCalendarPopup(True)
        self.proj_to_date.setDisplayFormat("dd/MM/yyyy")
        self.proj_to_date.setStyleSheet(self._input_style())
        filter_bar.addWidget(self.proj_to_date)

        self.proj_search = QLineEdit()
        self.proj_search.setPlaceholderText("ابحث هنا...")
        self.proj_search.setStyleSheet(self._input_style())
        filter_bar.addWidget(self.proj_search)

        filter_btn = QPushButton("بحث")
        filter_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
        """)
        filter_bar.addWidget(filter_btn)

        layout.addLayout(filter_bar)

        # Table
        self.projects_table = QTableWidget()
        self.projects_table.setColumnCount(8)
        self.projects_table.setHorizontalHeaderLabels([
            "اسم المشروع", "كود المشروع", "آخر تاريخ", "نوع المعاملة",
            "عدد الفواتير", "الإجمالي", "المدفوع", "المتبقي"
        ])
        self.projects_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.projects_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.projects_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.projects_table.setAlternatingRowColors(True)
        self.projects_table.verticalHeader().setVisible(False)
        self.projects_table.setStyleSheet("""
            QTableWidget {
                background-color: #0f172a;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
            }
            QTableWidget::item { padding: 10px; }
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
        hdr = self.projects_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for i in [1, 2, 3, 4, 5, 6, 7]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.projects_table)

        # Summary
        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(40)

        total_lbl = QLabel("الإجمالي الكلي")
        total_lbl.setStyleSheet("color: #94a3b8; font-size: 13px;")
        total_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.total_value = QLabel("0.00")
        self.total_value.setStyleSheet("color: #3b82f6; font-size: 20px; font-weight: bold;")
        self.total_value.setAlignment(Qt.AlignmentFlag.AlignCenter)

        paid_lbl = QLabel("إجمالي المدفوع")
        paid_lbl.setStyleSheet("color: #94a3b8; font-size: 13px;")
        paid_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.paid_value = QLabel("0.00")
        self.paid_value.setStyleSheet("color: #22c55e; font-size: 20px; font-weight: bold;")
        self.paid_value.setAlignment(Qt.AlignmentFlag.AlignCenter)

        remaining_lbl = QLabel("إجمالي المتبقي")
        remaining_lbl.setStyleSheet("color: #94a3b8; font-size: 13px;")
        remaining_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.remaining_value = QLabel("0.00")
        self.remaining_value.setStyleSheet("color: #ef4444; font-size: 20px; font-weight: bold;")
        self.remaining_value.setAlignment(Qt.AlignmentFlag.AlignCenter)

        summary_layout.addWidget(total_lbl)
        summary_layout.addWidget(self.total_value)
        summary_layout.addSpacing(40)
        summary_layout.addWidget(paid_lbl)
        summary_layout.addWidget(self.paid_value)
        summary_layout.addSpacing(40)
        summary_layout.addWidget(remaining_lbl)
        summary_layout.addWidget(self.remaining_value)
        summary_layout.addStretch()

        layout.addLayout(summary_layout)

        return widget

    # ═══════════════════════════════════════════════════════════════
    # شاشة مديونيات العملاء
    # ══════════════════════════════════════════════════════════════

    def _build_customers_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        
        back_btn = QPushButton("رجوع")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #6b7280;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
        """)
        back_btn.clicked.connect(self._show_main_view)
        header.addWidget(back_btn)

        self.show_all_checkbox = QCheckBox("عرض السجل الكامل (شامل)")
        self.show_all_checkbox.setStyleSheet("""
            QCheckBox {
                color: #94a3b8;
                font-size: 13px;
                background: transparent;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #475569;
                border-radius: 4px;
                background-color: #1e293b;
            }
            QCheckBox::indicator:checked {
                background-color: #22c55e;
                border-color: #22c55e;
            }
        """)
        self.show_all_checkbox.stateChanged.connect(self._load_customers_debts)
        header.addWidget(self.show_all_checkbox)

        header.addStretch()

        title = QLabel("مديونيات العملاء (آجل)")
        title.setStyleSheet("color: #ef4444; font-size: 18px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        layout.addLayout(header)

        # Table
        self.customers_table = QTableWidget()
        self.customers_table.setColumnCount(7)
        self.customers_table.setHorizontalHeaderLabels([
            "رقم الفاتورة", "التاريخ", "العميل", "الإجمالي", "المدفوع", "المتبقي", "الحالة"
        ])
        self.customers_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.customers_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.customers_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.customers_table.setAlternatingRowColors(True)
        self.customers_table.verticalHeader().setVisible(False)
        self.customers_table.setStyleSheet("""
            QTableWidget {
                background-color: #0f172a;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
            }
            QTableWidget::item { padding: 10px; }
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
        hdr = self.customers_table.horizontalHeader()
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        for i in [0, 1, 3, 4, 5, 6]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.customers_table)

        # Pay button
        pay_btn = QPushButton("سداد مديونية محددة")
        pay_btn.setStyleSheet("""
            QPushButton {
                background-color: #22c55e;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        pay_btn.clicked.connect(self._pay_debt)
        layout.addWidget(pay_btn)

        return widget

    def _load_customers_debts(self):
        show_all = self.show_all_checkbox.isChecked()
        invoices = db_manager.get_all_sales_invoices()
        
        if not show_all:
            invoices = [inv for inv in invoices if float(inv.get("remaining", 0)) > 0]
        
        self.customers_table.setRowCount(len(invoices))
        
        for i, inv in enumerate(invoices):
            self.customers_table.setItem(i, 0, QTableWidgetItem(inv.get("invoice_number", "")))
            self.customers_table.setItem(i, 1, QTableWidgetItem(arabic_date(inv.get("date", ""))))
            self.customers_table.setItem(i, 2, QTableWidgetItem(inv.get("customer_name") or "نقدي"))
            
            total_item = QTableWidgetItem(f"{fmt_money(inv.get('final_total', 0))} ج.م")
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.customers_table.setItem(i, 3, total_item)
            
            paid_item = QTableWidgetItem(f"{fmt_money(inv.get('paid', 0))} ج.م")
            paid_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.customers_table.setItem(i, 4, paid_item)
            
            remaining = float(inv.get("remaining", 0))
            remaining_item = QTableWidgetItem(f"{fmt_money(remaining)} ج.م")
            remaining_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if remaining > 0:
                remaining_item.setForeground(QColor("#ef4444"))
            self.customers_table.setItem(i, 5, remaining_item)
            
            status = "مُسدد" if remaining <= 0 else "مستحق"
            status_item = QTableWidgetItem(status)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if status == "مُسدد":
                status_item.setForeground(QColor("#22c55e"))
            else:
                status_item.setForeground(QColor("#ef4444"))
            self.customers_table.setItem(i, 6, status_item)

    def _pay_debt(self):
        selected = self.customers_table.selectedItems()
        if not selected:
            info(self, "تنبيه", "يرجى تحديد فاتورة أولاً")
            return
        row = self.customers_table.currentRow()
        invoice_number = self.customers_table.item(row, 0).text()
        
        invoices = db_manager.get_all_sales_invoices()
        invoice = None
        for inv in invoices:
            if inv.get("invoice_number") == invoice_number:
                invoice = inv
                break
        
        if invoice:
            dlg = PayDebtDialog(self, self.current_user, invoice)
            dlg.exec()
            self._load_customers_debts()

    # ═══════════════════════════════════════════════════════════════
    # شاشة المبيعات الإلكترونية
    # ══════════════════════════════════════════════════════════════

    def _build_sales_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        # Header
        header = QHBoxLayout()
        
        back_btn = QPushButton("رجوع")
        back_btn.setStyleSheet("""
            QPushButton {
                background-color: #6b7280;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
        """)
        back_btn.clicked.connect(self._show_main_view)
        header.addWidget(back_btn)

        header.addStretch()

        title = QLabel("المبيعات الإلكترونية")
        title.setStyleSheet("color: #22c55e; font-size: 18px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        layout.addLayout(header)

        # Filter bar
        filter_bar = QHBoxLayout()
        
        filter_bar.addWidget(QLabel("من:"))
        self.sales_from_date = QDateEdit(QDate.currentDate().addMonths(-1))
        self.sales_from_date.setCalendarPopup(True)
        self.sales_from_date.setDisplayFormat("dd/MM/yyyy")
        self.sales_from_date.setStyleSheet(self._input_style())
        filter_bar.addWidget(self.sales_from_date)

        filter_bar.addWidget(QLabel("إلى:"))
        self.sales_to_date = QDateEdit(QDate.currentDate())
        self.sales_to_date.setCalendarPopup(True)
        self.sales_to_date.setDisplayFormat("dd/MM/yyyy")
        self.sales_to_date.setStyleSheet(self._input_style())
        filter_bar.addWidget(self.sales_to_date)

        filter_btn = QPushButton("عرض")
        filter_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: bold;
            }
        """)
        filter_btn.clicked.connect(self._load_sales_report)
        filter_bar.addWidget(filter_btn)

        filter_bar.addStretch()
        layout.addLayout(filter_bar)

        # Table
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(7)
        self.sales_table.setHorizontalHeaderLabels([
            "رقم الفاتورة", "التاريخ", "العميل", "الإجمالي", "المدفوع", "المتبقي", "الحالة"
        ])
        self.sales_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.sales_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.sales_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.sales_table.setAlternatingRowColors(True)
        self.sales_table.verticalHeader().setVisible(False)
        self.sales_table.setStyleSheet("""
            QTableWidget {
                background-color: #0f172a;
                color: white;
                border: 1px solid #334155;
                border-radius: 8px;
                gridline-color: #334155;
            }
            QTableWidget::item { padding: 10px; }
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
        hdr = self.sales_table.horizontalHeader()
        hdr.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        for i in [0, 1, 3, 4, 5, 6]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.sales_table)

        # Summary
        summary_layout = QHBoxLayout()
        summary_layout.setSpacing(40)

        total_lbl = QLabel("إجمالي المبيعات")
        total_lbl.setStyleSheet("color: #94a3b8; font-size: 13px;")
        total_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sales_total_value = QLabel("0.00")
        self.sales_total_value.setStyleSheet("color: #3b82f6; font-size: 20px; font-weight: bold;")
        self.sales_total_value.setAlignment(Qt.AlignmentFlag.AlignCenter)

        paid_lbl = QLabel("إجمالي المحصل")
        paid_lbl.setStyleSheet("color: #94a3b8; font-size: 13px;")
        paid_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sales_paid_value = QLabel("0.00")
        self.sales_paid_value.setStyleSheet("color: #22c55e; font-size: 20px; font-weight: bold;")
        self.sales_paid_value.setAlignment(Qt.AlignmentFlag.AlignCenter)

        remaining_lbl = QLabel("إجمالي المتبقي")
        remaining_lbl.setStyleSheet("color: #94a3b8; font-size: 13px;")
        remaining_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.sales_remaining_value = QLabel("0.00")
        self.sales_remaining_value.setStyleSheet("color: #ef4444; font-size: 20px; font-weight: bold;")
        self.sales_remaining_value.setAlignment(Qt.AlignmentFlag.AlignCenter)

        summary_layout.addWidget(total_lbl)
        summary_layout.addWidget(self.sales_total_value)
        summary_layout.addSpacing(40)
        summary_layout.addWidget(paid_lbl)
        summary_layout.addWidget(self.sales_paid_value)
        summary_layout.addSpacing(40)
        summary_layout.addWidget(remaining_lbl)
        summary_layout.addWidget(self.sales_remaining_value)
        summary_layout.addStretch()

        layout.addLayout(summary_layout)

        return widget

    def _load_sales_report(self):
        date_from = self.sales_from_date.date().toString("yyyy-MM-dd")
        date_to = self.sales_to_date.date().toString("yyyy-MM-dd")
        invoices = db_manager.get_all_sales_invoices(date_from, date_to)
        
        self.sales_table.setRowCount(len(invoices))
        
        total = 0
        paid = 0
        remaining = 0
        
        for i, inv in enumerate(invoices):
            self.sales_table.setItem(i, 0, QTableWidgetItem(inv.get("invoice_number", "")))
            self.sales_table.setItem(i, 1, QTableWidgetItem(arabic_date(inv.get("date", ""))))
            self.sales_table.setItem(i, 2, QTableWidgetItem(inv.get("customer_name") or "نقدي"))
            
            inv_total = float(inv.get("final_total", 0))
            inv_paid = float(inv.get("paid", 0))
            inv_remaining = float(inv.get("remaining", 0))
            
            total_item = QTableWidgetItem(f"{fmt_money(inv_total)} ج.م")
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sales_table.setItem(i, 3, total_item)
            
            paid_item = QTableWidgetItem(f"{fmt_money(inv_paid)} ج.م")
            paid_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sales_table.setItem(i, 4, paid_item)
            
            remaining_item = QTableWidgetItem(f"{fmt_money(inv_remaining)} ج.م")
            remaining_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if inv_remaining > 0:
                remaining_item.setForeground(QColor("#ef4444"))
            self.sales_table.setItem(i, 5, remaining_item)
            
            status = "مُسدد" if inv_remaining <= 0 else "مستحق"
            status_item = QTableWidgetItem(status)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if status == "مُسدد":
                status_item.setForeground(QColor("#22c55e"))
            else:
                status_item.setForeground(QColor("#ef4444"))
            self.sales_table.setItem(i, 6, status_item)
            
            total += inv_total
            paid += inv_paid
            remaining += inv_remaining
        
        self.sales_total_value.setText(f"{fmt_money(total)}")
        self.sales_paid_value.setText(f"{fmt_money(paid)}")
        self.sales_remaining_value.setText(f"{fmt_money(remaining)}")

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

    def refresh(self):
        pass