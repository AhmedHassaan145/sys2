from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QLineEdit, QComboBox, QDoubleSpinBox,
    QWidget, QGroupBox, QGridLayout, QDateEdit, QMessageBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QCursor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, today_str, info, error, confirm


class ExpensesScreen(BaseScreen):
    """شاشة إدارة المصروفات."""

    def __init__(self, user, parent=None):
        super().__init__(user)
        self.parent_window = parent
        self.categories = []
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
        title = QLabel("إدارة وتسجيل المصروفات العامة")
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

        # ── Add Expense Form ──────────────────────────────────────
        form_group = QGroupBox("تسجيل مصروف جديد")
        form_group.setStyleSheet("""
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
        form_layout = QGridLayout(form_group)
        form_layout.setSpacing(12)

        # بند المصروف (التصنيف)
        form_layout.addWidget(QLabel("بند المصروف:"), 0, 3)
        self.category_combo = QComboBox()
        self.category_combo.setStyleSheet("""
            QComboBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 6px;
            }
        """)
        form_layout.addWidget(self.category_combo, 0, 2)

        # المبلغ
        form_layout.addWidget(QLabel("المبلغ (ج.م):"), 0, 1)
        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0, 9999999)
        self.amount_spin.setValue(0.00)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setStyleSheet("""
            QDoubleSpinBox {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 6px;
            }
        """)
        form_layout.addWidget(self.amount_spin, 0, 0)

        # التاريخ
        form_layout.addWidget(QLabel("التاريخ:"), 1, 3)
        self.date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("yyyy/MM/dd")
        self.date_edit.setStyleSheet("""
            QDateEdit {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 6px;
            }
        """)
        form_layout.addWidget(self.date_edit, 1, 2)

        # بيان المصروف
        form_layout.addWidget(QLabel("بيان المصروف:"), 1, 1)
        self.description_edit = QLineEdit()
        self.description_edit.setPlaceholderText("ملاحظات إضافية أو بيان المصروف...")
        self.description_edit.setStyleSheet("""
            QLineEdit {
                background-color: #334155;
                color: white;
                border: 1px solid #475569;
                border-radius: 5px;
                padding: 6px;
            }
        """)
        form_layout.addWidget(self.description_edit, 1, 0, 1, 2)

        # زرار تسجيل
        save_btn = QPushButton("💾 تسجيل المصروف الآن")
        save_btn.setFixedHeight(45)
        save_btn.setStyleSheet("""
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
        save_btn.clicked.connect(self._save_expense)
        form_layout.addWidget(save_btn, 2, 0, 1, 4)

        layout.addWidget(form_group)

        # ── Expenses Table ────────────────────────────────────────
        table_group = QGroupBox("سجل المصروفات الحالية")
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

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "إجراء",
            "البيان / الملاحظات",
            "المبلغ",
            "بند المصروف",
            "تاريخ والوقت",
            "#"
        ])
        self.table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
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
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #1e293b;
                color: #f59e0b;
                padding: 10px;
                border: none;
                border-bottom: 2px solid #334155;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        # Stretch columns
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)  # البيان
        for i in [0, 2, 3, 4, 5]:
            hdr.setSectionResizeMode(i, QHeaderView.ResizeMode.ResizeToContents)

        table_layout.addWidget(self.table)
        layout.addWidget(table_group)

        # ── Bottom Info ──────────────────────────────────────────
        info_label = QLabel(" معلومة: يمكنك حذف أي مصروف بالضغط على زر الحذف")
        info_label.setStyleSheet("""
            QLabel {
                color: #22c55e;
                font-size: 12px;
                background: transparent;
                padding: 5px;
            }
        """)
        layout.addWidget(info_label)

        # تحميل البيانات
        self._load_categories()
        self.refresh()

    def _load_categories(self):
        """تحميل تصنيفات المصروفات من الداتابيز."""
        self.categories = db_manager.get_expense_categories()
        self.category_combo.clear()
        self.category_combo.addItem("-- اختر بند المصروف --", None)
        for cat in self.categories:
            self.category_combo.addItem(cat["name"], cat["id"])

    def _save_expense(self):
        """حفظ مصروف جديد في الداتابيز."""
        category_id = self.category_combo.currentData()
        category_name = self.category_combo.currentText()
        amount = self.amount_spin.value()
        description = self.description_edit.text().strip()
        date = self.date_edit.date().toString("yyyy-MM-dd")
        
        if not category_id:
            error(self, "خطأ", "الرجاء اختيار بند المصروف")
            return
        
        if amount <= 0:
            error(self, "خطأ", "الرجاء إدخال مبلغ صالح")
            return
        
        if not description:
            description = category_name
        
        try:
            db_manager.add_expense(
                category_id=category_id,
                category_name=category_name,
                description=description,
                amount=amount,
                date=date,
                user_id=self.current_user.get("id")
            )
            info(self, "تم", "تم تسجيل المصروف بنجاح")
            
            # تفريغ الحقول
            self.amount_spin.setValue(0.00)
            self.description_edit.clear()
            self.category_combo.setCurrentIndex(0)
            
            # تحديث الجدول
            self.refresh()
            
        except Exception as e:
            error(self, "خطأ", f"حدث خطأ أثناء الحفظ: {str(e)}")

    def _delete_expense(self, expense_id):
        """حذف مصروف."""
        if confirm(self, "تأكيد الحذف", "هل أنت متأكد من حذف هذا المصروف؟"):
            try:
                db_manager.delete_expense(expense_id)
                info(self, "تم", "تم حذف المصروف بنجاح")
                self.refresh()
            except Exception as e:
                error(self, "خطأ", f"حدث خطأ أثناء الحذف: {str(e)}")

    def _go_back(self):
        """الرجوع للشاشة الرئيسية."""
        if self.parent_window:
            self.parent_window.sections_stack.setCurrentIndex(0)

    def refresh(self):
        """تحديث قائمة المصروفات من الداتابيز."""
        expenses = db_manager.get_all_expenses()
        self.table.setRowCount(len(expenses))
        
        for i, expense in enumerate(expenses):
            # ID
            id_item = QTableWidgetItem(str(expense["id"]))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 5, id_item)

            # التاريخ والوقت
            date_str = expense.get("date", "")
            time_str = expense.get("created_at", "").split(" ")[-1] if expense.get("created_at") else ""
            datetime_str = f"{date_str} {time_str}" if time_str else date_str
            date_item = QTableWidgetItem(datetime_str)
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 4, date_item)

            # بند المصروف
            category_item = QTableWidgetItem(expense.get("category_name") or "-")
            category_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(i, 3, category_item)

            # المبلغ
            amount_item = QTableWidgetItem(fmt_money(expense.get("amount", 0)))
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            amount_item.setForeground(Qt.GlobalColor.green)
            self.table.setItem(i, 2, amount_item)

            # البيان / الملاحظات
            desc_item = QTableWidgetItem(expense.get("description") or "-")
            desc_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(i, 1, desc_item)

            # زرار حذف
            delete_btn = QPushButton("🗑️ حذف")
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
            delete_btn.clicked.connect(lambda checked, eid=expense["id"]: self._delete_expense(eid))
            self.table.setCellWidget(i, 0, delete_btn)