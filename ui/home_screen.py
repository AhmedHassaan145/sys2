from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, QPushButton
)
from PyQt6.QtCore import Qt

from database import db_manager
from utils.helpers import fmt_money


class FinanceCard(QWidget):
    """كارت مالي - العنوان فوق والقيمة تحت."""

    def __init__(self, title, value, bg_color):
        super().__init__()
        
        # منع وراثة الـ stylesheet من الأب
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        
        # تحديد الحد الأدنى للحجم
        self.setMinimumSize(300, 140)
        
        # تطبيق اللون مباشرة
        self.setStyleSheet(f"""
            background-color: {bg_color};
            border-radius: 12px;
        """)

        # layout رئيسي
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(10)

        # العنوان
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: white; font-size: 15px; background: transparent;")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(title_lbl)

        layout.addStretch()

        # القيمة
        self.value_lbl = QLabel(value)
        self.value_lbl.setStyleSheet("color: white; font-size: 32px; font-weight: bold; background: transparent;")
        self.value_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.value_lbl)

    def update_value(self, value):
        self.value_lbl.setText(str(value))


class HomeScreen(QWidget):
    def __init__(self, user):
        super().__init__()
        self.current_user = user
        
        # خلفية الشاشة
        self.setStyleSheet("background-color: #1a1a1a;")
        
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 20)
        layout.setSpacing(20)

        # ── عنوان القسم ───────────────────────────────────────────────
        section_title = QLabel("الوضع المالي للخزنة (اليوم)")
        section_title.setStyleSheet("""
            QLabel {
                color: #f59e0b;
                font-size: 18px;
                font-weight: bold;
            }
        """)
        section_title.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(section_title)

        # ── شبكة الكروت (2x2) ────────────────────────────────────────
        grid = QGridLayout()
        grid.setSpacing(15)

        # الكروت الأربعة
        self.card_income = FinanceCard("وارد اليوم", "0.00 ج.م", "#16a34a")
        self.card_treasury = FinanceCard("رصيد الخزنة الحالي", "0.00 ج.م", "#2563eb")
        self.card_net = FinanceCard("صافي حركة اليوم", "0.00 ج.م", "#9333ea")
        self.card_expense = FinanceCard("صادر اليوم", "0.00 ج.م", "#dc2626")

        # ترتيب الكروت في الشبكة
        grid.addWidget(self.card_income, 0, 0)      # أخضر - فوق يمين
        grid.addWidget(self.card_treasury, 0, 1)    # أزرق - فوق شمال
        grid.addWidget(self.card_net, 1, 0)         # بنفسجي - تحت يمين
        grid.addWidget(self.card_expense, 1, 1)     # أحمر - تحت شمال

        layout.addLayout(grid)
        layout.addStretch()

        # ─ زر تحديث البيانات ────────────────────────────────────────
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.update_btn = QPushButton("تحديث البيانات")
        self.update_btn.setStyleSheet("""
            QPushButton {
                background-color: #374151;
                color: white;
                font-size: 14px;
                border: none;
                border-radius: 8px;
                padding: 10px 30px;
            }
            QPushButton:hover {
                background-color: #4b5563;
            }
        """)
        self.update_btn.setMinimumHeight(40)
        self.update_btn.clicked.connect(self.refresh)

        btn_layout.addWidget(self.update_btn)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

    def refresh(self):
        """تحديث البيانات."""
        try:
            stats = db_manager.get_dashboard_stats()
            
            treasury = fmt_money(stats.get('treasury_balance', 0))
            income = fmt_money(stats.get('sales_today', 0))
            expense = fmt_money(stats.get('purchases_today', 0))
            
            # حساب الصافي
            try:
                income_val = float(income.replace(',', ''))
                expense_val = float(expense.replace(',', ''))
                net = income_val - expense_val
                net_str = f"{net:,.2f}"
            except:
                net_str = "0.00"

            self.card_treasury.update_value(f"{treasury} ج.م")
            self.card_income.update_value(f"{income} ج.م")
            self.card_expense.update_value(f"{expense} ج.م")
            self.card_net.update_value(f"{net_str} ج.م")
            
        except Exception as e:
            print(f"Error: {e}")