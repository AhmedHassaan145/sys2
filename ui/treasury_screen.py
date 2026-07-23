from PyQt6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QDialog, QFormLayout,
    QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox, QAbstractItemView,
    QWidget, QGridLayout
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QCursor, QColor

from ui.base_screen import BaseScreen
from database import db_manager
from utils.helpers import fmt_money, today_str, confirm, info, error


class AddLiquidityDialog(QDialog):
    """نافذة إضافة سيولة / رصيد افتتاحي."""

    def __init__(self, parent, user):
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("إضافة سيولة / رصيد افتتاحي")
        self.setFixedSize(420, 280)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        title = QLabel("إضافة سيولة / رصيد افتتاحي")
        title.setStyleSheet("color: #f59e0b; font-size: 16px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(12)

        self.amount_spin = QDoubleSpinBox()
        self.amount_spin.setRange(0.01, 99999999)
        self.amount_spin.setDecimals(2)
        self.amount_spin.setSuffix(" ج.م")
        form.addRow("المبلغ:", self.amount_spin)

        self.desc_edit = QLineEdit()
        self.desc_edit.setPlaceholderText("ملاحظة / وصف")
        form.addRow("الوصف:", self.desc_edit)

        self.date_edit = QDateEdit(QDate.fromString(today_str(), "yyyy-MM-dd"))
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        form.addRow("التاريخ:", self.date_edit)

        layout.addLayout(form)

        btns = QHBoxLayout()
        save_btn = QPushButton("💾 حفظ")
        save_btn.setObjectName("btn_green")
        save_btn.setFixedHeight(38)
        save_btn.clicked.connect(self._save)
        cancel_btn = QPushButton("إلغاء")
        cancel_btn.setObjectName("btn_red")
        cancel_btn.setFixedHeight(38)
        cancel_btn.clicked.connect(self.reject)
        btns.addWidget(save_btn)
        btns.addWidget(cancel_btn)
        layout.addLayout(btns)

    def _save(self):
        amount = self.amount_spin.value()
        desc = self.desc_edit.text().strip()
        date = self.date_edit.date().toString("yyyy-MM-dd")
        db_manager.add_treasury_transaction(
            "وارد", desc or "رصيد افتتاحي", amount, date, self.user["id"]
        )
        info(self, "تم", "تم إضافة السيولة بنجاح")
        self.accept()


class FinanceCard(QWidget):
    """كارت مالي ملون - العنوان فوق والقيمة تحت."""

    def __init__(self, title, value, bg_color, icon=""):
        super().__init__()
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setMinimumSize(200, 100)
        self.setStyleSheet(f"""
            background-color: {bg_color};
            border-radius: 10px;
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(6)

        # الصف العلوي: الأيقونة + العنوان
        top = QHBoxLayout()
        top.setSpacing(8)

        if icon:
            icon_lbl = QLabel(icon)
            icon_lbl.setStyleSheet("font-size: 18px; background: transparent; color: white;")
            top.addWidget(icon_lbl)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 13px;
                background: transparent;
            }
        """)
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        top.addWidget(title_lbl)
        top.addStretch()
        layout.addLayout(top)

        layout.addStretch()

        # القيمة
        self.value_lbl = QLabel(str(value))
        self.value_lbl.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 26px;
                font-weight: bold;
                background: transparent;
            }
        """)
        self.value_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.value_lbl)

    def update_value(self, value):
        self.value_lbl.setText(str(value))


class TreasuryScreen(BaseScreen):
    def __init__(self, user):
        super().__init__(user)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(14)

        # ── Header: العنوان + زر إضافة سيولة ─────────────────────────
        header = QHBoxLayout()
        title = QLabel("  المركز المالي والأرباح")
        title.setStyleSheet("color: #f59e0b; font-size: 18px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignRight)

        add_btn = QPushButton("➕ إضافة سيولة / رصيد افتتاحي")
        add_btn.setObjectName("btn_green")
        add_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        add_btn.setFixedHeight(36)
        add_btn.clicked.connect(self._add_liquidity)

        header.addWidget(add_btn)
        header.addStretch()
        header.addWidget(title)
        layout.addLayout(header)

        # ── فلتر الفترة + زر احسب الأرباح ─────────────────────────────
        filter_row = QHBoxLayout()
        filter_row.setSpacing(10)

        self.date_from = QDateEdit(QDate.currentDate().addDays(-30))
        self.date_from.setCalendarPopup(True)
        self.date_from.setDisplayFormat("yyyy-MM-dd")
        self.date_from.setStyleSheet("""
            QDateEdit {
                background-color: #1e293b;
                color: white;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 6px 10px;
                min-height: 32px;
            }
        """)

        self.date_to = QDateEdit(QDate.currentDate())
        self.date_to.setCalendarPopup(True)
        self.date_to.setDisplayFormat("yyyy-MM-dd")
        self.date_to.setStyleSheet("""
            QDateEdit {
                background-color: #1e293b;
                color: white;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 6px 10px;
                min-height: 32px;
            }
        """)

        calc_btn = QPushButton("🧮 احسب الأرباح")
        calc_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 20px;
                font-weight: bold;
                min-height: 32px;
            }
            QPushButton:hover { background-color: #1d4ed8; }
        """)
        calc_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        calc_btn.clicked.connect(self.refresh)

        from_lbl = QLabel("الفترة من:")
        from_lbl.setStyleSheet("color: #cbd5e1; background: transparent;")
        to_lbl = QLabel("إلى:")
        to_lbl.setStyleSheet("color: #cbd5e1; background: transparent;")

        filter_row.addWidget(calc_btn)
        filter_row.addStretch()
        filter_row.addWidget(self.date_from)
        filter_row.addWidget(from_lbl)
        filter_row.addWidget(self.date_to)
        filter_row.addWidget(to_lbl)

        layout.addLayout(filter_row)

        # ─ الكروت المالية (3x2) ──────────────────────────────────────
        cards_grid = QGridLayout()
        cards_grid.setSpacing(12)

        # الصف الأول
        self.card_balance = FinanceCard(
            "رصيد الخزنة الحالي (السيولة)", "0.00 ج.م", "#1e3a5f", ""
        )
        self.card_sales = FinanceCard(
            "إجمالي المبيعات (في الفترة)", "0.00 ج.م", "#0d9488", "🛒"
        )
        self.card_cogs = FinanceCard(
            "تكلفة البضاعة المباعة", "0.00 ج.م", "#64748b", "📦"
        )

        # الصف الثاني
        self.card_profit = FinanceCard(
            "مجمل الربح (قبل المصاريف)", "0.00 ج.م", "#f59e0b", "📈"
        )
        self.card_expenses = FinanceCard(
            "المصروفات والرواتب", "0.00 ج.م", "#dc2626", "💸"
        )
        self.card_net = FinanceCard(
            "صافي الربح النهائي", "0.00 ج.م", "#9333ea", ""
        )

        cards_grid.addWidget(self.card_balance, 0, 0)
        cards_grid.addWidget(self.card_sales, 0, 1)
        cards_grid.addWidget(self.card_cogs, 0, 2)
        cards_grid.addWidget(self.card_profit, 1, 0)
        cards_grid.addWidget(self.card_expenses, 1, 1)
        cards_grid.addWidget(self.card_net, 1, 2)

        layout.addLayout(cards_grid)

        # ── عنوان الجدول ──────────────────────────────────────────────
        table_title = QLabel("سجل الحركات المالية خلال الفترة المحددة:")
        table_title.setStyleSheet("color: #cbd5e1; font-size: 13px; background: transparent;")
        table_title.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(table_title)

        # ── جدول الحركات ─────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["التاريخ", "النوع", "المبلغ", "التصنيف", "البيان"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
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
                padding: 8px;
                border: none;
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
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

    def _add_liquidity(self):
        dlg = AddLiquidityDialog(self, self.current_user)
        dlg.exec()
        self.refresh()

    def refresh(self):
        """تحديث البيانات."""
        try:
            # رصيد الخزنة
            bal = db_manager.get_treasury_balance()
            self.card_balance.update_value(f"{fmt_money(bal.get('balance', 0))} ج.م")

            # الفترة المحددة
            date_from = self.date_from.date().toString("yyyy-MM-dd")
            date_to = self.date_to.date().toString("yyyy-MM-dd")

            # إجمالي المبيعات في الفترة
            sales = db_manager.get_sales_in_period(date_from, date_to)
            self.card_sales.update_value(f"{fmt_money(sales)} ج.م")

            # تكلفة البضاعة المباعة
            cogs = db_manager.get_cogs_in_period(date_from, date_to)
            self.card_cogs.update_value(f"{fmt_money(cogs)} ج.م")

            # مجمل الربح
            gross_profit = float(sales) - float(cogs)
            self.card_profit.update_value(f"{fmt_money(gross_profit)} ج.م")

            # المصروفات والرواتب
            expenses = db_manager.get_expenses_in_period(date_from, date_to)
            self.card_expenses.update_value(f"{fmt_money(expenses)} ج.م")

            # صافي الربح
            net_profit = gross_profit - float(expenses)
            self.card_net.update_value(f"{fmt_money(net_profit)} ج.م")

            # تحديث الجدول - حركات الخزنة في الفترة
            transactions = db_manager.get_treasury_transactions_by_period(date_from, date_to)
            self.table.setRowCount(len(transactions))
            for i, t in enumerate(transactions):
                color = "#22c55e" if t.get("type") == "وارد" else "#ef4444"
                
                # التاريخ
                self._set_item(i, 0, t.get("date", ""))
                
                # النوع
                type_item = QTableWidgetItem(t.get("type", ""))
                type_item.setForeground(QColor(color))
                type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 1, type_item)

                # المبلغ
                amount_item = QTableWidgetItem(f"{fmt_money(t.get('amount', 0))} ج.م")
                amount_item.setForeground(QColor(color))
                amount_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(i, 2, amount_item)

                # التصنيف (reference_type)
                ref_type = t.get("reference_type", "") or "عادي"
                self._set_item(i, 3, ref_type)
                
                # البيان (الوصف)
                self._set_item(i, 4, t.get("description", ""), align_right=True)

        except Exception as e:
            print(f"Error refreshing treasury: {e}")

    def _set_item(self, row, col, text, align_right=False):
        item = QTableWidgetItem(str(text))
        if align_right:
            item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        else:
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.table.setItem(row, col, item)