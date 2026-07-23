from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QFormLayout,
    QLineEdit, QDoubleSpinBox, QDateEdit, QAbstractItemView,
    QWidget, QTabWidget, QComboBox, QTextEdit, QSpinBox, QTimeEdit,
    QCheckBox, QScrollArea
)
from PyQt6.QtCore import Qt, QDate, QTime
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, today_str, confirm, info, error, arabic_date


# ═══════════════════════════════════════════════════════════════════
# Dialog: إضافة/تعديل موظف
# ══════════════════════════════════════════════════════════════════

class AddEmployeeDialog(QDialog):
    def __init__(self, parent, employee=None):
        super().__init__(parent)
        self.employee = employee
        self.setWindowTitle("تعديل موظف" if employee else "إضافة موظف جديد")
        self.setFixedSize(440, 420)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build()
        if employee:
            self._load()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        title = QLabel("تعديل موظف" if self.employee else "إضافة موظف جديد")
        title.setStyleSheet("color: #f59e0b; font-size: 16px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("اسم الموظف")
        form.addRow("الاسم:", self.name_edit)

        self.position_edit = QLineEdit()
        self.position_edit.setPlaceholderText("المسمى الوظيفي")
        form.addRow("الوظيفة:", self.position_edit)

        self.salary_spin = QDoubleSpinBox()
        self.salary_spin.setRange(0, 9999999)
        self.salary_spin.setDecimals(2)
        self.salary_spin.setSuffix(" ج.م")
        form.addRow("الراتب:", self.salary_spin)

        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("رقم الهاتف")
        form.addRow("الهاتف:", self.phone_edit)

        self.hire_date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.hire_date_edit.setCalendarPopup(True)
        self.hire_date_edit.setDisplayFormat("dd/MM/yyyy")
        form.addRow("تاريخ التعيين:", self.hire_date_edit)

        self.notes_edit = QTextEdit()
        self.notes_edit.setPlaceholderText("ملاحظات")
        self.notes_edit.setMaximumHeight(70)
        form.addRow("ملاحظات:", self.notes_edit)

        layout.addLayout(form)
        btns = QHBoxLayout()
        save = QPushButton(" حفظ")
        save.setStyleSheet("""
            QPushButton {
                background-color: #22c55e; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 20px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #16a34a; }
        """)
        save.setFixedHeight(38)
        save.clicked.connect(self._save)
        cancel = QPushButton("إلغاء")
        cancel.setStyleSheet("""
            QPushButton {
                background-color: #dc2626; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 20px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #b91c1c; }
        """)
        cancel.setFixedHeight(38)
        cancel.clicked.connect(self.reject)
        btns.addWidget(save)
        btns.addWidget(cancel)
        layout.addLayout(btns)

    def _load(self):
        e = self.employee
        self.name_edit.setText(e.get("name") or "")
        self.position_edit.setText(e.get("position") or "")
        self.salary_spin.setValue(float(e.get("salary") or 0))
        self.phone_edit.setText(e.get("phone") or "")
        if e.get("hire_date"):
            self.hire_date_edit.setDate(QDate.fromString(e["hire_date"], "yyyy-MM-dd"))
        self.notes_edit.setPlainText(e.get("notes") or "")

    def _save(self):
        name = self.name_edit.text().strip()
        if not name:
            error(self, "خطأ", "يرجى إدخال اسم الموظف")
            return
        position = self.position_edit.text().strip()
        salary = self.salary_spin.value()
        phone = self.phone_edit.text().strip()
        hire_date = self.hire_date_edit.date().toString("yyyy-MM-dd")
        notes = self.notes_edit.toPlainText().strip()

        if self.employee:
            db_manager.update_employee(self.employee["id"], name, position, salary, phone, hire_date, notes)
            info(self, "تم", "تم تحديث بيانات الموظف بنجاح")
        else:
            db_manager.add_employee(name, position, salary, phone, hire_date, notes)
            info(self, "تم", "تم إضافة الموظف بنجاح")
        self.accept()


# ══════════════════════════════════════════════════════════════════
# Dialog: صرف راتب
# ══════════════════════════════════════════════════════════════════

class PaySalaryDialog(QDialog):
    def __init__(self, parent, user, employee):
        super().__init__(parent)
        self.user = user
        self.employee = employee
        self.setWindowTitle(f"صرف راتب - {employee['name']}")
        self.setFixedSize(400, 340)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        title = QLabel(f"صرف راتب - {self.employee['name']}")
        title.setStyleSheet("color: #f59e0b; font-size: 15px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)
        form.addRow("الموظف:", QLabel(self.employee["name"]))
        form.addRow("الراتب الأساسي:", QLabel(f"{fmt_money(self.employee.get('salary', 0))} ج.م"))

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 9999999)
        self.amount_spin.setValue(float(self.employee.get("salary") or 0))
        self.amount_spin.setDecimals(2)
        self.amount_spin.setSuffix(" ج.م")
        form.addRow("المبلغ:", self.amount_spin)

        self.month_spin = QSpinBox()
        self.month_spin.setRange(1, 12)
        self.month_spin.setValue(QDate.currentDate().month())
        form.addRow("الشهر:", self.month_spin)

        self.year_spin = QSpinBox()
        self.year_spin.setRange(2020, 2050)
        self.year_spin.setValue(QDate.currentDate().year())
        form.addRow("السنة:", self.year_spin)

        self.date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        form.addRow("تاريخ الصرف:", self.date_edit)

        self.notes_edit = QLineEdit()
        form.addRow("ملاحظات:", self.notes_edit)

        layout.addLayout(form)
        btns = QHBoxLayout()
        save = QPushButton("صرف الراتب")
        save.setStyleSheet("""
            QPushButton {
                background-color: #22c55e; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 20px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #16a34a; }
        """)
        save.setFixedHeight(38)
        save.clicked.connect(self._save)
        cancel = QPushButton("إلغاء")
        cancel.setStyleSheet("""
            QPushButton {
                background-color: #dc2626; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 20px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #b91c1c; }
        """)
        cancel.setFixedHeight(38)
        cancel.clicked.connect(self.reject)
        btns.addWidget(save)
        btns.addWidget(cancel)
        layout.addLayout(btns)

    def _save(self):
        amount = self.amount_spin.value()
        month = self.month_spin.value()
        year = self.year_spin.value()
        date = self.date_edit.date().toString("yyyy-MM-dd")
        notes = self.notes_edit.text().strip()
        db_manager.add_salary_payment(self.employee["id"], amount, month, year, date, notes, self.user["id"])
        info(self, "تم", "تم صرف الراتب وتسجيله بنجاح")
        self.accept()


# ══════════════════════════════════════════════════════════════════
# Dialog: إعطاء سلفة
# ═════════════════════════════════════════════════════════════════

class GiveAdvanceDialog(QDialog):
    def __init__(self, parent, user, employees):
        super().__init__(parent)
        self.user = user
        self.employees = employees
        self.setWindowTitle("إعطاء سلفة لموظف")
        self.setFixedSize(450, 320)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        title = QLabel("إعطاء سلفة لموظف")
        title.setStyleSheet("color: #f59e0b; font-size: 16px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)

        self.employee_combo = QComboBox()
        self.employee_combo.addItem("-- اختر موظف --", None)
        for emp in self.employees:
            self.employee_combo.addItem(emp["name"], emp["id"])
        form.addRow("موظف:", self.employee_combo)

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 9999999)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setSuffix(" ج.م")
        form.addRow("مبلغ السلفة:", self.amount_spin)

        self.reason_edit = QLineEdit()
        self.reason_edit.setPlaceholderText("سبب السلفة")
        form.addRow("سبب السلفة:", self.reason_edit)

        self.notes_edit = QLineEdit()
        self.notes_edit.setPlaceholderText("ملاحظة")
        form.addRow("ملاحظة:", self.notes_edit)

        self.date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        form.addRow("التاريخ:", self.date_edit)

        layout.addLayout(form)
        btns = QHBoxLayout()
        save = QPushButton("إعطاء سلفة")
        save.setStyleSheet("""
            QPushButton {
                background-color: #ea580c; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 20px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #c2410c; }
        """)
        save.setFixedHeight(38)
        save.clicked.connect(self._save)
        cancel = QPushButton("إلغاء")
        cancel.setStyleSheet("""
            QPushButton {
                background-color: #6b7280; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 20px; 
                font-weight: bold;
            }
        """)
        cancel.setFixedHeight(38)
        cancel.clicked.connect(self.reject)
        btns.addWidget(save)
        btns.addWidget(cancel)
        layout.addLayout(btns)

    def _save(self):
        employee_id = self.employee_combo.currentData()
        if not employee_id:
            error(self, "خطأ", "يرجى اختيار موظف")
            return
        amount = self.amount_spin.value()
        if amount <= 0:
            error(self, "خطأ", "يرجى إدخال مبلغ صحيح")
            return
        reason = self.reason_edit.text().strip()
        notes = self.notes_edit.text().strip()
        date = self.date_edit.date().toString("yyyy-MM-dd")
        db_manager.add_advance(employee_id, amount, reason, notes, date, self.user["id"])
        info(self, "تم", "تم إعطاء السلفة بنجاح")
        self.accept()


# ══════════════════════════════════════════════════════════════════
# Dialog: سداد سلفة
# ══════════════════════════════════════════════════════════════════

class PayAdvanceDialog(QDialog):
    def __init__(self, parent, user, advance):
        super().__init__(parent)
        self.user = user
        self.advance = advance
        self.setWindowTitle(f"سداد سلفة - {advance.get('employee_name', '')}")
        self.setFixedSize(400, 280)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        title = QLabel(f"سداد سلفة - {self.advance.get('employee_name', '')}")
        title.setStyleSheet("color: #f59e0b; font-size: 15px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(10)
        form.addRow("الموظف:", QLabel(self.advance.get("employee_name", "")))
        form.addRow("المبلغ الكلي:", QLabel(f"{fmt_money(self.advance.get('amount', 0))} ج.م"))
        form.addRow("المتبقي:", QLabel(f"{fmt_money(self.advance.get('remaining', 0))} ج.م"))

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, float(self.advance.get("remaining", 0)))
        self.amount_spin.setValue(float(self.advance.get("remaining", 0)))
        self.amount_spin.setDecimals(2)
        self.amount_spin.setSuffix(" ج.م")
        form.addRow("مبلغ السداد:", self.amount_spin)

        self.date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("dd/MM/yyyy")
        form.addRow("التاريخ:", self.date_edit)

        self.notes_edit = QLineEdit()
        form.addRow("ملاحظات:", self.notes_edit)

        layout.addLayout(form)
        btns = QHBoxLayout()
        save = QPushButton("سداد نقدي")
        save.setStyleSheet("""
            QPushButton {
                background-color: #22c55e; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 20px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #16a34a; }
        """)
        save.setFixedHeight(38)
        save.clicked.connect(self._save)
        cancel = QPushButton("إلغاء")
        cancel.setStyleSheet("""
            QPushButton {
                background-color: #6b7280; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 20px; 
                font-weight: bold;
            }
        """)
        cancel.setFixedHeight(38)
        cancel.clicked.connect(self.reject)
        btns.addWidget(save)
        btns.addWidget(cancel)
        layout.addLayout(btns)

    def _save(self):
        amount = self.amount_spin.value()
        date = self.date_edit.date().toString("yyyy-MM-dd")
        notes = self.notes_edit.text().strip()
        db_manager.pay_advance(self.advance["id"], amount, date, notes, self.user["id"])
        info(self, "تم", "تم سداد السلفة بنجاح")
        self.accept()


# ══════════════════════════════════════════════════════════════════
# الشاشة الرئيسية
# ══════════════════════════════════════════════════════════════════

class EmployeesScreen(BaseScreen):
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
        back_btn = QPushButton("رجوع")
        back_btn.setObjectName("btn_blue")
        back_btn.setFixedHeight(36)
        back_btn.setFixedWidth(80)
        back_btn.clicked.connect(self._go_back)
        
        title = QLabel("إدارة الموظفين والرواتب والحضور")
        title.setStyleSheet("color: #f59e0b; font-size: 20px; font-weight: bold;")
        
        header.addWidget(back_btn)
        header.addStretch()
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        # ── Tabs ───────────────────────────────────────────────────
        self.tabs = QTabWidget()
        self.tabs.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #334155;
                background-color: #1e293b;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #334155;
                color: white;
                padding: 10px 20px;
                margin-right: 4px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #ea580c;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: #475569;
            }
        """)
        
        self.tabs.addTab(self._build_employees_tab(), "👷 سجل الموظفين")
        self.tabs.addTab(self._build_attendance_tab(), "الحضور والانصراف")
        self.tabs.addTab(self._build_advances_tab(), "السلف (تقسيط)")
        self.tabs.addTab(self._build_salaries_tab(), "الرواتب والسجل المالي")
        
        layout.addWidget(self.tabs)

    def _go_back(self):
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    # ═══════════════════════════════════════════════════════════════
    # تبويب 1: سجل الموظفين
    # ═══════════════════════════════════════════════════════════════

    def _build_employees_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # ── شريط الإدخال ─────────────────────────────────────────
        input_bar = QHBoxLayout()
        input_bar.setSpacing(10)

        self.emp_name_input = QLineEdit()
        self.emp_name_input.setPlaceholderText("اسم الموظف")
        self.emp_name_input.setStyleSheet(self._input_style())
        input_bar.addWidget(self.emp_name_input, 3)

        self.emp_phone_input = QLineEdit()
        self.emp_phone_input.setPlaceholderText("الهاتف")
        self.emp_phone_input.setStyleSheet(self._input_style())
        input_bar.addWidget(self.emp_phone_input, 2)

        self.emp_salary_input = QLineEdit()
        self.emp_salary_input.setPlaceholderText("الراتب")
        self.emp_salary_input.setStyleSheet(self._input_style())
        input_bar.addWidget(self.emp_salary_input, 2)

        self.pay_type_combo = QComboBox()
        self.pay_type_combo.addItems(["شهري", "يومي", "بالقطعة"])
        self.pay_type_combo.setStyleSheet(self._input_style())
        input_bar.addWidget(self.pay_type_combo, 1)

        add_btn = QPushButton("إضافة ")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #22c55e; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 16px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #16a34a; }
        """)
        add_btn.clicked.connect(self._quick_add_employee)
        input_bar.addWidget(add_btn)

        layout.addLayout(input_bar)

        # ── Header للجدول ───────────────────────────────────────
        table_header = QHBoxLayout()
        table_header.setSpacing(10)
        
        archive_btn = QPushButton("📁 عرض الأرشيف")
        archive_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 6px 14px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #2563eb; }
        """)
        archive_btn.clicked.connect(self._show_archive)
        table_header.addWidget(archive_btn)
        
        table_header.addStretch()
        
        emp_count_lbl = QLabel("قائمة الموظفين الحاليين")
        emp_count_lbl.setStyleSheet("color: #f59e0b; font-weight: bold; font-size: 14px;")
        table_header.addWidget(emp_count_lbl)
        
        layout.addLayout(table_header)

        # ─ الجدول ─────────────────────────────────────────────
        self.emp_table = QTableWidget()
        self.emp_table.setColumnCount(7)
        self.emp_table.setHorizontalHeaderLabels([
            "م", "الاسم", "الهاتف", "الراتب", "نظام القبض", "ملف كامل", "إجراء"
        ])
        self.emp_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.emp_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.emp_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.emp_table.verticalHeader().setVisible(False)
        self.emp_table.setAlternatingRowColors(True)
        self.emp_table.setStyleSheet("""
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
        hdr = self.emp_table.horizontalHeader()
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        for i in [0, 2, 3, 4, 5, 6]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.emp_table)
        return widget

    def _quick_add_employee(self):
        """إضافة سريعة للموظف."""
        name = self.emp_name_input.text().strip()
        if not name:
            error(self, "خطأ", "يرجى إدخال اسم الموظف")
            return
        
        phone = self.emp_phone_input.text().strip()
        salary_text = self.emp_salary_input.text().strip()
        salary = float(salary_text) if salary_text else 0
        pay_type = self.pay_type_combo.currentText()
        
        try:
            db_manager.add_employee(name, pay_type, salary, phone, today_str(), "")
            info(self, "تم", f"تم إضافة الموظف: {name}")
            self.emp_name_input.clear()
            self.emp_phone_input.clear()
            self.emp_salary_input.clear()
            self.refresh()
        except Exception as e:
            error(self, "خطأ", f"حدث خطأ: {str(e)}")

    def _show_archive(self):
        """عرض الموظفين المحذوفين (الأرشيف)."""
        info(self, "الأرشيف", "سيتم عرض الموظفين المحذوفين قريباً")

    # ══════════════════════════════════════════════════════════════
    # تبويب 2: الحضور والانصراف
    # ══════════════════════════════════════════════════════════════

    def _build_attendance_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # ── شريط التسجيل ───────────────────────────────────────
        top_bar = QHBoxLayout()
        top_bar.setSpacing(10)

        top_bar.addWidget(QLabel("تسجيل اليوم:"))
        self.att_date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.att_date_edit.setCalendarPopup(True)
        self.att_date_edit.setDisplayFormat("dd/MM/yyyy")
        self.att_date_edit.setStyleSheet(self._input_style())
        top_bar.addWidget(self.att_date_edit)

        self.att_status_combo = QComboBox()
        self.att_status_combo.addItems(["حاضر", "غائب", "إجازة", "نصف يوم"])
        self.att_status_combo.setStyleSheet(self._input_style())
        top_bar.addWidget(self.att_status_combo)

        save_att_btn = QPushButton("💾 حفظ التغييرات")
        save_att_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 16px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1d4ed8; }
        """)
        save_att_btn.clicked.connect(self._save_attendance)
        top_bar.addWidget(save_att_btn)

        top_bar.addStretch()

        smart_btn = QPushButton("📋 السجل الذكي (بحث قديم)")
        smart_btn.setStyleSheet("""
            QPushButton {
                background-color: #ea580c; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 16px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #c2410c; }
        """)
        smart_btn.clicked.connect(self._show_old_attendance)
        top_bar.addWidget(smart_btn)

        layout.addLayout(top_bar)

        # ── الجدول ─────────────────────────────────────────────
        self.att_table = QTableWidget()
        self.att_table.setColumnCount(5)
        self.att_table.setHorizontalHeaderLabels([
            "الموظف", "الحالة", "حضور", "انصراف", "ملاحظات"
        ])
        self.att_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.att_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.att_table.verticalHeader().setVisible(False)
        self.att_table.setAlternatingRowColors(True)
        self.att_table.setStyleSheet("""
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
        hdr = self.att_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for i in [1, 2, 3, 4]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.att_table)
        return widget

    def _save_attendance(self):
        """حفظ الحضور والانصراف."""
        date = self.att_date_edit.date().toString("yyyy-MM-dd")
        employees = db_manager.get_all_employees()
        user_id = self.current_user.get("id")
        
        for row in range(self.att_table.rowCount()):
            emp_id_item = self.att_table.item(row, 0)
            if not emp_id_item:
                continue
            emp_id = emp_id_item.data(Qt.ItemDataRole.UserRole)
            
            # الحالة
            status_widget = self.att_table.cellWidget(row, 1)
            status_combo = status_widget.findChild(QComboBox) if status_widget else None
            status = status_combo.currentText() if status_combo else "حاضر"
            
            # الحضور
            check_in_widget = self.att_table.cellWidget(row, 2)
            check_in_edit = check_in_widget.findChild(QTimeEdit) if check_in_widget else None
            check_in = check_in_edit.time().toString("HH:mm") if check_in_edit else ""
            
            # الانصراف
            check_out_widget = self.att_table.cellWidget(row, 3)
            check_out_edit = check_out_widget.findChild(QTimeEdit) if check_out_widget else None
            check_out = check_out_edit.time().toString("HH:mm") if check_out_edit else ""
            
            # الملاحظات
            notes_item = self.att_table.item(row, 4)
            notes = notes_item.text() if notes_item else ""
            
            db_manager.save_attendance(emp_id, date, status, check_in, check_out, notes, user_id)
        
        info(self, "تم", "تم حفظ الحضور والانصراف بنجاح")

    def _show_old_attendance(self):
        """عرض سجل قديم."""
        info(self, "السجل الذكي", "سيتم فتح نافذة البحث في السجلات القديمة")

    # ═══════════════════════════════════════════════════════════════
    # تبويب 3: إدارة السلف
    # ═══════════════════════════════════════════════════════════════

    def _build_advances_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # ── شريط الإدخال ───────────────────────────────────────
        input_bar = QHBoxLayout()
        input_bar.setSpacing(10)

        input_bar.addWidget(QLabel("موظف:"))
        self.adv_emp_combo = QComboBox()
        self.adv_emp_combo.addItem("-- اختر موظف --", None)
        self.adv_emp_combo.setStyleSheet(self._input_style())
        input_bar.addWidget(self.adv_emp_combo, 2)

        input_bar.addWidget(QLabel("مبلغ:"))
        self.adv_amount_combo = QComboBox()
        self.adv_amount_combo.addItems(["مبلغ", "500", "1000", "2000", "5000"])
        self.adv_amount_combo.setStyleSheet(self._input_style())
        input_bar.addWidget(self.adv_amount_combo, 1)

        self.adv_amount_input = QLineEdit()
        self.adv_amount_input.setPlaceholderText("مبلغ السلفة")
        self.adv_amount_input.setStyleSheet(self._input_style())
        input_bar.addWidget(self.adv_amount_input, 2)

        self.adv_notes_input = QLineEdit()
        self.adv_notes_input.setPlaceholderText("ملاحظة")
        self.adv_notes_input.setStyleSheet(self._input_style())
        input_bar.addWidget(self.adv_notes_input, 2)

        self.adv_reason_input = QLineEdit()
        self.adv_reason_input.setPlaceholderText("سبب السلفة")
        self.adv_reason_input.setStyleSheet(self._input_style())
        input_bar.addWidget(self.adv_reason_input, 2)

        give_btn = QPushButton("إعطاء سلفة")
        give_btn.setStyleSheet("""
            QPushButton {
                background-color: #ea580c; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 16px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #c2410c; }
        """)
        give_btn.clicked.connect(self._give_advance)
        input_bar.addWidget(give_btn)

        layout.addLayout(input_bar)

        # ── Header ─────────────────────────────────────────────
        header_bar = QHBoxLayout()
        
        self.show_settled_checkbox = QCheckBox("عرض السلف المنتهية (الأرشيف)")
        self.show_settled_checkbox.setStyleSheet("""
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
        self.show_settled_checkbox.stateChanged.connect(self.refresh)
        header_bar.addWidget(self.show_settled_checkbox)
        
        header_bar.addStretch()
        
        adv_title = QLabel(" سجل السلف (التقسيط والمديونيات)")
        adv_title.setStyleSheet("color: #f59e0b; font-weight: bold; font-size: 14px;")
        header_bar.addWidget(adv_title)
        
        layout.addLayout(header_bar)

        # ── الجدول ─────────────────────────────────────────────
        self.adv_table = QTableWidget()
        self.adv_table.setColumnCount(7)
        self.adv_table.setHorizontalHeaderLabels([
            "الموظف", "المبلغ الكلي", "المدفوع", "المتبقي", "التاريخ", "ملاحظات", "سداد نقدي"
        ])
        self.adv_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.adv_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.adv_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.adv_table.verticalHeader().setVisible(False)
        self.adv_table.setAlternatingRowColors(True)
        self.adv_table.setStyleSheet("""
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
        hdr = self.adv_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for i in [1, 2, 3, 4, 5, 6]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.adv_table)
        return widget

    def _give_advance(self):
        """إعطاء سلفة."""
        employee_id = self.adv_emp_combo.currentData()
        if not employee_id:
            error(self, "خطأ", "يرجى اختيار موظف")
            return
        
        amount_text = self.adv_amount_input.text().strip()
        amount = float(amount_text) if amount_text else 0
        if amount <= 0:
            error(self, "خطأ", "يرجى إدخال مبلغ صحيح")
            return
        
        reason = self.adv_reason_input.text().strip()
        notes = self.adv_notes_input.text().strip()
        
        try:
            db_manager.add_advance(employee_id, amount, reason, notes, today_str(), self.current_user.get("id"))
            info(self, "تم", "تم إعطاء السلفة بنجاح")
            self.adv_amount_input.clear()
            self.adv_reason_input.clear()
            self.adv_notes_input.clear()
            self.refresh()
        except Exception as e:
            error(self, "خطأ", f"حدث خطأ: {str(e)}")

    # ═══════════════════════════════════════════════════════════════
    # تبويب 4: الرواتب والسجل المالي
    # ═══════════════════════════════════════════════════════════════

    def _build_salaries_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)

        # ── شريط الشهر ─────────────────────────────────────────
        top_bar = QHBoxLayout()
        top_bar.setSpacing(10)

        top_bar.addWidget(QLabel("شهر:"))
        self.sal_month_combo = QComboBox()
        current_year = QDate.currentDate().year()
        current_month = QDate.currentDate().month()
        self.sal_month_combo.addItem(f"{current_year}-{current_month:02d}", (current_year, current_month))
        for y in range(current_year, current_year - 3, -1):
            for m in range(12, 0, -1):
                if y == current_year and m > current_month:
                    continue
                self.sal_month_combo.addItem(f"{y}-{m:02d}", (y, m))
        self.sal_month_combo.setStyleSheet(self._input_style())
        top_bar.addWidget(self.sal_month_combo)

        show_btn = QPushButton("عرض")
        show_btn.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6; 
                color: white; 
                border: none;
                border-radius: 6px; 
                padding: 8px 20px; 
                font-weight: bold;
            }
            QPushButton:hover { background-color: #2563eb; }
        """)
        show_btn.clicked.connect(self._show_salaries)
        top_bar.addWidget(show_btn)
        top_bar.addStretch()

        layout.addLayout(top_bar)

        # ── الجدول ─────────────────────────────────────────────
        self.sal_table = QTableWidget()
        self.sal_table.setColumnCount(8)
        self.sal_table.setHorizontalHeaderLabels([
            "الموظف", "نظام القبض", "الراتب", "سلف معلقة", "الصافي", "الحالة", "صرف", "سجل"
        ])
        self.sal_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.sal_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.sal_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.sal_table.verticalHeader().setVisible(False)
        self.sal_table.setAlternatingRowColors(True)
        self.sal_table.setStyleSheet("""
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
        hdr = self.sal_table.horizontalHeader()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for i in [1, 2, 3, 4, 5, 6, 7]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)
        
        layout.addWidget(self.sal_table)
        return widget

    def _show_salaries(self):
        """عرض رواتب الشهر المحدد."""
        month_data = self.sal_month_combo.currentData()
        if not month_data:
            return
        year, month = month_data
        self._load_salaries(year, month)

    def _load_salaries(self, year, month):
        """تحميل بيانات الرواتب."""
        employees = db_manager.get_all_employees()
        self.sal_table.setRowCount(len(employees))
        
        for i, emp in enumerate(employees):
            emp_id = emp["id"]
            
            # الموظف
            name_item = QTableWidgetItem(emp["name"])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.sal_table.setItem(i, 0, name_item)
            
            # نظام القبض
            pay_type = emp.get("position") or "شهري"
            pay_item = QTableWidgetItem(pay_type)
            pay_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sal_table.setItem(i, 1, pay_item)
            
            # الراتب
            salary = emp.get("salary", 0)
            sal_item = QTableWidgetItem(fmt_money(salary))
            sal_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sal_table.setItem(i, 2, sal_item)
            
            # سلف معلقة
            advances = db_manager.get_all_advances(include_settled=False)
            emp_advances = sum(a["remaining"] for a in advances if a["employee_id"] == emp_id)
            adv_item = QTableWidgetItem(fmt_money(emp_advances))
            adv_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            adv_item.setForeground(QColor("#ef4444"))
            self.sal_table.setItem(i, 3, adv_item)
            
            # الصافي
            net = salary - emp_advances
            net_item = QTableWidgetItem(fmt_money(net))
            net_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            net_item.setForeground(QColor("#22c55e"))
            self.sal_table.setItem(i, 4, net_item)
            
            # الحالة
            status = "مُسدد" if net <= 0 else "مستحق"
            status_item = QTableWidgetItem(status)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if status == "مُسدد":
                status_item.setForeground(QColor("#22c55e"))
            else:
                status_item.setForeground(QColor("#f59e0b"))
            self.sal_table.setItem(i, 5, status_item)
            
            # زرار صرف
            pay_btn = QPushButton("صرف")
            pay_btn.setStyleSheet("""
                QPushButton {
                    background-color: #22c55e; 
                    color: white; 
                    border: none;
                    border-radius: 4px; 
                    padding: 5px 12px; 
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #16a34a; }
            """)
            pay_btn.clicked.connect(lambda checked, e=emp: self._pay_salary(e))
            self.sal_table.setCellWidget(i, 6, pay_btn)
            
            # زرار سجل
            history_btn = QPushButton("سجل")
            history_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3b82f6; 
                    color: white; 
                    border: none;
                    border-radius: 4px; 
                    padding: 5px 12px; 
                    font-weight: bold;
                }
                QPushButton:hover { background-color: #2563eb; }
            """)
            history_btn.clicked.connect(lambda checked, e=emp: self._show_salary_history(e))
            self.sal_table.setCellWidget(i, 7, history_btn)

    def _show_salary_history(self, emp):
        """عرض سجل رواتب الموظف."""
        info(self, "سجل الرواتب", f"سيتم عرض سجل رواتب: {emp['name']}")

    # ═══════════════════════════════════════════════════════════════
    # Refresh
    # ═══════════════════════════════════════════════════════════════

    def refresh(self):
        """تحديث كل البيانات."""
        self._refresh_employees()
        self._refresh_attendance()
        self._refresh_advances()

    def _refresh_employees(self):
        """تحديث جدول الموظفين."""
        employees = db_manager.get_all_employees()
        self.emp_table.setRowCount(len(employees))
        
        for i, e in enumerate(employees):
            # م
            num_item = QTableWidgetItem(str(i + 1))
            num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.emp_table.setItem(i, 0, num_item)
            
            # الاسم
            name_item = QTableWidgetItem(e["name"])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.emp_table.setItem(i, 1, name_item)
            
            # الهاتف
            phone_item = QTableWidgetItem(e.get("phone") or "-")
            phone_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.emp_table.setItem(i, 2, phone_item)
            
            # الراتب
            sal_item = QTableWidgetItem(f"{fmt_money(e.get('salary', 0))} ج.م")
            sal_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.emp_table.setItem(i, 3, sal_item)
            
            # نظام القبض
            pay_type = e.get("position") or "شهري"
            pay_item = QTableWidgetItem(pay_type)
            pay_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.emp_table.setItem(i, 4, pay_item)
            
            # ملف كامل - زرار كبير وواضح
            file_btn = QPushButton("📁 ملف كامل")
            file_btn.setStyleSheet("""
                QPushButton {
                    background-color: #6b7280; 
                    color: white; 
                    border: none;
                    border-radius: 4px; 
                    padding: 8px 30px;
                    font-weight: bold;
                    font-size: 12px;
                }
                QPushButton:hover { background-color: #4b5563; }
            """)
            file_btn.setFixedHeight(32)
            file_btn.clicked.connect(lambda checked, emp=e: self._edit_employee(emp))
            self.emp_table.setCellWidget(i, 5, file_btn)
            
            # إجراء - أزرار كبيرة وواضحة
            actions = QWidget()
            al = QHBoxLayout(actions)
            al.setContentsMargins(5, 5, 5, 5)
            al.setSpacing(8)
            
            edit_btn = QPushButton("✏️ تعديل")
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3b82f6; 
                    color: white; 
                    border: none;
                    border-radius: 4px; 
                    padding: 8px 30px;
                    font-weight: bold;
                    font-size: 12px;
                }
                QPushButton:hover { background-color: #2563eb; }
            """)
            edit_btn.setFixedHeight(32)
            edit_btn.setToolTip("تعديل")
            edit_btn.clicked.connect(lambda checked, emp=e: self._edit_employee(emp))
            al.addWidget(edit_btn)
            
            del_btn = QPushButton("️ حذف")
            del_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc2626; 
                    color: white; 
                    border: none;
                    border-radius: 4px; 
                    padding: 8px 20px;
                    font-weight: bold;
                    font-size: 12px;
                }
                QPushButton:hover { background-color: #b91c1c; }
            """)
            del_btn.setFixedHeight(32)
            del_btn.setToolTip("حذف")
            del_btn.clicked.connect(lambda checked, eid=e["id"]: self._delete_employee(eid))
            al.addWidget(del_btn)
            
            self.emp_table.setCellWidget(i, 6, actions)
        
        # ضبط ارتفاع الصفوف
        for i in range(self.emp_table.rowCount()):
            self.emp_table.setRowHeight(i, 65)

    def _refresh_attendance(self):
        """تحديث جدول الحضور."""
        date = self.att_date_edit.date().toString("yyyy-MM-dd")
        employees = db_manager.get_all_employees()
        attendance = db_manager.get_attendance_by_date(date)
        att_map = {a["employee_id"]: a for a in attendance}
        
        self.att_table.setRowCount(len(employees))
        
        for i, emp in enumerate(employees):
            emp_id = emp["id"]
            
            # الموظف (مع حفظ ID)
            name_item = QTableWidgetItem(emp["name"])
            name_item.setData(Qt.ItemDataRole.UserRole, emp_id)
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.att_table.setItem(i, 0, name_item)
            
            # الحالة - ComboBox كبير في widget
            status_widget = QWidget()
            status_layout = QHBoxLayout(status_widget)
            status_layout.setContentsMargins(5, 5, 5, 5)
            
            status_combo = QComboBox()
            status_combo.addItems(["حاضر", "غائب", "إجازة", "نصف يوم"])
            status_combo.setStyleSheet("""
                QComboBox {
                    background-color: #334155;
                    color: white;
                    border: 1px solid #475569;
                    border-radius: 4px;
                    padding: 8px;
                    font-size: 12px;
                }
            """)
            status_combo.setFixedHeight(32)
            if emp_id in att_map:
                idx = status_combo.findText(att_map[emp_id].get("status", "حاضر"))
                if idx >= 0:
                    status_combo.setCurrentIndex(idx)
            status_layout.addWidget(status_combo)
            self.att_table.setCellWidget(i, 1, status_widget)
            
            # الحضور - TimeEdit كبير في widget
            check_in_widget = QWidget()
            check_in_layout = QHBoxLayout(check_in_widget)
            check_in_layout.setContentsMargins(5, 5, 5, 5)
            
            check_in = QTimeEdit()
            check_in.setDisplayFormat("HH:mm")
            check_in.setStyleSheet("""
                QTimeEdit {
                    background-color: #334155;
                    color: white;
                    border: 1px solid #475569;
                    border-radius: 4px;
                    padding: 8px;
                    font-size: 12px;
                }
            """)
            check_in.setFixedHeight(32)
            if emp_id in att_map and att_map[emp_id].get("check_in"):
                check_in.setTime(QTime.fromString(att_map[emp_id]["check_in"], "HH:mm"))
            check_in_layout.addWidget(check_in)
            self.att_table.setCellWidget(i, 2, check_in_widget)
            
            # الانصراف - TimeEdit كبير في widget
            check_out_widget = QWidget()
            check_out_layout = QHBoxLayout(check_out_widget)
            check_out_layout.setContentsMargins(5, 5, 5, 5)
            
            check_out = QTimeEdit()
            check_out.setDisplayFormat("HH:mm")
            check_out.setStyleSheet("""
                QTimeEdit {
                    background-color: #334155;
                    color: white;
                    border: 1px solid #475569;
                    border-radius: 4px;
                    padding: 8px;
                    font-size: 12px;
                }
            """)
            check_out.setFixedHeight(32)
            if emp_id in att_map and att_map[emp_id].get("check_out"):
                check_out.setTime(QTime.fromString(att_map[emp_id]["check_out"], "HH:mm"))
            check_out_layout.addWidget(check_out)
            self.att_table.setCellWidget(i, 3, check_out_widget)
            
            # ملاحظات
            notes_item = QTableWidgetItem("")
            if emp_id in att_map:
                notes_item.setText(att_map[emp_id].get("notes") or "")
            self.att_table.setItem(i, 4, notes_item)
        
        # ضبط ارتفاع الصفوف
        for i in range(self.att_table.rowCount()):
            self.att_table.setRowHeight(i, 65)

    def _refresh_advances(self):
        """تحديث جدول السلف."""
        include_settled = self.show_settled_checkbox.isChecked()
        advances = db_manager.get_all_advances(include_settled)
        
        # تحديث combo الموظفين
        self.adv_emp_combo.clear()
        self.adv_emp_combo.addItem("-- اختر موظف --", None)
        employees = db_manager.get_all_employees()
        for emp in employees:
            self.adv_emp_combo.addItem(emp["name"], emp["id"])
        
        self.adv_table.setRowCount(len(advances))
        
        for i, a in enumerate(advances):
            # الموظف
            name_item = QTableWidgetItem(a.get("employee_name") or "-")
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.adv_table.setItem(i, 0, name_item)
            
            # المبلغ الكلي
            amount_item = QTableWidgetItem(fmt_money(a.get("amount", 0)))
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.adv_table.setItem(i, 1, amount_item)
            
            # المدفوع
            paid_item = QTableWidgetItem(fmt_money(a.get("paid", 0)))
            paid_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            paid_item.setForeground(QColor("#22c55e"))
            self.adv_table.setItem(i, 2, paid_item)
            
            # المتبقي
            remaining = a.get("remaining", 0)
            rem_item = QTableWidgetItem(fmt_money(remaining))
            rem_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if remaining > 0:
                rem_item.setForeground(QColor("#ef4444"))
            self.adv_table.setItem(i, 3, rem_item)
            
            # التاريخ
            date_item = QTableWidgetItem(arabic_date(a.get("date") or ""))
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.adv_table.setItem(i, 4, date_item)
            
            # ملاحظات
            notes = a.get("notes") or a.get("reason") or "-"
            notes_item = QTableWidgetItem(notes)
            notes_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.adv_table.setItem(i, 5, notes_item)
            
            # سداد نقدي
            if remaining > 0:
                pay_btn = QPushButton("سداد")
                pay_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #22c55e; 
                        color: white; 
                        border: none;
                        border-radius: 4px; 
                        padding: 5px 12px; 
                        font-weight: bold;
                    }
                    QPushButton:hover { background-color: #16a34a; }
                """)
                pay_btn.clicked.connect(lambda checked, adv=a: self._pay_advance(adv))
                self.adv_table.setCellWidget(i, 6, pay_btn)
            else:
                settled_lbl = QLabel("✅ مُسدد")
                settled_lbl.setStyleSheet("color: #22c55e; font-weight: bold;")
                settled_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.adv_table.setCellWidget(i, 6, settled_lbl)

    def _pay_advance(self, advance):
        """فتح نافذة سداد السلفة."""
        dlg = PayAdvanceDialog(self, self.current_user, advance)
        dlg.exec()
        self.refresh()

    def _edit_employee(self, emp):
        dlg = AddEmployeeDialog(self, emp)
        dlg.exec()
        self.refresh()

    def _delete_employee(self, eid):
        if confirm(self, "تأكيد الحذف", "هل تريد حذف هذا الموظف؟"):
            db_manager.delete_employee(eid)
            self.refresh()

    def _pay_salary(self, emp):
        dlg = PaySalaryDialog(self, self.current_user, emp)
        dlg.exec()
        self.refresh()

    def _input_style(self):
        return """
            QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox, QSpinBox, QTimeEdit {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 6px 10px;
                min-height: 32px;
            }
        """